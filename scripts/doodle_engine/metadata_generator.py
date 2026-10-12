"""
Viral Metadata & Thumbnail Generator
Produces high-CTR titles, timestamps, descriptions, tags,
and generates 5 high-CTR thumbnail images matching the tutorial strategy.
"""

from pathlib import Path
from typing import Dict, List, Any
import json
import re
import requests
from PIL import Image, ImageOps
import io

from .config import GROQ_API_KEY, GROQ_API_KEY_2, FORMATS, DOODLE_STYLE_PREFIX


def generate_metadata_and_thumbnails(
    script_data: Dict[str, Any],
    scene_records: List[Dict[str, Any]],
    output_dir: Path,
    video_format: str = "shorts"
) -> Dict[str, Any]:
    """
    Generates viral metadata packet and downloads 5 high-CTR thumbnail variants.
    """
    topic_title = script_data.get("title", "Viral Story")
    scenes = scene_records or []

    fmt = FORMATS.get(video_format, FORMATS["shorts"])
    width = fmt["width"]
    height = fmt["height"]

    print("\n[METADATA] Generating high-CTR title options, SEO description & tags...")

    # Build chapters/timestamps
    chapters = []
    for s in scenes[:8]:
        st = int(s.get("start_time", 0))
        mins, secs = divmod(st, 60)
        chapters.append(f"{mins:02d}:{secs:02d} - {s.get('action', s.get('text', 'Scene'))[:35]}")
    chapters_str = "\n".join(chapters)

    # 1. Generate Metadata via LLM
    keys = [k for k in [GROQ_API_KEY, GROQ_API_KEY_2] if k]
    model = "openai/gpt-oss-120b"
    prompt = f"""
Given this video script titled "{topic_title}":
Script summary: {script_data.get('full_script', '')[:300]}

Generate:
1. "titles": 5 ultra-high-CTR title variations (short, emotional, curiosity gap, with emojis).
2. "description": A high-converting YouTube description with a 2-line hook, call to action, and hashtags.
3. "tags": 15 high-volume search tags.
4. "thumbnail_prompts": 5 high-CTR doodle thumbnail prompts featuring an expressive stick figure with shocking or dramatic expressions.

Respond with RAW JSON ONLY:
{{
  "titles": ["..."],
  "description": "...",
  "tags": ["..."],
  "thumbnail_prompts": ["..."]
}}
"""
    metadata = {}
    if keys:
        try:
            resp = requests.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={"Authorization": f"Bearer {keys[0]}", "Content-Type": "application/json"},
                json={
                    "model": model,
                    "messages": [
                        {"role": "system", "content": "You are a top YouTube viral strategist. Output JSON only."},
                        {"role": "user", "content": prompt}
                    ],
                    "temperature": 0.7
                },
                timeout=15
            )
            if resp.status_code == 200:
                raw = resp.json()["choices"][0]["message"]["content"]
                m = re.search(r"\{.*\}", raw, re.DOTALL)
                if m:
                    metadata = json.loads(m.group(0))
        except Exception as e:
            print(f"[METADATA] LLM generation notice: {e}")

    # Fallbacks if LLM fails
    if not metadata.get("titles"):
        metadata["titles"] = [
            f"{topic_title} 🤯",
            f"The Harsh Truth About {topic_title.split()[0]} 🔥",
            f"Why Nobody Talks About This... 👀",
            f"Watch This Before You Sleep Tonight 😴",
            f"The 1 Habit Keeping You Behind ⚡"
        ]

    if not metadata.get("description"):
        metadata["description"] = (
            f"{topic_title}\n\n"
            f"A simple stickman story on the hidden psychology of why we do what we do.\n\n"
            f"⏱️ TIMESTAMPS:\n{chapters_str}\n\n"
            f"🔔 Subscribe for more daily doodle life & psychology lessons!\n\n"
            f"#shorts #doodle #stickman #psychology #animation #storytelling"
        )

    if not metadata.get("tags"):
        metadata["tags"] = [
            "doodle", "stickman", "animation", "storytelling", "psychology",
            "self improvement", "habits", "shorts", "viral", "life advice"
        ]

    if not metadata.get("thumbnail_prompts"):
        metadata["thumbnail_prompts"] = [
            "Shocked stickman staring at digital clock at 2 AM with giant question marks, dramatic doodle style",
            "Stickman sitting exhausted holding glowing phone in complete darkness, relatable doodle style",
            "Stick figure breaking mental chains around his brain, powerful minimalist doodle",
            "Happy sleeping stickman peacefully floating on a cloud with stars, clean pencil sketch",
            "Stick figure pointing directly at viewer with confident smirk, high contrast line art"
        ]

    # Save metadata JSON
    meta_path = output_dir / "metadata.json"
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)
    print(f"[METADATA] Saved video metadata -> {meta_path.name}")

    # 2. Generate the 5 thumbnail images
    thumb_dir = output_dir / "thumbnails"
    thumb_dir.mkdir(parents=True, exist_ok=True)
    print(f"[THUMBNAILS] Generating 5 high-CTR thumbnail variants ({width}x{height})...")

    thumb_paths = []
    for i, t_prompt in enumerate(metadata["thumbnail_prompts"], 1):
        target_path = thumb_dir / f"thumbnail_v{i}.jpg"
        if not target_path.exists():
            full_prompt = f"{DOODLE_STYLE_PREFIX}{t_prompt}, dramatic thumbnail composition, high CTR"
            enc = requests.utils.quote(full_prompt)
            url = f"https://image.pollinations.ai/prompt/{enc}?width={width}&height={height}&seed={i * 777}&nologo=true"
            try:
                res = requests.get(url, timeout=25)
                if res.status_code == 200 and "image" in res.headers.get("content-type", ""):
                    img = Image.open(io.BytesIO(res.content)).convert("RGB")
                    if img.size != (width, height):
                        img = ImageOps.fit(img, (width, height), method=Image.Resampling.LANCZOS)
                    img.save(target_path, "JPEG", quality=95)
                    thumb_paths.append(target_path)
                    print(f"  [THUMBNAIL #{i}] Saved -> {target_path.name}")
            except Exception as e:
                print(f"  [THUMBNAIL #{i}] Failed: {e}")
        else:
            thumb_paths.append(target_path)

    metadata["saved_thumbnails"] = [str(p) for p in thumb_paths]
    return metadata
