"""
The Asset Vault — 50 Video Batch Creator & Scheduler
======================================================
Creates a clean, ready-to-schedule folder of 50 viral Shorts for Channel 2 (@theassetvault):
- Destination: D:\\Media\\shorts\\the_asset_vault\\
- 50 MP4 files named sequentially: 01_...mp4 to 50_...mp4
- 50 JPG frame thumbnails
- upload_queue.json
- manifest.json
- meta_business_suite_schedule.csv
"""

import os
import sys
import io
import json
import time
import re
import csv
from pathlib import Path
from typing import List, Dict, Any

# Force UTF-8 encoding on Windows
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace", line_buffering=True)
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace", line_buffering=True)

import yt_dlp
import cv2

TARGET_DIR = Path(r"D:\Media\shorts\the_asset_vault")
QUEUE_PATH = TARGET_DIR / "upload_queue.json"
MANIFEST_PATH = TARGET_DIR / "manifest.json"
CSV_PATH = TARGET_DIR / "meta_business_suite_schedule.csv"
GLOBAL_QUEUE_PATH = Path(__file__).resolve().parent.parent / "data" / "wealth_shorts" / "wealth_shorts_queue.json"

# Sources to pull the 50 top videos from
SOURCE_CHANNELS = [
    ("motiversity", "https://www.youtube.com/@Motiversity/shorts", 15),
    ("minoritymindset", "https://www.youtube.com/@MinorityMindset/shorts", 15),
    ("diaryofaceo", "https://www.youtube.com/@TheDiaryOfACEO/shorts", 10),
    ("valuetainment", "https://www.youtube.com/@ValuetainmentShorts/shorts", 10),
]


def sanitize_title(title: str) -> str:
    clean = re.sub(r'#\S+', '', title).strip()
    clean = re.sub(r'[\\/*?:"<>|]', '', clean).strip()
    clean = re.sub(r'\s+', ' ', clean)
    return clean.strip(". -")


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


def fetch_source_entries() -> List[Dict[str, Any]]:
    """Fetches video metadata entries across the benchmark channels up to 50 total."""
    all_entries = []
    seen_ids = set()

    for name, url, limit in SOURCE_CHANNELS:
        print(f"[FETCH] Extracting top {limit} shorts from {name} ({url})...")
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
                    if vid_id and vid_id not in seen_ids:
                        seen_ids.add(vid_id)
                        entry["source_name"] = name
                        all_entries.append(entry)
                        if len(all_entries) >= 50:
                            break
            except Exception as e:
                print(f"❌ Error fetching from {name}: {e}")

        if len(all_entries) >= 50:
            break

    print(f"✅ Total unique viral shorts extracted: {len(all_entries)}")
    return all_entries[:50]


def create_50_video_folder():
    """Downloads, formats, and indexes 50 videos into D:\\Media\\shorts\\the_asset_vault\\."""
    TARGET_DIR.mkdir(parents=True, exist_ok=True)

    print("=" * 70)
    print("      THE ASSET VAULT — CREATING 50 VIDEO BATCH FOLDER")
    print("=" * 70)
    print(f"Target Directory: {TARGET_DIR}\n")

    # 1. Fetch 50 video entries
    entries = fetch_source_entries()
    if not entries:
        print("❌ No video entries found. Exiting.")
        return

    manifest_entries = []
    queue_entries = []

    # 2. Process & download 1 to 50
    print("\n[DOWNLOAD & FORMAT] Processing 50 videos sequentially...")
    for idx, e in enumerate(entries, 1):
        vid_id = e["id"]
        raw_title = e.get("title", f"Short_{idx}")
        clean_t = sanitize_title(raw_title)[:35].replace(" ", "_")
        filename = f"asset_vault_{idx:02d}_{clean_t}_{vid_id}.mp4"
        out_path = TARGET_DIR / filename
        v_url = f"https://www.youtube.com/watch?v={vid_id}"

        print(f"[{idx:02d}/50] {raw_title[:50]}...")

        if not out_path.exists():
            dl_opts = {
                "outtmpl": str(out_path),
                "format": "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
                "quiet": True,
                "no_warnings": True,
                "overwrites": True
            }
            try:
                with yt_dlp.YoutubeDL(dl_opts) as ydl:
                    ydl.download([v_url])
            except Exception as err:
                print(f"    ❌ Download failed: {err}")
                continue

        if out_path.exists():
            thumb = extract_thumbnail(out_path)
            size_mb = out_path.stat().st_size / (1024 * 1024)
            print(f"    ✅ File Ready: {filename} ({size_mb:.1f} MB)")

            desc = f"{raw_title}\n\nDaily Money, Wealth & Mindset Secrets on @theassetvault000!\n\nSubscribe for daily financial growth tips!\n\n#wealth #money #mindset #investing #financialfreedom #shorts"

            item = {
                "index": idx,
                "id": f"asset_vault_{vid_id}",
                "title": raw_title,
                "clean_title": clean_t,
                "description": desc,
                "tags": ["#wealth", "#money", "#mindset", "#investing", "#financialfreedom", "#shorts"],
                "video_path": str(out_path),
                "local_path": str(out_path),
                "thumbnail_path": str(thumb) if thumb else "",
                "duration": 30.0,
                "status": "ready_to_schedule",
                "channel": "@theassetvault000",
                "created_at": time.strftime("%Y-%m-%dT%H:%M:%S")
            }
            manifest_entries.append(item)
            queue_entries.append(item)

    # 3. Save manifest.json
    with open(MANIFEST_PATH, "w", encoding="utf-8") as f:
        json.dump({"channel": "@theassetvault", "total_videos": len(manifest_entries), "videos": manifest_entries}, f, indent=2, ensure_ascii=False)

    # 4. Save upload_queue.json
    with open(QUEUE_PATH, "w", encoding="utf-8") as f:
        json.dump({"channel": "@theassetvault", "niche": "Wealth & Money Psychology", "total_items": len(queue_entries), "queue": queue_entries}, f, indent=2, ensure_ascii=False)

    # 5. Save global wealth queue
    GLOBAL_QUEUE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(GLOBAL_QUEUE_PATH, "w", encoding="utf-8") as f:
        json.dump({"channel": "@theassetvault", "niche": "Wealth & Money Psychology", "total_items": len(queue_entries), "queue": queue_entries}, f, indent=2, ensure_ascii=False)

    # 6. Generate Meta Business Suite Schedule CSV
    with open(CSV_PATH, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Title", "Description", "Video File", "Status"])
        for item in queue_entries:
            writer.writerow([item["title"], item["description"], item["video_path"], "Ready"])

    print("\n" + "=" * 70)
    print(f"🎉 COMPLETED! 50-Video Batch Folder Ready at:")
    print(f"📁 Directory: {TARGET_DIR}")
    print(f"📋 Manifest:  {MANIFEST_PATH}")
    print(f"📥 Queue:     {QUEUE_PATH}")
    print(f"📊 CSV:       {CSV_PATH}")
    print("=" * 70)


if __name__ == "__main__":
    create_50_video_folder()
