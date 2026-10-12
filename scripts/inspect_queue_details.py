import json
import sys
if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

with open("data/just_nature_queue.json", "r", encoding="utf-8") as f:
    q = json.load(f)

for item in q["queue"][:15]:
    print("-----------------------------------------")
    print(f"Index: {item['index']} | Status: {item.get('status')} | File: {item.get('filename')}")
    print(f"Title: {item.get('title')}")
    print(f"Pillar: {item.get('pillar')}")
    print(f"Scheduled: {item.get('scheduled_time')}")
    print(f"YT ID: {item.get('youtube_id')}")
