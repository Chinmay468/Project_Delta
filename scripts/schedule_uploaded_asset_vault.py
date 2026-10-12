"""Fixes titles/descriptions/tags of the 10 manually uploaded Asset Vault shorts and schedules them 1/day."""
import sys, json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
yt = build("youtube", "v3", credentials=Credentials.from_authorized_user_file(str(ROOT / "config" / "token.json")))

FOOTER = ("\n\n💰 The Asset Vault — daily wealth, money & mindset lessons in under 60 seconds.\n"
          "🔔 Subscribe @theassetvault000 and turn on notifications so you never miss one.\n\n"
          "#shorts #mindset #motivation #wealth #money #success #selfimprovement #financialfreedom")
BASE_TAGS = ["mindset", "motivation", "wealth", "money", "success", "self improvement",
             "financial freedom", "shorts", "the asset vault"]

# youtube_id -> (source_id, title, hook, extra_tags)
VIDEOS = [
    ("m_PT2M0b7mk", "qF3LRE9ZYvU", "It's Never Too Late To Start 🔥 #shorts",
     "Think you've missed your shot? Every wealthy person you admire started from zero at some point. The best time to start was yesterday — the second best time is today.",
     ["never too late", "start now"]),
    ("kVfvI4T1Bw0", "aRVg0mU1MwQ", "Simon Sinek Wants You To Know This 😳 #shorts",
     "Simon Sinek on the lesson most people learn too late. Watch till the end — this one changes how you see success.",
     ["simon sinek", "life advice"]),
    ("poNNR9bQBBo", "-WkkMeVQUg8", "The Power Of Letting Go ⚡ #shorts",
     "What you hold on to is holding you back. Letting go of what you can't control is the first step to building the life you want.",
     ["letting go", "mental strength"]),
    ("ffw2jNWFvxo", "En_9mCMJsPI", "The Advice You Didn't Know You Needed #shorts",
     "Save this one. The kind of advice that hits different when you hear it at the right time.",
     ["life advice", "wisdom"]),
    ("cuJskPn4dVM", "qHuO2pzWXB0", "You're Doing Enough 🖤 #shorts",
     "If you're tired of feeling behind, listen to this. Progress is quiet — keep going.",
     ["mel robbins", "self worth"]),
    ("DKDVb57QLQk", "ygVT72StvUk", "Change Your Life In 50 Seconds ✨ #shorts",
     "50 seconds that can change the way you approach every single day. Watch it twice.",
     ["mel robbins", "life changing"]),
    ("iQJyuNh-P1o", "xEvK-jJq0_o", "The Mindset Of A Winner 🏆 #shorts",
     "Winners and everyone else face the same problems. The difference is how they think about them.",
     ["winner mindset", "discipline"]),
    ("rbLvd0uHKSk", "Grn8Kzb8myw", "Turn Your Pain Into Power 💪 #shorts",
     "Every setback is fuel. The people who win are the ones who use their pain instead of being stopped by it.",
     ["pain into power", "resilience"]),
    ("FuoTc-xRp9s", "49F276NRpsc", "Become 1% Better Every Day 🔥 #shorts",
     "1% better every day = 37x better in a year. Small habits compound just like money does.",
     ["1 percent better", "habits", "compounding"]),
    ("RdYXhXBXfUA", "Yz6cnbsy_vI", "Perspective Changes Everything 💥 #shorts",
     "Arnold Schwarzenegger on why the way you see your situation matters more than the situation itself.",
     ["arnold schwarzenegger", "perspective"]),
]

# 1/day at 21:00 UTC (5 PM EST / 2:30 AM IST), starting with the next 21:00 UTC slot
now = datetime.now(timezone.utc)
start = now.replace(hour=21, minute=0, second=0, microsecond=0)
if start <= now + timedelta(minutes=30):
    start += timedelta(days=1)

results = {}
for n, (yt_id, src_id, title, hook, extra) in enumerate(VIDEOS):
    publish = (start + timedelta(days=n)).strftime("%Y-%m-%dT%H:%M:%SZ")
    body = {
        "id": yt_id,
        "snippet": {"title": title, "description": hook + FOOTER,
                    "tags": BASE_TAGS + extra, "categoryId": "22",
                    "defaultLanguage": "en", "defaultAudioLanguage": "en"},
        "status": {"privacyStatus": "private", "publishAt": publish,
                   "selfDeclaredMadeForKids": False},
    }
    yt.videos().update(part="snippet,status", body=body).execute()
    results[src_id] = (yt_id, publish)
    print(f"✅ {publish}  {title}  https://youtube.com/shorts/{yt_id}")

# Mark these as scheduled in the local queue/manifest so the bulk scheduler skips them
for name in ("upload_queue.json", "manifest.json"):
    p = Path(r"D:\Media\shorts\the_asset_vault") / name
    data = json.loads(p.read_text(encoding="utf-8"))
    for item in data.get("queue") or data.get("videos") or []:
        src = item["id"].removeprefix("asset_vault_")
        if src in results:
            item["status"], item["youtube_id"], item["publish_at"] = "scheduled", *results[src]
    p.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
print("LAST_SLOT", max(v[1] for v in results.values()))
