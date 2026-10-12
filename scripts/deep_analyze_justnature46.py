import sys
if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import os
import json
from datetime import datetime
from instagrapi import Client

os.makedirs("scratch/justnature_analysis", exist_ok=True)
cl = Client()
cl.load_settings("config/instagram_session.json")

user_id = cl.user_id_from_username("justnature46")
user_info = cl.user_info(user_id)
print(f"=== ANALYZING @{user_info.username} ===")
print(f"Name: {user_info.full_name}")
print(f"Bio: {user_info.biography}")
print(f"Total Posts: {user_info.media_count} | Followers: {user_info.follower_count} | Following: {user_info.following_count}")

# Fetch all available posts
medias = cl.user_medias(user_id, amount=100)
print(f"Fetched {len(medias)} medias from profile.")

records = []
for idx, m in enumerate(medias, 1):
    cap = m.caption_text or ""
    # extract hashtags
    hashtags = [w.strip("#") for w in cap.split() if w.startswith("#")]
    
    # media type
    mtype = "Reel" if m.media_type == 2 else ("Carousel" if m.media_type == 8 else "Photo")
    
    # view / play count
    views = getattr(m, "view_count", 0) or getattr(m, "play_count", 0) or 0
    likes = getattr(m, "like_count", 0) or 0
    comments = getattr(m, "comment_count", 0) or 0
    
    # audio info if available
    audio_info = {}
    if hasattr(m, "clips_metadata") and m.clips_metadata:
        cm = m.clips_metadata
        if isinstance(cm, dict):
            audio_info = {
                "audio_type": cm.get("audio_type"),
                "music_info": cm.get("music_info", {})
            }
    
    # timestamp
    taken_at = m.taken_at.isoformat() if hasattr(m, "taken_at") and m.taken_at else ""
    
    records.append({
        "index": idx,
        "code": m.code,
        "id": str(m.id),
        "pk": str(m.pk),
        "type": mtype,
        "views": views,
        "likes": likes,
        "comments": comments,
        "video_duration": getattr(m, "video_duration", 0),
        "taken_at": taken_at,
        "caption": cap,
        "hashtags": hashtags,
        "video_url": str(m.video_url) if hasattr(m, "video_url") and m.video_url else None,
        "thumbnail_url": str(m.thumbnail_url) if hasattr(m, "thumbnail_url") and m.thumbnail_url else None,
        "url": f"https://www.instagram.com/reel/{m.code}/" if m.media_type == 2 else f"https://www.instagram.com/p/{m.code}/"
    })

# Save full json
with open("scratch/justnature_analysis/all_posts_raw.json", "w", encoding="utf-8") as f:
    json.dump(records, f, indent=2, ensure_ascii=False)

print(f"Saved {len(records)} posts to scratch/justnature_analysis/all_posts_raw.json")
