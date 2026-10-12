import sys
if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import json
from pathlib import Path
from instagrapi import Client

cl = Client()
try:
    cl.load_settings("config/instagram_session.json")
    print("Instagram session loaded successfully.")
except Exception as e:
    print(f"Failed to load session: {e}")

try:
    user_id = cl.user_id_from_username("justnature46")
    user_info = cl.user_info(user_id)
    print(f"Profile: @{user_info.username} (ID: {user_id})")
    print(f"Full Name: {user_info.full_name}")
    print(f"Total Posts: {user_info.media_count}")
    
    medias = cl.user_medias(user_id, amount=50)
    print(f"Fetched {len(medias)} media items.\n")
    
    posts_data = []
    for idx, m in enumerate(medias, 1):
        cap = (m.caption_text or "").replace("\n", " ")
        mtype = "Reel" if m.media_type == 2 else ("Carousel" if m.media_type == 8 else "Photo")
        v_url = str(m.video_url) if hasattr(m, "video_url") and m.video_url else None
        views = getattr(m, "view_count", 0) or getattr(m, "play_count", 0) or 0
        likes = getattr(m, "like_count", 0) or 0
        
        post_obj = {
            "index": idx,
            "code": m.code,
            "id": str(m.id),
            "media_type": mtype,
            "views": views,
            "likes": likes,
            "video_url": v_url,
            "caption": cap,
            "url": f"https://www.instagram.com/reel/{m.code}/" if m.media_type == 2 else f"https://www.instagram.com/p/{m.code}/"
        }
        posts_data.append(post_obj)
        print(f"#{idx:02d} | [{mtype}] Code: {m.code} | Views: {views:6d} | Likes: {likes:4d}")
        print(f"     URL:     {post_obj['url']}")
        print(f"     Caption: {cap[:100]}")
        print(f"     Has Video URL: {bool(v_url)}")
        print("-" * 60)
        
    Path("scratch").mkdir(parents=True, exist_ok=True)
    with open("scratch/justnature_posts.json", "w", encoding="utf-8") as f:
        json.dump(posts_data, f, indent=2, ensure_ascii=False)
        
    print(f"\nSaved {len(posts_data)} posts to scratch/justnature_posts.json")
except Exception as e:
    import traceback
    traceback.print_exc()
    print(f"Error fetching media: {e}")
