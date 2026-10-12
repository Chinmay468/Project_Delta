import os
import sys
if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import json
import subprocess
from instagrapi import Client

os.makedirs("scratch/justnature_samples", exist_ok=True)
artifact_dir = r"C:\Users\VICTUS\.gemini\antigravity\brain\bf5840ea-6324-46df-aad6-d6e9b73c7abb"

cl = Client()
cl.load_settings("config/instagram_session.json")

# Top target shortcodes to inspect
target_codes = ["CkDqLWTMMO6", "Cpz_S7Bro-A", "Cpo6XhztC7U", "Cpmk8bDAn3P", "Cp2tihesK1U"]

for code in target_codes:
    try:
        media_id = cl.media_id(cl.media_pk_from_code(code))
        m = cl.media_info(media_id)
        print(f"\nProcessing {code}:")
        print(f"  Caption: {(m.caption_text or '')[:80]}")
        print(f"  Likes: {m.like_count}")
        
        # Download video
        target_path = os.path.join("scratch/justnature_samples", f"{code}.mp4")
        if not os.path.exists(target_path):
            video_path = cl.video_download(m.pk, folder="scratch/justnature_samples")
            # rename to code.mp4
            if os.path.exists(video_path):
                os.replace(video_path, target_path)
        print(f"  Downloaded: {target_path}")
        
        # Extract a middle frame to artifact dir
        frame_path = os.path.join(artifact_dir, f"ig_sample_{code}.jpg")
        cmd = [
            "ffmpeg", "-y", "-ss", "00:00:02", "-i", target_path,
            "-vframes", "1", "-q:v", "2", frame_path
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f"  Saved frame: {frame_path}")
    except Exception as e:
        print(f"  Error on {code}: {e}")
