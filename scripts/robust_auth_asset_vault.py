import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

import json
import time
import urllib.parse
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path
import subprocess
import requests
import webbrowser
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

ROOT_DIR = Path(__file__).resolve().parent.parent
CONFIG_DIR = ROOT_DIR / "config"
CLIENT_SECRET_FILE = CONFIG_DIR / "client_secret.json"
TOKEN_FILE = CONFIG_DIR / "token.json"  # The Asset Vault token

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.force-ssl",
    "https://www.googleapis.com/auth/youtube.readonly",
]

PORT = 8080
auth_code = None

class OAuthCallbackHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        global auth_code
        parsed = urllib.parse.urlparse(self.path)
        qs = urllib.parse.parse_qs(parsed.query)

        if "code" in qs:
            auth_code = qs["code"][0]
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            html = """
            <html>
            <body style="font-family: sans-serif; text-align: center; padding: 50px;">
                <h1 style="color: #2e7d32;">✅ The Asset Vault Authenticated!</h1>
                <p>Google OAuth authorization code received successfully.</p>
                <p>Token saved & syncing with GitHub Actions...</p>
                <p>You can close this tab now.</p>
            </body>
            </html>
            """
            self.wfile.write(html.encode("utf-8"))
        elif "error" in qs:
            self.send_response(400)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            err = qs.get("error", ["Unknown error"])[0]
            self.wfile.write(f"<h1>Authentication Error: {err}</h1>".encode("utf-8"))
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        pass


def main():
    if not CLIENT_SECRET_FILE.exists():
        print(f"Error: {CLIENT_SECRET_FILE} not found!")
        sys.exit(1)

    with open(CLIENT_SECRET_FILE, "r", encoding="utf-8") as f:
        cs_data = json.load(f)
    client_type = "installed" if "installed" in cs_data else "web"
    client_id = cs_data[client_type]["client_id"]
    client_secret = cs_data[client_type]["client_secret"]
    auth_uri = cs_data[client_type]["auth_uri"]
    token_url = cs_data[client_type]["token_uri"]

    redirect_uri = f"http://localhost:{PORT}/"

    auth_params = {
        "client_id": client_id,
        "redirect_uri": redirect_uri,
        "response_type": "code",
        "scope": " ".join(SCOPES),
        "access_type": "offline",
        "prompt": "consent",
    }

    url = f"{auth_uri}?{urllib.parse.urlencode(auth_params)}"
    print(f"\n[AUTH REQUIRED] Authorizing The Asset Vault (@theassetvault000)")
    print(f"Opening browser link:\n{url}\n", flush=True)

    server = HTTPServer(("localhost", PORT), OAuthCallbackHandler)
    webbrowser.open(url)

    print("Waiting for callback on http://localhost:8080/...", flush=True)
    while auth_code is None:
        server.handle_request()

    server.server_close()
    print("Received authorization code! Exchanging for tokens...", flush=True)

    token_req_data = {
        "code": auth_code,
        "client_id": client_id,
        "client_secret": client_secret,
        "redirect_uri": redirect_uri,
        "grant_type": "authorization_code"
    }

    resp = requests.post(token_url, data=token_req_data)
    if resp.status_code != 200:
        print(f"Error fetching token: {resp.text}")
        sys.exit(1)

    t_data = resp.json()
    expiry = None
    if "expires_in" in t_data:
        from datetime import datetime, timezone, timedelta
        expiry = (datetime.now(timezone.utc) + timedelta(seconds=t_data["expires_in"])).isoformat()

    token_save = {
        "token": t_data["access_token"],
        "refresh_token": t_data.get("refresh_token"),
        "token_uri": token_url,
        "client_id": client_id,
        "client_secret": client_secret,
        "scopes": SCOPES,
        "universe_domain": "googleapis.com",
        "expiry": expiry
    }

    TOKEN_FILE.write_text(json.dumps(token_save, indent=2), encoding="utf-8")
    print(f"✅ Token saved successfully to: {TOKEN_FILE}", flush=True)

    # Verify channel identity
    creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)
    yt = build("youtube", "v3", credentials=creds)
    ch = yt.channels().list(part="snippet", mine=True).execute()["items"][0]
    ch_title = ch['snippet']['title']
    ch_handle = ch['snippet'].get('customUrl', '')
    print(f"🎉 Authenticated as: {ch_title} ({ch_handle})", flush=True)

    if "asset" not in ch_title.lower():
        print(f"\n❌ [ERROR] You authenticated as '{ch_title}' instead of 'The Asset Vault'!", flush=True)
        print("Please restart authorization and make sure to select the Google account / channel for 'The Asset Vault (@theassetvault000)'.", flush=True)
        sys.exit(1)

    # Sync token to GitHub Secrets for Actions runner
    try:
        token_str = json.dumps(token_save)
        proc = subprocess.run(
            ["gh", "secret", "set", "YOUTUBE_TOKEN_ASSET_VAULT"],
            input=token_str,
            text=True,
            capture_output=True,
            check=True
        )
        print("✅ Synced fresh token to GitHub Secret: YOUTUBE_TOKEN_ASSET_VAULT", flush=True)
    except Exception as e:
        print(f"[WARN] Failed to sync secret to GitHub CLI: {e}", flush=True)

    # Proceed to publish today's pending item for asset_vault unless --auth-only
    if "--auth-only" in sys.argv:
        print("\n✅ --auth-only specified: Skipping video upload. Token & GitHub secret are updated.", flush=True)
        return

    # Sync local queue with remote before publishing to prevent stale-queue duplicates
    print("\n[+] Syncing latest queue from origin/main...", flush=True)
    subprocess.run(["git", "pull", "--rebase", "origin", "main"], cwd=str(ROOT_DIR), check=False)

    # Proceed to publish today's pending item for asset_vault
    print("\n[+] Proceeding to publish today's pending Asset Vault Short...", flush=True)
    pub_proc = subprocess.run(
        [sys.executable, str(ROOT_DIR / "scripts" / "youtube_cloud_publisher.py"), "--channel", "asset_vault", "--post-next", "--force"],
        text=True
    )
    if pub_proc.returncode == 0:
        print("✅ YouTube Short published successfully!", flush=True)
        subprocess.run(["git", "add", "data/wealth_shorts/wealth_shorts_queue.json", "scripts/robust_auth_asset_vault.py"], cwd=str(ROOT_DIR), check=False)
        subprocess.run(["git", "commit", "-m", "chore: record posted asset vault short [skip ci]"], cwd=str(ROOT_DIR), check=False)
        subprocess.run(["git", "pull", "--rebase", "origin", "main"], cwd=str(ROOT_DIR), check=False)
        subprocess.run(["git", "push", "origin", "main"], cwd=str(ROOT_DIR), check=False)
    else:
        print(f"[WARN] Publishing returned exit code {pub_proc.returncode}", flush=True)

if __name__ == "__main__":
    main()
