import sys
if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import os
import json
import csv
import subprocess
import yt_dlp
from datetime import datetime, timedelta

# Output directories
OUTPUT_DIR = r"D:\Media\shorts\just_nature"
TEMP_DIR = r"D:\Media\shorts\just_nature\temp_download"
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(TEMP_DIR, exist_ok=True)

# 15 Curated Videos matching Just Nature (@Just.Nature46) aesthetic
VIDEOS = [
    {
        "index": 1,
        "id": "amce8L8GNYY",
        "pillar": "Scenic Swiss Trains",
        "location": "Luzern–Interlaken Express, Switzerland",
        "title": "Luzern–Interlaken Express: Winter Wonderland Train Ride 🚆❄️",
        "slug": "luzern_interlaken_winter_express",
        "hook": "The most peaceful winter train ride in the world."
    },
    {
        "index": 2,
        "id": "RAgqnBwxE_Y",
        "pillar": "Scenic Swiss Trains",
        "location": "Lake Brienz & Interlaken, Switzerland",
        "title": "Postcard View: Swiss Train Curving Beside Turquoise Lake Brienz 🇨🇭🚂",
        "slug": "swiss_train_curving_lake_brienz",
        "hook": "This train ride feels like stepping straight into a postcard."
    },
    {
        "index": 3,
        "id": "XUwhf7rzDTE",
        "pillar": "Scenic Swiss Trains",
        "location": "Glacier Express, Swiss Alps",
        "title": "Glacier Express: The Slowest Express Train in the World 🏔️🚆",
        "slug": "glacier_express_swiss_alps",
        "hook": "8 hours through 91 tunnels and 291 bridges in the Swiss Alps."
    },
    {
        "index": 4,
        "id": "GKWvzcUVeYk",
        "pillar": "Scenic Swiss Trains",
        "location": "Bernina Express, Graubünden, Switzerland",
        "title": "The Bernina Express: UNESCO World Heritage Train Ride 🇨🇭✨",
        "slug": "bernina_express_panoramic_ride",
        "hook": "From snow glaciers to Italian palms on one single train track."
    },
    {
        "index": 5,
        "id": "zWoRT5fqDlM",
        "pillar": "Scenic Swiss Trains",
        "location": "GoldenPass Panoramic Line, Switzerland",
        "title": "GoldenPass Express: Panoramic Swiss Mountain Views 🌄🚆",
        "slug": "goldenpass_panoramic_express",
        "hook": "Unbroken panoramic windows looking out over alpine peaks."
    },
    {
        "index": 6,
        "id": "zIDDznBxw1M",
        "pillar": "Turquoise Alpine Lakes",
        "location": "Lake Thun (Thunersee), Switzerland",
        "title": "Lake Thun, Switzerland — This view looks unreal in person 🌊🏔️",
        "slug": "lake_thun_unreal_view",
        "hook": "Can you believe water can actually look this blue?"
    },
    {
        "index": 7,
        "id": "BQorKJlMAFI",
        "pillar": "Turquoise Alpine Lakes",
        "location": "Lake Thun & Interlaken, Switzerland",
        "title": "Sparkling Lake Thun: Switzerland's Alpine Paradise 🇨🇭💎",
        "slug": "sparkling_lake_thun_paradise",
        "hook": "Crystal glacial waters surrounded by towering mountain peaks."
    },
    {
        "index": 8,
        "id": "nMqHJOkMdXs",
        "pillar": "Turquoise Alpine Lakes",
        "location": "Giessbach Falls, Lake Brienz, Switzerland",
        "title": "Giessbach Waterfalls Cascading into Lake Brienz 💦🏔️",
        "slug": "giessbach_falls_lake_brienz",
        "hook": "14 cascading waterfall stages plunging straight into turquoise glacial waters."
    },
    {
        "index": 9,
        "id": "1NIafKZ4v8U",
        "pillar": "Turquoise Alpine Lakes",
        "location": "Lake Brienz (Brienzersee), Switzerland",
        "title": "Boat Ride on Lake Brienz: Pure Glacial Magic 🚤🇨🇭",
        "slug": "lake_brienz_boat_ride",
        "hook": "Gliding across Switzerland's purest turquoise glacial lake."
    },
    {
        "index": 10,
        "id": "s5gSW5fj54k",
        "pillar": "Turquoise Alpine Lakes",
        "location": "Oeschinensee, Kandersteg, Switzerland",
        "title": "Oeschinensee: Hidden Alpine Mirror Lake in the Swiss Alps 🏔️✨",
        "slug": "oeschinensee_hidden_mirror_lake",
        "hook": "A hidden alpine lake locked inside towering 3,000-meter cliffs."
    },
    {
        "index": 11,
        "id": "jueasjrjENA",
        "pillar": "Fairytale Alpine Villages",
        "location": "Lauterbrunnen Valley, Switzerland",
        "title": "Lauterbrunnen: The Valley of 72 Waterfalls 🏡💦",
        "slug": "lauterbrunnen_valley_waterfalls",
        "hook": "The real-world fairytale village that inspired Rivendell."
    },
    {
        "index": 12,
        "id": "WzisqNbuSVQ",
        "pillar": "Fairytale Alpine Villages",
        "location": "Lauterbrunnen, Switzerland",
        "title": "Can wake up anytime for this view in Lauterbrunnen 🏔️🇨🇭",
        "slug": "lauterbrunnen_wake_up_view",
        "hook": "Waking up to Staubbach Falls right outside your wooden chalet window."
    },
    {
        "index": 13,
        "id": "0w_72hBcTeo",
        "pillar": "Fairytale Alpine Villages",
        "location": "Lauterbrunnen & Sprutz Falls, Switzerland",
        "title": "Lauterbrunnen Aerial View: Switzerland's Most Beautiful Valley 🌲🦅",
        "slug": "lauterbrunnen_aerial_drone",
        "hook": "Gliding above lush green pastures and cascading alpine falls."
    },
    {
        "index": 14,
        "id": "yK5laHg2yik",
        "pillar": "Fairytale Alpine Villages",
        "location": "Zermatt & The Matterhorn, Switzerland",
        "title": "Zermatt: Sunrise on the Iconic Matterhorn Peak 🏔️🌅",
        "slug": "zermatt_matterhorn_sunrise",
        "hook": "Switzerland's most famous pyramid mountain touching the sky."
    },
    {
        "index": 15,
        "id": "Xy6avZFIg2U",
        "pillar": "Fairytale Alpine Villages",
        "location": "Wengen, Bernese Oberland, Switzerland",
        "title": "Wengen: Car-Free Fairytale Village High Above the Clouds ☁️🇨🇭",
        "slug": "wengen_fairytale_alpine_village",
        "hook": "Perched on a sun terrace 400 meters above the Lauterbrunnen valley."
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
        f"#matterhorn #zermatt #scenicview #wanderlust #landscape #4knature"
    )

def main():
    print(f"=== Starting batch packaging of 15 Just Nature shorts ===")
    start_date = datetime(2026, 10, 4, 18, 0, 0) # Tomorrow 6:00 PM
    
    ydl_opts_base = {
        "quiet": True,
        "no_warnings": True,
        "format": "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
        "js_runtimes": {"node": {}},
        "remote_components": ["ejs:github"],
    }
    
    manifest = []
    upload_queue = []
    csv_rows = [["Scheduled Time (ISO)", "Filename", "Title", "Description", "Tags"]]
    
    for idx, v in enumerate(VIDEOS, 1):
        vid_id = v["id"]
        slug = f"just_nature_{idx:02d}_{v['slug']}"
        raw_download_path = os.path.join(TEMP_DIR, f"{slug}_raw.mp4")
        final_video_path = os.path.join(OUTPUT_DIR, f"{slug}.mp4")
        thumb_path = os.path.join(OUTPUT_DIR, f"{slug}_thumb.jpg")
        
        print(f"\n[{idx:02d}/15] Processing: {v['title']}")
        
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
                # Already vertical or square: scale to 1080:1920 with padding if needed
                vf = "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2"
            else:
                # Horizontal: full-bleed center crop to 1080x1920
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
            
            # Clean temp raw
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
            
        # 5. Metadata calculation
        scheduled_dt = start_date + timedelta(days=idx-1)
        sched_iso = scheduled_dt.isoformat() + "Z"
        desc = build_description(v)
        tags = [
            "switzerland", "swissalps", "nature", "travel", "shorts", "viralshorts",
            "wanderlust", "trainview", "lakethun", "lakebrienz", "lauterbrunnen",
            "matterhorn", "zermatt", "glacierexpress", "landscape"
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

    # Clean temp folder
    try:
        os.rmdir(TEMP_DIR)
    except Exception:
        pass

    # Save manifest.json
    manifest_path = os.path.join(OUTPUT_DIR, "manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
        
    # Save upload_queue.json
    queue_path = os.path.join(OUTPUT_DIR, "upload_queue.json")
    with open(queue_path, "w", encoding="utf-8") as f:
        json.dump(upload_queue, f, indent=2, ensure_ascii=False)
        
    # Save schedule.csv
    csv_path = os.path.join(OUTPUT_DIR, "schedule.csv")
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerows(csv_rows)
        
    print(f"\nAll 15 shorts packaged successfully!")
    print(f"Manifest: {manifest_path}")
    print(f"Queue:    {queue_path}")
    print(f"CSV:      {csv_path}")

if __name__ == "__main__":
    main()
