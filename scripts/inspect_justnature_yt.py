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

ch = youtube.channels().list(mine=True, part="snippet,contentDetails").execute()
ch_info = ch["items"][0]
print("Channel Title:", ch_info["snippet"]["title"])
print("Channel ID:", ch_info["id"])
uploads_playlist_id = ch_info["contentDetails"]["relatedPlaylists"]["uploads"]
print("Uploads Playlist ID:", uploads_playlist_id)

playlist_items = []
next_page_token = None
while True:
    res = youtube.playlistItems().list(
        playlistId=uploads_playlist_id,
        part="snippet,contentDetails,status",
        maxResults=50,
        pageToken=next_page_token
    ).execute()
    playlist_items.extend(res.get("items", []))
    next_page_token = res.get("nextPageToken")
    if not next_page_token:
        break

print(f"Total Videos in Uploads Playlist: {len(playlist_items)}")
video_ids = [item["contentDetails"]["videoId"] for item in playlist_items]

if video_ids:
    # chunk into batches of 50
    for i in range(0, len(video_ids), 50):
        batch = video_ids[i:i+50]
        v_res = youtube.videos().list(id=",".join(batch), part="snippet,status,contentDetails").execute()
        for v in v_res.get("items", []):
            vid = v["id"]
            status = v["status"]
            snippet = v["snippet"]
            publish_at = status.get("publishAt")
            privacy = status.get("privacyStatus")
            title = snippet.get("title", "")
            print(f"- ID: {vid} | Privacy: {privacy:8s} | PublishAt: {publish_at} | Title: {title}")
