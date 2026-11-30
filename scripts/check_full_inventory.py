import json
import sys
from pathlib import Path
from datetime import datetime, timezone, timedelta

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

repo = Path("D:/Projects/MSP/movie-shorts-pipeline")
data_dir = repo / "data"

print("=" * 70)
print("             COMPLETE INVENTORY AUDIT (ALL CHANNELS)")
print(f" Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')}")
print("=" * 70)

# 1. Instagram Queue
ig_file = data_dir / "instagram_queue.json"
if ig_file.exists():
    ig_data = json.loads(ig_file.read_text(encoding="utf-8"))
    queue = ig_data.get("queue", [])
    posted = [x for x in queue if x.get("status") == "posted"]
    pending = [x for x in queue if x.get("status") in ["approved_for_publishing", "pending"] and not x.get("instagram_media_id")]
    print("\n📸 INSTAGRAM (@sitcomvaultdaily)")
    print(f"  • Total in Queue:      {len(queue)}")
    print(f"  • Already Posted:      {len(posted)} (Latest: #{posted[-1].get('queue_index')} on {str(posted[-1].get('posted_at', ''))[:10]})")
    print(f"  • Remaining Pending:   {len(pending)}")
    print(f"  • Buffer (at 1/day):   ~{len(pending)} days")
    print("  • Next 3 in Line:")
    for x in pending[:3]:
        print(f"     - #{x.get('queue_index')}: {x.get('title')}")

# 2. Facebook Queue
fb_file = data_dir / "facebook_queue.json"
if fb_file.exists():
    fb_data = json.loads(fb_file.read_text(encoding="utf-8"))
    queue = fb_data.get("queue", [])
    posted = [x for x in queue if x.get("status") == "posted" or x.get("facebook_video_id")]
    pending = [x for x in queue if x.get("status") != "posted" and not x.get("facebook_video_id")]
    print("\n🔵 FACEBOOK (Sitcom Vault Page)")
    print(f"  • Total in Queue:      {len(queue)}")
    print(f"  • Already Posted:      {len(posted)} (Latest: #{posted[-1].get('queue_index')} on {str(posted[-1].get('facebook_posted_at', ''))[:10]})")
    print(f"  • Remaining Pending:   {len(pending)}")
    print(f"  • Buffer (at 1/day):   ~{len(pending)} days")
    print("  • Next 3 in Line:")
    for x in pending[:3]:
        print(f"     - #{x.get('queue_index')}: {x.get('title')}")

# 3. YouTube: Sitcom Vault Daily
if ig_file.exists():
    queue = ig_data.get("queue", [])
    posted = [x for x in queue if x.get("youtube_id")]
    pending = [x for x in queue if not x.get("youtube_id")]
    print("\n🔴 YOUTUBE (Sitcom Vault Daily @sitcomvaultdaily)")
    print(f"  • Total in Queue:      {len(queue)}")
    print(f"  • Already Posted:      {len(posted)} (Latest: #{posted[-1].get('queue_index')} on {str(posted[-1].get('published_at', ''))[:10]})")
    print(f"  • Remaining Pending:   {len(pending)}")
    print(f"  • Buffer (at 1/day):   ~{len(pending)} days")
    print("  • Next 3 in Line:")
    for x in pending[:3]:
        print(f"     - #{x.get('queue_index')}: {x.get('title')}")

# 4. YouTube: The Asset Vault
w_file = data_dir / "wealth_shorts" / "wealth_shorts_queue.json"
if w_file.exists():
    w_data = json.loads(w_file.read_text(encoding="utf-8"))
    queue = w_data.get("queue", [])
    posted = [x for x in queue if x.get("status") == "posted"]
    pending = [x for x in queue if x.get("status") == "pending"]
    print("\n💰 YOUTUBE (The Asset Vault @theassetvault000)")
    print(f"  • Total in Queue:      {len(queue)}")
    print(f"  • Already Posted:      {len(posted)} (Latest: #{posted[-1].get('index')} on {str(posted[-1].get('published_at', ''))[:10]})")
    print(f"  • Remaining Pending:   {len(pending)}")
    print(f"  • Buffer (at 1/day):   ~{len(pending)} days")
    print("  • Next 3 in Line:")
    for x in pending[:3]:
        print(f"     - #{x.get('index')}: {x.get('title')}")

# 5. Other Queues (Just Nature / Kids)
jn_file = data_dir / "just_nature_queue.json"
if jn_file.exists():
    jn_data = json.loads(jn_file.read_text(encoding="utf-8"))
    queue = jn_data.get("queue", []) if isinstance(jn_data, dict) else jn_data
    posted = [x for x in queue if x.get("status") == "posted"]
    pending = [x for x in queue if x.get("status") != "posted"]
    print("\n🌿 YOUTUBE (Just Nature @justnature46)")
    print(f"  • Total: {len(queue)} | Posted: {len(posted)} | Pending: {len(pending)}")

kids_file = data_dir / "kids_shorts" / "kids_shorts_queue.json"
if kids_file.exists():
    kids_data = json.loads(kids_file.read_text(encoding="utf-8"))
    queue = kids_data.get("queue", []) if isinstance(kids_data, dict) else kids_data
    posted = [x for x in queue if x.get("status") == "posted"]
    pending = [x for x in queue if x.get("status") != "posted"]
    print("\n🧸 KIDS SHORTS")
    print(f"  • Total: {len(queue)} | Posted: {len(posted)} | Pending: {len(pending)}")

print("\n" + "=" * 70)
