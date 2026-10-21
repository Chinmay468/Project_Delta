import os
import sys
import io
import json
from pathlib import Path
from datetime import datetime

# UTF-8 stdout
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

import requests
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

REPO_ROOT = Path(__file__).resolve().parent.parent
CONFIG_DIR = REPO_ROOT / "config"
DATA_DIR = REPO_ROOT / "data"

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.readonly",
    "https://www.googleapis.com/auth/youtube"
]

def check_youtube(channel_name, token_file_name, queue_file_name=None):
    print(f"\n{'='*65}")
    print(f" YOUTUBE ANALYTICS: {channel_name}")
    print(f"{'='*65}")
    token_path = CONFIG_DIR / token_file_name
    if not token_path.exists():
        print(f"  [MISSING] Token file not found: {token_path}")
        return

    try:
        creds = Credentials.from_authorized_user_file(str(token_path))
        if creds.expired and creds.refresh_token:
            creds.refresh(Request())
            with open(token_path, "w", encoding="utf-8") as f:
                f.write(creds.to_json())

        yt = build("youtube", "v3", credentials=creds)
        ch_resp = yt.channels().list(mine=True, part="snippet,statistics").execute()
        items = ch_resp.get("items", [])
        if not items:
            print("  [ERROR] No channel found.")
            return

        ch = items[0]
        stats = ch["statistics"]
        snip = ch["snippet"]
        print(f"Channel Name:    {snip.get('title')}")
        print(f"Handle / URL:    {snip.get('customUrl', 'N/A')}")
        print(f"Channel ID:      {ch.get('id')}")
        print(f"Subscribers:     {stats.get('subscriberCount', '0')}")
        print(f"Total Views:     {stats.get('viewCount', '0')}")
        print(f"Total Videos:    {stats.get('videoCount', '0')}")

        # Fetch recent uploads playlist
        uploads_id = ch["contentDetails"]["relatedPlaylists"]["uploads"] if "contentDetails" in ch else None
        if not uploads_id:
            # query contentDetails
            ch_cd = yt.channels().list(id=ch["id"], part="contentDetails").execute()
            uploads_id = ch_cd["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]

        pl_resp = yt.playlistItems().list(playlistId=uploads_id, part="snippet", maxResults=10).execute()
        video_ids = [it["snippet"]["resourceId"]["videoId"] for it in pl_resp.get("items", [])]

        if video_ids:
            v_resp = yt.videos().list(id=",".join(video_ids), part="snippet,statistics,contentDetails").execute()
            print("\nRecent Videos Performance:")
            for v in v_resp.get("items", []):
                v_title = v["snippet"]["title"][:50]
                v_stats = v.get("statistics", {})
                v_pub = v["snippet"]["publishedAt"][:10]
                views = int(v_stats.get("viewCount", 0))
                likes = int(v_stats.get("likeCount", 0))
                comments = int(v_stats.get("commentCount", 0))
                print(f"  • [{v_pub}] {v_title}... | Views: {views:,} | Likes: {likes} | Comments: {comments}")

    except Exception as e:
        print(f"  [ERROR] YouTube API failed: {e}")

def check_facebook():
    print(f"\n{'='*65}")
    print(" FACEBOOK PAGE ANALYTICS (Sitcom Vault)")
    print(f"{'='*65}")
    try:
        from facebook_reels_uploader import get_credentials, GRAPH_API_VERSION
        page_id, token = get_credentials()
        
        # Page Info
        p_url = f"https://graph.facebook.com/{GRAPH_API_VERSION}/{page_id}"
        p_resp = requests.get(p_url, params={"fields": "id,name,fan_count,followers_count", "access_token": token}, timeout=15).json()
        print(f"Page Name:       {p_resp.get('name')}")
        print(f"Page ID:         {p_resp.get('id')}")
        print(f"Followers:       {p_resp.get('followers_count', 'N/A')}")
        print(f"Fans/Likes:      {p_resp.get('fan_count', 'N/A')}")

        # Recent Videos
        v_url = f"https://graph.facebook.com/{GRAPH_API_VERSION}/{page_id}/videos"
        v_resp = requests.get(v_url, params={
            "fields": "id,description,created_time,views,likes.summary(true),comments.summary(true)",
            "access_token": token,
            "limit": 10
        }, timeout=15).json()

        v_list = v_resp.get("data", [])
        print(f"\nRecent Videos ({len(v_list)} found):")
        total_fb_views = 0
        total_fb_likes = 0
        for idx, v in enumerate(v_list, 1):
            created = v.get("created_time", "")[:10]
            views = v.get("views", 0)
            likes = v.get("likes", {}).get("summary", {}).get("total_count", 0)
            comments = v.get("comments", {}).get("summary", {}).get("total_count", 0)
            total_fb_views += views
            total_fb_likes += likes
            desc = v.get("description", "").splitlines()[0][:45] if v.get("description") else "Untitled"
            print(f"  • [{created}] {desc}... | Views: {views} | Likes: {likes} | Comments: {comments}")

        print(f"Total Video Views across fetched: {total_fb_views} | Total Likes: {total_fb_likes}")
    except Exception as e:
        print(f"  [ERROR] Facebook Graph API failed: {e}")

def check_instagram_summary():
    print(f"\n{'='*65}")
    print(" INSTAGRAM SUMMARY (@sitcomvaultdaily)")
    print(f"{'='*65}")
    # Read from data/instagram_queue.json
    q_file = DATA_DIR / "instagram_queue.json"
    if q_file.exists():
        with open(q_file, "r", encoding="utf-8") as f:
            q_data = json.load(f)
        posted = [x for x in q_data.get("queue", []) if x.get("status") == "posted"]
        print(f"Total Posts Tracked: {len(posted)}")
        print(f"Latest Posted Index: Reel #{posted[-1].get('queue_index')} ({posted[-1].get('title')}) - Posted at {posted[-1].get('posted_at')}")

if __name__ == "__main__":
    check_facebook()
    check_youtube("Sitcom Vault Daily", "token_sitcom.json")
    check_youtube("The Asset Vault", "token.json")
    check_youtube("Just Nature", "token_just_nature.json")
