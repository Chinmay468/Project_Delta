"""Read-only inventory of existing YouTube queue bookkeeping (not live analytics)."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QUEUES = {
    "asset_vault": ("@theassetvault000", "data/wealth_shorts/wealth_shorts_queue.json"),
    "sitcom_vault": ("@sitcomvaultdaily", "data/instagram_queue.json"),
}


def summarize(channel: str, root: Path = ROOT) -> dict:
    handle, relpath = QUEUES[channel]
    data = json.loads((root / relpath).read_text(encoding="utf-8"))
    rows = data["queue"]
    if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
        raise ValueError("Queue must be a list of objects")
    if channel == "sitcom_vault":
        pending = [row for row in rows if not row.get("youtube_id") and not row.get("published_at")]
    else:
        pending = [row for row in rows if row.get("status") in {"pending", "ready_to_schedule"}]
    return {
        "channel": handle,
        "source": relpath,
        "queue_items": len(rows),
        "queue_status_counts": dict(Counter(str(row.get("status", "unknown")) for row in rows)),
        "recorded_youtube_ids": sum(bool(row.get("youtube_id")) for row in rows),
        "legacy_pending_youtube": len(pending),
        "pending_indices": [row.get("index", row.get("queue_index")) for row in pending],
        "policy": "HOLD: all existing entries need an independent rights and channel audit; no upload allowed.",
        "note": "Repository bookkeeping only. IDs and statuses are not proof of current public visibility, rights, or qualifying views.",
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--channel", choices=[*QUEUES, "all"], default="all")
    args = parser.parse_args()
    keys = list(QUEUES) if args.channel == "all" else [args.channel]
    print(json.dumps([summarize(key) for key in keys], indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
