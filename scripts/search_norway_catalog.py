import sys
if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import json
import subprocess

TOPICS = [
    ("flamsbana train norway", "The Flåm Railway", "Scenic Fjord Trains"),
    ("flam norway train view", "The Flåm Railway", "Scenic Fjord Trains"),
    ("voringsfossen waterfall norway", "Vøringsfossen Waterfall", "Roaring Waterfalls"),
    ("latefossen waterfall norway", "Låtefossen Twin Falls", "Roaring Waterfalls"),
    ("geirangerfjord norway", "Geirangerfjord", "Fjord Wonders"),
    ("naeroyfjord norway", "Nærøyfjord", "Fjord Wonders"),
    ("aurlandsfjord norway", "Aurlandsfjord & Stegastein", "Fjord Wonders"),
    ("lofoten islands drone 4k", "Lofoten Islands", "Arctic Peaks & Fjords"),
    ("reine lofoten norway", "Reine, Lofoten", "Arctic Peaks & Fjords"),
    ("hamnoy lofoten norway", "Hamnøy, Lofoten", "Arctic Peaks & Fjords"),
    ("sakrisoy lofoten norway", "Sakrisøy, Lofoten", "Arctic Peaks & Fjords"),
    ("preikestolen pulpit rock norway", "Preikestolen (Pulpit Rock)", "Dramatic Cliffs"),
    ("trolltunga norway scenic", "Trolltunga (Troll's Tongue)", "Dramatic Cliffs"),
    ("kjeragbolten norway", "Kjeragbolten", "Dramatic Cliffs"),
    ("atlantic ocean road norway", "Atlantic Ocean Road", "Coastal Wonders"),
    ("tromso northern lights norway", "Tromsø Aurora", "Northern Lights"),
    ("senja norway scenic", "Senja Island", "Arctic Peaks & Fjords"),
    ("alesund norway aksla", "Ålesund Viewpoint", "Fairytale Coastal Towns"),
    ("briksdalsbreen glacier norway", "Briksdalsbreen Glacier", "Glaciers & Ice"),
    ("trollstigen mountain road norway", "Trollstigen Serpentine Road", "Mountain Passes"),
    ("hardangerfjord norway", "Hardangerfjord", "Fjord Wonders"),
    ("seven sisters waterfall geirangerfjord", "Seven Sisters Waterfall", "Roaring Waterfalls"),
    ("sommaroy arctic paradise norway", "Sommarøy", "Arctic Paradise"),
    ("hjorundfjord norway", "Hjørundfjord", "Fjord Wonders")
]

seen_ids = set()
curated = []

for query, loc, pillar in TOPICS:
    cmd = [
        sys.executable, "-m", "yt_dlp",
        f"ytsearch8:{query} #shorts",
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
            dur = v.get("duration") or 0
            if not (5 <= dur <= 60):
                continue
            
            seen_ids.add(vid)
            curated.append({
                "id": vid,
                "title": v.get("title", ""),
                "duration": dur,
                "view_count": v.get("view_count") or 0,
                "like_count": v.get("like_count") or 0,
                "location": loc,
                "pillar": pillar,
                "width": v.get("width"),
                "height": v.get("height"),
                "url": f"https://www.youtube.com/shorts/{vid}"
            })
        except Exception:
            continue

print(f"Total curated Norway shorts: {len(curated)}")
with open("scratch/norway_curated_raw.json", "w", encoding="utf-8") as f:
    json.dump(curated, f, indent=2, ensure_ascii=False)
