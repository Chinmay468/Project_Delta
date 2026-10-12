import sys
if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import json

data = json.load(open("scratch/justnature46_posts.json", encoding="utf-8"))
top = sorted([d for d in data if d["type"] == "Video/Reel"], key=lambda x: x["likes"], reverse=True)[:15]

for idx, r in enumerate(top, 1):
    print(f"#{idx}: {r['likes']} likes | Code: {r['code']} | URL: {r['url']}")
    print(f"Caption: {r['caption']}\n")
