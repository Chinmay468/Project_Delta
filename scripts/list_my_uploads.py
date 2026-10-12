"""Lists the authorized channel and all its uploads (incl. private/scheduled)."""
import sys, json
from pathlib import Path
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

sys.stdout.reconfigure(encoding="utf-8")
TOKEN = Path(__file__).resolve().parent.parent / "config" / "token.json"
yt = build("youtube", "v3", credentials=Credentials.from_authorized_user_file(str(TOKEN)))

ch = yt.channels().list(mine=True, part="snippet,contentDetails").execute()["items"][0]
print("CHANNEL:", ch["snippet"]["title"], ch["snippet"].get("customUrl"), ch["id"])
uploads = ch["contentDetails"]["relatedPlaylists"]["uploads"]

ids, token = [], None
while True:
    r = yt.playlistItems().list(playlistId=uploads, part="contentDetails", maxResults=50, pageToken=token).execute()
    ids += [i["contentDetails"]["videoId"] for i in r["items"]]
    token = r.get("nextPageToken")
    if not token:
        break

out = []
for i in range(0, len(ids), 50):
    r = yt.videos().list(id=",".join(ids[i:i+50]), part="snippet,status,contentDetails").execute()
    for v in r["items"]:
        out.append({"id": v["id"], "title": v["snippet"]["title"],
                    "description": v["snippet"]["description"],
                    "privacy": v["status"]["privacyStatus"],
                    "publishAt": v["status"].get("publishAt"),
                    "duration": v["contentDetails"]["duration"]})
print(json.dumps(out, indent=1, ensure_ascii=False))
