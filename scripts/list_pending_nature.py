import json
import sys
if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

with open("data/just_nature_queue.json", "r", encoding="utf-8") as f:
    q = json.load(f)

print(f"Total queue items: {len(q['queue'])}")
for item in q["queue"]:
    if item.get("status") == "pending":
        print(f"#{item['index']:02d} | Region: {item.get('region', ''):11s} | Pillar: {item.get('pillar', ''):30s} | File: {item.get('filename')}")
        print(f"     Title: {item.get('title')}")
