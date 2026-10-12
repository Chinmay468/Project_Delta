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

queries = [
    "Warren Buffett money rules #shorts",
    "Robert Kiyosaki 1 percent money rule #shorts",
    "the rule of the 1% money #shorts"
]

found = []
for q in queries:
    print(f"Searching: {q}...")
    cmd = [
        "python", "-m", "yt_dlp",
        f"ytsearch20:{q}",
        "--dump-json"
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    for line in res.stdout.strip().split("\n"):
        if not line.strip():
            continue
        try:
            d = json.loads(line)
            views = d.get("view_count") or 0
            likes = d.get("like_count") or 0
            title = d.get("title")
            vid_id = d.get("id")
            channel = d.get("uploader")
            print(f"Found: {views:,} views | {likes:,} likes | {title} (by {channel})")
            found.append({
                "id": vid_id,
                "title": title,
                "channel": channel,
                "views": views,
                "likes": likes,
                "url": f"https://youtube.com/shorts/{vid_id}"
            })
        except Exception:
            pass

if found:
    found.sort(key=lambda x: x["views"], reverse=True)
    winner = found[0]
    print("\n" + "="*60)
    print("TOP PURE FINANCE VIRAL SHORT:")
    print(f"Title:   {winner['title']}")
    print(f"Channel: {winner['channel']}")
    print(f"Views:   {winner['views']:,}")
    print(f"Likes:   {winner['likes']:,}")
    print(f"URL:     {winner['url']}")
    print("="*60)
    
    out_tmpl = str(REF_DIR / "viral_finance_reference_%(id)s.%(ext)s")
    dl_cmd = [
        "python", "-m", "yt_dlp",
        "-f", "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
        "-o", out_tmpl,
        winner["url"]
    ]
    subprocess.run(dl_cmd, check=True)
    print("Downloaded finance reference successfully!")
