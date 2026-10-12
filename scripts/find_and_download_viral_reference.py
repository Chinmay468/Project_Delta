import sys
import io
import json
import subprocess
from pathlib import Path

# Force UTF-8 on Windows
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace", line_buffering=True)
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace", line_buffering=True)

REF_DIR = Path("media_output/references")
REF_DIR.mkdir(parents=True, exist_ok=True)

queries = [
    "the 1% rule of money shorts",
    "money rules the 1% know shorts",
    "how the 1% make money shorts"
]

print("[SEARCH] Finding viral YouTube Shorts with >500k views on the 1% money rule...")

candidates = []
seen_ids = set()

for q in queries:
    cmd = [
        "python", "-m", "yt_dlp",
        f"ytsearch15:{q}",
        "--dump-json",
        "--flat-playlist"
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    for line in res.stdout.strip().split("\n"):
        if not line.strip():
            continue
        try:
            item = json.loads(line)
            vid_id = item.get("id")
            if vid_id and vid_id not in seen_ids:
                seen_ids.add(vid_id)
                candidates.append(item)
        except Exception:
            pass

print(f"[SEARCH] Found {len(candidates)} unique candidates. Checking view counts...")

viral_shorts = []

for c in candidates:
    vid_id = c.get("id")
    # Fetch full video details
    det_cmd = [
        "python", "-m", "yt_dlp",
        "--dump-json",
        f"https://www.youtube.com/watch?v={vid_id}"
    ]
    det_res = subprocess.run(det_cmd, capture_output=True, text=True, encoding="utf-8")
    if det_res.returncode == 0 and det_res.stdout.strip():
        try:
            det = json.loads(det_res.stdout.strip().split("\n")[0])
            duration = det.get("duration", 0)
            views = det.get("view_count", 0) or 0
            likes = det.get("like_count", 0) or 0
            title = det.get("title", "")
            channel = det.get("uploader", "")
            
            # Must be a short (under 75s) and have high views
            if duration and duration <= 75 and views >= 300000:
                print(f" -> MATCH: {views:,} views | {likes:,} likes | {title[:50]} (ID: {vid_id})")
                viral_shorts.append({
                    "id": vid_id,
                    "title": title,
                    "channel": channel,
                    "views": views,
                    "likes": likes,
                    "duration": duration,
                    "url": f"https://youtube.com/shorts/{vid_id}"
                })
                # If we found 3 top viral candidates with >500k views, stop early to save time
                if len([v for v in viral_shorts if v['views'] >= 500000]) >= 3:
                    break
        except Exception as e:
            pass

# Sort by views descending
viral_shorts.sort(key=lambda x: x["views"], reverse=True)

if not viral_shorts:
    print("[NOTICE] No shorts found with >= 300k in this query batch. Widening search...")
    sys.exit(1)

best = viral_shorts[0]
print("\n" + "=" * 65)
print("🏆 TOP VIRAL SHORT SELECTED:")
print(f"Title:       {best['title']}")
print(f"Channel:     {best['channel']}")
print(f"Views:       {best['views']:,} views")
print(f"Likes:       {best['likes']:,} likes")
print(f"Duration:    {best['duration']}s")
print(f"URL:         {best['url']}")
print("=" * 65)

# Download the video in best quality
safe_title = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in best['title'])[:40].strip("_")
out_template = str(REF_DIR / f"viral_ref_{safe_title}_%(id)s.%(ext)s")

print(f"\n[DOWNLOAD] Downloading top viral reference short to {REF_DIR}...")
dl_cmd = [
    "python", "-m", "yt_dlp",
    "-f", "bestvideo+bestaudio/best",
    "--merge-output-format", "mp4",
    "-o", out_template,
    best["url"]
]
subprocess.run(dl_cmd, check=True)
print("[DOWNLOAD SUCCESS] Reference viral video downloaded successfully!")
