import json
import sys
from pathlib import Path
if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

with open("data/just_nature_queue.json", "r", encoding="utf-8") as f:
    q = json.load(f)

print(f"Total items in queue: {len(q['queue'])}")
print(f"Total items reported: {q.get('total_items')}, posted: {q.get('posted_items')}, pending: {q.get('pending_items')}")

for item in q["queue"]:
    status = item.get("status")
    sched = item.get("scheduled_time")
    yt_id = item.get("youtube_id")
    idx = item.get("index")
    title = item.get("title", "")
    print(f"#{idx:02d} | Status: {status:10s} | Sched: {sched} | YT ID: {yt_id} | Title: {title[:45]}")
