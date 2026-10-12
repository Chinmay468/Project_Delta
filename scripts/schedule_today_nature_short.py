import sys
if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
import os
import json
import time
from pathlib import Path
from datetime import datetime, timezone
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

ROOT_DIR = Path(__file__).resolve().parent.parent
CONFIG_DIR = ROOT_DIR / "config"
TOKEN_FILE = CONFIG_DIR / "token_just_nature.json"
QUEUE_FILE = ROOT_DIR / "data" / "just_nature_queue.json"
VIDEO_PATH = Path(r"D:\Media\shorts\just_nature\switzerland_beauty_h264.mp4")

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.force-ssl",
    "https://www.googleapis.com/auth/youtube.readonly",
]

def upload_and_schedule():
    if not TOKEN_FILE.exists():
        print(f"[ERROR] Token file not found: {TOKEN_FILE}")
        return False

    creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)
    if not creds.valid:
        if creds.expired and creds.refresh_token:
            creds.refresh(Request())
            TOKEN_FILE.write_text(creds.to_json())
        else:
            print("[ERROR] Credentials not valid.")
            return False

    youtube = build("youtube", "v3", credentials=creds)

    ch_resp = youtube.channels().list(part="snippet", mine=True).execute()
    ch = ch_resp.get("items", [])[0]
    print(f"Logged in as: {ch['snippet']['title']} ({ch['snippet'].get('customUrl', '')})")

    # Target today's peak hour: 6:30 PM IST (13:00:00 UTC) on 2026-10-11
    # If already past, schedule 1 hour from now
    target_utc = datetime(2026, 10, 11, 13, 0, 0, tzinfo=timezone.utc)
    now_utc = datetime.now(timezone.utc)
    if now_utc > target_utc:
        from datetime import timedelta
        target_utc = now_utc + timedelta(hours=1)

    scheduled_time_str = target_utc.strftime("%Y-%m-%dT%H:%M:%SZ")
    print(f"Scheduling for: {scheduled_time_str} (6:30 PM IST)")

    title = "The Beauty of Switzerland 🇨🇭 Heavenly Alpine Mountain Stream 🏔️🌿 #shorts"
    description = (
        "The Beauty of Switzerland 🇨🇭 Crystal clear alpine waters cascading towards "
        "turquoise glacial lakes surrounded by snow-capped peaks.\n\n"
        "📍 Location: Swiss Alps, Switzerland\n"
        "🏔️ Category: Alpine Waters & Peaks\n\n"
        "Welcome to Just Nature (@Just.Nature46)! We bring you the most breathtaking landscapes, "
        "scenic train journeys, and peaceful nature views from Switzerland and around the world.\n\n"
        "✨ Subscribe to @Just.Nature46 for daily wanderlust & nature relaxation!\n"
        "❤️ Like, save, and share this with someone who needs to see this view!\n\n"
        "#switzerland #nature #travel #swissalps #shorts #mountainstream #swissviews #naturetherapy #wanderlust #landscape #4knature"
    )
    tags = [
        "switzerland", "nature", "travel", "swissalps", "shorts",
        "mountainstream", "swissviews", "naturetherapy", "wanderlust", "landscape"
    ]

    body = {
        "snippet": {
            "title": title,
            "description": description,
            "tags": tags,
            "categoryId": "19", # Travel & Events
            "defaultLanguage": "en"
        },
        "status": {
            "privacyStatus": "private",
            "publishAt": scheduled_time_str,
            "selfDeclaredMadeForKids": False
        }
    }

    print(f"Uploading {VIDEO_PATH.name} ({VIDEO_PATH.stat().st_size / (1024*1024):.2f} MB)...")
    media = MediaFileUpload(str(VIDEO_PATH), chunksize=1024*1024*4, resumable=True, mimetype="video/mp4")
    request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)

    response = None
    while response is None:
        status_prog, response = request.next_chunk()
        if status_prog:
            print(f"  Progress: {int(status_prog.progress() * 100)}%")

    vid_id = response["id"]
    yt_url = f"https://www.youtube.com/shorts/{vid_id}"
    print(f"\n✅ Upload Successful! Video ID: {vid_id}")
    print(f"🔗 Scheduled Link: {yt_url}")
    print(f"⏰ Publish Time: {scheduled_time_str}")

    # Update just_nature_queue.json
    try:
        if QUEUE_FILE.exists():
            with open(QUEUE_FILE, "r", encoding="utf-8") as f:
                qdata = json.load(f)
            q_list = qdata if isinstance(qdata, list) else qdata.get("queue", [])
            new_item = {
                "index": len(q_list) + 1,
                "region": "Switzerland",
                "filename": VIDEO_PATH.name,
                "local_path": str(VIDEO_PATH),
                "title": title,
                "description": description,
                "tags": tags,
                "scheduled_time": scheduled_time_str,
                "status": "posted",
                "youtube_id": vid_id,
                "youtube_url": yt_url
            }
            q_list.append(new_item)
            with open(QUEUE_FILE, "w", encoding="utf-8") as f:
                json.dump(qdata, f, indent=2, ensure_ascii=False)
            print("Updated data/just_nature_queue.json!")
    except Exception as e:
        print(f"Queue update note: {e}")

    return yt_url

if __name__ == "__main__":
    upload_and_schedule()
