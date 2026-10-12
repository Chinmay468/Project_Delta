"""
Wealth & Money Channel Shorts Auto-Sync & Repost Engine
======================================================
Mirrors the Sitcom Vault Daily workflow:
1. Target-downloads viral Shorts directly from top wealth/money/motivation channels.
2. Extracts high-res thumbnails and clean metadata (titles, tags, descriptions).
3. Auto-queues downloaded videos into data/wealth_shorts/wealth_shorts_queue.json.
4. Maintains full separation from Sitcom Vault Daily.
"""

import os
import sys
import io
import json
import time
import re
import argparse
from pathlib import Path
from typing import List, Dict, Any

# Force UTF-8 stdout on Windows
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace", line_buffering=True)
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace", line_buffering=True)

import yt_dlp
import cv2

REPO_ROOT = Path(__file__).resolve().parent.parent
WEALTH_MEDIA_DIR = Path(r"D:\Media\wealth_shorts")
QUEUE_PATH = REPO_ROOT / "data" / "wealth_shorts" / "wealth_shorts_queue.json"
MANIFEST_PATH = WEALTH_MEDIA_DIR / "manifest.json"

# Recommended High-Performing Benchmark Channels
DEFAULT_BENCHMARK_CHANNELS = {
    "motiversity": "https://www.youtube.com/@Motiversity/shorts",
    "minoritymindset": "https://www.youtube.com/@MinorityMindset/shorts",
    "diaryofaceo": "https://www.youtube.com/@TheDiaryOfACEO/shorts",
    "valuetainment": "https://www.youtube.com/@ValuetainmentShorts/shorts"
}


def sanitize_title(title: str) -> str:
    clean = re.sub(r'#\S+', '', title).strip()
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
        print(f"    [WARN] Thumbnail extraction: {e}")
    return None


def sync_wealth_channel(channel_url: str, limit: int = 10, channel_name: str = "wealth_source") -> List[Dict[str, Any]]:
    """Downloads viral Shorts from source channel and updates the wealth queue."""
    target_dir = WEALTH_MEDIA_DIR / channel_name
    target_dir.mkdir(parents=True, exist_ok=True)
    
    print("=" * 70)
    print(f"  SYNCING WEALTH SHORTS FROM: {channel_url}")
    print(f"  Target Output: {target_dir}")
    print("=" * 70)

    # 1. Extract shorts playlist
    url = channel_url.rstrip("/")
    if not url.endswith("/shorts"):
        shorts_url = f"{url}/shorts"
    else:
        shorts_url = url

    ydl_opts = {
        "quiet": True,
        "extract_flat": "in_playlist",
        "playlistend": limit,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        try:
            info = ydl.extract_info(shorts_url, download=False)
            entries = info.get("entries", [])
        except Exception as e:
            print(f"❌ Error fetching playlist: {e}")
            return []

    print(f"Found {len(entries)} shorts to process (limit={limit})...\n")

    downloaded_items = []

    # 2. Download videos
    for idx, entry in enumerate(entries, 1):
        vid_id = entry.get("id")
        raw_title = entry.get("title", f"wealth_short_{idx}")
        clean_name = sanitize_title(raw_title)[:40].replace(" ", "_")
        v_url = f"https://www.youtube.com/watch?v={vid_id}"
        out_file = target_dir / f"{idx:02d}_{clean_name}_{vid_id}.mp4"

        print(f"[{idx:02d}/{len(entries)}] {raw_title[:50]}...")

        if not out_file.exists():
            d_opts = {
                "format": "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
                "outtmpl": str(out_file),
                "quiet": True,
            }
            with yt_dlp.YoutubeDL(d_opts) as d_ydl:
                try:
                    d_ydl.download([v_url])
                except Exception as e:
                    print(f"    ❌ Download failed: {e}")
                    continue

        if out_file.exists():
            thumb = extract_thumbnail(out_file)
            size_mb = out_file.stat().st_size / (1024 * 1024)
            print(f"    ✅ Ready: {out_file.name} ({size_mb:.1f} MB)")

            item = {
                "id": f"wealth_{vid_id}",
                "title": raw_title,
                "description": f"{raw_title}\n\nDaily Money & Wealth Mindset Motivation!\n\n#wealth #money #mindset #investing #shorts",
                "tags": ["#wealth", "#money", "#mindset", "#investing", "#shorts"],
                "local_path": str(out_file),
                "thumbnail": str(thumb) if thumb else "",
                "duration": 30.0,
                "status": "rendered",
                "source_channel": channel_url,
                "created_at": time.strftime("%Y-%m-%dT%H:%M:%S")
            }
            downloaded_items.append(item)

    # 3. Add items to wealth queue
    if downloaded_items:
        _update_wealth_queue(downloaded_items)

    return downloaded_items


def _update_wealth_queue(items: List[Dict[str, Any]]):
    """Appends downloaded shorts into data/wealth_shorts/wealth_shorts_queue.json."""
    QUEUE_PATH.parent.mkdir(parents=True, exist_ok=True)
    q_data = {
        "channel": "@theassetvault",
        "niche": "Wealth & Money Psychology Repost Vault",
        "queue": []
    }
    if QUEUE_PATH.exists():
        try:
            with open(QUEUE_PATH, "r", encoding="utf-8") as f:
                q_data = json.load(f)
        except Exception:
            pass

    existing_ids = {x.get("id") for x in q_data.get("queue", [])}
    added_count = 0

    for item in items:
        if item["id"] not in existing_ids:
            item["queue_index"] = len(q_data["queue"]) + 1
            q_data["queue"].append(item)
            existing_ids.add(item["id"])
            added_count += 1

    q_data["total_items"] = len(q_data["queue"])
    q_data["rendered_items"] = sum(1 for x in q_data["queue"] if x.get("status") == "rendered")
    q_data["last_updated"] = time.strftime("%Y-%m-%d %H:%M:%S")

    with open(QUEUE_PATH, "w", encoding="utf-8") as f:
        json.dump(q_data, f, indent=2, ensure_ascii=False)

    print(f"\n🎉 Successfully queued {added_count} new Shorts into {QUEUE_PATH.name}!")


def main():
    parser = argparse.ArgumentParser(description="Sync and Repost Shorts from Wealth Channels")
    parser.add_argument("--url", type=str, default=None, help="YouTube Channel URL to scrape")
    parser.add_argument("--key", type=str, default=None, help="Preset benchmark key (e.g., motiversity, minoritymindset, diaryofaceo)")
    parser.add_argument("--limit", type=int, default=10, help="Max shorts to download")
    args = parser.parse_args()

    channel_url = args.url
    channel_name = "wealth_source"

    if args.key and args.key in DEFAULT_BENCHMARK_CHANNELS:
        channel_url = DEFAULT_BENCHMARK_CHANNELS[args.key]
        channel_name = args.key

    if not channel_url:
        print("Available benchmark channels:")
        for k, u in DEFAULT_BENCHMARK_CHANNELS.items():
            print(f"  - {k}: {u}")
        channel_url = DEFAULT_BENCHMARK_CHANNELS["motiversity"]
        channel_name = "motiversity"

    sync_wealth_channel(channel_url, limit=args.limit, channel_name=channel_name)


if __name__ == "__main__":
    main()
