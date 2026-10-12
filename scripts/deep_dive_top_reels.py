import os
import sys
if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import json
import subprocess
from instagrapi import Client

os.makedirs("scratch/justnature_top_analysis", exist_ok=True)
artifact_dir = r"C:\Users\VICTUS\.gemini\antigravity\brain\bf5840ea-6324-46df-aad6-d6e9b73c7abb"

cl = Client()
cl.load_settings("config/instagram_session.json")

top_codes = ["CkDqLWTMMO6", "ClEC067s6sH", "Ck3HH3RPGqG", "Cjml8bILqNS"]

for code in top_codes:
    try:
        media_id = cl.media_id(cl.media_pk_from_code(code))
        m = cl.media_info(media_id)
        print(f"\nProcessing Top #{code}:")
        print(f"  Likes: {m.like_count} | Comments: {m.comment_count} | Views: {getattr(m, 'view_count', 0)}")
        print(f"  Caption: {m.caption_text}")
        
        target_path = os.path.join("scratch/justnature_top_analysis", f"{code}.mp4")
        if not os.path.exists(target_path):
            video_path = cl.video_download(m.pk, folder="scratch/justnature_top_analysis")
            if os.path.exists(video_path):
                os.replace(video_path, target_path)
        print(f"  Downloaded to: {target_path}")
        
        # Extract 3 frames: start (0.5s), mid (3s), end (6s)
        for sec in [1, 3, 5]:
            frame_path = os.path.join(artifact_dir, f"top_{code}_sec{sec}.jpg")
            cmd = ["ffmpeg", "-y", "-ss", f"00:00:0{sec}", "-i", target_path, "-vframes", "1", "-q:v", "2", frame_path]
            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            
        # Probe audio info
        probe_audio = ["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=codec_name,bit_rate,sample_rate", "-of", "json", target_path]
        audio_meta = subprocess.run(probe_audio, capture_output=True, text=True).stdout
        print(f"  Audio: {audio_meta.strip()}")
    except Exception as e:
        print(f"  Error on {code}: {e}")
