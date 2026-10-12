"""Runs OAuth with a live localhost:8080 listener and saves tokens with support for multi-channel."""
import sys
import argparse
from pathlib import Path
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.force-ssl",
    "https://www.googleapis.com/auth/youtube.readonly",
]

CONFIG = Path(__file__).resolve().parent.parent / "config"

parser = argparse.ArgumentParser(description="Authorize YouTube channel via OAuth")
parser.add_argument("--token", default="config/token.json", help="Path to token JSON output file")
args = parser.parse_args()

token_path = Path(args.token)
if not token_path.is_absolute():
    token_path = Path(__file__).resolve().parent.parent / args.token

token_path.parent.mkdir(parents=True, exist_ok=True)

client_secret_file = CONFIG / "client_secret.json"
if not client_secret_file.exists():
    print(f"ERROR: {client_secret_file} not found!")
    sys.exit(1)

flow = InstalledAppFlow.from_client_secrets_file(str(client_secret_file), SCOPES)
creds = flow.run_local_server(
    port=8080,
    open_browser=True,
    access_type="offline",
    prompt="consent",
    authorization_prompt_message="Open this link in your browser if it didn't open automatically:\n{url}\n",
    success_message="Authentication successful! You can now close this tab.",
)

token_path.write_text(creds.to_json())
print(f"\n[SUCCESS] Token saved to: {token_path}")

# Verify authenticated channel
try:
    youtube = build("youtube", "v3", credentials=creds)
    ch_resp = youtube.channels().list(part="snippet,statistics", mine=True).execute()
    for item in ch_resp.get("items", []):
        snippet = item.get("snippet", {})
        title = snippet.get("title")
        custom_url = snippet.get("customUrl", "")
        subs = item.get("statistics", {}).get("subscriberCount", "0")
        print(f"Authenticated as: {title} ({custom_url}) | Subscribers: {subs}")
except Exception as e:
    print(f"Note: Could not fetch channel name immediately: {e}")
