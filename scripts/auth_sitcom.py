import os
import sys
from pathlib import Path
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

os.environ["OAUTHLIB_RELAX_TOKEN_SCOPE"] = "1"
os.environ["OAUTHLIB_INSECURE_TRANSPORT"] = "1"

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.force-ssl",
    "https://www.googleapis.com/auth/youtube.readonly",
]

client_secret = Path("config/client_secret.json")
flow = InstalledAppFlow.from_client_secrets_file(str(client_secret), SCOPES)
# Use dynamic port (port=0) to prevent browser state caching
creds = flow.run_local_server(port=0, open_browser=True, prompt="consent")

token_path = Path("config/token_sitcom.json")
token_path.write_text(creds.to_json())
print(f"[SUCCESS] Token saved to {token_path}")

yt = build("youtube", "v3", credentials=creds)
ch = yt.channels().list(mine=True, part="snippet").execute()
print("AUTHENTICATED CHANNEL:", ch['items'][0]['snippet']['title'])
