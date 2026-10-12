import sys
if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import json
from instagrapi import Client

cl = Client()
try:
    cl.load_settings("config/instagram_session.json")
    print("Session loaded.")
    user_id = cl.user_id_from_username("justnature46")
    user = cl.user_info(user_id)
    print(f"Profile: @{user.username}")
    print(f"Name: {user.full_name}")
    print(f"Bio: {user.biography}")
    print(f"Posts: {user.media_count} | Followers: {user.follower_count}")
    
    medias = cl.user_medias(user_id, amount=25)
    results = []
    for idx, m in enumerate(medias, 1):
        cap = (m.caption_text or "").replace("\n", " ")
        mtype = "Video/Reel" if m.media_type == 2 else ("Carousel" if m.media_type == 8 else "Photo")
        views = getattr(m, "view_count", 0) or getattr(m, "play_count", 0) or 0
        likes = getattr(m, "like_count", 0) or 0
        vurl = str(m.video_url) if hasattr(m, "video_url") and m.video_url else None
        
        item_data = {
            "index": idx,
            "code": m.code,
            "type": mtype,
            "views": views,
            "likes": likes,
            "caption": cap,
            "url": f"https://www.instagram.com/reel/{m.code}/" if m.media_type == 2 else f"https://www.instagram.com/p/{m.code}/"
        }
        results.append(item_data)
        print(f"{idx}. [{mtype}] Code: {m.code} | Views: {views} | Likes: {likes}")
        print(f"   Caption: {cap[:100]}")
        print(f"   URL: {item_data['url']}")
        
    with open("scratch/justnature46_posts.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("\nSaved to scratch/justnature46_posts.json")
except Exception as e:
    import traceback
    traceback.print_exc()
    print(f"Error: {e}")
