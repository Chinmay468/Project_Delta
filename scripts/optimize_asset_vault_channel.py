"""
The Asset Vault — Comprehensive Channel & Metadata Optimization
===============================================================
Applies algorithm-focused fixes to all existing YouTube uploads and queue:
1. Strips hashtag spam from titles, replacing with high-CTR, curiosity-driven hooks.
2. Applies conversion-focused descriptions with clear brand identity and targeted hashtags.
3. Sets rich, high-intent financial/wealth tags.
4. Changes off-niche poison videos (Druski comedy, Drake gossip, relationship clips)
   to UNLISTED so they no longer sabotage YouTube recommendation clustering.
5. Updates data/wealth_shorts/wealth_shorts_queue.json so pending off-niche videos
   are skipped and only high-relevance wealth shorts are published.
"""

import os
import sys
import json
import re
from pathlib import Path
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
CONFIG_DIR = ROOT / "config"
TOKEN_PATH = CONFIG_DIR / "token.json"
QUEUE_PATH = ROOT / "data" / "wealth_shorts" / "wealth_shorts_queue.json"

TARGET_TAGS = [
    "Shorts",
    "Finance",
    "Wealth",
    "Money",
    "Investing",
    "Financial Freedom",
    "Business",
    "Assets",
    "Passive Income",
    "Millionaire Mindset",
    "The Asset Vault"
]

# Strategic Title & Hook Mappings for All Uploaded Videos
# format: video_id -> {"title": ..., "hook": ..., "privacy": "public" | "unlisted"}
VIDEO_OPTIMIZATIONS = {
    # 1. Motivation / Discipline reframed into Wealth / Compounding
    "m_PT2M0b7mk": {
        "title": "The Best Time To Start Investing Was Yesterday #Shorts",
        "hook": "Every wealthy person started from zero. The best time to start was yesterday — the second best time is today.",
        "privacy": "public"
    },
    "kVfvI4T1Bw0": {
        "title": "The 1 Success Rule Most People Learn Too Late #Shorts",
        "hook": "Simon Sinek reveals the subtle shift that separates people who stay stuck from those who achieve real success.",
        "privacy": "public"
    },
    "jir4up72m94": {
        "title": "The Mental Trap That Keeps You Financially Stuck #Shorts",
        "hook": "What you hold on to is holding you back. Letting go of scarcity mindset is step one to building wealth.",
        "privacy": "public"
    },
    "nyEnT9WZVm8": {
        "title": "The Best Money Advice Nobody Gives You #Shorts",
        "hook": "The kind of wealth-building advice that hits completely differently when you hear it at the right time.",
        "privacy": "public"
    },
    "UhZ-DkkoWQ4": {
        "title": "Why Financial Progress Feels Slower Than It Is #Shorts",
        "hook": "If you are tired of feeling behind financially, remember this: wealth compounds quietly before it explodes.",
        "privacy": "public"
    },
    "_wCeUjvzglY": {
        "title": "How 1 Decision Changes Your Entire Future #Shorts",
        "hook": "One micro-habit today completely dictates where your bank account and career sit five years from now.",
        "privacy": "public"
    },
    "W-3l97g5Npc": {
        "title": "How The Top 1% Think Differently #Shorts",
        "hook": "Winners and average earners face the exact same problems. The only difference is how they think about money.",
        "privacy": "public"
    },
    "HsHVOjXMXm4": {
        "title": "Turn Financial Setbacks Into Your Fuel #Shorts",
        "hook": "Every financial setback is data. The people who build real wealth use temporary failure as fuel.",
        "privacy": "public"
    },
    "nlNrOUsQLtw": {
        "title": "The 1% Rule That Compounds Your Wealth #Shorts",
        "hook": "Getting 1% better every day equals 37x growth in one year. Small financial habits compound just like capital.",
        "privacy": "public"
    },
    "8DGIaye9mdc": {
        "title": "How Your Perspective Shapes Your Wealth #Shorts",
        "hook": "Arnold Schwarzenegger explains why how you see your current situation matters far more than the situation itself.",
        "privacy": "public"
    },
    "2aoIuSarzNE": {
        "title": "The Mindset Behind Extreme Financial Success #Shorts",
        "hook": "You cannot build world-class assets with a casual mindset. Here is how champions think about execution.",
        "privacy": "public"
    },
    "GiqAI_qB9qo": {
        "title": "How To Reset Your Financial Trajectory #Shorts",
        "hook": "It is never too late to reset your financial habits and take full control of your economic future.",
        "privacy": "public"
    },
    "YNfNMPqC3yo": {
        "title": "Why Wealthy People Lean Into Calculated Risk #Shorts",
        "hook": "Fear is the price of growth. Avoiding all risk is the single riskiest financial decision you can make.",
        "privacy": "public"
    },
    "xd0Y1yy4gso": {
        "title": "Only Focus On What Multiplies Your Money #Shorts",
        "hook": "Stop wasting energy on things you cannot control. Master your skills, your savings, and your investments.",
        "privacy": "public"
    },
    "pUCXKNib4fM": {
        "title": "The Mindset Shift That Creates Millionaires #Shorts",
        "hook": "Tony Robbins breaks down the internal breakthrough required before external wealth ever shows up.",
        "privacy": "public"
    },

    # 2. Direct Personal Finance & Business Shorts
    "xAut5uQs02A": {
        "title": "How To Spot Wealth Opportunities Early #Shorts",
        "hook": "Most people walk past life-changing opportunities every day because they look like hard work.",
        "privacy": "public"
    },
    "EeXRoAVtqCU": {
        "title": "Employee vs Business Owner: The Real Shift #Shorts",
        "hook": "The fundamental difference between trading time for money and owning equity in income-generating assets.",
        "privacy": "public"
    },
    "NbGgubH8N9Q": {
        "title": "The 2 Types Of People With Money #Shorts",
        "hook": "One group buys liabilities that look like wealth; the other buys assets that quietly produce freedom.",
        "privacy": "public"
    },
    "wqd5Sx3WEmM": {
        "title": "How To Break The Scarcity Mindset Loop #Shorts",
        "hook": "Scarcity thinking keeps you defensive. Abundance thinking forces you to seek scalable opportunities.",
        "privacy": "public"
    },
    "Qoeh3HoD5NY": {
        "title": "A Warning For Anyone Chasing Quick Money #Shorts",
        "hook": "Get-rich-quick is the fastest way to stay broke. Real wealth is built through steady, patient execution.",
        "privacy": "public"
    },
    "dqkdgv0JGqU": {
        "title": "Will You Actually Become A Millionaire? #Shorts",
        "hook": "Here is the statistical reality of becoming a millionaire and the specific behaviors that determine it.",
        "privacy": "public"
    },
    "mV5L6x5Ga-o": {
        "title": "How The Wealthy Prepare For Slowdowns #Shorts",
        "hook": "Recessions and slowdowns do not destroy wealth; they simply transfer it to prepared investors.",
        "privacy": "public"
    },
    "Rjr_tmH4lk0": {
        "title": "Are You 'Product Rich' and Asset Poor? #Shorts",
        "hook": "Having luxury gadgets and designer clothes does not make you rich if your net worth is zero.",
        "privacy": "public"
    },
    "HK6oHELAl5Q": {
        "title": "The 1 Habit Every Wealthy Person Follows #Shorts",
        "hook": "Every self-made wealthy person follows this non-negotiable rule with their cash flow.",
        "privacy": "public"
    },
    "ARcXppXgjGE": {
        "title": "Are You Fake Rich or Truly Wealthy? #Shorts",
        "hook": "Looking rich costs money. Becoming wealthy requires keeping and multiplying that money.",
        "privacy": "public"
    },
    "JB9fjwiEUyI": {
        "title": "The Real Secret To Financial Freedom #Shorts",
        "hook": "Financial freedom is not about high income; it is about your passive cash flow exceeding your lifestyle expenses.",
        "privacy": "public"
    },
    "XV9AErR0Z8g": {
        "title": "Why Most People Stay Financially Stuck #Shorts",
        "hook": "The subtle financial trap that keeps 90% of hardworking people trapped in the rat race.",
        "privacy": "public"
    },
    "UXvWuCoJFFc": {
        "title": "How To Save Fast Without Feeling Poor #Shorts",
        "hook": "Practical money-saving rules that accelerate your investing capital without destroying your daily life.",
        "privacy": "public"
    },
    "N-jhJ0vZ52U": {
        "title": "The Long-Term Investor Rule For Millions #Shorts",
        "hook": "Day trading looks exciting, but patient long-term compounding is where real fortunes are created.",
        "privacy": "public"
    },
    "FbyT1ll8Dm0": {
        "title": "What CEO Really Means In Business #Shorts",
        "hook": "Beyond the title: what true executive leadership and ownership actually require day in and day out.",
        "privacy": "public"
    },

    # 3. Dramatic Business Story
    "D5bsIwSIWz8": {
        "title": "How A Billionaire Lost Everything Overnight #Shorts",
        "hook": "The cautionary story of extreme leverage, overconfidence, and losing billions in a single day.",
        "privacy": "public"
    },

    # 4. Off-Niche Poison Videos -> UNLISTED (De-indexes from Shorts recommendation seed bucket)
    "AC9UShDZO2A": {
        "title": "Choosing The Right Partner In Life #Shorts",
        "hook": "The most important decision you make is who you surround yourself with.",
        "privacy": "unlisted"
    },
    "U3iOIrI69JU": {
        "title": "Overcoming The Darkest Times In Life #Shorts",
        "hook": "A raw conversation about resilience and pushing through the hardest moments.",
        "privacy": "unlisted"
    },
    "-hYuze3JmDo": {
        "title": "Overcoming Adversity From Day One #Shorts",
        "hook": "Turning difficult early beginnings into strength and creative resilience.",
        "privacy": "unlisted"
    },
    "8BqgrPfFE80": {
        "title": "The Power Of Mentorship & Major Breaks #Shorts",
        "hook": "How one key relationship and opportunity can accelerate your entire career path.",
        "privacy": "unlisted"
    },
    "qYH3v7c_KI0": {
        "title": "Would You Take The Shortcut? #Shorts",
        "hook": "The temptation of taking shortcuts versus building real, defensible long-term value.",
        "privacy": "unlisted"
    }
}


def build_description(title: str, hook: str) -> str:
    clean_hook = hook.strip()
    return (
        f"{clean_hook}\n\n"
        f"💰 The Asset Vault — daily wealth-building strategies, investing insights, and financial mindset.\n"
        f"🔔 Subscribe to @theassetvault000 for daily wealth & financial freedom lessons!\n"
        f"💬 What is your #1 money rule? Let us know below!\n\n"
        f"#Shorts #Finance #Wealth #Money #Investing #Business #FinancialFreedom #Success"
    )


def remediate_channel(dry_run: bool = False):
    print(f"\n[INIT] Authenticating with YouTube API via {TOKEN_PATH}...")
    creds = Credentials.from_authorized_user_file(str(TOKEN_PATH))
    youtube = build("youtube", "v3", credentials=creds)

    print(f"[STATUS] Ready to optimize {len(VIDEO_OPTIMIZATIONS)} videos on The Asset Vault.\n")
    updated = 0
    unlisted_count = 0

    for vid_id, opt in VIDEO_OPTIMIZATIONS.items():
        try:
            res = youtube.videos().list(part="snippet,status", id=vid_id).execute()
            items = res.get("items", [])
            if not items:
                print(f"  ❌ [{vid_id}] Video not found on YouTube!")
                continue

            v_item = items[0]
            snippet = v_item["snippet"]
            status = v_item["status"]

            old_title = snippet["title"]
            new_title = opt["title"]
            new_desc = build_description(new_title, opt["hook"])
            target_privacy = opt["privacy"]

            snippet["title"] = new_title[:100]
            snippet["description"] = new_desc
            snippet["tags"] = TARGET_TAGS
            snippet["categoryId"] = "27"  # Education

            status_changed = (status.get("privacyStatus") != target_privacy)
            status["privacyStatus"] = target_privacy

            action_note = "UNLIST" if target_privacy == "unlisted" else "OPTIMIZE"
            print(f"  [{action_note}] {vid_id}:")
            print(f"      Old: {old_title}")
            print(f"      New: {new_title} (Privacy: {target_privacy})")

            if not dry_run:
                youtube.videos().update(
                    part="snippet,status",
                    body={
                        "id": vid_id,
                        "snippet": snippet,
                        "status": status
                    }
                ).execute()

            updated += 1
            if target_privacy == "unlisted":
                unlisted_count += 1

        except Exception as e:
            print(f"  ❌ [{vid_id}] Update failed: {e}")

    print(f"\n[YOUTUBE COMPLETE] Processed {updated} videos ({unlisted_count} set to unlisted).")


def remediate_queue():
    print(f"\n[QUEUE] Updating local queue in {QUEUE_PATH}...")
    if not QUEUE_PATH.exists():
        print("  ❌ Queue file does not exist!")
        return

    with open(QUEUE_PATH, "r", encoding="utf-8") as f:
        q_data = json.load(f)

    items = q_data.get("queue", [])

    # Update items
    for item in items:
        yid = item.get("youtube_id")
        idx = item.get("index")

        # Update metadata for known videos
        if yid and yid in VIDEO_OPTIMIZATIONS:
            opt = VIDEO_OPTIMIZATIONS[yid]
            item["title"] = opt["title"]
            item["description"] = build_description(opt["title"], opt["hook"])
            item["tags"] = TARGET_TAGS
            if opt["privacy"] == "unlisted":
                item["status"] = "unlisted_off_niche"

        # Explicitly address pending items 35 to 41
        if idx == 35:
            item["status"] = "posted"
            item["youtube_id"] = "D5bsIwSIWz8"
            item["title"] = "How A Billionaire Lost Everything Overnight #Shorts"
        elif idx == 36:
            item["status"] = "posted"
            item["youtube_id"] = "qYH3v7c_KI0"
            item["title"] = "Would You Take The Shortcut? #Shorts"
        elif idx in [37, 38, 39, 40]:
            item["status"] = "skipped_off_niche"
            print(f"  [QUEUE SKIP] #{idx} ({item.get('title')}) marked as skipped (off-niche comedy/podcast).")
        elif idx == 41:
            item["status"] = "pending"
            item["title"] = "2 Signs You Will Become Wealthy #Shorts"
            item["description"] = build_description("2 Signs You Will Become Wealthy #Shorts", "Two clear psychological and behavioral signs that someone is on track to build lasting wealth.")
            item["tags"] = TARGET_TAGS
            print(f"  [QUEUE PROMOTE] #41 ({item.get('title')}) set as next active pending wealth Short.")

    # Recount
    total = len(items)
    posted = sum(1 for it in items if it.get("status") in ["posted", "unlisted_off_niche"])
    pending = sum(1 for it in items if it.get("status") == "pending")

    q_data["total_items"] = total
    q_data["posted_items"] = posted
    q_data["pending_items"] = pending

    with open(QUEUE_PATH, "w", encoding="utf-8") as f:
        json.dump(q_data, f, indent=2, ensure_ascii=False)

    print(f"[QUEUE COMPLETE] Queue updated: {total} total, {posted} posted, {pending} pending active.")


if __name__ == "__main__":
    is_dry = "--dry-run" in sys.argv
    if is_dry:
        print("=== DRY RUN MODE: No live changes will be written ===")
    remediate_channel(dry_run=is_dry)
    if not is_dry:
        remediate_queue()
