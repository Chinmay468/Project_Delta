import json
from pathlib import Path

queue_file = Path("data/instagram_queue.json")
with open(queue_file, "r", encoding="utf-8") as f:
    data = json.load(f)

updated = False
for item in data.get("queue", []):
    if item.get("file_name") == "reel_17_sheldon_naked_sex_20s.mp4":
        item["youtube_id"] = "V9poo8Zi9C4"
        item["youtube_url"] = "https://www.youtube.com/shorts/V9poo8Zi9C4"
        item["published_at"] = "2026-10-22T19:12:13Z"
        updated = True
        print("Updated reel_17_sheldon_naked_sex_20s.mp4 in queue!")
        break

if updated:
    with open(queue_file, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print("Saved instagram_queue.json successfully.")
else:
    print("Item not found!")
