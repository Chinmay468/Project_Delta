from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent

# 1. Fix telegram_notifier.py to use actual IST (UTC+05:30)
tel_path = ROOT / "scripts" / "telegram_notifier.py"
tel_text = tel_path.read_text(encoding="utf-8")
tel_text = tel_text.replace(
    "from datetime import datetime",
    "from datetime import datetime, timezone, timedelta\n\nIST = timezone(timedelta(hours=5, minutes=30))"
)
tel_text = tel_text.replace(
    'now_str = datetime.now().strftime("%Y-%m-%d %I:%M %p IST")',
    'now_str = datetime.now(IST).strftime("%Y-%m-%d %I:%M %p IST")'
)
tel_path.write_text(tel_text, encoding="utf-8")
print("Updated telegram_notifier.py to true IST timezone.")

# Helper code to parse any timestamp string into IST YYYY-MM-DD
IST_HELPER = '''
def _get_ist_date_str(ts_val):
    if not ts_val:
        return ""
    from datetime import timezone, timedelta
    ist_tz = timezone(timedelta(hours=5, minutes=30))
    ts_str = str(ts_val).strip()
    try:
        if ts_str.endswith("Z"):
            dt = datetime.fromisoformat(ts_str[:-1] + "+00:00")
        else:
            dt = datetime.fromisoformat(ts_str)
        if dt.tzinfo is None:
            # Naive timestamps from GitHub Actions are UTC
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(ist_tz).strftime("%Y-%m-%d")
    except Exception:
        return ts_str[:10]
'''

# 2. Update youtube_cloud_publisher.py to use IST for DAILY GUARD and published_at
yt_path = ROOT / "scripts" / "youtube_cloud_publisher.py"
yt_text = yt_path.read_text(encoding="utf-8")

if "def _get_ist_date_str" not in yt_text:
    yt_text = yt_text.replace("def log(msg):", IST_HELPER + "\ndef log(msg):")

old_yt_block = """    from datetime import timezone
    today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    if not getattr(args, "force", False) and not args.dry_run:
        already_today = [q for q in queue if (q.get("published_at") or "")[:10] == today_str]
        if already_today:
            log(f"[DAILY GUARD] Video #{already_today[0].get('index', already_today[0].get('queue_index', 1))} was already published today ({today_str} UTC) for {cfg['name']}. Skipping duplicate run.")
            return"""

new_yt_block = """    from datetime import timezone, timedelta
    ist_tz = timezone(timedelta(hours=5, minutes=30))
    today_str = datetime.now(ist_tz).strftime("%Y-%m-%d")
    if not getattr(args, "force", False) and not args.dry_run:
        already_today = [q for q in queue if _get_ist_date_str(q.get("published_at")) == today_str]
        if already_today:
            log(f"[DAILY GUARD] Video #{already_today[0].get('index', already_today[0].get('queue_index', 1))} was already published today ({today_str} IST) for {cfg['name']}. Skipping duplicate run.")
            return"""

yt_text = yt_text.replace(old_yt_block, new_yt_block)
yt_text = yt_text.replace(
    'next_item["published_at"] = datetime.now(timezone.utc).isoformat()',
    'next_item["published_at"] = datetime.now(timezone(timedelta(hours=5, minutes=30))).isoformat()'
)
yt_path.write_text(yt_text, encoding="utf-8")
print("Updated youtube_cloud_publisher.py to enforce 1 video per IST day.")

# 3. Update instagram_graph_publisher.py to use IST for DAILY GUARD and posted_at
ig_path = ROOT / "scripts" / "instagram_graph_publisher.py"
ig_text = ig_path.read_text(encoding="utf-8")

if "def _get_ist_date_str" not in ig_text:
    ig_text = ig_text.replace("def log(msg: str):", IST_HELPER + "\ndef log(msg: str):")

old_ig_block = """    # Select item to post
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
                return"""

new_ig_block = """    # Select item to post
    from datetime import timezone, timedelta
    ist_tz = timezone(timedelta(hours=5, minutes=30))
    today_ist = datetime.now(ist_tz).strftime("%Y-%m-%d")
    if args.post_index:
        matched = [q for q in queue if q.get("queue_index") == args.post_index]
        if not matched:
            log(f"[ERROR] No queue item found with queue_index {args.post_index}")
            sys.exit(1)
        target_item = matched[0]
    else:
        if not args.dry_run:
            already_today = [q for q in queue if _get_ist_date_str(q.get("posted_at")) == today_ist]
            if already_today:
                log(f"[DAILY GUARD] Reel #{already_today[0].get('queue_index')} was already published today ({today_ist} IST). Skipping duplicate run.")
                return"""

ig_text = ig_text.replace(old_ig_block, new_ig_block)
ig_text = ig_text.replace(
    'target_item["posted_at"] = datetime.now(timezone.utc).isoformat()',
    'target_item["posted_at"] = datetime.now(timezone(timedelta(hours=5, minutes=30))).isoformat()'
)
ig_path.write_text(ig_text, encoding="utf-8")
print("Updated instagram_graph_publisher.py to enforce 1 video per IST day.")

# 4. Update facebook_reels_uploader.py to use IST for DAILY GUARD and facebook_posted_at
fb_path = ROOT / "scripts" / "facebook_reels_uploader.py"
fb_text = fb_path.read_text(encoding="utf-8")

if "def _get_ist_date_str" not in fb_text:
    fb_text = fb_text.replace("def get_credentials()", IST_HELPER + "\ndef get_credentials()")

old_fb_block = """    from datetime import datetime, timezone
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
                return True"""

new_fb_block = """    from datetime import datetime, timezone, timedelta
    ist_tz = timezone(timedelta(hours=5, minutes=30))
    today_ist = datetime.now(ist_tz).strftime("%Y-%m-%d")
    if target_index is not None:
        matched = [it for it in items if it.get("queue_index") == target_index]
        if not matched:
            print(f"[FB ERROR] Queue item #{target_index} not found in {target_queue_file.name}!")
            return False
        target_item = matched[0]
    else:
        if not dry_run:
            already_today = [it for it in items if _get_ist_date_str(it.get("facebook_posted_at")) == today_ist]
            if already_today:
                print(f"[FB DAILY GUARD] Reel #{already_today[0].get('queue_index')} was already published to Facebook today ({today_ist} IST). Skipping duplicate run.")
                return True"""

fb_text = fb_text.replace(old_fb_block, new_fb_block)
fb_text = fb_text.replace(
    'target_item["facebook_posted_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")',
    'target_item["facebook_posted_at"] = datetime.now(timezone(timedelta(hours=5, minutes=30))).isoformat()'
)
fb_path.write_text(fb_text, encoding="utf-8")
print("Updated facebook_reels_uploader.py to enforce 1 video per IST day.")

# 5. Update workflow crons to 10:35-10:45 UTC (4:05-4:15 PM IST) so with GitHub's ~3h15m queue lag they land at ~7:30 PM IST
wf_dir = ROOT / ".github" / "workflows"

for wf_name, c1, c2 in [
    ("daily_youtube_asset_vault.yml", "35 10 * * *", "11 14 * * *"),
    ("daily_reel.yml", "40 10 * * *", "17 14 * * *"),
    ("daily_youtube_sitcom_vault.yml", "45 10 * * *", "23 14 * * *"),
]:
    wf_p = wf_dir / wf_name
    txt = wf_p.read_text(encoding="utf-8")
    txt = re.sub(
        r"  schedule:.*?(?=  workflow_dispatch:)",
        f"  schedule:\n    # Primary window at ~10:40 UTC (4:10 PM IST) to compensate for GitHub's ~3h15m cron queue delay (landing ~7:30 PM IST)\n    - cron: '{c1}'\n    - cron: '{c2}'\n",
        txt,
        flags=re.DOTALL
    )
    wf_p.write_text(txt, encoding="utf-8")
    print(f"Updated {wf_name} cron to '{c1}' + backup '{c2}'")
