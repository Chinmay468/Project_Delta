import json
import sys
from pathlib import Path
if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

creds_file = Path("config/token_just_nature.json")
creds = Credentials.from_authorized_user_file(str(creds_file))
youtube = build("youtube", "v3", credentials=creds)

with open("data/just_nature_queue.json", "r", encoding="utf-8") as f:
    q = json.load(f)

for item in q["queue"][:12]:
    yt_id = item.get("youtube_id")
    idx = item.get("index")
    sched = item.get("scheduled_time")
    title = item.get("title")
    if yt_id:
        v_res = youtube.videos().list(id=yt_id, part="snippet,status").execute()
        items = v_res.get("items", [])
        if items:
            v = items[0]
            status = v["status"]["privacyStatus"]
            publish_at = v["status"].get("publishAt")
            print(f"Index #{idx:02d} (Sched: {sched}) - ID: {yt_id} -> EXISTS! Status: {status}, PublishAt: {publish_at}, Title: {v['snippet']['title'][:40]}")
        else:
            print(f"Index #{idx:02d} (Sched: {sched}) - ID: {yt_id} -> DELETED / NOT FOUND ON YOUTUBE!")
    else:
        print(f"Index #{idx:02d} (Sched: {sched}) - ID: None -> PENDING IN QUEUE")
