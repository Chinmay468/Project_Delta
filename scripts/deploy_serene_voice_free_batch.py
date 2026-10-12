import shutil
import subprocess
import json
from pathlib import Path

target_dir = Path(r"D:\Media\shorts\justnature_instagram_ready")
target_dir.mkdir(parents=True, exist_ok=True)

# Clean out directory first
for f in target_dir.glob("*"):
    if f.is_file():
        f.unlink()

reels_data = [
    {
        "src": Path("scratch/user_serene_examples/example_1_DMmfm5mALxB.mp4"),
        "filename": "01_lofoten_midnight_sun_reinebringen.mp4",
        "title": "Midnight Sun in Reinebringen, Lofoten 🌅🇳🇴",
        "location": "Reinebringen, Lofoten Islands, Norway",
        "creator": "@m.j.fotografia",
        "caption": """Midnight Sun in Lofoten ~ 🇳🇴🌅✨

When the sun never sets and the golden sky paints the fjords in fire and peace. Take a deep breath and take in this view. 🌿

📍 Reinebringen, Lofoten, Norway
🎥 Video by @m.j.fotografia

✨ Follow @justnature46 for daily moments of serene wanderlust.
📌 Save this reel for your Norway travel dream.

#lofoten #norway #reinebringen #midnightsun #visitnorway #earthfocus #visualambassadors #roamtheplanet #travelnorway #serenenature #beautifuldestinations""",
        "vibe": "Golden midnight sun glowing over glassy fjord, mountain tarn, and alpine wildflowers."
    },
    {
        "src": Path("scratch/user_serene_examples/example_2_DMLhPU0TcAM.mp4"),
        "filename": "02_hamnoy_golden_hour_serenity.mp4",
        "title": "Norway Doesn’t Rush. It Breathes. 🏔️✨",
        "location": "Hamnøy & Sakrisøy, Lofoten, Norway",
        "creator": "@ronald_soethje",
        "caption": """Norway doesn’t rush. It breathes. 🇳🇴🏔️✨

Cliffs stretch into the sea, the sky changes by the minute, and the soft golden light paints everything slower. Here, even stillness feels like movement. 🕊️

📍 Hamnøy, Lofoten Islands, Norway
🎥 Video by @ronald_soethje

✨ Follow @justnature46 for daily peaceful escapes into nature.
💬 Tag someone who needs a moment of calm today.

#hamnøy #lofoten #norway #nordiclife #scandinavia #dronephotography #calm #peacefulvibes #earthpix #folkscenery #artofvisuals""",
        "vibe": "Gentle golden hour drone glide across calm arctic waters and island bridges."
    },
    {
        "src": Path("scratch/user_serene_examples/example_3_DDG9TruN0wB.mp4"),
        "filename": "03_magenta_aurora_silent_snow_lake.mp4",
        "title": "Electric Pink Aurora Dancing in the Arctic 🌌🩷",
        "location": "Northern Norway",
        "creator": "@yelyzaveta_dmitriieva",
        "caption": """When the cosmos paints the sky in shades of pink and magenta 🌌🩷✨

Standing beneath the silent dance of the Northern Lights over frozen snow. One of the rarest and most magical sights on earth. ❄️

📍 Northern Norway
🎥 Video by @yelyzaveta_dmitriieva

✨ Follow @justnature46 for the world’s most magical natural wonders.
📌 Save this to manifest seeing the pink aurora.

#northernlights #auroraborealis #pinkaurora #norway #winterwonderland #nightsky #magicalnature #earthfocus #wanderlust #arctic""",
        "vibe": "Rare neon magenta Aurora ribbon swaying silently over pristine winter snow."
    },
    {
        "src": Path("scratch/user_serene_examples/example_4_DYoU5nzIWl1.mp4"),
        "filename": "04_spring_meadow_stryn_glacier_peaks.mp4",
        "title": "Springtime in Fairy Tale Norway 🌿🏡",
        "location": "Hjelle, Stryn, Western Norway",
        "creator": "@_life_is_amazing___",
        "caption": """Springtime in fairy tale Norway 🌿🏡🏔️

A quiet country road, golden dandelions swaying in the breeze, traditional red cabins, and ancient glaciers watching from above. Pure peace. 🤍

📍 Hjelle, Stryn, Norway
🎥 Video by @_life_is_amazing___

✨ Follow @justnature46 for daily wanderlust & nature therapy.

#stryn #hjelle #norway #springinnorway #fjordnorway #visitnorway #countryside #fairytale #peacefulmoments #naturelovers #earthfocus""",
        "vibe": "Idyllic green flower meadow, red cabins, country road, and snow-capped glaciers."
    },
    {
        "src": Path("scratch/reference_analysis/ref_alex_kassner.mp4"),
        "filename": "05_senja_where_old_gods_walked.mp4",
        "title": "Where the Old Gods Walked ~ ⛰️🌊",
        "location": "Senja, Northern Norway",
        "creator": "@alex.kassner",
        "caption": """Where the old gods walked ~ 🇳🇴⛰️🌊

Towering jagged peaks rising straight from the Arctic sea into sunlit clouds. Untamed, ancient, and breathtaking.

📍 Senja, Northern Norway
🎥 Video by @alex.kassner

✨ Follow @justnature46 for daily cinematic escapes into the wild.
📌 Save this for your Scandinavian bucket list.

#senja #norway #arcticnorway #djimavic3cine #visualambassadors #moodygrams #artofvisuals #norwaytravel #folkscenery #earthfocus""",
        "vibe": "Cinematic sweeping drone shot of Senja jagged mountain spires and deep blue tarn."
    }
]

manifest = []

for idx, item in enumerate(reels_data, 1):
    dst_path = target_dir / item["filename"]
    shutil.copy2(item["src"], dst_path)
    
    thumb_path = target_dir / item["filename"].replace(".mp4", "_thumb.jpg")
    subprocess.run(["ffmpeg", "-y", "-ss", "00:00:02", "-i", str(dst_path), "-vframes", "1", "-q:v", "2", str(thumb_path)], capture_output=True)
    
    res = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration,size", "-of", "json", str(dst_path)], capture_output=True, text=True)
    data = json.loads(res.stdout) if res.stdout else {}
    dur = float(data.get("format", {}).get("duration", 0.0))
    sz = int(data.get("format", {}).get("size", 0))
    
    entry = {
        "index": idx,
        "filename": item["filename"],
        "title": item["title"],
        "location": item["location"],
        "creator": item["creator"],
        "vibe": item["vibe"],
        "caption": item["caption"],
        "duration_seconds": round(dur, 2),
        "size_mb": round(sz / (1024 * 1024), 2),
        "resolution": "1080x1920",
        "aspect_ratio": "9:16",
        "audio": "Voice-free serene instrumental / ambient music",
        "local_path": str(dst_path),
        "thumbnail_path": str(thumb_path)
    }
    manifest.append(entry)
    print(f"[{idx}/5] Ready: {item['filename']} ({entry['size_mb']} MB, {dur:.1f}s) - {item['creator']}")

with open(target_dir / "reels_manifest.json", "w", encoding="utf-8") as f:
    json.dump(manifest, f, indent=2, ensure_ascii=False)

print("\nManifest successfully written to D:\\Media\\shorts\\justnature_instagram_ready\\reels_manifest.json")
