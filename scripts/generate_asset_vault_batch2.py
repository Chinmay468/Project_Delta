"""
The Asset Vault — Batch 2 Generation Script
===========================================
Downloads and indexes 25 high-performing, 100% on-niche personal finance & wealth shorts
into D:\\Media\\shorts\\the_asset_vault\\ sequentially numbered from #42 onwards.
Appends entries to data/wealth_shorts/wealth_shorts_queue.json preserving posted history.
"""

import sys
import io
import json
import time
import re
from pathlib import Path
from typing import List, Dict, Any

if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace", line_buffering=True)
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace", line_buffering=True)

import yt_dlp
import cv2

ROOT = Path(__file__).resolve().parent.parent
TARGET_DIR = Path(r"D:\Media\shorts\the_asset_vault")
GLOBAL_QUEUE_PATH = ROOT / "data" / "wealth_shorts" / "wealth_shorts_queue.json"

# Strict on-niche channels
SOURCE_CHANNELS = [
    ("minoritymindset", "https://www.youtube.com/@MinorityMindset/shorts", 25),
    ("humphrey", "https://www.youtube.com/@humphrey/shorts", 25),
    ("grahamstephan", "https://www.youtube.com/@GrahamStephan/shorts", 15)
]

# Negative title filters to exclude non-finance/sponsored content
NEGATIVE_KEYWORDS = [
    "#ad", "sponsor", "partner", "claude", "nordvpn", "druski", "drake",
    "kanye", "dating", "girlfriend", "boyfriend", "women", "store", "teacher"
]


def sanitize_filename_title(title: str) -> str:
    clean = re.sub(r'#\S+', '', title).strip()
    clean = re.sub(r'[\\/*?:"<>|]', '', clean).strip()
    clean = re.sub(r'\s+', '_', clean)
    return clean[:35].strip("._-")


def clean_hook_title(raw_title: str) -> str:
    clean = re.sub(r'#\S+', '', raw_title).strip()
    clean = re.sub(r'[|].*', '', clean).strip()
    clean = re.sub(r'\s+', ' ', clean).strip(" -:")
    if not clean.lower().endswith("#shorts"):
        if len(clean) + len(" #Shorts") <= 60:
            clean = f"{clean} #Shorts"
        else:
            clean = f"{clean[:50].strip()} #Shorts"
    return clean


def extract_thumbnail(video_path: Path) -> Path:
    thumb_path = video_path.with_suffix(".jpg")
    if thumb_path.exists() and thumb_path.stat().st_size > 1000:
        return thumb_path
    try:
        cap = cv2.VideoCapture(str(video_path))
        cap.set(cv2.CAP_PROP_POS_MSEC, 1500)
        ret, frame = cap.read()
        if not ret:
            cap.set(cv2.CAP_PROP_POS_MSEC, 0)
            ret, frame = cap.read()
        cap.release()
        if ret and frame is not None:
            cv2.imwrite(str(thumb_path), frame)
            return thumb_path
    except Exception as e:
        print(f"    [WARN] Thumbnail extraction error: {e}")
    return None


def fetch_candidates(existing_ids: set, target_count: int = 25) -> List[Dict[str, Any]]:
    candidates = []
    seen = set(existing_ids)

    for name, url, limit in SOURCE_CHANNELS:
        print(f"[FETCH] Scanning top {limit} shorts from {name}...")
        ydl_opts = {
            "quiet": True,
            "extract_flat": "in_playlist",
            "playlistend": limit,
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            try:
                info = ydl.extract_info(url, download=False)
                for entry in info.get("entries", []):
                    vid_id = entry.get("id")
                    title = entry.get("title", "")
                    if not vid_id or vid_id in seen:
                        continue
                    
                    t_lower = title.lower()
                    if any(kw in t_lower for kw in NEGATIVE_KEYWORDS):
                        continue

                    seen.add(vid_id)
                    entry["source_channel"] = name
                    candidates.append(entry)
                    if len(candidates) >= target_count:
                        break
            except Exception as e:
                print(f"❌ Error fetching from {name}: {e}")

        if len(candidates) >= target_count:
            break

    return candidates[:target_count]


def main():
    TARGET_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Load current global queue
    if GLOBAL_QUEUE_PATH.exists():
        with open(GLOBAL_QUEUE_PATH, "r", encoding="utf-8") as f:
            queue_data = json.load(f)
    else:
        queue_data = {
            "channel": "@theassetvault",
            "niche": "Wealth & Money Psychology",
            "queue": [],
            "mega_folder": "https://mega.nz/folder/PkJCxZiK#Hifq4nNRbUKvVWOzTnNXIQ"
        }

    queue_list = queue_data.get("queue", [])
    existing_ids = {x.get("id", "").replace("asset_vault_", "") for x in queue_list}
    last_index = max([x.get("index", 0) for x in queue_list], default=0)
    print(f"Existing queue items: {len(queue_list)} | Highest index: #{last_index}")

    target_count = 25
    candidates = fetch_candidates(existing_ids, target_count=target_count)
    print(f"Selected {len(candidates)} high-CTR candidates for download.")

    new_items = []
    start_idx = last_index + 1

    for i, entry in enumerate(candidates):
        cur_idx = start_idx + i
        vid_id = entry["id"]
        raw_title = entry.get("title", f"Wealth_Short_{cur_idx}")
        clean_file_t = sanitize_filename_title(raw_title)
        filename = f"asset_vault_{cur_idx:02d}_{clean_file_t}_{vid_id}.mp4"
        out_path = TARGET_DIR / filename
        source_url = f"https://www.youtube.com/shorts/{vid_id}"

        print(f"\n[{cur_idx:02d}/{start_idx + len(candidates) - 1}] Downloading: {raw_title[:60]}")

        if not out_path.exists() or out_path.stat().st_size == 0:
            dl_opts = {
                "outtmpl": str(out_path),
                "format": "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
                "quiet": True,
                "no_warnings": True,
                "overwrites": True
            }
            try:
                with yt_dlp.YoutubeDL(dl_opts) as ydl:
                    ydl.download([source_url])
            except Exception as err:
                print(f"    ❌ Download failed: {err}")
                continue

        if out_path.exists() and out_path.stat().st_size > 0:
            thumb = extract_thumbnail(out_path)
            size_mb = out_path.stat().st_size / (1024 * 1024)
            print(f"    ✅ Ready: {filename} ({size_mb:.1f} MB)")

            hook_title = clean_hook_title(raw_title)
            desc_hook = hook_title.replace("#Shorts", "").strip()
            desc = (
                f"{desc_hook}\n\n"
                "Daily financial wisdom, wealth-building strategies, and success mindsets.\n\n"
                "💰 The Asset Vault — daily wealth-building strategies, investing insights, and financial mindset.\n"
                "🔔 Subscribe to @theassetvault000 for daily wealth & financial freedom lessons!\n"
                "💬 What is your #1 money rule? Let us know below!\n\n"
                "#Shorts #Finance #Wealth #Money #Investing #Business #Success #FinancialFreedom"
            )

            tags = [
                "Shorts", "Finance", "Wealth", "Money", "Investing",
                "Business", "Success", "Financial Freedom", "Assets",
                "Passive Income", "Millionaire Mindset", "The Asset Vault"
            ]

            item = {
                "index": cur_idx,
                "id": f"asset_vault_{vid_id}",
                "video_id": vid_id,
                "source_url": source_url,
                "source_channel": entry.get("source_channel", ""),
                "title": hook_title,
                "clean_title": clean_file_t,
                "description": desc,
                "tags": tags,
                "filename": filename,
                "video_path": str(out_path),
                "local_path": str(out_path),
                "thumbnail_path": str(thumb) if thumb else "",
                "duration": 30.0,
                "status": "pending",
                "channel": "@theassetvault000",
                "mega_folder": queue_data.get("mega_folder", "https://mega.nz/folder/PkJCxZiK#Hifq4nNRbUKvVWOzTnNXIQ"),
                "created_at": time.strftime("%Y-%m-%dT%H:%M:%S")
            }
            new_items.append(item)

    print(f"\nSuccessfully downloaded and prepared {len(new_items)} new items.")

    # Append to queue
    queue_list.extend(new_items)
    queue_data["queue"] = queue_list
    queue_data["total_items"] = len(queue_list)
    queue_data["pending_items"] = sum(1 for x in queue_list if x.get("status") == "pending")
    queue_data["posted_items"] = sum(1 for x in queue_list if x.get("status") == "posted")
    queue_data["scheduled_items"] = queue_data["pending_items"]

    with open(GLOBAL_QUEUE_PATH, "w", encoding="utf-8") as f:
        json.dump(queue_data, f, indent=2, ensure_ascii=False)
    print(f"Updated global queue saved at: {GLOBAL_QUEUE_PATH}")
    print(f"Total: {queue_data['total_items']} | Pending: {queue_data['pending_items']} | Posted: {queue_data['posted_items']}")


if __name__ == "__main__":
    main()
