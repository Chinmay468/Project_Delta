import sys
if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import json

data = json.load(open("scratch/norway_curated_raw.json", encoding="utf-8"))

# Sort by view_count
data.sort(key=lambda x: x["view_count"], reverse=True)

print(f"--- 60 CURATED NORWAY SHORTS CANDIDATES ---")
for idx, d in enumerate(data, 1):
    w, h = d.get("width") or 0, d.get("height") or 0
    aspect = "9:16" if h >= w else f"{w}x{h}"
    print(f"#{idx:02d} [{aspect} | {d['duration']}s | {d['view_count']:,} views] {d['title'][:60]}")
    print(f"     Pillar: {d['pillar']} | Location: {d['location']}")
    print(f"     URL: {d['url']}\n")
