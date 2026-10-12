import json
import sys
if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

with open("data/just_nature_queue.json", "r", encoding="utf-8") as f:
    q = json.load(f)

indices = [8, 11, 12, 13, 16]
for item in q["queue"]:
    if item["index"] in indices:
        print("========================================")
        print(f"Index: {item['index']}")
        print(f"File: {item.get('filename')}")
        print(f"Title: {item.get('title')}")
        print(f"Description:\n{item.get('description')}")
        print(f"Tags: {item.get('tags')}")
