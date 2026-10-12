import sys
if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import os
import json
import csv
import subprocess

OUTPUT_DIR = r"D:\Media\shorts\just_nature"

REPLACEMENTS = [
    {
        "filename": "just_nature_07_glacier_express_landwasser_viaduct.mp4",
        "thumb": "just_nature_07_glacier_express_landwasser_viaduct_thumb.jpg",
        "raw": r"C:\Users\VICTUS\.gemini\antigravity\brain\bf5840ea-6324-46df-aad6-d6e9b73c7abb\scratch\glacier_express_landwasser_viaduct.mp4",
        "id": "RpT-NaxUoFk",
        "scheduled_time": "2026-10-10T18:00:00Z",
        "title": "Glacier Express Crossing the Snowy Landwasser Viaduct 🇨🇭❄️",
        "location": "Landwasser Viaduct, Graubünden, Switzerland",
        "pillar": "Scenic Swiss Trains",
        "hook": "The world-famous red train gliding across 65-meter stone arches into the mountain tunnel."
    },
    {
        "filename": "just_nature_08_valle_verzasca_emerald_paradise.mp4",
        "thumb": "just_nature_08_valle_verzasca_emerald_paradise_thumb.jpg",
        "raw": r"C:\Users\VICTUS\.gemini\antigravity\brain\bf5840ea-6324-46df-aad6-d6e9b73c7abb\scratch\valle_verzasca_emerald.mp4",
        "id": "fO4AoQGRNh8",
        "scheduled_time": "2026-10-11T18:00:00Z",
        "title": "Valle Verzasca: Switzerland's Crystal Emerald Paradise 💚🌊",
        "location": "Lavertezzo, Valle Verzasca, Switzerland",
        "pillar": "Turquoise Alpine Waters",
        "hook": "Water so transparent and emerald green you can count every pebble on the riverbed."
    }
]

def build_desc(item):
    return (
        f"{item['title']}\n\n"
        f"{item['hook']}\n\n"
        f"📍 Location: {item['location']}\n"
        f"🏔️ Category: {item['pillar']}\n\n"
        f"Welcome to Just Nature (@Just.Nature46)! We bring you the most breathtaking landscapes, "
        f"scenic train journeys, and peaceful nature views from Switzerland and around the world.\n\n"
        f"✨ Subscribe to @Just.Nature46 for daily wanderlust & nature relaxation!\n"
        f"❤️ Like, save, and share this with someone who needs to see this view!\n\n"
        f"#switzerland #nature #travel #swissalps #shorts #glacierexpress #landwasser #valleverzasca "
        f"#lavertezzo #wanderlust #landscape #4knature #emeraldwater"
    )

print("Formatting replacements into full-bleed 1080x1920 vertical shorts...")

for item in REPLACEMENTS:
    final_video = os.path.join(OUTPUT_DIR, item["filename"])
    thumb_path = os.path.join(OUTPUT_DIR, item["thumb"])
    raw_path = item["raw"]
    
    # ffprobe dimensions
    probe_cmd = [
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height", "-of", "csv=p=0",
        raw_path
    ]
    w, h = map(int, subprocess.run(probe_cmd, capture_output=True, text=True).stdout.strip().split(","))
    
    if h >= w:
        vf = "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2"
    else:
        vf = "scale=-1:1920,crop=1080:1920"
        
    ffmpeg_cmd = [
        "ffmpeg", "-y", "-i", raw_path,
        "-vf", vf,
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-c:a", "aac", "-b:a", "192k",
        "-x264-params", "rc-lookahead=10:b-adapt=0:threads=2",
        final_video
    ]
    subprocess.run(ffmpeg_cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
    # Extract thumbnail
    thumb_cmd = [
        "ffmpeg", "-y", "-ss", "00:00:03", "-i", final_video,
        "-vframes", "1", "-q:v", "2", thumb_path
    ]
    subprocess.run(thumb_cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"[OK] Generated: {item['filename']} + thumbnail")

# Now update manifest.json, upload_queue.json, and schedule.csv
manifest_path = os.path.join(OUTPUT_DIR, "manifest.json")
queue_path = os.path.join(OUTPUT_DIR, "upload_queue.json")
csv_path = os.path.join(OUTPUT_DIR, "schedule.csv")

with open(manifest_path, "r", encoding="utf-8") as f:
    manifest = json.load(f)
with open(queue_path, "r", encoding="utf-8") as f:
    queue = json.load(f)

# Insert the two items at positions for Oct 10 and Oct 11
tags = [
    "switzerland", "swissalps", "nature", "travel", "shorts", "viralshorts",
    "wanderlust", "trainview", "glacierexpress", "landwasser", "valleverzasca",
    "lavertezzo", "landscape"
]

new_entries = []
for it in REPLACEMENTS:
    entry = {
        "filename": it["filename"],
        "filepath": os.path.join(OUTPUT_DIR, it["filename"]),
        "thumbnail": os.path.join(OUTPUT_DIR, it["thumb"]),
        "title": it["title"],
        "pillar": it["pillar"],
        "location": it["location"],
        "hook": it["hook"],
        "description": build_desc(it),
        "tags": tags,
        "scheduled_time": it["scheduled_time"],
        "source_id": it["id"],
        "source_url": f"https://www.youtube.com/shorts/{it['id']}"
    }
    new_entries.append(entry)

# Insert into queue and manifest sorted by scheduled_time
all_queue = [q for q in queue if q["scheduled_time"] not in ["2026-10-10T18:00:00Z", "2026-10-11T18:00:00Z"]]
all_queue.extend(new_entries)
all_queue.sort(key=lambda x: x["scheduled_time"])

all_manifest = [m for m in manifest if m["scheduled_time"] not in ["2026-10-10T18:00:00Z", "2026-10-11T18:00:00Z"]]
all_manifest.extend(new_entries)
all_manifest.sort(key=lambda x: x["scheduled_time"])

with open(queue_path, "w", encoding="utf-8") as f:
    json.dump(all_queue, f, indent=2, ensure_ascii=False)
with open(manifest_path, "w", encoding="utf-8") as f:
    json.dump(all_manifest, f, indent=2, ensure_ascii=False)

csv_rows = [["Scheduled Time (ISO)", "Filename", "Title", "Description", "Tags"]]
for item in all_queue:
    csv_rows.append([
        item["scheduled_time"],
        item["filename"],
        item["title"],
        item["description"],
        ", ".join(item["tags"])
    ])

with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.writer(f)
    writer.writerows(csv_rows)

print("\nUpdated manifest, queue, and schedule.csv successfully!")
