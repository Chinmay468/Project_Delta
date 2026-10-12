"""
Queue Manager for High-CPM Wealth Shorts
=========================================
Maintains data/wealth_shorts_queue.json completely separate from the Sitcom queue.
"""

import json
import time
from pathlib import Path
from typing import Dict, List, Any, Optional
from .config import DATA_DIR, QUEUE_FILENAME, CHANNEL_HANDLE, NICHE

QUEUE_FILE = DATA_DIR / QUEUE_FILENAME


def load_queue() -> Dict[str, Any]:
    """Loads queue data from disk."""
    if not QUEUE_FILE.exists():
        initial = {
            "channel": CHANNEL_HANDLE,
            "niche": NICHE,
            "total_items": 0,
            "pending_items": 0,
            "rendered_items": 0,
            "published_items": 0,
            "last_updated": time.strftime("%Y-%m-%d %H:%M:%S"),
            "queue": []
        }
        save_queue(initial)
        return initial

    with open(QUEUE_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_queue(data: Dict[str, Any]):
    """Saves queue data safely to disk."""
    QUEUE_FILE.parent.mkdir(parents=True, exist_ok=True)
    data["total_items"] = len(data.get("queue", []))
    data["pending_items"] = sum(1 for x in data.get("queue", []) if x.get("status") == "pending")
    data["rendered_items"] = sum(1 for x in data.get("queue", []) if x.get("status") == "rendered")
    data["published_items"] = sum(1 for x in data.get("queue", []) if x.get("status") == "published")
    data["last_updated"] = time.strftime("%Y-%m-%d %H:%M:%S")

    with open(QUEUE_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def add_item_to_queue(item: Dict[str, Any]) -> Dict[str, Any]:
    """Adds a newly created script/video to the queue."""
    q_data = load_queue()
    item["queue_index"] = len(q_data["queue"]) + 1
    item["created_at"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    if "status" not in item:
        item["status"] = "pending"
    q_data["queue"].append(item)
    save_queue(q_data)
    print(f"[QUEUE] Added to {CHANNEL_HANDLE} queue #{item['queue_index']}: {item.get('title')}")
    return item


def get_next_item_to_publish() -> Optional[Dict[str, Any]]:
    """Returns the next rendered item ready for publishing."""
    q_data = load_queue()
    for item in q_data.get("queue", []):
        if item.get("status") == "rendered":
            return item
    return None
