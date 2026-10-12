"""
Tiny Tales TV (@TinyTalesTV1230) — 50 Viral Kids Shorts Downloader & Packager
=============================================================================
Selects top viral shorts from the 5+ most popular kids channels:
1. Masha and The Bear (@MashaBearEN)
2. Cocomelon (@CoComelon)
3. ChuChu TV (@ChuChuTV)
4. Peekaboo Kidz (@Peekaboo_Kidz)
5. Morphle TV (@Morphle)
6. Videogyan Kids (@VideogyanKids)
7. Super Simple Songs (@SuperSimpleSongs)

Produces exactly 50 sequentially numbered MP4s + JPG thumbnails (tiny_tales_01 to tiny_tales_50)
in D:\\Media\\shorts\\tiny_tales_tv\\ with manifest.json, upload_queue.json, and meta_business_suite_schedule.csv.
"""

import os
import sys
import json
import time
import re
import csv
import shutil
from pathlib import Path
from typing import List, Dict, Any

# Ensure UTF-8 output on Windows
if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

import yt_dlp
import cv2

TARGET_DIR = Path(r"D:\Media\shorts\tiny_tales_tv")
QUEUE_PATH = TARGET_DIR / "upload_queue.json"
MANIFEST_PATH = TARGET_DIR / "manifest.json"
CSV_PATH = TARGET_DIR / "meta_business_suite_schedule.csv"
GLOBAL_QUEUE_PATH = Path(__file__).resolve().parent.parent / "data" / "kids_shorts" / "kids_shorts_queue.json"

SOURCE_CHANNELS = [
    ("masha_and_bear", "https://www.youtube.com/@MashaBearEN/shorts", 12),
    ("cocomelon", "https://www.youtube.com/@CoComelon/shorts", 12),
    ("chuchu_tv", "https://www.youtube.com/@ChuChuTV/shorts", 12),
    ("peekaboo_kidz", "https://www.youtube.com/@Peekaboo_Kidz/shorts", 12),
    ("morphle_tv", "https://www.youtube.com/@Morphle/shorts", 12),
    ("videogyan_kids", "https://www.youtube.com/@VideogyanKids/shorts", 10),
    ("super_simple", "https://www.youtube.com/@SuperSimpleSongs/shorts", 10),
]


def sanitize_title(title: str) -> str:
    clean = re.sub(r'#\S+', '', title).strip()
    clean = re.sub(r'[\\/*?:"<>|]', '', clean).strip()
    clean = re.sub(r'[^\x00-\x7F]+', '', clean).strip()
    clean = re.sub(r'\s+', ' ', clean)
    return clean.strip(". -_")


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


def fetch_source_entries(target_count: int = 65) -> List[Dict[str, Any]]:
    """Fetches video metadata entries across candidate channels with retries."""
    all_entries = []
    seen_ids = set()

    for name, url, limit in SOURCE_CHANNELS:
        print(f"[FETCH] Querying up to {limit} shorts from {name} ({url})...")
        ydl_opts = {
            "quiet": True,
            "extract_flat": "in_playlist",
            "playlistend": limit,
            "js_runtimes": {"node": {}},
            "remote_components": ["ejs:github"],
            "socket_timeout": 30,
            "retries": 5,
        }

        success = False
        for attempt in range(1, 4):
            try:
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    info = ydl.extract_info(url, download=False)
                    count = 0
                    for entry in info.get("entries", []):
                        vid_id = entry.get("id")
                        if vid_id and vid_id not in seen_ids:
                            seen_ids.add(vid_id)
                            entry["source_name"] = name
                            all_entries.append(entry)
                            count += 1
                            if count >= limit:
                                break
                    print(f"   --> Success: {count} shorts added from {name}")
                    success = True
                    break
            except Exception as e:
                print(f"   [Attempt {attempt}/3] Error fetching {name}: {e}")
                time.sleep(2)

        if len(all_entries) >= target_count:
            break

    print(f"\n✅ Total candidate shorts discovered: {len(all_entries)}")
    return all_entries


def get_existing_downloaded_ids() -> Dict[str, Path]:
    """Finds already downloaded videos by their YouTube ID."""
    existing = {}
    if not TARGET_DIR.exists():
        return existing
    for mp4 in TARGET_DIR.glob("*.mp4"):
        m = re.search(r'_([a-zA-Z0-9_-]{11})\.mp4$', mp4.name)
        if m:
            existing[m.group(1)] = mp4
    return existing


def build_50_kids_shorts_batch():
    """Ensures 50 complete shorts exist, renumbers them 01..50, and builds manifest + queue."""
    TARGET_DIR.mkdir(parents=True, exist_ok=True)

    print("=" * 70)
    print("   TINY TALES TV (@TinyTalesTV1230) — 50 VIRAL KIDS SHORTS PACKAGER")
    print("=" * 70)
    print(f"Target Directory: {TARGET_DIR}\n")

    ffmpeg_bin = shutil.which("ffmpeg")
    ffmpeg_dir = os.path.dirname(ffmpeg_bin) if ffmpeg_bin else None

    existing_files = get_existing_downloaded_ids()
    print(f"Existing downloaded videos found: {len(existing_files)}")

    candidates = fetch_source_entries(target_count=70)
    
    # Track completed items: list of dicts with file path, title, etc.
    completed_videos = []

    # First add already existing files
    for entry in candidates:
        vid_id = entry["id"]
        if vid_id in existing_files:
            mp4_path = existing_files[vid_id]
            thumb_path = extract_thumbnail(mp4_path)
            completed_videos.append({
                "id": vid_id,
                "title": entry.get("title", mp4_path.stem),
                "source_channel": entry.get("source_name", "kids"),
                "file_path": mp4_path,
                "thumb_path": thumb_path
            })
            if len(completed_videos) >= 50:
                break

    # Download remaining until we reach 50
    needed = 50 - len(completed_videos)
    if needed > 0:
        print(f"\n[DOWNLOAD] Need {needed} more videos to reach 50. Downloading now...")
        for entry in candidates:
            if len(completed_videos) >= 50:
                break
            vid_id = entry["id"]
            if any(v["id"] == vid_id for v in completed_videos):
                continue

            raw_title = entry.get("title", f"Kids_Short_{vid_id}")
            clean_t = sanitize_title(raw_title)[:35].replace(" ", "_") or f"Short_{vid_id}"
            temp_filename = f"temp_{clean_t}_{vid_id}.mp4"
            out_path = TARGET_DIR / temp_filename
            v_url = f"https://www.youtube.com/watch?v={vid_id}"

            print(f"Downloading [{entry.get('source_name', 'kids')}]: {raw_title[:60]}...")
            dl_opts = {
                "outtmpl": str(out_path),
                "format": "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/bestvideo[height<=1080]+bestaudio/best[ext=mp4]/best",
                "merge_output_format": "mp4",
                "js_runtimes": {"node": {}},
                "remote_components": ["ejs:github"],
                "quiet": True,
                "no_warnings": True,
                "overwrites": True,
                "socket_timeout": 30,
                "retries": 5
            }
            if ffmpeg_dir:
                dl_opts["ffmpeg_location"] = ffmpeg_dir

            download_success = False
            for attempt in range(1, 3):
                try:
                    with yt_dlp.YoutubeDL(dl_opts) as ydl:
                        ydl.download([v_url])
                    if out_path.exists() and out_path.stat().st_size > 500000:
                        download_success = True
                        break
                except Exception as err:
                    print(f"   [Attempt {attempt}] Download error: {err}")
                    time.sleep(1)

            if download_success and out_path.exists():
                thumb_path = extract_thumbnail(out_path)
                size_mb = out_path.stat().st_size / (1024 * 1024)
                print(f"   ✅ Done: {out_path.name} ({size_mb:.1f} MB)")
                completed_videos.append({
                    "id": vid_id,
                    "title": raw_title,
                    "source_channel": entry.get("source_name", "kids"),
                    "file_path": out_path,
                    "thumb_path": thumb_path
                })
            else:
                print(f"   ❌ Skipping {vid_id} due to download error")

    total_ready = len(completed_videos)
    print(f"\n[STANDARDIZATION] Total ready videos: {total_ready}")

    # Standardize renaming to tiny_tales_01_... to tiny_tales_50_...
    manifest_entries = []
    queue_entries = []

    for idx, item in enumerate(completed_videos, 1):
        vid_id = item["id"]
        raw_title = item["title"]
        clean_t = sanitize_title(raw_title)[:35].replace(" ", "_") or f"Short_{idx}"
        target_name = f"tiny_tales_{idx:02d}_{clean_t}_{vid_id}.mp4"
        final_video_path = TARGET_DIR / target_name
        final_thumb_path = TARGET_DIR / f"tiny_tales_{idx:02d}_{clean_t}_{vid_id}.jpg"

        curr_file = item["file_path"]
        if curr_file.resolve() != final_video_path.resolve():
            if final_video_path.exists():
                final_video_path.unlink()
            curr_file.rename(final_video_path)

        curr_thumb = item.get("thumb_path")
        if curr_thumb and curr_thumb.exists():
            if curr_thumb.resolve() != final_thumb_path.resolve():
                if final_thumb_path.exists():
                    final_thumb_path.unlink()
                curr_thumb.rename(final_thumb_path)
        else:
            extract_thumbnail(final_video_path)

        desc = (
            f"{raw_title}\n\n"
            f"Fun, colorful & magical kids moments on @TinyTalesTV1230!\n\n"
            f"Subscribe for daily fun cartoons, learning & adventures!\n\n"
            f"#kids #cartoons #animation #tinytales #kidsshorts #funnykids #shorts"
        )

        entry = {
            "index": idx,
            "id": f"tiny_tales_{vid_id}",
            "title": raw_title,
            "clean_title": clean_t,
            "source_channel": item["source_channel"],
            "description": desc,
            "tags": ["#kids", "#cartoons", "#animation", "#tinytales", "#kidsshorts", "#funnykids", "#shorts"],
            "video_path": str(final_video_path),
            "local_path": str(final_video_path),
            "thumbnail_path": str(final_thumb_path) if final_thumb_path.exists() else "",
            "duration": 30.0,
            "status": "ready_to_schedule",
            "channel": "@TinyTalesTV1230",
            "created_at": time.strftime("%Y-%m-%dT%H:%M:%S")
        }
        manifest_entries.append(entry)
        queue_entries.append(entry)

    # Save manifest.json
    with open(MANIFEST_PATH, "w", encoding="utf-8") as f:
        json.dump({"channel": "@TinyTalesTV1230", "total_videos": len(manifest_entries), "videos": manifest_entries}, f, indent=2, ensure_ascii=False)

    # Save upload_queue.json
    with open(QUEUE_PATH, "w", encoding="utf-8") as f:
        json.dump({"channel": "@TinyTalesTV1230", "niche": "Kids Animation & Fun Cartoons", "total_items": len(queue_entries), "queue": queue_entries}, f, indent=2, ensure_ascii=False)

    # Save global queue
    GLOBAL_QUEUE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(GLOBAL_QUEUE_PATH, "w", encoding="utf-8") as f:
        json.dump({"channel": "@TinyTalesTV1230", "niche": "Kids Animation & Fun Cartoons", "total_items": len(queue_entries), "queue": queue_entries}, f, indent=2, ensure_ascii=False)

    # Save CSV
    with open(CSV_PATH, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Title", "Description", "Video File", "Status"])
        for item in queue_entries:
            writer.writerow([item["title"], item["description"], item["video_path"], "Ready"])

    print("\n" + "=" * 70)
    print(f"🎉 COMPLETED! {len(manifest_entries)} Kids Shorts Packaged at:")
    print(f"📁 Directory: {TARGET_DIR}")
    print(f"📋 Manifest:  {MANIFEST_PATH}")
    print(f"📥 Queue:     {QUEUE_PATH}")
    print(f"📊 CSV:       {CSV_PATH}")
    print("=" * 70)


if __name__ == "__main__":
    build_50_kids_shorts_batch()
