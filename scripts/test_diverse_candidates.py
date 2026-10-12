import yt_dlp, subprocess
from pathlib import Path

out_dir = Path("scratch/diverse_candidates")
out_dir.mkdir(parents=True, exist_ok=True)
art_dir = Path(r"C:\Users\VICTUS\.gemini\antigravity\brain\bf5840ea-6324-46df-aad6-d6e9b73c7abb\diverse_test")
art_dir.mkdir(parents=True, exist_ok=True)

candidates = [
    ('4ZJylR66jj4', 'giulio_stone_bridge_verzasca', 'Ponte dei Salti Roman bridge, crystal emerald river'),
    ('9A_aV9Whok8', 'giulio_autumn_lake_shore', 'Quiet alpine lake shore, autumn colors'),
    ('wuEdQuw3K60', 'giulio_hiking_trail_pov', 'Mountain hiking trail POV'),
    ('A8mjqeSB1E0', 'visitnorway_hiking_trail_boots', 'Hiking footsteps and trail POV in Norway'),
    ('rVKYA9ytOb8', 'ronald_silent_mirror_lake', 'Silent morning lake shore reflection'),
    ('qimCOCWtbCw', 'giulio_scenic_train_window', 'Panoramic train window through snowy Alps'),
    ('44OQf7-2gBA', 'giulio_lake_lucerne_bench', 'Wooden bench viewpoint over Lake Lucerne')
]

ydl_opts_base = {
    'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
    'quiet': True
}

for vid_id, label, desc in candidates:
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

    # Extract 2 frames: ss 2s and ss 5s
    for ss, pos in [('00:00:02', 'f1'), ('00:00:05', 'f2')]:
        frame = art_dir / f"{label}_{pos}.jpg"
        subprocess.run(['ffmpeg', '-y', '-ss', ss, '-i', str(out_file), '-vframes', '1', '-q:v', '2', str(frame)], capture_output=True)
        print(f"Saved {frame.name}")
