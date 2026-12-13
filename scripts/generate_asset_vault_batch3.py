"""
The Asset Vault — Batch 3 Generation Script (28 Search-Optimized Shorts)
========================================================================
Downloads 28 verified short-duration (15-36s) personal finance & wealth shorts
into D:\\Media\\shorts\\the_asset_vault\\ sequentially from #67 onwards, applying
YouTube Studio's search-intent title and description guidelines.
Appends entries to data/wealth_shorts/wealth_shorts_queue.json.
"""

import sys
import io
import json
import time
import re
from pathlib import Path

if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace", line_buffering=True)
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace", line_buffering=True)

import yt_dlp
import cv2

ROOT = Path(__file__).resolve().parent.parent
TARGET_DIR = Path(r"D:\Media\shorts\the_asset_vault")
GLOBAL_QUEUE_PATH = ROOT / "data" / "wealth_shorts" / "wealth_shorts_queue.json"

# Curated 28 clips (strictly 15-36s, on-niche finance/investing/money math, search-ready titles)
CURATED_BATCH3 = [
    ("nischa", "f6WCgPCNKdE", 33.0, "The 100% Instant Return Most People Turn Down", "How employer 401k matching works and why skipping it turns down a guaranteed 100% return."),
    ("nischa", "mY62iV6q5as", 31.0, "What Happens When Your Money Sits Doing Nothing?", "Why leaving cash in a low-interest account loses purchasing power to inflation every year."),
    ("nischa", "TSpP8JHR6HM", 33.0, "Why Earning More Money Rarely Feels Like Enough", "How lifestyle creep quietly absorbs pay raises and how to actually keep more of your income."),
    ("nischa", "kgqgjGxr9Z4", 31.0, "Why You Have No Idea Where Your Money Went", "The simple monthly spending tracking habit that reveals hidden cash leaks immediately."),
    ("nischa", "zd_1VP6rbQ0", 33.0, "Why Asking About Salary Changes Your Finances", "How asking directly for what you want in salary and money negotiations pays off."),
    ("grahamstephan", "yBH_ES9824Q", 27.0, "How $100K Invested Grows Into $2.5 Million", "Breaking down the compound interest math that turns $100k invested into $2.5 million over time."),
    ("grahamstephan", "U2GjDh_Mc5g", 27.0, "How Bad Is Inflation Actually Getting?", "Real cost-of-living numbers showing how inflation impacts everyday bills and long-term savings."),
    ("grahamstephan", "OjDJGu_oLC0", 29.0, "Testing Viral Money Advice: Smart or Terrible?", "Evaluating popular social media finance tips against real personal finance math."),
    ("grahamstephan", "M7YeGnFscz4", 25.0, "Hidden Fees You Should Stop Overpaying Today", "Simple monthly bill negotiation tricks that can save you hundreds of dollars every year."),
    ("marktilbury", "K2atMPgZxw4", 22.0, "Why You Should NEVER Use a Credit Card at an ATM", "How credit card cash advance fees and immediate interest charges quietly trap borrowers."),
    ("marktilbury", "bVIuUdwhow4", 17.0, "How Billionaires Legally Reduce Their Taxes", "Understanding how wealthy investors borrow against appreciating assets instead of selling."),
    ("marktilbury", "9jHBGbAD79A", 35.0, "Can You Understand Investing in 35 Seconds?", "A simple breakdown of how index investing, dividends, and compounding build wealth."),
    ("marktilbury", "RD4X17sCXXI", 23.0, "What Real Millionaires Actually Spend Money On", "Why true wealth is built on income-producing assets instead of flashy depreciating liabilities."),
    ("marktilbury", "N4lHgcRcp5w", 22.0, "How McDonald's Actually Makes Billions in Real Estate", "The business and real estate franchise model behind one of the biggest fortunes in the world."),
    ("marktilbury", "rRsluEFr7pg", 23.0, "Is Buying Gold at Costco Actually Worth It?", "Evaluating gold bullion premiums, resale spread, and inflation hedging for retail investors."),
    ("marktilbury", "zGHPej9jGKk", 31.0, "1990 vs 2026 Prices: How Inflation Destroys Cash", "Comparing everyday prices from 1990 to today to show why cash loses value if uninvested."),
    ("marktilbury", "turirdvr75k", 27.0, "3 Money Books Every Billionaire Recommends", "Three essential finance and investing books that reshape how you think about building wealth."),
    ("marktilbury", "1ndXNUlfdF4", 32.0, "Stocks vs Cash: How Billionaire Wealth Works", "Why ultra-high-net-worth wealth is tied to equity ownership rather than a bank balance."),
    ("marktilbury", "OIkDMY5nApk", 26.0, "Cost vs Price: How High-Margin Businesses Win", "Understanding gross margins and pricing power behind profitable consumer brands."),
    ("marktilbury", "mlCx2b404Rc", 27.0, "Why Profit Margins Matter More Than Revenue", "Breaking down unit cost vs retail price so you understand real business profitability."),
    ("marktilbury", "nVl7-VNdaNM", 19.0, "The 85% Profit Margin Business Model Explained", "Why concession pricing beats core ticket sales and how smart businesses monetize attention."),
    ("marktilbury", "P-eZK5a8auw", 18.0, "How Compounding Small Margins Builds $1 Million", "How small, repeatable pricing and investing edges compound into massive wealth over time."),
    ("marktilbury", "zd1O7AdonNs", 30.0, "How Patience & Delayed Purchases Save You $5,000", "Using opportunity-cost math to avoid impulse spending and keep thousands invested."),
    ("marktilbury", "-_Rz8zvqRug", 23.0, "Why Gas & Living Costs Vary So Much Globally", "How taxes, supply chains, and currency strength change everyday consumer costs."),
    ("marktilbury", "FDuAcUXg6yE", 20.0, "What Actually Gives Paper Money Value?", "How fiat currency works and why governments strictly control physical currency."),
    ("marktilbury", "SB1RYGZMd3E", 18.0, "Why Polymer Currency Lasts Longer Than Paper", "How modern central banks engineer physical money to prevent counterfeiting and wear."),
    ("marktilbury", "9hhrUjqCdwY", 28.0, "True Wealth Mindset vs Looking Rich in NYC", "Why quiet wealth outperforms flashy spending habits in high-cost cities."),
    ("marktilbury", "sng5H-IGKZk", 26.0, "One Overpriced Purchase That Keeps People Broke", "Spotting high-depreciation traps before they drain your monthly investing budget."),
]


def sanitize_filename_title(title: str) -> str:
    clean = re.sub(r'#\S+', '', title).strip()
    clean = re.sub(r'[\\/*?:"<>|]', '', clean).strip()
    clean = re.sub(r'\s+', '_', clean)
    return clean[:35].strip("._-")


def format_shorts_title(title: str) -> str:
    clean = re.sub(r'#\S+', '', title).strip()
    clean = re.sub(r'\s+', ' ', clean).strip(" -:")
    if len(clean) + len(" #Shorts") <= 60:
        return f"{clean} #Shorts"
    return f"{clean[:51].strip()} #Shorts"


def extract_thumbnail(video_path: Path) -> Path:
    thumb_path = video_path.with_suffix(".jpg")
    if thumb_path.exists() and thumb_path.stat().st_size > 1000:
        return thumb_path
    try:
        cap = cv2.VideoCapture(str(video_path))
        cap.set(cv2.CAP_PROP_POS_MSEC, 1500)
        ret, frame = cap.read()
        if not ret:
            cap.set(cv2.CAP_PROP_POS_MSEC, 0)
            ret, frame = cap.read()
        cap.release()
        if ret and frame is not None:
            cv2.imwrite(str(thumb_path), frame)
            return thumb_path
    except Exception as e:
        print(f"    [WARN] Thumbnail extraction error: {e}")
    return None


def main():
    TARGET_DIR.mkdir(parents=True, exist_ok=True)

    with open(GLOBAL_QUEUE_PATH, "r", encoding="utf-8") as f:
        queue_data = json.load(f)

    queue_list = queue_data.get("queue", [])
    existing_ids = {x.get("video_id") or x.get("id", "").replace("asset_vault_", "") for x in queue_list}
    last_index = max([x.get("index", 0) for x in queue_list], default=0)
    print(f"Existing Asset Vault items: {len(queue_list)} | Highest index: #{last_index}")

    new_items = []
    cur_idx = last_index + 1

    for src_ch, vid_id, dur, raw_title, search_lead in CURATED_BATCH3:
        if vid_id in existing_ids:
            print(f"  [SKIP] {vid_id} already in queue")
            continue

        clean_file_t = sanitize_filename_title(raw_title)
        filename = f"asset_vault_{cur_idx:02d}_{clean_file_t}_{vid_id}.mp4"
        out_path = TARGET_DIR / filename
        source_url = f"https://www.youtube.com/shorts/{vid_id}"

        print(f"\n[#{cur_idx:02d}] Downloading ({src_ch}, {dur:.0f}s): {raw_title}")
        if not out_path.exists() or out_path.stat().st_size == 0:
            dl_opts = {
                "outtmpl": str(out_path),
                "format": "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
                "merge_output_format": "mp4",
                "quiet": True,
                "no_warnings": True,
                "overwrites": True,
            }
            try:
                with yt_dlp.YoutubeDL(dl_opts) as ydl:
                    ydl.download([source_url])
            except Exception as err:
                print(f"    ❌ Download failed: {err}")
                continue

        if out_path.exists() and out_path.stat().st_size > 0:
            thumb = extract_thumbnail(out_path)
            size_mb = out_path.stat().st_size / (1024 * 1024)
            print(f"    ✅ Ready: {filename} ({size_mb:.1f} MB)")

            hook_title = format_shorts_title(raw_title)
            desc = (
                f"{search_lead}\n\n"
                "💰 Subscribe to @theassetvault000 to build your asset base faster with daily wealth & investing math.\n"
                "💬 What is your #1 money rule? Drop it below!\n\n"
                "#Shorts #PersonalFinance #Investing #WealthBuilding #MoneyTips #FinancialFreedom"
            )
            tags = [
                "Shorts", "Personal Finance", "Finance", "Wealth", "Money",
                "Investing", "Compound Interest", "Financial Freedom", "Assets",
                "Millionaire Mindset", "The Asset Vault", "Money Tips"
            ]

            item = {
                "index": cur_idx,
                "id": f"asset_vault_{vid_id}",
                "video_id": vid_id,
                "source_url": source_url,
                "source_channel": src_ch,
                "title": hook_title,
                "clean_title": clean_file_t,
                "description": desc,
                "tags": tags,
                "filename": filename,
                "video_path": str(out_path),
                "local_path": str(out_path),
                "thumbnail_path": str(thumb) if thumb else "",
                "duration": dur,
                "status": "pending",
                "channel": "@theassetvault000",
                "mega_folder": queue_data.get("mega_folder", "https://mega.nz/folder/PkJCxZiK#Hifq4nNRbUKvVWOzTnNXIQ"),
                "created_at": time.strftime("%Y-%m-%dT%H:%M:%S")
            }
            new_items.append(item)
            existing_ids.add(vid_id)
            cur_idx += 1

    queue_list.extend(new_items)
    queue_data["queue"] = queue_list
    queue_data["total_items"] = len(queue_list)
    queue_data["pending_items"] = sum(1 for x in queue_list if x.get("status") == "pending")
    queue_data["posted_items"] = sum(1 for x in queue_list if x.get("status") == "posted")
    queue_data["scheduled_items"] = queue_data["pending_items"]

    with open(GLOBAL_QUEUE_PATH, "w", encoding="utf-8") as f:
        json.dump(queue_data, f, indent=2, ensure_ascii=False)

    print(f"\n✅ Asset Vault Batch 3 saved: Added {len(new_items)} items | Pending: {queue_data['pending_items']} | Posted: {queue_data['posted_items']}")


if __name__ == "__main__":
    main()
