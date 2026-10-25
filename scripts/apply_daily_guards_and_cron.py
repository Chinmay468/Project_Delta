import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# 1. Patch youtube_cloud_publisher.py
yt_path = ROOT / "scripts" / "youtube_cloud_publisher.py"
yt_text = yt_path.read_text(encoding="utf-8")

old_yt_guard = """    from datetime import timezone
    today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    item_date = (next_item.get("scheduled_time") or next_item.get("publish_at") or "")[:10]
    if not getattr(args, "force", False) and item_date and item_date > today_str:
        log(f"[SCHEDULE GUARD] Next item #{next_item.get('index', 1)} is scheduled for {item_date}. Current date is {today_str}. Upcoming dates are already scheduled on YouTube Studio. Skipping run.")
        return"""

new_yt_guard = """    from datetime import timezone
    today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    if not getattr(args, "force", False) and not args.dry_run:
        already_today = [q for q in queue if (q.get("published_at") or "")[:10] == today_str]
        if already_today:
            log(f"[DAILY GUARD] Video #{already_today[0].get('index', already_today[0].get('queue_index', 1))} was already published today ({today_str} UTC) for {cfg['name']}. Skipping duplicate run.")
            return

    item_date = (next_item.get("scheduled_time") or next_item.get("publish_at") or "")[:10]
    if not getattr(args, "force", False) and item_date and item_date > today_str:
        log(f"[SCHEDULE GUARD] Next item #{next_item.get('index', 1)} is scheduled for {item_date}. Current date is {today_str}. Upcoming dates are already scheduled on YouTube Studio. Skipping run.")
        return"""

yt_text = yt_text.replace(old_yt_guard, new_yt_guard)
yt_text = yt_text.replace(
    'is_pre_rendered = video_path.name.startswith("part_") or video_path.name.startswith("reel_")',
    'is_pre_rendered = video_path.name.startswith("part_") or video_path.name.startswith("reel_") or video_path.name.startswith("batch")'
)
yt_text = yt_text.replace(
    'next_item["published_at"] = datetime.now().isoformat()',
    'next_item["published_at"] = datetime.now(timezone.utc).isoformat()'
)
yt_path.write_text(yt_text, encoding="utf-8")
print("Patched youtube_cloud_publisher.py")

# 2. Patch instagram_graph_publisher.py
ig_path = ROOT / "scripts" / "instagram_graph_publisher.py"
ig_text = ig_path.read_text(encoding="utf-8")

old_ig_select = """    # Select item to post
    if args.post_index:
        matched = [q for q in queue if q.get("queue_index") == args.post_index]
        if not matched:
            log(f"[ERROR] No queue item found with queue_index {args.post_index}")
            sys.exit(1)
        target_item = matched[0]
    else:
        pending = [q for q in queue if q.get("status") != "posted" and not q.get("instagram_media_id")]"""

new_ig_select = """    # Select item to post
    from datetime import timezone
    today_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    if args.post_index:
        matched = [q for q in queue if q.get("queue_index") == args.post_index]
        if not matched:
            log(f"[ERROR] No queue item found with queue_index {args.post_index}")
            sys.exit(1)
        target_item = matched[0]
    else:
        if not args.dry_run:
            already_today = [q for q in queue if (q.get("posted_at") or "")[:10] == today_utc]
            if already_today:
                log(f"[DAILY GUARD] Reel #{already_today[0].get('queue_index')} was already published today ({today_utc} UTC). Skipping duplicate run.")
                return
        pending = [q for q in queue if q.get("status") != "posted" and not q.get("instagram_media_id")]"""

ig_text = ig_text.replace(old_ig_select, new_ig_select)
ig_text = ig_text.replace(
    'target_item["posted_at"] = datetime.now().isoformat()',
    'target_item["posted_at"] = datetime.now(timezone.utc).isoformat()'
)
ig_path.write_text(ig_text, encoding="utf-8")
print("Patched instagram_graph_publisher.py")

# 3. Patch facebook_reels_uploader.py
fb_path = ROOT / "scripts" / "facebook_reels_uploader.py"
fb_text = fb_path.read_text(encoding="utf-8")

old_fb_select = """    if target_index is not None:
        matched = [it for it in items if it.get("queue_index") == target_index]
        if not matched:
            print(f"[FB ERROR] Queue item #{target_index} not found in {target_queue_file.name}!")
            return False
        target_item = matched[0]
    else:
        # Pick the next item that hasn't been posted to Facebook yet"""

new_fb_select = """    from datetime import datetime, timezone
    today_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    if target_index is not None:
        matched = [it for it in items if it.get("queue_index") == target_index]
        if not matched:
            print(f"[FB ERROR] Queue item #{target_index} not found in {target_queue_file.name}!")
            return False
        target_item = matched[0]
    else:
        if not dry_run:
            already_today = [it for it in items if (it.get("facebook_posted_at") or "")[:10] == today_utc]
            if already_today:
                print(f"[FB DAILY GUARD] Reel #{already_today[0].get('queue_index')} was already published to Facebook today ({today_utc} UTC). Skipping duplicate run.")
                return True
        # Pick the next item that hasn't been posted to Facebook yet"""

fb_text = fb_text.replace(old_fb_select, new_fb_select)
fb_text = fb_text.replace(
    'target_item["facebook_posted_at"] = time.strftime("%Y-%m-%dT%H:%M:%S")',
    'target_item["facebook_posted_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")'
)
fb_path.write_text(fb_text, encoding="utf-8")
print("Patched facebook_reels_uploader.py")

# 4. Update GitHub Actions cron schedules to beat GitHub's 3-4h runner queue delay
wf_dir = ROOT / ".github" / "workflows"

reel_wf = wf_dir / "daily_reel.yml"
reel_text = reel_wf.read_text(encoding="utf-8")
reel_text = re.sub(
    r"  schedule:\s+#.*?\n\s+- cron: '5 14 \* \* \*'",
    "  schedule:\n    # Primary window at 11:23 UTC (16:53 IST) to offset GitHub's 2-3h schedule delay, plus backup at 14:17 UTC\n    - cron: '23 11 * * *'\n    - cron: '17 14 * * *'",
    reel_text
)
reel_wf.write_text(reel_text, encoding="utf-8")
print("Updated daily_reel.yml cron")

sitcom_wf = wf_dir / "daily_youtube_sitcom_vault.yml"
sitcom_text = sitcom_wf.read_text(encoding="utf-8")
sitcom_text = re.sub(
    r"  schedule:\s+#.*?\n\s+- cron: '5 14 \* \* \*'",
    "  schedule:\n    # Primary window at 11:27 UTC (16:57 IST) to offset GitHub's 2-3h schedule delay, plus backup at 14:23 UTC\n    - cron: '27 11 * * *'\n    - cron: '23 14 * * *'",
    sitcom_text
)
sitcom_wf.write_text(sitcom_text, encoding="utf-8")
print("Updated daily_youtube_sitcom_vault.yml cron")

av_wf = wf_dir / "daily_youtube_asset_vault.yml"
av_text = av_wf.read_text(encoding="utf-8")
av_text = re.sub(
    r"  schedule:\s+#.*?\n\s+- cron: '0 14 \* \* \*'",
    "  schedule:\n    # Primary window at 11:17 UTC (16:47 IST) to offset GitHub's 2-3h schedule delay, plus backup at 14:11 UTC\n    - cron: '17 11 * * *'\n    - cron: '11 14 * * *'",
    av_text
)
av_wf.write_text(av_text, encoding="utf-8")
print("Updated daily_youtube_asset_vault.yml cron")
