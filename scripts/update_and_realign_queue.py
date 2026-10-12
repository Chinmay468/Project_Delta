import json
from datetime import datetime, timedelta
from pathlib import Path

QUEUE_FILE = Path("data/just_nature_queue.json")

with open(QUEUE_FILE, "r", encoding="utf-8") as f:
    data = json.load(f)

queue = data["queue"]

# 1. Update the 8 active scheduled/posted items
SCHEDULED_MAP = {
    11: {
        "scheduled_time": "2026-10-06T18:00:00Z",
        "youtube_id": "O_23BL2I1OU",
        "youtube_url": "https://www.youtube.com/shorts/O_23BL2I1OU",
        "status": "posted"
    },
    12: {
        "scheduled_time": "2026-10-07T18:00:00Z",
        "youtube_id": "pqwbkyxpOnw",
        "youtube_url": "https://www.youtube.com/shorts/pqwbkyxpOnw",
        "status": "posted"
    },
    8: {
        "scheduled_time": "2026-10-08T18:00:00Z",
        "youtube_id": "8ZrGJlg3y1M",
        "youtube_url": "https://www.youtube.com/shorts/8ZrGJlg3y1M",
        "status": "posted"
    },
    6: {
        "scheduled_time": "2026-10-09T18:00:00Z",
        "youtube_id": "xShGmn-9xhA",
        "youtube_url": "https://www.youtube.com/shorts/xShGmn-9xhA",
        "status": "posted"
    },
    7: {
        "scheduled_time": "2026-10-10T18:00:00Z",
        "youtube_id": "KNd7lJu4k8k",
        "youtube_url": "https://www.youtube.com/shorts/KNd7lJu4k8k",
        "status": "posted"
    },
    13: {
        "scheduled_time": "2026-10-11T18:00:00Z",
        "youtube_id": "t7ISvdjkDcU",
        "youtube_url": "https://www.youtube.com/shorts/t7ISvdjkDcU",
        "status": "posted"
    },
    9: {
        "scheduled_time": "2026-10-12T18:00:00Z",
        "youtube_id": "y-NGE_NA-Cs",
        "youtube_url": "https://www.youtube.com/shorts/y-NGE_NA-Cs",
        "status": "posted"
    },
    16: {
        "scheduled_time": "2026-10-13T18:00:00Z",
        "youtube_id": "AJLW0Dxqr_M",
        "youtube_url": "https://www.youtube.com/shorts/AJLW0Dxqr_M",
        "status": "posted"
    }
}

DELETED_INDICES = [1, 2, 3, 4, 5, 10]

for item in queue:
    idx = item["index"]
    if idx in SCHEDULED_MAP:
        for k, v in SCHEDULED_MAP[idx].items():
            item[k] = v
    elif idx in DELETED_INDICES:
        item["status"] = "replaced_by_user"
        item["note"] = "Video was deleted from channel by user and replaced by fresh diverse nature shorts to fill schedule gaps."

# 2. Realign remaining pending items starting from 2026-10-14
current_date = datetime(2026, 10, 14, 18, 0, 0)

for item in queue:
    if item.get("status") == "pending":
        item["scheduled_time"] = current_date.strftime("%Y-%m-%dT%H:%M:%SZ")
        current_date += timedelta(days=1)

# Recount stats
posted_count = sum(1 for q in queue if q.get("status") == "posted")
pending_count = sum(1 for q in queue if q.get("status") == "pending")
data["total_items"] = len(queue)
data["posted_items"] = posted_count
data["pending_items"] = pending_count

with open(QUEUE_FILE, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2, ensure_ascii=False)

print(f"Queue updated successfully!")
print(f"Total items: {len(queue)}")
print(f"Posted/Scheduled: {posted_count}")
print(f"Pending: {pending_count}")
print(f"Replaced by user: {len(DELETED_INDICES)}")
