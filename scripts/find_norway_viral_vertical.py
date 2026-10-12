import sys
if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import json
import subprocess

SEARCH_QUERIES = [
    ("norway #shorts", "Norway Landscape"),
    ("norway 4k #shorts", "Pristine Nature"),
    ("norway travel #shorts", "Travel Wanderlust"),
    ("flam norway #shorts", "Scenic Fjord Train"),
    ("flamsbana train #shorts", "Scenic Fjord Train"),
    ("geirangerfjord #shorts", "Fjords & Glacial Waters"),
    ("norway fjords #shorts", "Fjords & Glacial Waters"),
    ("lofoten islands #shorts", "Lofoten Arctic Peaks"),
    ("reine lofoten #shorts", "Lofoten Arctic Peaks"),
    ("voringsfossen #shorts", "Roaring Waterfalls"),
    ("latefossen #shorts", "Roaring Waterfalls"),
    ("norway waterfalls #shorts", "Roaring Waterfalls"),
    ("preikestolen pulpit rock #shorts", "Dramatic Cliffs"),
    ("trolltunga #shorts", "Dramatic Cliffs"),
    ("northern lights norway #shorts", "Aurora Borealis"),
    ("tromso aurora #shorts", "Aurora Borealis")
]

seen_ids = set()
candidates = []

print("Searching for top vertical viral shorts for Norway...")

for q, pillar in SEARCH_QUERIES:
    print(f"-> Query: '{q}' ({pillar})")
    cmd = [
        sys.executable, "-m", "yt_dlp",
        f"ytsearch15:{q}",
        "--dump-json",
        "--default-search", "ytsearch",
        "--no-playlist",
        "--ignore-errors"
    ]
    
    proc = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
    for line in proc.stdout.strip().split("\n"):
        if not line:
            continue
        try:
            v = json.loads(line)
            vid = v.get("id")
            if not vid or vid in seen_ids:
                continue
            
            dur = v.get("duration", 0)
            if not (5 <= dur <= 60):
                continue
                
            w = v.get("width") or 0
            h = v.get("height") or 0
            
            # Prefer vertical or high res
            views = v.get("view_count") or 0
            likes = v.get("like_count") or 0
            
            seen_ids.add(vid)
            candidates.append({
                "id": vid,
                "title": v.get("title", ""),
                "duration": dur,
                "view_count": views,
                "like_count": likes,
                "channel": v.get("channel", "") or v.get("uploader", ""),
                "webpage_url": f"https://www.youtube.com/shorts/{vid}",
                "pillar": pillar,
                "width": w,
                "height": h,
                "is_vertical": h >= w
            })
        except Exception:
            continue

# Sort by views / likes
candidates.sort(key=lambda x: (x["is_vertical"], x["view_count"]), reverse=True)

print(f"\nTotal curated candidates: {len(candidates)}")
print(f"Vertical shorts count: {sum(1 for c in candidates if c['is_vertical'])}")

with open("scratch/norway_candidates_vertical.json", "w", encoding="utf-8") as f:
    json.dump(candidates, f, indent=2, ensure_ascii=False)

print("\n--- TOP 15 CANDIDATES ---")
for idx, c in enumerate(candidates[:15], 1):
    vert_str = "9:16" if c["is_vertical"] else "Landscape"
    print(f"#{idx} [{vert_str} | {c['duration']}s | {c['view_count']} views] {c['title'][:60]}")
    print(f"   URL: {c['webpage_url']} | Pillar: {c['pillar']}")
