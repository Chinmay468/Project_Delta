import sys
import io
import json
import subprocess
from pathlib import Path

if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace", line_buffering=True)
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace", line_buffering=True)

REF_DIR = Path("media_output/references")
REF_DIR.mkdir(parents=True, exist_ok=True)

search_queries = [
    "ytsearch25:the 1 percent rule of money #shorts",
    "ytsearch25:1% rule of money #shorts",
    "ytsearch25:rules of money the 1% know #shorts"
]

all_videos = []
seen = set()

for sq in search_queries:
    print(f"[SEARCH] Querying: {sq}...")
    cmd = [
        "python", "-m", "yt_dlp",
        sq,
        "--dump-json",
        "--match-filter", "duration <= 70 & duration >= 15"
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    for line in res.stdout.strip().split("\n"):
        if not line.strip():
            continue
        try:
            d = json.loads(line)
            vid_id = d.get("id")
            if not vid_id or vid_id in seen:
                continue
            seen.add(vid_id)
            views = d.get("view_count") or 0
            likes = d.get("like_count") or 0
            title = d.get("title")
            channel = d.get("uploader")
            dur = d.get("duration")
            all_videos.append({
                "id": vid_id,
                "title": title,
                "channel": channel,
                "views": views,
                "likes": likes,
                "duration": dur,
                "url": f"https://youtube.com/shorts/{vid_id}"
            })
        except Exception:
            pass

all_videos.sort(key=lambda x: x["views"], reverse=True)

print(f"\nTotal Shorts retrieved: {len(all_videos)}")
print("Top 5 candidates by view count:")
for i, v in enumerate(all_videos[:5], 1):
    print(f"[{i}] {v['views']:,} views | {v['likes']:,} likes | {v['title']} (by {v['channel']})")

if not all_videos:
    print("[ERROR] No shorts found.")
    sys.exit(1)

best = all_videos[0]
print("\n" + "=" * 65)
print("🏆 WINNING VIRAL SHORT TO DOWNLOAD:")
print(f"Title:       {best['title']}")
print(f"Channel:     {best['channel']}")
print(f"Views:       {best['views']:,}")
print(f"Likes:       {best['likes']:,}")
print(f"URL:         {best['url']}")
print("=" * 65)

safe_title = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in best['title'])[:40].strip("_")
out_template = str(REF_DIR / f"viral_ref_{safe_title}_%(id)s.%(ext)s")

print(f"\n[DOWNLOAD] Downloading {best['url']} to {REF_DIR}...")
dl_cmd = [
    "python", "-m", "yt_dlp",
    "-f", "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
    "-o", out_template,
    best["url"]
]
subprocess.run(dl_cmd, check=True)
print("\n[SUCCESS] Viral reference short downloaded!")
