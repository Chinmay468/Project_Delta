import os
import sys
import json
from pathlib import Path
from datetime import datetime

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"

def check_sitcom_vault():
    print("=" * 70)
    print("1. SITCOM VAULT DAILY (@sitcomvaultdaily)")
    print("=" * 70)
    ig_path = DATA_DIR / "instagram_queue.json"
    if not ig_path.exists():
        print("Missing instagram_queue.json")
        return

    with open(ig_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    queue = data.get("queue", [])
    print(f"Total Queue Items: {len(queue)}")

    # Platforms
    ig_posted = [x for x in queue if x.get("instagram_media_id") or x.get("posted")]
    fb_posted = [x for x in queue if x.get("facebook_video_id") or x.get("facebook_status") == "posted"]
    yt_posted = [x for x in queue if x.get("youtube_id") or x.get("published_at")]

    print(f"Instagram: {len(ig_posted)} posted | {len(queue) - len(ig_posted)} pending")
    print(f"Facebook:  {len(fb_posted)} posted | {len(queue) - len(fb_posted)} pending")
    print(f"YouTube:   {len(yt_posted)} posted | {len(queue) - len(yt_posted)} pending")

    print("\nNext Up for Instagram:")
    ig_pending = [x for x in queue if not (x.get("instagram_media_id") or x.get("posted"))]
    for idx, x in enumerate(ig_pending[:5]):
        print(f"  #{idx+1}: {x.get('file_name')} | Sched: {x.get('scheduled_for')} | Title: {x.get('title')}")

    print("\nNext Up for Facebook:")
    fb_pending = [x for x in queue if not (x.get("facebook_video_id") or x.get("facebook_status") == "posted")]
    for idx, x in enumerate(fb_pending[:5]):
        print(f"  #{idx+1}: {x.get('file_name')} | Sched: {x.get('facebook_scheduled_for')} | Title: {x.get('title')}")

    print("\nNext Up for YouTube:")
    yt_pending = [x for x in queue if not (x.get("youtube_id") or x.get("published_at"))]
    for idx, x in enumerate(yt_pending[:5]):
        print(f"  #{idx+1}: {x.get('file_name')} | Title: {x.get('title')}")

def check_asset_vault():
    print("\n" + "=" * 70)
    print("2. THE ASSET VAULT (@theassetvault000)")
    print("=" * 70)
    av_path = DATA_DIR / "wealth_shorts" / "wealth_shorts_queue.json"
    if not av_path.exists():
        print("Missing wealth_shorts_queue.json")
        return

    with open(av_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    queue = data.get("queue", [])
    posted = [x for x in queue if x.get("status") == "posted" or x.get("youtube_id")]
    pending = [x for x in queue if x.get("status") in ["pending", "ready_to_schedule"] and not x.get("youtube_id")]

    print(f"Total Queue Items: {len(queue)}")
    print(f"YouTube: {len(posted)} posted | {len(pending)} pending")

    print("\nNext Up for The Asset Vault:")
    for idx, x in enumerate(pending[:5]):
        title = x.get("title") or x.get("youtube_title")
        fn = x.get("filename") or x.get("file_name")
        sched = x.get("scheduled_time") or x.get("publish_at") or x.get("scheduled_date")
        print(f"  #{idx+1}: {fn} | Sched: {sched} | Title: {title}")

def check_just_nature():
    print("\n" + "=" * 70)
    print("3. JUST NATURE (@just.nature46)")
    print("=" * 70)
    jn_path = DATA_DIR / "just_nature_queue.json"
    if not jn_path.exists():
        print("Missing just_nature_queue.json")
        return

    with open(jn_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    queue = data.get("queue", [])
    posted = [x for x in queue if x.get("status") == "posted" or x.get("youtube_id")]
    pending = [x for x in queue if x.get("status") in ["pending", "ready_to_schedule"] and not x.get("youtube_id")]

    print(f"Total Queue Items: {len(queue)}")
    print(f"YouTube: {len(posted)} posted | {len(pending)} pending")

    print("\nNext Up for Just Nature:")
    for idx, x in enumerate(pending[:5]):
        title = x.get("title") or x.get("youtube_title")
        fn = x.get("filename") or x.get("file_name")
        sched = x.get("scheduled_time") or x.get("publish_at") or x.get("scheduled_date")
        print(f"  #{idx+1}: {fn} | Sched: {sched} | Title: {title}")

def check_kids_shorts():
    print("\n" + "=" * 70)
    print("4. KIDS SHORTS")
    print("=" * 70)
    ks_path = DATA_DIR / "kids_shorts" / "kids_shorts_queue.json"
    if not ks_path.exists():
        print("Missing kids_shorts_queue.json")
        return

    with open(ks_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    queue = data.get("queue", [])
    posted = [x for x in queue if x.get("status") == "posted" or x.get("youtube_id")]
    pending = [x for x in queue if x.get("status") in ["pending", "ready_to_schedule"] and not x.get("youtube_id")]
    print(f"Total Queue Items: {len(queue)}")
    print(f"Posted: {len(posted)} | Pending: {len(pending)}")

def check_james_earl_jones():
    print("\n" + "=" * 70)
    print("JAMES EARL JONES BATCH DETAILS")
    print("=" * 70)
    with open(DATA_DIR / "instagram_queue.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    for idx, x in enumerate(data.get("queue", [])):
        fn = x.get("file_name", "")
        if "james_earl_jones" in fn or "star_wars" in fn or "weeny" in fn:
            print(f"#{idx+1}: {fn}")
            print(f"   status: {x.get('status')}")
            print(f"   scheduled_for: {x.get('scheduled_for')}")
            print(f"   instagram_media_id: {x.get('instagram_media_id')}")
            print(f"   youtube_id: {x.get('youtube_id')}")
            print(f"   facebook_status: {x.get('facebook_status')}")

def check_facebook_standalone():
    print("\n" + "=" * 70)
    print("FACEBOOK STANDALONE QUEUE (data/facebook_queue.json)")
    print("=" * 70)
    fb_path = DATA_DIR / "facebook_queue.json"
    if not fb_path.exists():
        print("Missing facebook_queue.json")
        return
    with open(fb_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    queue = data.get("queue", [])
    posted = [x for x in queue if x.get("status") == "posted" or x.get("facebook_video_id")]
    pending = [x for x in queue if not (x.get("status") == "posted" or x.get("facebook_video_id"))]
    print(f"Total: {len(queue)} | Posted: {len(posted)} | Pending: {len(pending)}")
    print("Pending Items:")
    for idx, x in enumerate(pending):
        print(f"  #{idx+1}: {x.get('file_name')} | Sched: {x.get('scheduled_for')} | Title: {x.get('title')}")

def main():
    check_sitcom_vault()
    check_facebook_standalone()
    check_james_earl_jones()
    check_asset_vault()
    check_just_nature()
    check_kids_shorts()

if __name__ == "__main__":
    main()
