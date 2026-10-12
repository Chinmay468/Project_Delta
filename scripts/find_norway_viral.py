import sys
if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import json
import subprocess

QUERIES = [
    ("flamsbana norway train shorts", "Scenic Fjord Train"),
    ("geirangerfjord norway landscape shorts", "Fjords & Glacial Waters"),
    ("voringsfossen waterfall norway shorts", "Roaring Waterfalls"),
    ("latefossen waterfall norway shorts", "Roaring Waterfalls"),
    ("lofoten islands drone 4k shorts", "Lofoten Arctic Peaks"),
    ("preikestolen pulpit rock norway shorts", "Dramatic Cliffs & Viewpoints"),
    ("trolltunga norway scenic shorts", "Dramatic Cliffs & Viewpoints"),
    ("northern lights norway tromso shorts", "Aurora & Night Sky"),
    ("norway scenic landscape 4k shorts", "Pristine Nature")
]

results = []
seen_ids = set()

for q, pillar in QUERIES:
    print(f"Searching: '{q}' ({pillar})...")
    cmd = [
        sys.executable, "-m", "yt_dlp",
        f"ytsearch10:{q}",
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
            if not (4 <= dur <= 60):
                continue
                
            seen_ids.add(vid)
            results.append({
                "id": vid,
                "title": v.get("title", ""),
                "duration": dur,
                "view_count": v.get("view_count", 0),
                "like_count": v.get("like_count", 0),
                "channel": v.get("channel", "") or v.get("uploader", ""),
                "webpage_url": v.get("webpage_url", f"https://www.youtube.com/shorts/{vid}"),
                "pillar": pillar,
                "width": v.get("width"),
                "height": v.get("height")
            })
        except Exception:
            continue

print(f"\nFound {len(results)} candidate shorts for Norway!")
with open("scratch/norway_candidates.json", "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2, ensure_ascii=False)
