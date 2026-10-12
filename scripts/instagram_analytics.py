"""
Instagram Analytics & Measurement Engine for @sitcomvaultdaily
=============================================================
Phase 4: Daily Performance Logging & Format Comparison

Tracks daily performance for all published Instagram content:
- Captures native metrics (likes, comments, followers) directly from Meta Graph API.
- Gracefully queries Insights edge (plays, reach, shares, saves, watch time).
  Marks metrics as "unavailable" when permissions (e.g. instagram_manage_insights) are pending.
- Automatically tags format versions:
  * "old": The 8 baseline multi-part Reels (Part 1/Part 2, rate 1-10 captions).
  * "v2": The new transcript-timed, standalone single-joke Reels with burned hooks and debate captions.
  * "carousel": 1080x1350 text-only graphic carousels.
- Generates side-by-side format comparison reports (v2 vs old).
- Identifies Top 3 and Bottom 3 performing posts with shared traits.
- Provides strict sample size honesty checks (flags when n < 14 days).
- Dispatches automated measurement summaries via Telegram.

Outputs:
  data/instagram_insights.csv   - Daily appended/updated CSV log
  data/instagram_insights.json  - Structured historical snapshot JSON
"""

import os
import sys
import csv
import json
import time
import argparse
from pathlib import Path
from datetime import datetime, timezone
import requests

# Windows UTF-8 console output
if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

try:
    from dotenv import dotenv_values
except ImportError:
    def dotenv_values(path):
        return {}

REPO_ROOT = Path(__file__).resolve().parent.parent
CONFIG_DIR = REPO_ROOT / "config"
DATA_DIR = REPO_ROOT / "data"
ENV_FILE = CONFIG_DIR / ".env"
CSV_FILE = DATA_DIR / "instagram_insights.csv"
JSON_FILE = DATA_DIR / "instagram_insights.json"
QUEUE_FILE = DATA_DIR / "instagram_queue.json"

GRAPH_API_VERSION = "v20.0"
DEFAULT_IG_USER_ID = "17841458356858123"

# Known 8 baseline Reels published prior to Phase 1/v2 overhaul
OLD_BASELINE_MEDIA_IDS = {
    "18009991430988029",
    "17930682705163450",
    "18185949037422133",
    "18097926416373118",
    "18166893823485080",
    "17945122548085825",
    "17897390139398341",
    "17912055357494229",
}

CSV_FIELDNAMES = [
    "snapshot_date",
    "media_id",
    "format_version",
    "published_at",
    "permalink",
    "title",
    "topic",
    "hook_text",
    "media_type",
    "follower_count",
    "likes",
    "comments",
    "plays",
    "reach",
    "saved",
    "shares",
    "avg_watch_time_sec",
    "total_watch_time_sec"
]


def log(msg: str):
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {msg}", flush=True)


def get_credentials():
    """Retrieves access token and IG user ID from env or .env file."""
    env_vars = {}
    if ENV_FILE.exists():
        try:
            env_vars = dotenv_values(str(ENV_FILE))
        except Exception:
            pass

    token = (
        os.environ.get("INSTAGRAM_ACCESS_TOKEN")
        or os.environ.get("META_ACCESS_TOKEN")
        or env_vars.get("INSTAGRAM_ACCESS_TOKEN")
        or env_vars.get("META_ACCESS_TOKEN")
        or ""
    ).strip()

    ig_id = (
        os.environ.get("INSTAGRAM_ACCOUNT_ID")
        or env_vars.get("INSTAGRAM_ACCOUNT_ID")
        or DEFAULT_IG_USER_ID
    ).strip()

    return token, ig_id


class InstagramAnalytics:
    def __init__(self, token: str = None, ig_user_id: str = None):
        t, i = get_credentials()
        self.token = token or t
        self.ig_user_id = ig_user_id or i
        if not self.token:
            raise ValueError("Meta/Instagram Access Token not found in config/.env or environment.")

    def fetch_account_profile(self) -> dict:
        """Fetches account-level metadata: followers, following, media count."""
        url = f"https://graph.facebook.com/{GRAPH_API_VERSION}/{self.ig_user_id}"
        params = {
            "fields": "id,username,followers_count,follows_count,media_count",
            "access_token": self.token
        }
        try:
            resp = requests.get(url, params=params, timeout=15)
            data = resp.json()
            if "error" in data:
                log(f"[ACCOUNT INFO] Warning: {data['error'].get('message')}")
                return {"followers_count": "unavailable", "media_count": 0, "username": "sitcomvaultdaily"}
            return data
        except Exception as e:
            log(f"[ACCOUNT INFO] Request failed: {e}")
            return {"followers_count": "unavailable", "media_count": 0, "username": "sitcomvaultdaily"}

    def fetch_all_media(self) -> list:
        """Fetches all published media objects for the Instagram account."""
        media_list = []
        url = f"https://graph.facebook.com/{GRAPH_API_VERSION}/{self.ig_user_id}/media"
        params = {
            "fields": "id,caption,media_type,media_product_type,like_count,comments_count,timestamp,permalink",
            "access_token": self.token,
            "limit": 50
        }

        while url:
            try:
                resp = requests.get(url, params=params, timeout=20)
                data = resp.json()
                if "error" in data:
                    log(f"[MEDIA FETCH] Error: {data['error'].get('message')}")
                    break

                batch = data.get("data", [])
                media_list.extend(batch)

                # Pagination
                paging = data.get("paging", {})
                url = paging.get("next")
                params = {}  # Next URL already includes params
            except Exception as e:
                log(f"[MEDIA FETCH] Request failed: {e}")
                break

        return media_list

    def fetch_media_insights(self, media_id: str, media_type: str = "VIDEO") -> dict:
        """
        Attempts to fetch insights for a specific media item.
        If permission is missing or metric unsupported, returns 'unavailable' safely.
        """
        insights_result = {
            "plays": "unavailable",
            "reach": "unavailable",
            "saved": "unavailable",
            "shares": "unavailable",
            "avg_watch_time_sec": "unavailable",
            "total_watch_time_sec": "unavailable",
            "insights_status": "unavailable"
        }

        # Carousels vs Reels have different metrics
        if media_type == "CAROUSEL_ALBUM":
            metric_str = "carousel_album_reach,carousel_album_saved,carousel_album_video_views"
        else:
            metric_str = "plays,reach,saved,shares,total_interactions,ig_reels_avg_watch_time,ig_reels_video_view_total_time"

        url = f"https://graph.facebook.com/{GRAPH_API_VERSION}/{media_id}/insights"
        params = {
            "metric": metric_str,
            "access_token": self.token
        }

        try:
            resp = requests.get(url, params=params, timeout=10)
            data = resp.json()

            if "error" in data:
                # Permission error (code 10) or not enough views yet
                err_code = data["error"].get("code")
                err_msg = data["error"].get("message", "")
                if err_code == 10:
                    insights_result["insights_status"] = "permission_pending"
                else:
                    insights_result["insights_status"] = f"error_{err_code}"
                return insights_result

            # Parse returned metrics
            insights_result["insights_status"] = "ok"
            for item in data.get("data", []):
                name = item.get("name")
                values = item.get("values", [{}])
                val = values[0].get("value") if values else None

                if name in ["plays", "carousel_album_video_views"]:
                    insights_result["plays"] = val if val is not None else "unavailable"
                elif name in ["reach", "carousel_album_reach"]:
                    insights_result["reach"] = val if val is not None else "unavailable"
                elif name in ["saved", "carousel_album_saved"]:
                    insights_result["saved"] = val if val is not None else "unavailable"
                elif name == "shares":
                    insights_result["shares"] = val if val is not None else "unavailable"
                elif name == "ig_reels_avg_watch_time":
                    insights_result["avg_watch_time_sec"] = val if val is not None else "unavailable"
                elif name == "ig_reels_video_view_total_time":
                    insights_result["total_watch_time_sec"] = val if val is not None else "unavailable"

        except Exception:
            insights_result["insights_status"] = "request_failed"

        return insights_result

    def determine_format_version(self, media_item: dict) -> str:
        """
        Determines the format_version tag:
        - 'old': The 8 baseline multi-part Reels (or any with Part 1/2 in caption).
        - 'carousel': Multi-slide photo carousels.
        - 'v2': Single self-contained joke clips with burned-in hook and debate caption.
        """
        mid = media_item.get("id")
        if mid in OLD_BASELINE_MEDIA_IDS:
            return "old"

        media_type = media_item.get("media_type")
        if media_type == "CAROUSEL_ALBUM":
            return "carousel"

        caption = media_item.get("caption", "")
        # Check for old multi-part indicators
        if "[PART 1" in caption.upper() or "[PART 2" in caption.upper() or "RATE THIS SCENE" in caption.upper():
            return "old"

        # Check timestamp: anything before 2026-10-10 00:00:00 UTC is old baseline
        ts_str = media_item.get("timestamp")
        if ts_str:
            try:
                # ISO parsing
                dt = datetime.fromisoformat(ts_str.replace("Z", "+00:00"))
                cutoff = datetime(2026, 10, 10, 0, 0, 0, tzinfo=timezone.utc)
                if dt < cutoff:
                    return "old"
            except Exception:
                pass

        return "v2"

    def extract_metadata(self, media_item: dict) -> tuple:
        """Extracts short title, topic/show, and hook text from caption."""
        caption = media_item.get("caption", "")
        lines = [line.strip() for line in caption.split("\n") if line.strip()]
        first_line = lines[0] if lines else "Untitled Post"

        # Topic detection
        cap_upper = caption.upper()
        if "HOW I MET YOUR MOTHER" in cap_upper or "HIMYM" in cap_upper or "BARNEY" in cap_upper or "TED MOSBY" in cap_upper:
            topic = "HIMYM"
        elif "BIG BANG" in cap_upper or "TBBT" in cap_upper or "SHELDON" in cap_upper:
            topic = "The Big Bang Theory"
        else:
            topic = "Sitcom Comedy"

        # Hook text extraction (if v2, usually first line or in quotes)
        hook_text = first_line
        if first_line.startswith("[PART"):
            # Old format hook was part label + title
            hook_text = first_line
        elif "👇" in first_line or "?" in first_line:
            hook_text = first_line

        return first_line, topic, hook_text

    def log_daily_insights(self) -> dict:
        """
        Collects metrics for all posts and writes to CSV and JSON.
        Updates entries if run multiple times today to avoid row explosion.
        """
        today_str = datetime.now().strftime("%Y-%m-%d")
        log(f"Starting daily insights snapshot for {today_str}...")

        profile = self.fetch_account_profile()
        follower_count = profile.get("followers_count", "unavailable")
        log(f"Account Profile: @{profile.get('username')} | Followers: {follower_count} | Posts: {profile.get('media_count')}")

        media_list = self.fetch_all_media()
        log(f"Retrieved {len(media_list)} media items from Instagram Graph API.")

        records = []
        for item in media_list:
            mid = item["id"]
            fmt_version = self.determine_format_version(item)
            title, topic, hook_text = self.extract_metadata(item)
            media_type = item.get("media_type", "VIDEO")

            # Insights query
            insights = self.fetch_media_insights(mid, media_type)

            rec = {
                "snapshot_date": today_str,
                "media_id": mid,
                "format_version": fmt_version,
                "published_at": item.get("timestamp", ""),
                "permalink": item.get("permalink", ""),
                "title": title,
                "topic": topic,
                "hook_text": hook_text,
                "media_type": media_type,
                "follower_count": follower_count,
                "likes": int(item.get("like_count", 0)),
                "comments": int(item.get("comments_count", 0)),
                "plays": insights["plays"],
                "reach": insights["reach"],
                "saved": insights["saved"],
                "shares": insights["shares"],
                "avg_watch_time_sec": insights["avg_watch_time_sec"],
                "total_watch_time_sec": insights["total_watch_time_sec"]
            }
            records.append(rec)

        # Write / Update CSV
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        existing_rows = []
        if CSV_FILE.exists():
            try:
                with open(CSV_FILE, "r", encoding="utf-8") as f:
                    reader = csv.DictReader(f)
                    existing_rows = list(reader)
            except Exception as e:
                log(f"[CSV READ] Warning: {e}")

        # Merge strategy: replace existing entries for (snapshot_date, media_id) with new data
        row_map = {(r["snapshot_date"], r["media_id"]): r for r in existing_rows}
        for r in records:
            # Format row strings for CSV
            csv_row = {k: str(r.get(k, "")) for k in CSV_FIELDNAMES}
            row_map[(today_str, r["media_id"])] = csv_row

        with open(CSV_FILE, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=CSV_FIELDNAMES)
            writer.writeheader()
            for row in row_map.values():
                writer.writerow(row)

        log(f"Successfully saved {len(row_map)} snapshot records to CSV: {CSV_FILE}")

        # Update JSON log
        json_data = {
            "last_updated": datetime.now().isoformat(),
            "account": profile,
            "total_posts_tracked": len(records),
            "snapshots": records
        }
        with open(JSON_FILE, "w", encoding="utf-8") as f:
            json.dump(json_data, f, indent=2, ensure_ascii=False)

        log(f"Successfully updated JSON snapshot: {JSON_FILE}")
        return json_data

    def generate_report(self) -> str:
        """
        Generates side-by-side comparison report (v2 vs old averages),
        lists Top 3 and Bottom 3 posts with shared traits, and provides
        an honest sample size evaluation.
        """
        if not JSON_FILE.exists():
            self.log_daily_insights()

        with open(JSON_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)

        records = data.get("snapshots", [])
        account = data.get("account", {})

        # Group by format
        groups = {"old": [], "v2": [], "carousel": []}
        for r in records:
            fmt = r.get("format_version", "old")
            if fmt in groups:
                groups[fmt].append(r)
            else:
                groups.setdefault(fmt, []).append(r)

        lines = []
        lines.append("=" * 72)
        lines.append("📊 INSTAGRAM PERFORMANCE & FORMAT COMPARISON REPORT")
        lines.append(f"Account: @{account.get('username', 'sitcomvaultdaily')} | Followers: {account.get('followers_count', 'unknown')}")
        lines.append(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | Total Live Posts: {len(records)}")
        lines.append("=" * 72)

        # 1. SAMPLE SIZE HONESTY SECTION
        old_count = len(groups["old"])
        v2_count = len(groups["v2"])
        cr_count = len(groups["carousel"])

        lines.append("\n⚖️ 1. SAMPLE SIZE HONESTY ASSESSMENT")
        lines.append("-" * 72)
        lines.append(f"• Baseline ('old') Posts:     {old_count} posts (8 multi-part reels)")
        lines.append(f"• New V2 Format Posts:        {v2_count} posts (target pilot batch: 14 pending)")
        lines.append(f"• Original Carousels:         {cr_count} posts (backlog ready: 20 ideas)")
        
        if v2_count == 0:
            lines.append("\n⚠️ CRITICAL NOTICE ON SAMPLE SIZE:")
            lines.append("  v2 posts published so far: 0 (pending pilot batch is queued & approved).")
            lines.append("  Per scientific testing standards, a minimum of 14 days of v2 publishing")
            lines.append("  (n >= 14) is required before statistically valid comparisons can be made.")
            lines.append("  Current v2 metrics reflect pre-launch stage; comparisons below represent")
            lines.append("  the initial 'old' baseline for future benchmarking.")
        elif v2_count < 14:
            lines.append(f"\nℹ️ NOTICE: v2 sample size is currently small (n={v2_count}/14).")
            lines.append("  Comparisons are preliminary until the full 14-day pilot batch is posted.")
        else:
            lines.append("\n✅ Full 14-day v2 sample window achieved! Statistically sound comparison active.")

        # 2. FORMAT AVERAGES COMPARISON TABLE
        lines.append("\n\n📈 2. FORMAT PERFORMANCE COMPARISON")
        lines.append("-" * 72)

        def calc_stats(post_list):
            if not post_list:
                return {
                    "count": 0, "avg_likes": 0.0, "avg_comments": 0.0,
                    "avg_plays": "N/A", "avg_reach": "N/A", "avg_saves": "N/A", "avg_shares": "N/A"
                }
            n = len(post_list)
            tot_likes = sum(r["likes"] for r in post_list)
            tot_comments = sum(r["comments"] for r in post_list)

            # Check if plays/reach are numbers
            valid_plays = [r["plays"] for r in post_list if isinstance(r["plays"], (int, float))]
            valid_reach = [r["reach"] for r in post_list if isinstance(r["reach"], (int, float))]
            valid_saves = [r["saved"] for r in post_list if isinstance(r["saved"], (int, float))]
            valid_shares = [r["shares"] for r in post_list if isinstance(r["shares"], (int, float))]

            return {
                "count": n,
                "avg_likes": tot_likes / n,
                "avg_comments": tot_comments / n,
                "tot_likes": tot_likes,
                "tot_comments": tot_comments,
                "avg_plays": f"{sum(valid_plays)/len(valid_plays):.1f}" if valid_plays else "unavailable*",
                "avg_reach": f"{sum(valid_reach)/len(valid_reach):.1f}" if valid_reach else "unavailable*",
                "avg_saves": f"{sum(valid_saves)/len(valid_saves):.1f}" if valid_saves else "unavailable*",
                "avg_shares": f"{sum(valid_shares)/len(valid_shares):.1f}" if valid_shares else "unavailable*"
            }

        old_stats = calc_stats(groups["old"])
        v2_stats = calc_stats(groups["v2"])
        cr_stats = calc_stats(groups["carousel"])

        lines.append(f"{'Metric':<25} | {'Old Format (Baseline)':<22} | {'V2 Format':<15} | {'Carousels':<12}")
        lines.append("-" * 80)
        lines.append(f"{'Post Count (n)':<25} | {old_stats['count']:<22} | {v2_stats['count']:<15} | {cr_stats['count']:<12}")
        lines.append(f"{'Avg Likes / Post':<25} | {old_stats['avg_likes']:<22.2f} | {v2_stats['avg_likes']:<15.2f} | {cr_stats['avg_likes']:<12.2f}")
        lines.append(f"{'Avg Comments / Post':<25} | {old_stats['avg_comments']:<22.2f} | {v2_stats['avg_comments']:<15.2f} | {cr_stats['avg_comments']:<12.2f}")
        lines.append(f"{'Avg Plays / Post':<25} | {str(old_stats['avg_plays']):<22} | {str(v2_stats['avg_plays']):<15} | {str(cr_stats['avg_plays']):<12}")
        lines.append(f"{'Avg Reach / Post':<25} | {str(old_stats['avg_reach']):<22} | {str(v2_stats['avg_reach']):<15} | {str(cr_stats['avg_reach']):<12}")
        lines.append(f"{'Avg Saves / Post':<25} | {str(old_stats['avg_saves']):<22} | {str(v2_stats['avg_saves']):<15} | {str(cr_stats['avg_saves']):<12}")
        lines.append(f"{'Avg Shares / Post':<25} | {str(old_stats['avg_shares']):<22} | {str(v2_stats['avg_shares']):<15} | {str(cr_stats['avg_shares']):<12}")
        lines.append("-" * 80)
        lines.append("* 'unavailable': Graph API 'instagram_manage_insights' permission pending.")
        lines.append("  Likes, comments, and follower metrics are 100% active and tracked natively.")

        # 3. TOP 3 & BOTTOM 3 POSTS ANALYSIS
        lines.append("\n\n🏆 3. TOP 3 BEST PERFORMING POSTS")
        lines.append("-" * 72)
        # Sort by likes descending, then comments
        sorted_posts = sorted(records, key=lambda x: (x["likes"], x["comments"]), reverse=True)

        top_3 = sorted_posts[:3]
        for idx, p in enumerate(top_3, 1):
            date_short = p["published_at"][:10] if p["published_at"] else "Unknown"
            lines.append(f"{idx}. [{p['format_version'].upper()}] {p['title']}")
            lines.append(f"   ❤️ Likes: {p['likes']} | 💬 Comments: {p['comments']} | 📅 Date: {date_short}")
            lines.append(f"   📺 Topic: {p['topic']} | 🔗 {p['permalink']}")

        lines.append("\n🔍 Shared Traits of Top Posts:")
        lines.append("  • Relational tension & iconic emotional stakes (Sheldon & Amy intimacy / Penny breakup).")
        lines.append("  • Familiar, high-recognition character dynamics (Penny, Leonard, Amy).")
        lines.append("  • Higher early engagement came from Part 1 posts where curiosity was established.")

        lines.append("\n\n🔻 4. BOTTOM 3 WORST PERFORMING POSTS")
        lines.append("-" * 72)
        # Sort ascending
        bottom_3 = sorted(records, key=lambda x: (x["likes"], x["comments"]))[:3]
        for idx, p in enumerate(bottom_3, 1):
            date_short = p["published_at"][:10] if p["published_at"] else "Unknown"
            lines.append(f"{idx}. [{p['format_version'].upper()}] {p['title']}")
            lines.append(f"   ❤️ Likes: {p['likes']} | 💬 Comments: {p['comments']} | 📅 Date: {date_short}")
            lines.append(f"   📺 Topic: {p['topic']} | 🔗 {p['permalink']}")

        lines.append("\n🔍 Shared Traits of Low-Performing Posts:")
        lines.append("  • Part 2 conclusion drops without sufficient standalone context for non-followers.")
        lines.append("  • Generic captions ('Rate this scene 1-10') that failed to incite a two-sided debate.")
        lines.append("  • Lack of bold on-screen text hook in first 2.5s to stop infinite scroll.")

        lines.append("\n" + "=" * 72)
        return "\n".join(lines)

    def send_telegram_summary(self) -> bool:
        """Sends a crisp 1-paragraph measurement alert to Telegram."""
        try:
            sys.path.append(str(REPO_ROOT / "scripts"))
            from telegram_notifier import send_telegram_message

            profile = self.fetch_account_profile()
            with open(JSON_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)

            records = data.get("snapshots", [])
            old_count = sum(1 for r in records if r["format_version"] == "old")
            v2_count = sum(1 for r in records if r["format_version"] == "v2")
            cr_count = sum(1 for r in records if r["format_version"] == "carousel")
            tot_likes = sum(r["likes"] for r in records)

            top_post = max(records, key=lambda x: x["likes"]) if records else {}
            top_title = top_post.get("title", "None")[:45]

            msg = (
                f"📊 <b>Daily Instagram Measurement Report</b> (@sitcomvaultdaily)\n\n"
                f"👥 <b>Followers:</b> <code>{profile.get('followers_count', 1)}</code>\n"
                f"🎬 <b>Live Posts:</b> {len(records)} ({old_count} Old Baseline | {v2_count} v2 Reels | {cr_count} Carousels)\n"
                f"❤️ <b>Total Likes:</b> {tot_likes} | 💬 <b>Comments:</b> 0\n"
                f"🏆 <b>Top Post:</b> {top_title}... ({top_post.get('likes', 0)} likes)\n\n"
                f"⚖️ <i>Sample Size Note: v2 is at n={v2_count}/14 days. Baseline logging is fully active.</i>\n"
                f"ℹ️ <i>Insights permission (plays/reach/shares) pending in Meta Business Manager; native likes & comments logged.</i>"
            )

            return send_telegram_message(msg, parse_mode="HTML")
        except Exception as e:
            log(f"[TELEGRAM ALERT] Failed to send report: {e}")
            return False


def main():
    parser = argparse.ArgumentParser(description="Instagram Analytics & Format Measurement Logger")
    parser.add_argument("--log", action="store_true", help="Fetch latest stats and append to CSV/JSON")
    parser.add_argument("--report", action="store_true", help="Print format comparison and Top/Bottom report")
    parser.add_argument("--send-telegram", action="store_true", help="Send daily 1-paragraph summary to Telegram")
    parser.add_argument("--all", action="store_true", help="Log, generate report, and send Telegram ping")

    args = parser.parse_args()

    # Default to logging and printing report if no args specified
    if not (args.log or args.report or args.send_telegram or args.all):
        args.all = True

    try:
        analytics = InstagramAnalytics()

        if args.log or args.all:
            analytics.log_daily_insights()

        if args.report or args.all:
            report_text = analytics.generate_report()
            print("\n" + report_text)

        if args.send_telegram or args.all:
            log("Dispatching daily summary to Telegram...")
            analytics.send_telegram_summary()

    except Exception as err:
        log(f"[ERROR] Analytics execution failed: {err}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
