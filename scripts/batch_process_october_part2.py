import sys
if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import os
import json
import csv
import subprocess
import yt_dlp
from datetime import datetime

OUTPUT_DIR = r"D:\Media\shorts\just_nature"
TEMP_DIR = r"D:\Media\shorts\just_nature\temp_download"
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(TEMP_DIR, exist_ok=True)

# 13 Additional Curated Videos to cover Oct 19 to Oct 31
VIDEOS_PART2 = [
    {
        "index": 16,
        "id": "ZJVFaFxAr_Y",
        "date": "2026-10-19T18:00:00Z",
        "pillar": "Scenic Swiss Trains & Funiculars",
        "location": "Gelmerbahn, Bernese Oberland, Switzerland",
        "title": "Gelmerbahn: Europe's Steepest Open Train Ride 🎢🇨🇭",
        "slug": "gelmerbahn_steepest_open_train",
        "hook": "A 106% incline open-air roller-coaster train straight down the Swiss mountains!"
    },
    {
        "index": 17,
        "id": "ORRgEHWGHcw",
        "date": "2026-10-20T18:00:00Z",
        "pillar": "Turquoise Alpine Lakes",
        "location": "Riffelsee, Zermatt, Switzerland",
        "title": "Riffelsee: The Mirror Lake of the Matterhorn 🏔️💎",
        "slug": "riffelsee_matterhorn_mirror_lake",
        "hook": "The legendary reflection of the Matterhorn in pure crystal glacial waters."
    },
    {
        "index": 18,
        "id": "nA_Vjk4WnhU",
        "date": "2026-10-21T18:00:00Z",
        "pillar": "Fairytale Alpine Villages & Peaks",
        "location": "Grindelwald First, Switzerland",
        "title": "Grindelwald First: The Thrilling Alpine Cliff Walk 🦅🌲",
        "slug": "grindelwald_first_cliff_walk",
        "hook": "Suspended high above a 2,000-meter drop beneath the Eiger peak."
    },
    {
        "index": 19,
        "id": "rdeATR7GMa8",
        "date": "2026-10-22T18:00:00Z",
        "pillar": "Turquoise Alpine Lakes",
        "location": "Blausee Nature Park, Switzerland",
        "title": "Blausee: The Magical Crystal Clear Lake of Switzerland 🌿✨",
        "slug": "blausee_crystal_clear_lake",
        "hook": "Water so transparent you can see ancient sunken trees resting at the bottom."
    },
    {
        "index": 20,
        "id": "sowxfIpZGOM",
        "date": "2026-10-23T18:00:00Z",
        "pillar": "Turquoise Alpine Lakes",
        "location": "Seealpsee, Appenzell, Switzerland",
        "title": "Seealpsee: Switzerland's Hidden Alpine Jewel 🏔️🛶",
        "slug": "seealpsee_appenzell_hidden_jewel",
        "hook": "Tucked away in the Alpstein mountains where dairy bells echo across the water."
    },
    {
        "index": 21,
        "id": "BXnWqtZkR9Q",
        "date": "2026-10-24T18:00:00Z",
        "pillar": "Breathtaking Nature Views",
        "location": "Rhine Falls, Schaffhausen, Switzerland",
        "title": "Standing Next to Europe's Largest Waterfall! Rhine Falls 🇨🇭💦",
        "slug": "rhine_falls_largest_waterfall",
        "hook": "600,000 liters of water rushing every single second over the falls."
    },
    {
        "index": 22,
        "id": "fO4AoQGRNh8",
        "date": "2026-10-25T18:00:00Z",
        "pillar": "Turquoise Alpine Lakes & Rivers",
        "location": "Valle Verzasca, Ticino, Switzerland",
        "title": "Valle Verzasca: Switzerland's Emerald River Paradise 💚🌊",
        "slug": "valle_verzasca_emerald_river",
        "hook": "Emerald green waters carved through smooth granite rocks under a Roman stone bridge."
    },
    {
        "index": 23,
        "id": "Cgn5GUYAh00",
        "date": "2026-10-26T18:00:00Z",
        "pillar": "Fairytale Alpine Villages",
        "location": "Iseltwald, Lake Brienz, Switzerland",
        "title": "Iseltwald: The Fairytale Pier on Lake Brienz 🇨🇭🎹",
        "slug": "iseltwald_lake_brienz_pier",
        "hook": "The world-famous wooden pier looking out across crystal glacial waters."
    },
    {
        "index": 24,
        "id": "iPMajuhw4Ww",
        "date": "2026-10-27T18:00:00Z",
        "pillar": "Scenic Swiss Trains & Funiculars",
        "location": "Mount Pilatus, Lucerne, Switzerland",
        "title": "Mount Pilatus: World's Steepest Cogwheel Railway 🏔️🚆",
        "slug": "mount_pilatus_cogwheel_railway",
        "hook": "Climbing a 48% vertical incline from Lake Lucerne right to the clouds."
    },
    {
        "index": 25,
        "id": "Z15hWeRh77A",
        "date": "2026-10-28T18:00:00Z",
        "pillar": "Fairytale Alpine Villages",
        "location": "Foroglio, Bavona Valley, Switzerland",
        "title": "Foroglio: Fairytale Waterfall & Ancient Stone Chalets 🏡💦",
        "slug": "foroglio_fairytale_waterfall_chalets",
        "hook": "An ancient car-free village built from pure granite stone beneath a roaring waterfall."
    },
    {
        "index": 26,
        "id": "bRZarJoU9QA",
        "date": "2026-10-29T18:00:00Z",
        "pillar": "Fairytale Alpine Villages",
        "location": "St. Moritz, Engadin, Switzerland",
        "title": "St. Moritz: A Real-Life Winter Wonderland in the Swiss Alps ❄️🏰",
        "slug": "st_moritz_winter_wonderland",
        "hook": "Crystal alpine air, frozen lakes, and 300 days of sunshine in the high Alps."
    },
    {
        "index": 27,
        "id": "ukk9SJIhBHY",
        "date": "2026-10-30T18:00:00Z",
        "pillar": "Scenic Swiss Trains & Funiculars",
        "location": "Gornergrat Bahn, Zermatt, Switzerland",
        "title": "Gornergrat Bahn: Train Ride to the Highest Open-Air Station 🚆🏔️",
        "slug": "gornergrat_bahn_zermatt_railway",
        "hook": "Reaching 3,089 meters overlooking 29 towering 4,000-meter peaks."
    },
    {
        "index": 28,
        "id": "qTeQUzwaggE",
        "date": "2026-10-31T18:00:00Z",
        "pillar": "Breathtaking Nature Views",
        "location": "Swiss Alps Panorama, Switzerland",
        "title": "Grand Swiss Finale: Heaven on Earth 🇨🇭✨",
        "slug": "grand_swiss_finale_heaven_on_earth",
        "hook": "Wrapping up our Switzerland month with the most breathtaking view of all."
    }
]

def build_description(item):
    return (
        f"{item['title']}\n\n"
        f"{item['hook']}\n\n"
        f"📍 Location: {item['location']}\n"
        f"🏔️ Category: {item['pillar']}\n\n"
        f"Welcome to Just Nature (@Just.Nature46)! We bring you the most breathtaking landscapes, "
        f"scenic train journeys, and peaceful nature views from Switzerland and around the world.\n\n"
        f"✨ Subscribe to @Just.Nature46 for daily wanderlust & nature relaxation!\n"
        f"❤️ Like, save, and share this with someone who needs to see this view!\n\n"
        f"#switzerland #nature #travel #swissalps #shorts #lauterbrunnen #trainview #lakethun "
        f"#matterhorn #zermatt #wanderlust #landscape #4knature #gelmerbahn #blausee"
    )

def main():
    print("=== Processing 13 Additional Shorts to Complete October (Oct 19 - Oct 31) ===")
    
    ydl_opts_base = {
        "quiet": True,
        "no_warnings": True,
        "format": "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
        "js_runtimes": {"node": {}},
        "remote_components": ["ejs:github"],
    }
    
    # Load existing manifest, queue, csv
    manifest_path = os.path.join(OUTPUT_DIR, "manifest.json")
    queue_path = os.path.join(OUTPUT_DIR, "upload_queue.json")
    csv_path = os.path.join(OUTPUT_DIR, "schedule.csv")
    
    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)
    with open(queue_path, "r", encoding="utf-8") as f:
        upload_queue = json.load(f)
        
    csv_rows = []
    if os.path.exists(csv_path):
        with open(csv_path, "r", encoding="utf-8-sig") as f:
            reader = csv.reader(f)
            csv_rows = list(reader)
    if not csv_rows:
        csv_rows = [["Scheduled Time (ISO)", "Filename", "Title", "Description", "Tags"]]

    for idx, v in enumerate(VIDEOS_PART2, 16):
        vid_id = v["id"]
        slug = f"just_nature_{idx:02d}_{v['slug']}"
        raw_download_path = os.path.join(TEMP_DIR, f"{slug}_raw.mp4")
        final_video_path = os.path.join(OUTPUT_DIR, f"{slug}.mp4")
        thumb_path = os.path.join(OUTPUT_DIR, f"{slug}_thumb.jpg")
        
        print(f"\n[{idx:02d}/28] Processing: {v['title']}")
        
        # 1. Download source if needed
        if not os.path.exists(final_video_path):
            if not os.path.exists(raw_download_path):
                print(f"  -> Downloading {v['id']}...")
                ydl_opts = dict(ydl_opts_base)
                ydl_opts["outtmpl"] = raw_download_path
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    ydl.extract_info(f"https://www.youtube.com/shorts/{vid_id}", download=True)
            
            # 2. Check dimensions via ffprobe
            probe_cmd = [
                "ffprobe", "-v", "error", "-select_streams", "v:0",
                "-show_entries", "stream=width,height,duration", "-of", "csv=p=0",
                raw_download_path
            ]
            probe_res = subprocess.run(probe_cmd, capture_output=True, text=True).stdout.strip().split(",")
            w = int(probe_res[0])
            h = int(probe_res[1])
            print(f"  -> Raw dimensions: {w}x{h}")
            
            # 3. Format into pristine 1080x1920 vertical video
            if h >= w:
                vf = "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2"
            else:
                vf = "scale=-1:1920,crop=1080:1920"
                
            print(f"  -> Formatting to vertical 1080x1920...")
            ffmpeg_cmd = [
                "ffmpeg", "-y", "-i", raw_download_path,
                "-vf", vf,
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                "-c:a", "aac", "-b:a", "192k",
                "-x264-params", "rc-lookahead=10:b-adapt=0:threads=2",
                final_video_path
            ]
            subprocess.run(ffmpeg_cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            
            try:
                os.remove(raw_download_path)
            except Exception:
                pass
        else:
            print(f"  -> Final video already exists at {final_video_path}")
            
        # 4. Generate high-res cover thumbnail
        if not os.path.exists(thumb_path):
            thumb_cmd = [
                "ffmpeg", "-y", "-ss", "00:00:03", "-i", final_video_path,
                "-vframes", "1", "-q:v", "2", thumb_path
            ]
            subprocess.run(thumb_cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            
        # 5. Metadata
        sched_iso = v["date"]
        desc = build_description(v)
        tags = [
            "switzerland", "swissalps", "nature", "travel", "shorts", "viralshorts",
            "wanderlust", "trainview", "lakethun", "lakebrienz", "lauterbrunnen",
            "matterhorn", "zermatt", "gelmerbahn", "blausee", "landscape"
        ]
        
        item_meta = {
            "index": idx,
            "filename": f"{slug}.mp4",
            "filepath": final_video_path,
            "thumbnail": thumb_path,
            "title": v["title"],
            "pillar": v["pillar"],
            "location": v["location"],
            "hook": v["hook"],
            "description": desc,
            "tags": tags,
            "scheduled_time": sched_iso,
            "source_id": vid_id,
            "source_url": f"https://www.youtube.com/shorts/{vid_id}"
        }
        
        manifest.append(item_meta)
        upload_queue.append(item_meta)
        csv_rows.append([sched_iso, f"{slug}.mp4", v["title"], desc, ", ".join(tags)])
        print(f"  -> Scheduled for: {sched_iso} | Cover thumbnail generated")

    try:
        os.rmdir(TEMP_DIR)
    except Exception:
        pass

    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
        
    with open(queue_path, "w", encoding="utf-8") as f:
        json.dump(upload_queue, f, indent=2, ensure_ascii=False)
        
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerows(csv_rows)
        
    print(f"\nAll 28 shorts for October (Oct 4 - Oct 31) are fully packaged!")

if __name__ == "__main__":
    main()
