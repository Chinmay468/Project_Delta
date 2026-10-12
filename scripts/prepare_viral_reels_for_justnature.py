import sys
if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import os
import json
import subprocess
import yt_dlp

TARGET_DIR = r"D:\Media\shorts\justnature_instagram_ready"
os.makedirs(TARGET_DIR, exist_ok=True)

# Curated viral-formula reels tailored specifically for @justnature46
VIRAL_BLUEPRINTS = [
    {
        "id": "Aof7LSK6VDo", # Vøringsfossen 182m massive roaring waterfall with person for scale
        "filename": "01_roaring_waterfall_scale_viral.mp4",
        "title": "Livestreaming. Literally. 🌊💦",
        "caption": "Livestreaming. Literally. 🌊💦\n\n182 meters of pure thundering glacial power. Would you stand at the edge?\n\nFollow @justnature46 for daily nature therapy 🌿\nTag someone who needs to see this view! 👇\n\n#nature #waterfall #wanderlust #waterfalls #naturelovers #earthfocus #roaringwater #peace #adventure #chasingwaterfalls",
        "formula": "The Sublime Scale: Colossal thundering waterfall with human silhouette on cliff edge"
    },
    {
        "id": "ZJVFaFxAr_Y", # Gelmerbahn 106% steepest open coaster in Swiss Alps
        "filename": "02_alpine_coaster_adrenaline_viral.mp4",
        "title": "Tag the person you would ride this with! 😱🎢",
        "caption": "Tag the person you would ride this with! 😱🎢🇨🇭\n\nEurope’s steepest open-air mountain railway at a 106% incline straight into the Swiss valley!\n\nFollow @justnature46 for daily wanderlust ✨\nSave this for your Switzerland bucket list! 📌\n\n#switzerland #gelmerbahn #rollercoaster #adrenaline #swissalps #nature #travel #bucketlist #travelgram #adventure",
        "formula": "Adrenaline + Interactive Tag Hook: High-emotion alpine drop that drives 10x comments"
    },
    {
        "id": "fO4AoQGRNh8", # Valle Verzasca crystalline emerald rushing water & ancient Roman bridge
        "filename": "03_crystal_emerald_river_viral.mp4",
        "title": "Water so clear it looks like floating on glass 💎🌊",
        "caption": "Water so clear it looks like floating on glass 💎🌊\n\n📍 Valle Verzasca, Switzerland\n\nFollow @justnature46 for the world's most peaceful nature views 🌿\nShare this to bless someone's feed today! ✨\n\n#valleverzasca #switzerland #emeraldwater #crystalclear #naturephotography #naturelovers #calm #peace #wanderlust #landscape",
        "formula": "Visual Dopamine: Unreal neon emerald water clarity with smooth forward glide"
    },
    {
        "id": "RAgqnBwxE_Y", # Swiss red train curving along turquoise Lake Brienz
        "filename": "04_red_train_turquoise_lake_viral.mp4",
        "title": "This train ride feels completely unreal 🇨🇭🚂",
        "caption": "This train ride feels completely unreal 🇨🇭🚂\n\nGliding beside pure turquoise glacial waters under the Swiss peaks.\n\nFollow @justnature46 for daily escapes into nature 🏔️\nDouble tap if you'd rather be here right now! ❤️\n\n#switzerland #swissviews #trainview #lakebrienz #travel #naturegram #beautifuldestinations #wanderlust #swissalps #loveswitzerland",
        "formula": "Color Pop: High-contrast red train contrasting against electric turquoise lake"
    },
    {
        "id": "ZTWRSKmlg74", # 8K Reine, Lofoten Aurora Borealis timelapse over red cabins
        "filename": "05_aurora_dancing_arctic_viral.mp4",
        "title": "The night sky dancing over the edge of the world 🌌✨",
        "caption": "The night sky dancing over the edge of the world 🌌✨\n\n📍 Reine, Lofoten Islands, Norway\n\nFollow @justnature46 for daily wonder 🏔️\nSave this to manifest seeing the Northern Lights! 💫\n\n#norway #northernlights #auroraborealis #lofoten #reine #nightsky #naturelovers #peace #earthfocus #wanderlust",
        "formula": "Night Wonder & Spiritual Awe: Hypnotic emerald aurora ribbons over arctic village"
    }
]

print("=== Downloading and Re-Encoding 5 Viral-Formula Reels for @justnature46 ===")

ydl_opts_base = {
    "quiet": True,
    "no_warnings": True,
    "format": "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
    "js_runtimes": {"node": {}},
    "remote_components": ["ejs:github"],
}

ready_manifest = []

for idx, item in enumerate(VIRAL_BLUEPRINTS, 1):
    out_video = os.path.join(TARGET_DIR, item["filename"])
    thumb_path = os.path.join(TARGET_DIR, item["filename"].replace(".mp4", "_thumb.jpg"))
    raw_path = os.path.join(TARGET_DIR, f"temp_{item['id']}.mp4")
    
    print(f"\n[{idx}/5] Processing: {item['title']}")
    print(f"     Winning Formula: {item['formula']}")
    
    if not os.path.exists(out_video):
        ydl_opts = dict(ydl_opts_base)
        ydl_opts["outtmpl"] = raw_path
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            try:
                ydl.extract_info(f"https://www.youtube.com/shorts/{item['id']}", download=True)
            except Exception:
                ydl.extract_info(f"https://www.youtube.com/watch?v={item['id']}", download=True)
                
        # Probe dimensions
        probe = subprocess.run([
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=width,height", "-of", "csv=p=0", raw_path
        ], capture_output=True, text=True).stdout.strip().split(",")
        w, h = int(probe[0]), int(probe[1])
        
        if h >= w:
            vf = "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2"
        else:
            vf = "scale=-1:1920,crop=1080:1920"
            
        cmd = [
            "ffmpeg", "-y", "-i", raw_path,
            "-vf", vf,
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
            "-c:a", "aac", "-b:a", "192k",
            "-x264-params", "rc-lookahead=10:b-adapt=0:threads=2",
            out_video
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if os.path.exists(raw_path):
            os.remove(raw_path)
            
    # Thumbnail
    if not os.path.exists(thumb_path):
        subprocess.run([
            "ffmpeg", "-y", "-ss", "00:00:03", "-i", out_video,
            "-vframes", "1", "-q:v", "2", thumb_path
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        
    ready_manifest.append({
        "index": idx,
        "filename": item["filename"],
        "path": out_video,
        "thumbnail": thumb_path,
        "title": item["title"],
        "caption": item["caption"],
        "formula": item["formula"]
    })
    print(f"     [READY] Saved: {out_video}")

with open(os.path.join(TARGET_DIR, "reels_manifest.json"), "w", encoding="utf-8") as f:
    json.dump(ready_manifest, f, indent=2, ensure_ascii=False)

print("\nAll 5 Viral-Formula Reels downloaded, formatted, and ready in:")
print(TARGET_DIR)
