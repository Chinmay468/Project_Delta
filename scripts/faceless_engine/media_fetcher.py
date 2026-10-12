"""
Media & B-Roll Fetcher
======================
Retrieves high-resolution vertical 9:16 stock video clips.
Sources:
1. Pexels API (Free API key, portrait orientation)
2. Pixabay API
3. Local Asset Bank (assets/broll/)
4. Procedural Cinematic Fallback Engine (generates smooth ambient motion loops via FFmpeg)
"""

import os
import re
import random
import subprocess
from pathlib import Path
from typing import List, Dict, Any
import requests
from .config import PEXELS_API_KEY, PIXABAY_API_KEY, BROLL_DIR, TEMP_DIR, VIDEO_WIDTH, VIDEO_HEIGHT, VIDEO_FPS, IS_KIDS


def _search_pexels(query: str, count: int = 1) -> List[str]:
    """Queries Pexels for vertical HD stock videos."""
    if not PEXELS_API_KEY:
        return []
    try:
        url = f"https://api.pexels.com/videos/search?query={requests.utils.quote(query)}&orientation=portrait&per_page={count}"
        headers = {"Authorization": PEXELS_API_KEY}
        resp = requests.get(url, headers=headers, timeout=15)
        if resp.status_code == 200:
            data = resp.json()
            video_urls = []
            for item in data.get("videos", []):
                # Pick 1080x1920 or highest portrait file
                files = item.get("video_files", [])
                hd_portrait = [f["link"] for f in files if f.get("width") and f.get("height") and f["height"] > f["width"]]
                if hd_portrait:
                    video_urls.append(hd_portrait[0])
                elif files:
                    video_urls.append(files[0]["link"])
            return video_urls
    except Exception as e:
        print(f"[B-ROLL] Pexels search error: {e}")
    return []


# Curated visual keyword mapper to guarantee 100% cinematic, high-aesthetic B-roll clips
AESTHETIC_QUERY_MAP = {
    "money": "counting hundred dollar bills cash",
    "wealth": "luxury penthouse night view",
    "cash": "stack of dollar bills cash",
    "gold": "gold bullion bars shiny vault",
    "vault": "bank vault door opening dark",
    "bank": "grand financial district architecture",
    "stocks": "stock market candle chart green",
    "chart": "digital financial stock graph",
    "trading": "crypto stock trading screen chart",
    "rich": "luxury supercar night drive",
    "car": "black luxury sports car speed",
    "mansion": "modern luxury villa architecture",
    "business": "executive boardroom skyscraper view",
    "chess": "chess king queen strategy move",
    "time": "hourglass sand running dark",
    "clock": "ticking luxury watch wrist",
    "brain": "dark futuristic neural network glow",
    "psychology": "dramatic silhouette reflection dark",
    "city": "cinematic city skyline night neon",
    "thief": "dark hooded figure alley shadow",
    "alarm": "red glowing neon warning light",
    "danger": "stormy dark cloud lightning sky",
    "fire": "burning money dollar bill flame",
    "burn": "burning dollar cash fire dark"
}

KIDS_AESTHETIC_QUERY_MAP = {
    "rabbit": "cute cartoon rabbit animation",
    "bunny": "cute cartoon bunny rabbit",
    "turtle": "cute cartoon turtle nature",
    "tortoise": "cute turtle cartoon nature",
    "elephant": "cute cartoon elephant animal",
    "lion": "cute lion cub cartoon",
    "bird": "cute cartoon bird flying",
    "ant": "cute little ant cartoon insect",
    "mouse": "cute cartoon mouse cheese",
    "forest": "colorful cartoon forest meadow nature",
    "meadow": "sunny cartoon meadow colorful flowers",
    "garden": "beautiful cartoon garden flowers",
    "animal": "cute cartoon animals friendship",
    "friends": "cute cartoon animals playing together",
    "carrot": "cartoon vegetables garden nature",
    "rainbow": "colorful rainbow sky cartoon clouds",
    "sun": "smiling happy cartoon sun sunny day",
    "pond": "cute cartoon pond duck water",
    "tree": "cute cartoon green tree nature",
    "star": "cute shining stars night sky cartoon"
}


def _map_to_aesthetic_query(raw_query: str) -> str:
    """Translates raw AI keywords into high-end curated search queries."""
    clean_q = raw_query.lower()
    if IS_KIDS:
        for key, mapped in KIDS_AESTHETIC_QUERY_MAP.items():
            if key in clean_q:
                return mapped
        return f"{raw_query} cute cartoon animation"

    for key, mapped in AESTHETIC_QUERY_MAP.items():
        if key in clean_q:
            return mapped
    return f"{raw_query} luxury cinematic"


def _search_pixabay(query: str, count: int = 1) -> List[str]:
    """Queries Pixabay for video clips with smart aesthetic keyword mapping."""
    if not PIXABAY_API_KEY:
        return []

    # Map query to high-aesthetic search terms
    aesthetic_query = _map_to_aesthetic_query(query)
    
    if IS_KIDS:
        candidate_queries = [
            aesthetic_query,
            query,
            "cute cartoon animals animation",
            "colorful cartoon meadow nature",
            "cute cartoon forest",
            "happy cartoon character"
        ]
    else:
        candidate_queries = [
            aesthetic_query,
            query,
            "luxury cash money",
            "stock market chart",
            "gold vault luxury",
            "dark aesthetic city night"
        ]

    headers = {"User-Agent": "Mozilla/5.0"}
    for q_term in candidate_queries:
        try:
            url = f"https://pixabay.com/api/videos/?key={PIXABAY_API_KEY}&q={requests.utils.quote(q_term)}&per_page=10"
            resp = requests.get(url, headers=headers, timeout=12)
            if resp.status_code == 200:
                hits = resp.json().get("hits", [])
                urls = []
                for item in hits:
                    vids = item.get("videos", {})
                    cand = vids.get("large", {}).get("url") or vids.get("medium", {}).get("url")
                    if cand:
                        urls.append(cand)
                if urls:
                    # Pick a random hit from top 5 for variety
                    selected = random.sample(urls, min(count, len(urls)))
                    return selected
        except Exception as e:
            print(f"[B-ROLL] Pixabay search error for '{q_term}': {e}")

    return []


def _download_video(url: str, output_path: Path) -> bool:
    """Downloads remote MP4 video to local disk."""
    try:
        r = requests.get(url, stream=True, timeout=30)
        if r.status_code == 200:
            with open(output_path, "wb") as f:
                for chunk in r.iter_content(chunk_size=1024*1024):
                    if chunk:
                        f.write(chunk)
            return True
    except Exception as e:
        print(f"[B-ROLL] Download error ({url}): {e}")
    return False


def _generate_cinematic_fallback(output_path: Path, duration: float = 6.0, theme_seed: int = 1):
    """
    Generates a dark, luxurious cinematic vertical motion background using FFmpeg.
    Ensures the pipeline is 100% resilient even with zero external API keys.
    """
    if IS_KIDS:
        colors = [
            ("0x38bdf8", "0x6ee7b7"),  # Sky blue & mint green
            ("0xfbbf24", "0xf472b6"),  # Sunny yellow & candy pink
            ("0xa78bfa", "0x38bdf8"),  # Soft lavender & bright sky
            ("0x34d399", "0xfde047")   # Meadow green & sunshine
        ]
    else:
        colors = [
            ("0x0a0d14", "0x1e293b"),  # Dark tech / luxury slate
            ("0x120c03", "0x382205"),  # Warm rich gold / amber
            ("0x050f14", "0x0f2e42"),  # Deep ocean / corporate blue
            ("0x0d0314", "0x28073a")   # Dark royal purple / matrix
        ]
    c1, c2 = colors[theme_seed % len(colors)]

    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-threads", "2",
        "-f", "lavfi",
        "-i", f"gradients=s={VIDEO_WIDTH}x{VIDEO_HEIGHT}:d={duration}:c0={c1}:c1={c2}:speed=0.015",
        "-vf", "vignette=PI/4,noise=alls=5:allf=t",
        "-t", str(duration),
        "-c:v", "libx264",
        "-preset", "ultrafast",
        "-pix_fmt", "yuv420p",
        "-r", str(VIDEO_FPS),
        str(output_path)
    ]
    try:
        subprocess.run(cmd, check=True)
    except Exception as e:
        simple_cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-threads", "2",
            "-f", "lavfi", "-i", f"color=c=0x0a0d14:s={VIDEO_WIDTH}x{VIDEO_HEIGHT}:d={duration}",
            "-c:v", "libx264",
            "-preset", "ultrafast",
            "-pix_fmt", "yuv420p", "-r", str(VIDEO_FPS),
            str(output_path)
        ]
        subprocess.run(simple_cmd, check=True)


def get_video_dimensions(video_path: Path):
    """Detects width and height of video."""
    cmd = [
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height", "-of", "csv=s=x:p=0",
        str(video_path)
    ]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, check=True)
        w, h = res.stdout.strip().split("x")
        return int(w), int(h)
    except Exception:
        return 1920, 1080


def standardize_clip(input_path: Path, output_path: Path, target_duration: float):
    """
    Standardizes video to 1080x1920 (9:16 portrait).
    - If native portrait: scales & crops cleanly to full screen.
    - If landscape: uses a high-end 4:5 cinematic framing with soft blurred background,
      preventing extreme over-zooming while filling the entire screen.
    """
    w, h = get_video_dimensions(input_path)
    is_landscape = w >= h

    if is_landscape:
        # Prevent extreme zoom: Center 1080x1350 video over a blurred, dimmed 1080x1920 backdrop
        # Downscale 4K input to 1080p first and blur at low res to prevent memory allocation crashes
        filter_complex = (
            f"[0:v]scale=w=1080:h=-2:force_original_aspect_ratio=decrease[src];"
            f"[src]split=2[bg_in][fg_in];"
            f"[bg_in]scale=540:960:force_original_aspect_ratio=increase,crop=540:960,boxblur=10:5,scale={VIDEO_WIDTH}:{VIDEO_HEIGHT},eq=brightness=-0.12[bg];"
            f"[fg_in]scale={VIDEO_WIDTH}:1350:force_original_aspect_ratio=increase,crop={VIDEO_WIDTH}:1350[fg];"
            f"[bg][fg]overlay=(W-w)/2:(H-h)/2,fps={VIDEO_FPS}"
        )
        cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-threads", "2",
            "-stream_loop", "3",
            "-i", str(input_path),
            "-filter_complex", filter_complex,
            "-t", f"{target_duration:.2f}",
            "-an",
            "-c:v", "libx264",
            "-preset", "veryfast",
            "-pix_fmt", "yuv420p",
            str(output_path)
        ]
    else:
        # Native portrait: scale to fill 1080x1920 directly
        scale_filter = (
            f"scale={VIDEO_WIDTH}:{VIDEO_HEIGHT}:force_original_aspect_ratio=increase,"
            f"crop={VIDEO_WIDTH}:{VIDEO_HEIGHT},"
            f"fps={VIDEO_FPS}"
        )
        cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-threads", "2",
            "-stream_loop", "3",
            "-i", str(input_path),
            "-vf", scale_filter,
            "-t", f"{target_duration:.2f}",
            "-an",
            "-c:v", "libx264",
            "-preset", "veryfast",
            "-pix_fmt", "yuv420p",
            str(output_path)
        ]

    subprocess.run(cmd, check=True)


def get_broll_for_scenes(scenes: List[Dict[str, str]], scene_durations: List[float]) -> List[Path]:
    """
    Resolves or downloads matching vertical B-roll clips for each scene in the script.
    Returns: List of standardized 1080x1920 MP4 files matching scene_durations.
    """
    final_clips = []
    clip_cache_dir = TEMP_DIR / "clips"
    clip_cache_dir.mkdir(parents=True, exist_ok=True)

    # Check local library first
    local_files = list(BROLL_DIR.glob("*.mp4"))

    for i, scene in enumerate(scenes):
        duration = scene_durations[i] if i < len(scene_durations) else 4.0
        query = scene.get("visual", "luxury money")
        raw_clip = clip_cache_dir / f"raw_scene_{i:02d}.mp4"
        std_clip = clip_cache_dir / f"std_scene_{i:02d}.mp4"

        got_video = False

        # 1. Search Pexels API
        if PEXELS_API_KEY:
            urls = _search_pexels(query, count=2)
            if urls:
                print(f"[B-ROLL] Found Pexels video for '{query}'")
                if _download_video(urls[0], raw_clip):
                    got_video = True

        # 2. Search Pixabay API
        if not got_video and PIXABAY_API_KEY:
            urls = _search_pixabay(query, count=2)
            if urls:
                print(f"[B-ROLL] Found Pixabay video for '{query}'")
                if _download_video(urls[0], raw_clip):
                    got_video = True

        # 3. Use local library if present
        if not got_video and local_files:
            chosen = random.choice(local_files)
            raw_clip = chosen
            got_video = True

        # 4. Fallback procedural generator (Guaranteed high-quality result)
        if not got_video:
            print(f"[B-ROLL] Generating cinematic ambient visual for: '{query}'")
            _generate_cinematic_fallback(raw_clip, duration=duration + 1.0, theme_seed=i + 1)
            got_video = True

        # Standardize to 1080x1920 portrait
        try:
            standardize_clip(raw_clip, std_clip, duration)
            final_clips.append(std_clip)
        except Exception as e:
            print(f"[B-ROLL] Error standardizing clip {i}: {e}")
            _generate_cinematic_fallback(std_clip, duration=duration, theme_seed=i)
            final_clips.append(std_clip)

    return final_clips
