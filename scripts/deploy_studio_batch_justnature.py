import shutil
import subprocess
import json
from pathlib import Path

target_dir = Path(r"D:\Media\shorts\justnature_instagram_ready")
target_dir.mkdir(parents=True, exist_ok=True)

src_files = [
    (
        Path("scratch/reference_analysis/ref_alex_kassner.mp4"),
        "01_senja_where_old_gods_walked_norway.mp4",
        "Where the old gods walked ~",
        """Where the old gods walked ~ 🇳🇴🏔️

Standing among the ancient giants of Senja. Raw, untamed, and timeless.

📍 Senja, Northern Norway
🎥 Video by @alex.kassner

✨ Follow @justnature46 for daily cinematic escapes into the wild.
📌 Save this reel for your Nordic bucket list.

#senja #norway #visitnorway #earthfocus #visualambassadors #moodygrams #artofvisuals #norwaytravel #folkscenery #beautifuldestinations"""
    ),
    (
        Path("scratch/alex_kassner_shorts/lofoten_winter_G77jsrkqJyQ.mp4"),
        "02_lofoten_arctic_spire_winter_norway.mp4",
        "Winter at the edge of the Arctic",
        """Winter at the edge of the Arctic ❄️🏔️

When the morning light hits the frosted spires of Lofoten, it feels like another planet entirely.

📍 Lofoten Islands, Norway
🎥 Video by @alex.kassner

✨ Follow @justnature46 for daily moments of wonder.

#lofoten #norway #arctic #winterwonderland #mountainlovers #visitnorway #earthpix #roamtheplanet #naturelovers #cinematic"""
    ),
    (
        Path("scratch/alex_kassner_shorts/old_gods_calling_Mpg5GvFI-fM.mp4"),
        "03_vestrahorn_old_gods_black_sand.mp4",
        "The old gods are calling",
        """The old gods are calling 🌊🖤

Black volcanic sands meeting the endless roar of the North Atlantic under the watchful gaze of the stone monoliths.

📍 Vestrahorn, Iceland
🎥 Video by @alex.kassner

✨ Follow @justnature46 for the world’s most cinematic wilderness.

#vestrahorn #iceland #mysticnature #blackbeach #moodygrams #earthfocus #djimavic3cine #landscapephotography #naturelovers #cinematicvideo"""
    ),
    (
        Path("scratch/alex_kassner_shorts/epic_ireland_I5T-2_kPjVQ.mp4"),
        "04_benbulbin_emerald_cliff_wall.mp4",
        "Carved by legends and time",
        """Carved by legends and time 🌿⛰️

A colossal sheer cliff rising straight out of the emerald plains into the golden hour sky.

📍 Benbulbin, Ireland
🎥 Video by @alex.kassner

✨ Follow @justnature46 for daily jaw-dropping landscape journeys.

#benbulbin #ireland #wildatlanticway #irelandtravel #earthpix #visualambassadors #moodyapertures #dronelife #naturephotography #scenicview"""
    ),
    (
        Path("scratch/alex_kassner_shorts/scenic_ireland_1PzAaND1YUk.mp4"),
        "05_mystic_spire_shadow_ridge.mp4",
        "Guardians of the mystic North",
        """Guardians of the mystic North ⛰️✨

Untouched stone needles standing silent against the rushing mist.

🎥 Video by @alex.kassner

✨ Follow @justnature46 for daily cinematic nature.

#sceniclandscapes #mountains #earthfocus #moodygrams #visualsoflife #cinematicdrone #naturetherapy #wanderlust #landscape"""
    )
]

manifest = []

for idx, (src, dst_name, title, caption) in enumerate(src_files, 1):
    dst_path = target_dir / dst_name
    shutil.copy2(src, dst_path)
    
    thumb_path = target_dir / dst_name.replace(".mp4", "_thumb.jpg")
    subprocess.run(["ffmpeg", "-y", "-ss", "00:00:02", "-i", str(dst_path), "-vframes", "1", "-q:v", "2", str(thumb_path)], capture_output=True)
    
    res = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration,size", "-of", "json", str(dst_path)], capture_output=True, text=True)
    data = json.loads(res.stdout) if res.stdout else {}
    dur = float(data.get("format", {}).get("duration", 0.0))
    sz = int(data.get("format", {}).get("size", 0))
    
    item = {
        "index": idx,
        "filename": dst_name,
        "title": title,
        "caption": caption,
        "duration_seconds": round(dur, 2),
        "size_mb": round(sz / (1024 * 1024), 2),
        "resolution": "1080x1920",
        "aspect_ratio": "9:16",
        "style": "Nordic & Celtic Moody Cinematic Drone",
        "creator": "@alex.kassner",
        "local_path": str(dst_path),
        "thumbnail_path": str(thumb_path)
    }
    manifest.append(item)
    print(f"[{idx}/5] Ready: {dst_name} ({item['size_mb']} MB, {dur:.1f}s)")

with open(target_dir / "reels_manifest.json", "w", encoding="utf-8") as f:
    json.dump(manifest, f, indent=2, ensure_ascii=False)

print("\nManifest successfully saved to D:\\Media\\shorts\\justnature_instagram_ready\\reels_manifest.json")
