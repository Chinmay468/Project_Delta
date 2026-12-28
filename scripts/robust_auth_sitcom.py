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
TOKEN_FILE = CONFIG_DIR / "token_sitcom.json"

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
                <h1 style="color: #2e7d32;">✅ Sitcom Vault Daily Authenticated!</h1>
                <p>Google OAuth authorization code received successfully.</p>
                <p>Tokens saved & YouTube upload starting in background...</p>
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
        return

def get_auth_url(client_id: str, redirect_uri: str) -> str:
    params = {
        "client_id": client_id,
        "redirect_uri": redirect_uri,
        "response_type": "code",
        "scope": " ".join(SCOPES),
        "access_type": "offline",
        "prompt": "consent",
    }
    return f"https://accounts.google.com/o/oauth2/auth?{urllib.parse.urlencode(params)}"

def main():
    global auth_code

    with open(CLIENT_SECRET_FILE, "r", encoding="utf-8") as f:
        cs_data = json.load(f)
    installed = cs_data.get("installed") or cs_data.get("web", {})
    client_id = installed["client_id"]
    client_secret = installed["client_secret"]

    redirect_uri = f"http://localhost:{PORT}/"
    auth_url = get_auth_url(client_id, redirect_uri)

    print("\n" + "=" * 60)
    print("   YOUTUBE AUTHENTICATION FOR SITCOM VAULT DAILY")
    print("=" * 60)
    print("Opening Google OAuth sign-in page in browser...")
    print(f"\nDirect Auth Link:\n{auth_url}\n")
    print("=" * 60 + "\n", flush=True)

    server = HTTPServer(("localhost", PORT), OAuthCallbackHandler)
    webbrowser.open(auth_url)

    print(f"Waiting for authorization callback on port {PORT}...", flush=True)
    while auth_code is None:
        server.handle_request()

    server.server_close()
    print("\n[+] Authorization code received from Google! Exchanging for permanent tokens...", flush=True)

    token_url = "https://oauth2.googleapis.com/token"
    payload = {
        "client_id": client_id,
        "client_secret": client_secret,
        "code": auth_code,
        "grant_type": "authorization_code",
        "redirect_uri": redirect_uri
    }

    resp = requests.post(token_url, data=payload, timeout=30)
    t_data = resp.json()

    if resp.status_code != 200 or "access_token" not in t_data:
        print(f"[ERROR] Token exchange failed: {t_data}", flush=True)
        sys.exit(1)

    expiry = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() + t_data.get("expires_in", 3600)))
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

    TOKEN_FILE.write_text(json.dumps(token_save, indent=2))
    print(f"✅ Token saved successfully to: {TOKEN_FILE}", flush=True)

    # Verify channel identity
    creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)
    yt = build("youtube", "v3", credentials=creds)
    ch = yt.channels().list(part="snippet", mine=True).execute()["items"][0]
    ch_title = ch["snippet"]["title"]
    print(f"🎉 Authenticated as: {ch_title} ({ch['snippet'].get('customUrl')})", flush=True)

    if "sitcom" not in ch_title.lower():
        print(f"\n❌ [ABORT] Authenticated channel '{ch_title}' is NOT Sitcom Vault Daily!", flush=True)
        print("   Please re-run and select the 'Sitcom Vault Daily' brand channel in Google sign-in.", flush=True)
        TOKEN_FILE.unlink(missing_ok=True)
        sys.exit(1)

    # Sync token to GitHub Secrets for Actions runner
    try:
        token_str = json.dumps(token_save)
        proc = subprocess.run(
            ["gh", "secret", "set", "YOUTUBE_TOKEN_SITCOM_VAULT"],
            input=token_str,
            text=True,
            capture_output=True,
            check=True
        )
        print("✅ Synced fresh token to GitHub Secret: YOUTUBE_TOKEN_SITCOM_VAULT", flush=True)
    except Exception as e:
        print(f"[WARN] Failed to sync secret to GitHub CLI: {e}", flush=True)

    # Proceed to publish next pending item for sitcom_vault unless --auth-only
    if "--auth-only" in sys.argv:
        print("\n✅ --auth-only specified: Skipping video upload. Token & GitHub secret are updated.", flush=True)
        return

    # Sync local queue with remote before publishing to prevent stale-queue duplicates
    print("\n[+] Syncing latest queue from origin/main...", flush=True)
    subprocess.run(["git", "pull", "--rebase", "origin", "main"], cwd=str(ROOT_DIR), check=False)

    # Proceed to publish next pending item for sitcom_vault
    print("\n[+] Proceeding to publish today's pending Sitcom Vault Short...", flush=True)
    pub_proc = subprocess.run(
        [sys.executable, str(ROOT_DIR / "scripts" / "youtube_cloud_publisher.py"), "--channel", "sitcom_vault", "--post-next", "--force"],
        text=True
    )
    if pub_proc.returncode == 0:
        print("✅ YouTube Short published successfully!", flush=True)
        # Push queue update
        subprocess.run(["git", "add", "data/instagram_queue.json"], cwd=str(ROOT_DIR), check=False)
        subprocess.run(["git", "commit", "-m", "chore: record posted sitcom vault short [skip ci]"], cwd=str(ROOT_DIR), check=False)
        subprocess.run(["git", "pull", "--rebase", "origin", "main"], cwd=str(ROOT_DIR), check=False)
        subprocess.run(["git", "push", "origin", "main"], cwd=str(ROOT_DIR), check=False)
    else:
        print(f"[WARN] Publishing returned exit code {pub_proc.returncode}", flush=True)

if __name__ == "__main__":
    main()
