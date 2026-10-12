import sys
from pathlib import Path

# Force UTF-8 on Windows
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace", line_buffering=True)
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace", line_buffering=True)

from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.readonly",
    "https://www.googleapis.com/auth/youtube",
    "https://www.googleapis.com/auth/youtubepartner"
]

token_file = Path("config/token.json")
if not token_file.exists():
    print("[ERROR] Token file config/token.json does not exist.")
    sys.exit(0)

try:
    creds = Credentials.from_authorized_user_file(str(token_file), SCOPES)
    if creds.expired and creds.refresh_token:
        print("[AUTH] Refreshing expired token...")
        creds.refresh(Request())
        with open(token_file, "w") as f:
            f.write(creds.to_json())

    youtube = build("youtube", "v3", credentials=creds)
    channels_resp = youtube.channels().list(mine=True, part="snippet,statistics,contentDetails").execute()
    items = channels_resp.get("items", [])
    
    if not items:
        print("[NOTICE] No YouTube channel found associated with this Google account.")
        sys.exit(0)

    for c in items:
        title = c["snippet"]["title"]
        custom_url = c["snippet"].get("customUrl", "N/A")
        channel_id = c["id"]
        stats = c["statistics"]
        sub_count = stats.get("subscriberCount", "0")
        view_count = stats.get("viewCount", "0")
        video_count = stats.get("videoCount", "0")
        hidden_subs = stats.get("hiddenSubscriberCount", False)

        print("==========================================")
        print(f" YOUTUBE CHANNEL ANALYTICS")
        print("==========================================")
        print(f"Channel Name:    {title}")
        print(f"Handle / URL:    {custom_url}")
        print(f"Channel ID:      {channel_id}")
        print(f"Subscribers:     {sub_count} (Hidden: {hidden_subs})")
        print(f"Total Views:     {view_count}")
        print(f"Total Videos:    {video_count}")

        uploads_playlist = c["contentDetails"]["relatedPlaylists"]["uploads"]
        playlist_resp = youtube.playlistItems().list(playlistId=uploads_playlist, part="snippet", maxResults=10).execute()
        uploaded_items = playlist_resp.get("items", [])
        
        print("\n==========================================")
        print(f" RECENT UPLOADS ({len(uploaded_items)} retrieved)")
        print("==========================================")
        if not uploaded_items:
            print("No public/unlisted uploads found on this channel.")
        
        for item in uploaded_items:
            snip = item["snippet"]
            vid_id = snip["resourceId"]["videoId"]
            v_title = snip["title"]
            pub_date = snip["publishedAt"]
            
            try:
                v_resp = youtube.videos().list(id=vid_id, part="statistics,status").execute()
                v_items = v_resp.get("items", [])
                if v_items:
                    v_stat = v_items[0].get("statistics", {})
                    v_status = v_items[0].get("status", {})
                    privacy = v_status.get("privacyStatus", "unknown")
                    views = v_stat.get("viewCount", "0")
                    likes = v_stat.get("likeCount", "0")
                    comments = v_stat.get("commentCount", "0")
                    print(f"\n* Title:    {v_title}")
                    print(f"  Video ID: {vid_id} (Privacy: {privacy})")
                    print(f"  URL:      https://youtu.be/{vid_id}")
                    print(f"  Posted:   {pub_date}")
                    print(f"  Views:    {views} | Likes: {likes} | Comments: {comments}")
            except Exception as ve:
                print(f"  [Error fetching video stats for {vid_id}]: {ve}")

except Exception as e:
    print(f"[ERROR] Failed to query YouTube API: {e}")
