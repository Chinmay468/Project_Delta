import sys
import io
import json
import subprocess

if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace", line_buffering=True)
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace", line_buffering=True)

channel_url = "https://www.youtube.com/@SitcomVaultDaily"
print(f"Fetching channel videos for {channel_url}...")

# Check shorts tab
res = subprocess.run(
    ["python", "-m", "yt_dlp", "--flat-playlist", "--dump-json", f"{channel_url}/shorts"],
    capture_output=True, text=True, encoding="utf-8"
)
lines = [json.loads(line) for line in res.stdout.strip().split("\n") if line.strip()]

print(f"\nTotal Shorts on channel: {len(lines)}")
for item in lines:
    vid_id = item.get("id")
    # Fetch detailed metadata
    det_res = subprocess.run(
        ["python", "-m", "yt_dlp", "--dump-json", f"https://youtube.com/shorts/{vid_id}"],
        capture_output=True, text=True, encoding="utf-8"
    )
    if det_res.returncode == 0:
        det = json.loads(det_res.stdout)
        title = det.get("title")
        views = det.get("view_count", 0)
        likes = det.get("like_count", 0)
        comments = det.get("comment_count", 0)
        upload_date = det.get("upload_date")
        print(f"\n* Title:       {title}")
        print(f"  URL:         https://youtube.com/shorts/{vid_id}")
        print(f"  Upload Date: {upload_date}")
        print(f"  Views:       {views}")
        print(f"  Likes:       {likes}")
        print(f"  Comments:    {comments}")
    else:
        print(f"  * {item.get('title')} (ID: {vid_id}) - Error fetching details")

# Check videos tab
res2 = subprocess.run(
    ["python", "-m", "yt_dlp", "--flat-playlist", "--dump-json", f"{channel_url}/videos"],
    capture_output=True, text=True, encoding="utf-8"
)
lines2 = [json.loads(line) for line in res2.stdout.strip().split("\n") if line.strip()]

print(f"\nTotal Videos (standard) on channel: {len(lines2)}")
for item in lines2:
    title = item.get("title")
    vid_id = item.get("id")
    views = item.get("view_count")
    print(f"  * {title}")
    print(f"    ID: {vid_id} | Link: https://youtu.be/{vid_id} | Views: {views}")
