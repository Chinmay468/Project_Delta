import sys
if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import json
from collections import defaultdict

data = json.load(open("scratch/justnature_analysis/all_posts_raw.json", encoding="utf-8"))

reels = [d for d in data if d["type"] == "Reel"]
photos = [d for d in data if d["type"] != "Reel"]

print(f"=== OVERVIEW ===")
print(f"Total Posts: {len(data)}")
print(f"Reels: {len(reels)}")
print(f"Photos/Carousels: {len(photos)}")

# Rank reels by likes
reels_sorted = sorted(reels, key=lambda x: x["likes"], reverse=True)

print(f"\n=== TOP 10 HIGHEST PERFORMING REELS ===")
for idx, r in enumerate(reels_sorted[:10], 1):
    print(f"#{idx:02d} | Likes: {r['likes']:,} | Comments: {r['comments']} | Code: {r['code']} | Dur: {r['video_duration']}s")
    print(f"     Date: {r['taken_at'][:10]} | URL: {r['url']}")
    print(f"     Caption: {r['caption'].replace(chr(10), ' ')[:100]}")
    print(f"     Hashtags ({len(r['hashtags'])}): {', '.join(r['hashtags'][:8])}\n")

# Topic Categorization
def detect_niche(post):
    text = (post["caption"] + " " + " ".join(post["hashtags"])).lower()
    if any(k in text for k in ["waterfall", "waterfalls", "livestreaming", "cascad"]):
        return "Waterfalls & Cascades"
    elif any(k in text for k in ["train", "express", "funicular", "railway", "bernina", "glacier express", "luzern"]):
        return "Scenic Trains & Funiculars"
    elif any(k in text for k in ["swiss", "switzerland", "alps", "oberland", "appenzell", "grindelwald", "zermatt"]):
        return "Switzerland Alpine Vistas"
    elif any(k in text for k in ["lake", "lago", "braies", "sea", "ocean", "beach", "waves", "water"]):
        return "Lakes, Waters & Fjords"
    elif any(k in text for k in ["sunset", "sunrise", "sunbath", "morning"]):
        return "Sunsets, Sunrises & Golden Hour"
    elif any(k in text for k in ["moon", "night", "city", "dark"]):
        return "Moon, Night & Sky"
    elif any(k in text for k in ["quote", "saying", "phrases", "life", "mood"]):
        return "Quotes & Life Musings"
    else:
        return "General Nature & Relaxation"

categories = defaultdict(list)
for r in reels:
    cat = detect_niche(r)
    categories[cat].append(r)

print(f"\n=== CATEGORY PERFORMANCE COMPARISON ===")
cat_summary = []
for cat, items in categories.items():
    total_likes = sum(i["likes"] for i in items)
    avg_likes = total_likes / len(items) if items else 0
    max_likes = max(i["likes"] for i in items) if items else 0
    cat_summary.append({
        "category": cat,
        "count": len(items),
        "total_likes": total_likes,
        "avg_likes": round(avg_likes, 1),
        "max_likes": max_likes
    })

cat_summary.sort(key=lambda x: x["avg_likes"], reverse=True)
for c in cat_summary:
    print(f"- {c['category']:<30} | Count: {c['count']:2d} | Avg Likes: {c['avg_likes']:8.1f} | Peak: {c['max_likes']:,}")

# Bottom 5 reels (what didn't work)
print(f"\n=== LOWEST PERFORMING REELS (WHAT TO AVOID) ===")
for idx, r in enumerate(reels_sorted[-5:], 1):
    print(f"#{idx:02d} | Likes: {r['likes']} | Code: {r['code']} | Dur: {r['video_duration']}s")
    print(f"     Caption: {r['caption'].replace(chr(10), ' ')[:90]}")
    print(f"     Hashtags: {', '.join(r['hashtags'][:6])}\n")
