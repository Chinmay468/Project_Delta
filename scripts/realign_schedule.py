import json
import csv
from datetime import datetime, timedelta

manifest_path = r"D:\Media\shorts\just_nature\manifest.json"
queue_path = r"D:\Media\shorts\just_nature\upload_queue.json"
csv_path = r"D:\Media\shorts\just_nature\schedule.csv"
progress_path = r"D:\Media\shorts\just_nature\upload_progress.json"

with open(manifest_path, "r", encoding="utf-8") as f:
    manifest = json.load(f)
with open(queue_path, "r", encoding="utf-8") as f:
    queue = json.load(f)
with open(progress_path, "r", encoding="utf-8") as f:
    progress = json.load(f)

# Delete from progress if present
if "just_nature_07_sparkling_lake_thun_paradise.mp4" in progress:
    del progress["just_nature_07_sparkling_lake_thun_paradise.mp4"]
with open(progress_path, "w", encoding="utf-8") as f:
    json.dump(progress, f, indent=2)

# Filter out deleted videos 07 and 08
deleted_slugs = ["sparkling_lake_thun_paradise", "giessbach_falls"]
manifest = [m for m in manifest if not any(d in m["filename"] for d in deleted_slugs)]
queue = [q for q in queue if not any(d in q["filename"] for d in deleted_slugs)]

# Live videos currently scheduled:
# 01 (Oct 4), 02 (Oct 5), 03 (Oct 6), 04 (Oct 7), 05 (Oct 8), 06 (Oct 9)
# 09 (Oct 12), 10 (Oct 13)
# Open slots before Oct 12: Oct 10, Oct 11!
unuploaded = [q for q in queue if q["filename"] not in progress]

if len(unuploaded) >= 2:
    unuploaded[0]["scheduled_time"] = "2026-10-10T18:00:00Z"
    unuploaded[1]["scheduled_time"] = "2026-10-11T18:00:00Z"

# Next unuploaded from Oct 14 onwards
start_dt = datetime(2026, 10, 14, 18, 0, 0)
for idx, item in enumerate(unuploaded[2:], 0):
    sched_dt = start_dt + timedelta(days=idx)
    item["scheduled_time"] = sched_dt.strftime("%Y-%m-%dT%H:%M:%SZ")

sched_map = {item["filename"]: item["scheduled_time"] for item in queue}
for m in manifest:
    if m["filename"] in sched_map:
        m["scheduled_time"] = sched_map[m["filename"]]

with open(manifest_path, "w", encoding="utf-8") as f:
    json.dump(manifest, f, indent=2, ensure_ascii=False)
with open(queue_path, "w", encoding="utf-8") as f:
    json.dump(queue, f, indent=2, ensure_ascii=False)

csv_rows = [["Scheduled Time (ISO)", "Filename", "Title", "Description", "Tags"]]
for item in queue:
    csv_rows.append([
        item["scheduled_time"],
        item["filename"],
        item["title"],
        item["description"],
        ", ".join(item["tags"])
    ])

with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.writer(f)
    writer.writerows(csv_rows)

print("Schedule realigned successfully:")
for it in unuploaded[:4]:
    print(f"  • {it['filename']} -> {it['scheduled_time']}")
