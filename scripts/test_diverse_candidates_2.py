import yt_dlp, subprocess
from pathlib import Path

out_dir = Path("scratch/diverse_candidates_2")
out_dir.mkdir(parents=True, exist_ok=True)
art_dir = Path(r"C:\Users\VICTUS\.gemini\antigravity\brain\bf5840ea-6324-46df-aad6-d6e9b73c7abb\diverse_test_2")
art_dir.mkdir(parents=True, exist_ok=True)

candidates = [
    ('Lg8x-1y8KwI', 'swiss_countryside_stroll'),
    ('lMmB_scXeCU', 'mountain_hiking_recharging'),
    ('a_S-UffojY8', 'swiss_village_walk'),
    ('Q0M0yGEpUz8', 'ticino_stone_village'),
    ('99wMyVtuW7s', 'cabin_in_woods'),
    ('wtluEwUKCLg', 'norway_waterfall_ground')
]

ydl_opts_base = {
    'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
    'quiet': True
}

for vid_id, label in candidates:
    out_file = out_dir / f"{label}_{vid_id}.mp4"
    if not out_file.exists():
        url = f"https://www.youtube.com/shorts/{vid_id}"
        ydl_opts = dict(ydl_opts_base)
        ydl_opts['outtmpl'] = str(out_file)
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.extract_info(url, download=True)
            print(f"Downloaded {label}: {out_file.stat().st_size / (1024*1024):.2f} MB")
        except Exception as e:
            print(f"Error {label}: {e}")
            continue

    frame = art_dir / f"{label}_sample.jpg"
    subprocess.run(['ffmpeg', '-y', '-ss', '00:00:02', '-i', str(out_file), '-vframes', '1', '-q:v', '2', str(frame)], capture_output=True)
    print(f"Saved {frame.name}")
