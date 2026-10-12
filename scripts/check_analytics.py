import json
import sys
from pathlib import Path

# Force UTF-8 on Windows
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace", line_buffering=True)
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace", line_buffering=True)

from instagrapi import Client

SESSION_FILE = Path("config/instagram_session.json")
QUEUE_FILE = Path("data/instagram_queue.json")

cl = Client()
if SESSION_FILE.exists():
    cl.load_settings(str(SESSION_FILE))
    print("[AUTH] Loaded session from config/instagram_session.json")

try:
    user = cl.user_info_by_username("sitcomvaultdaily")
    print(f"\n==========================================")
    print(f" PROFILE ANALYTICS: @{user.username}")
    print(f"==========================================")
    print(f"Full Name:       {user.full_name}")
    print(f"Biography:       {user.biography}")
    print(f"Followers:       {user.follower_count}")
    print(f"Following:       {user.following_count}")
    print(f"Total Posts:     {user.media_count}")
    print(f"External URL:    {user.external_url}")
except Exception as e:
    print(f"[ERROR] Failed to fetch user info: {e}")

if QUEUE_FILE.exists():
    with open(QUEUE_FILE, "r", encoding="utf-8") as f:
        q_data = json.load(f)

    posted = [x for x in q_data.get("queue", []) if x.get("status") == "posted"]
    print(f"\n==========================================")
    print(f" POST ANALYTICS ({len(posted)} Posts Live)")
    print(f"==========================================")
    for idx, item in enumerate(posted, 1):
        code = item.get("instagram_code")
        title = item.get("title")
        posted_at = item.get("posted_at")
        print(f"\n[{idx}] {title}")
        print(f"    URL:         https://www.instagram.com/reel/{code}/")
        print(f"    Posted At:   {posted_at}")
        
        try:
            pk = cl.media_pk_from_code(code)
            media = cl.media_info(pk)
            likes = getattr(media, "like_count", 0)
            comments = getattr(media, "comment_count", 0)
            views = getattr(media, "view_count", 0)
            plays = getattr(media, "play_count", 0)
            duration = getattr(media, "video_duration", 0)
            
            print(f"    Plays / Views: {plays} plays | {views} views")
            print(f"    Likes:         {likes}")
            print(f"    Comments:      {comments}")
            print(f"    Duration:      {duration:.1f}s")
        except Exception as me:
            print(f"    [Error fetching media metrics]: {me}")
