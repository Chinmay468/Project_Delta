"""
Automatic Bulk Upload & Scheduling Engine for @theassetvault000
================================================================
Loops through all videos in D:\\Media\\shorts\\the_asset_vault\\upload_queue.json,
uploads them via YouTube Data API v3, sets full title, rich description, tags,
and schedules them 1 per day at 5:00 PM EST (21:00 UTC).
"""

import os
import sys
import io
import json
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

# Force UTF-8 stdout
if __name__ == "__main__" and sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace", line_buffering=True)
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace", line_buffering=True)

from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

try:
    from .youtube_legacy_guard import require_legacy_youtube_allowed
except ImportError:  # direct script invocation
    from youtube_legacy_guard import require_legacy_youtube_allowed

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.force-ssl"
]
REPO_ROOT = Path(__file__).resolve().parent.parent
CONFIG_DIR = REPO_ROOT / "config"
CLIENT_SECRET_FILE = CONFIG_DIR / "client_secret.json"
TOKEN_FILE = CONFIG_DIR / "token.json"
QUEUE_FILE = Path(r"D:\Media\shorts\the_asset_vault\upload_queue.json")


def get_authenticated_service():
    """Returns authenticated YouTube API service."""
    creds = None
    if TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
            except Exception as e:
                print(f"⚠️ Token refresh error: {e}. Re-authenticating...")
                creds = None
        if not creds:
            if not CLIENT_SECRET_FILE.exists():
                print(f"❌ Client secret file not found: {CLIENT_SECRET_FILE}")
                sys.exit(1)
            flow = InstalledAppFlow.from_client_secrets_file(str(CLIENT_SECRET_FILE), SCOPES)
            creds = flow.run_local_server(port=8080)
        with open(TOKEN_FILE, "w", encoding="utf-8") as f:
            f.write(creds.to_json())
    return build("youtube", "v3", credentials=creds)


def schedule_all_asset_vault_shorts(start_days_from_now: int = 1, daily_hour_utc: int = 21):
    """Uploads and schedules all ready videos in the queue."""
    require_legacy_youtube_allowed("asset_vault")
    if not QUEUE_FILE.exists():
        print(f"❌ Queue file not found: {QUEUE_FILE}")
        return

    with open(QUEUE_FILE, "r", encoding="utf-8") as f:
        queue_data = json.load(f)

    videos = queue_data.get("queue", [])
    print("=" * 75)
    print(f"  STARTING BULK UPLOAD & SCHEDULING FOR @theassetvault000")
    print(f"  Total Videos in Queue: {len(videos)}")
    print("=" * 75)

    youtube = get_authenticated_service()

    # Calculate starting schedule time (e.g. tomorrow at 21:00 UTC = 5:00 PM EST)
    now_utc = datetime.now(timezone.utc)
    target_start_date = (now_utc + timedelta(days=start_days_from_now)).replace(hour=daily_hour_utc, minute=0, second=0, microsecond=0)

    scheduled_count = 0

    for idx, item in enumerate(videos, 0):
        video_path = Path(item.get("video_path") or item.get("local_path"))
        if not video_path.exists():
            print(f"⚠️ [{idx+1}/{len(videos)}] File missing: {video_path.name}")
            continue

        if item.get("status") == "scheduled" and item.get("youtube_id"):
            print(f"⏩ [{idx+1}/{len(videos)}] Already scheduled: {item['title'][:40]}")
            continue

        # Schedule timestamp: 1 video per day
        publish_dt = target_start_date + timedelta(days=scheduled_count)
        publish_iso = publish_dt.strftime("%Y-%m-%dT%H:%M:%SZ")

        title = item.get("title", f"Short #{idx+1}")[:100]
        description = item.get("description", f"Daily Money & Wealth Secrets on @theassetvault000!\n\n#wealth #money #shorts")
        tags = item.get("tags", ["#wealth", "#money", "#shorts"])

        print(f"\n[{idx+1}/{len(videos)}] Uploading: '{title[:45]}...'")
        print(f"    📅 Scheduling for: {publish_iso} (UTC)")

        body = {
            "snippet": {
                "title": title,
                "description": description,
                "tags": [t.replace("#", "") for t in tags],
                "categoryId": "27",  # Education / Finance
            },
            "status": {
                "privacyStatus": "private",
                "publishAt": publish_iso,
                "selfDeclaredMadeForKids": False,
            }
        }

        media = MediaFileUpload(str(video_path), chunksize=-1, resumable=True, mimetype="video/mp4")

        try:
            req = youtube.videos().insert(part="snippet,status", body=body, media_body=media)
            res = req.execute()
            yt_id = res.get("id")
            print(f"    ✅ UPLOAD & SCHEDULE SUCCESS! Video ID: {yt_id}")
            print(f"    🔗 Watch URL: https://youtube.com/shorts/{yt_id}")

            item["status"] = "scheduled"
            item["youtube_id"] = yt_id
            item["publish_at"] = publish_iso
            scheduled_count += 1

            # Update queue file after each upload
            with open(QUEUE_FILE, "w", encoding="utf-8") as qf:
                json.dump(queue_data, qf, indent=2, ensure_ascii=False)

            time.sleep(2)

        except Exception as e:
            print(f"    ❌ Upload error: {e}")
            break

    print("\n" + "=" * 75)
    print(f"🎉 COMPLETED! Scheduled {scheduled_count} Shorts for @theassetvault000!")
    print("=" * 75)


if __name__ == "__main__":
    schedule_all_asset_vault_shorts()
