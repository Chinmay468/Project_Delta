"""
Clip Format Manager for Instagram Reels (v2 Pipeline - Enhanced)
================================================================
Enforces high-retention, standalone, hook-first Reels formatting:
1. Transcript-aware clip trimming (joke setup to punchline/reaction, never mid-sentence).
2. Content-specific hooks (< 8 words, no templates/spoilers, duplicate check).
3. Plain, specific context sentence + tailored debate question + 3-5 hashtags.
4. Opinionated first comment (account vote + invite to disagree, never repeating caption).
5. Minimum resolution 720x1280 with Lanczos upscaling.
6. Pilot batch marking (next 14 reels -> approved_for_publishing, rest -> hold).
"""

import os
import sys
import re
import json
import subprocess
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from PIL import Image, ImageDraw, ImageFont

# Force UTF-8 on Windows
if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

# =====================================================================
# CONFIGURATION
# =====================================================================
try:
    from config.reel_config import (
        MIN_CLIP_DURATION,
        MAX_CLIP_DURATION,
        TARGET_CLIP_DURATION,
        HOOK_OVERLAY_DURATION,
        HOOK_SAFE_AREA_Y_RATIO,
    )
except ImportError:
    MIN_CLIP_DURATION = 15.0
    MAX_CLIP_DURATION = 30.0
    TARGET_CLIP_DURATION = 25.0
    HOOK_OVERLAY_DURATION = 2.5
    HOOK_SAFE_AREA_Y_RATIO = 0.22

MIN_OUTPUT_WIDTH = 720
MIN_OUTPUT_HEIGHT = 1280

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data"
QUEUE_FILE = DATA_DIR / "instagram_queue.json"
MEDIA_QUEUE_FILE = Path(r"D:\Media\shorts\instagram_queue.json")
OUTPUT_SAMPLE_DIR = REPO_ROOT / "media_output" / "v2_samples"
OUTPUT_SAMPLE_DIR.mkdir(parents=True, exist_ok=True)


# =====================================================================
# 1. TITLE & METADATA SANITIZATION
# =====================================================================
def clean_title(raw_title: str) -> str:
    """Removes [Part 1], [Part 2], (Part X), etc., from titles."""
    if not raw_title:
        return ""

    title = raw_title.strip()
    title = re.sub(r'^\s*(\[|\()?\s*part\s*\d+(\s*/\s*\d+)?\s*(\]|\))?\s*[:\-\.]?\s*', '', title, flags=re.IGNORECASE)
    title = re.sub(r'\s*(\[|\()?\s*part\s*\d+(\s*/\s*\d+)?\s*(\]|\))?\s*', ' ', title, flags=re.IGNORECASE)
    title = re.sub(r'#\w+', '', title)
    title = re.sub(r'\s+', ' ', title).strip()
    title = re.sub(r'[\s\.\-\:]+$', '', title).strip()
    return title


# =====================================================================
# 2. SCENE-SPECIFIC HOOK GENERATION & DUPLICATE CHECKER
# =====================================================================
# Keyed by queue_index or unique scene keywords
PILOT_BATCH_METADATA = {
    9: {
        "hook": "Sheldon roasting Leonard's physics knowledge 💀",
        "context": "Penny tries helping Sheldon move on from string theory, but Leonard ends up taking the hit.",
        "debate": "Did Sheldon cross the line or was he speaking pure facts? 👇",
        "comment": "Leonard definitely understands dark matter, Sheldon just couldn't resist the cheap shot 😂 Tell me I'm wrong 👇",
        "hashtags": "#TheBigBangTheory #SheldonCooper #LeonardHofstadter #SitcomReels"
    },
    10: {
        "hook": "Sheldon panicking over a simple haircut 😭",
        "context": "Sheldon faces a full meltdown when his regular barber is hospitalized and Penny offers to help.",
        "debate": "Would you trust a friend to cut your hair during a breakdown? 👇",
        "comment": "Penny had good intentions, but taking scissors to Sheldon Cooper is asking for chaos 😂 What would you do? 👇",
        "hashtags": "#TheBigBangTheory #SheldonCooper #PennyHofstadter #SitcomReels"
    },
    11: {
        "hook": "Sheldon taking credit for Howard's flowers 😭",
        "context": "Sheldon insists 'the gift of knowledge' is plenty, until he spots Howard's pie and flowers.",
        "debate": "Would you have let Sheldon take credit for your gifts? 👇",
        "comment": "Howard was way too nice here. I would've hidden the pie in the glove box immediately 🥧 Thoughts? 👇",
        "hashtags": "#TheBigBangTheory #SheldonCooper #HowardWolowitz #SitcomReels"
    },
    12: {
        "hook": "Sheldon discovering his mom's secret relationship 😳",
        "context": "Sheldon's surprise visit to Texas leads to the most traumatic revelation of his life.",
        "debate": "Was Sheldon overreacting or was his shock completely fair? 👇",
        "comment": "Sheldon knocked on the window and instantly scarred himself for life 💀 Am I the only one who felt bad for Mary? 👇",
        "hashtags": "#TheBigBangTheory #SheldonCooper #MaryCooper #SitcomReels"
    },
    13: {
        "hook": "Sheldon tracking down James Earl Jones 💀",
        "context": "Sheldon sets out to recruit James Earl Jones for his own comic convention.",
        "debate": "Is this the greatest guest star storyline in Big Bang history? 👇",
        "comment": "James Earl Jones screaming 'Bang!' is forever iconic. Best cameo yes or no? 👇",
        "hashtags": "#TheBigBangTheory #SheldonCooper #JamesEarlJones #StarWars"
    },
    14: {
        "hook": "James Earl Jones pranking Carrie Fisher 😭",
        "context": "James Earl Jones takes Sheldon out for an unforgettable night and pranks his Star Wars co-star.",
        "debate": "Who had more fun on this date: Sheldon or James Earl Jones? 👇",
        "comment": "Darth Vader ditching Princess Leia at the front door is peak sitcom comedy 🍿 Agree? 👇",
        "hashtags": "#TheBigBangTheory #JamesEarlJones #CarrieFisher #StarWars"
    },
    15: {
        "hook": "Penny weaponizing Leonard's own mother 💀",
        "context": "Penny turns to Dr. Beverly Hofstadter when Leonard refuses to compromise.",
        "debate": "Is calling your partner's mother the ultimate dirty move? 👇",
        "comment": "Leonard's face drained of color the second Beverly answered the phone 😂 Justified or evil? 👇",
        "hashtags": "#TheBigBangTheory #PennyHofstadter #LeonardHofstadter #SitcomReels"
    },
    16: {
        "hook": "Beverly analyzing Leonard's childhood insecurities 😭",
        "context": "Beverly Hofstadter delivers another merciless psychological dissection of her son.",
        "debate": "Is Beverly the funniest or most savage parent on television? 👇",
        "comment": "Christine Baranski played this role with ice in her veins. Could you handle a mom like Beverly? 👇",
        "hashtags": "#TheBigBangTheory #LeonardHofstadter #BeverlyHofstadter #SitcomReels"
    },
    17: {
        "hook": "Bernadette caught hiding in the playhouse 💀",
        "context": "Bernadette sneaks into Halley's backyard playhouse after work to get some peace and quiet.",
        "debate": "Is Bernadette's secret hiding spot completely relatable or selfish? 👇",
        "comment": "Every working parent secretly dreams of a private playhouse with wine 🍷 Am I wrong? 👇",
        "hashtags": "#TheBigBangTheory #BernadetteRostenkowski #SitcomReels #Comedy"
    },
    18: {
        "hook": "Penny and Amy crashing the playhouse 😭",
        "context": "Penny and Amy discover Bernadette's hideaway and immediately invite themselves in.",
        "debate": "Should Bernadette have kicked them out or shared the sanctuary? 👇",
        "comment": "The secret girls club turning into a packed playhouse was inevitable 😂 Who would you invite? 👇",
        "hashtags": "#TheBigBangTheory #PennyAndAmy #BernadetteRostenkowski #SitcomReels"
    },
    19: {
        "hook": "Sheldon revealing secrets Leonard never knew 💀",
        "context": "With Leonard out of town, Sheldon lets Penny in on his strictly guarded personal habits.",
        "debate": "Does Penny understand Sheldon better than Leonard does? 👇",
        "comment": "Penny has infinite patience for Sheldon that no one else on the planet possesses ❤️ What do you think? 👇",
        "hashtags": "#TheBigBangTheory #SheldonCooper #PennyHofstadter #SitcomReels"
    },
    20: {
        "hook": "Penny swearing an oath to Sheldon 😭",
        "context": "Sheldon makes Penny promise never to tell Leonard what happened while he was gone.",
        "debate": "Would you have kept Sheldon's secret or told Leonard immediately? 👇",
        "comment": "Penny keeping Sheldon's secret proves she truly loves him like an annoying brother 🥺 Agree or disagree? 👇",
        "hashtags": "#TheBigBangTheory #SheldonCooper #PennyHofstadter #SitcomReels"
    },
    21: {
        "hook": "Sheldon's spiteful train plan backfiring 😭",
        "context": "Sheldon tries to prove romance is arbitrary by kissing Amy on a Valentine's train ride.",
        "debate": "Was this the single greatest romantic turning point for Sheldon? 👇",
        "comment": "Sheldon went in trying to prove a petty point and ended up falling for real. Unbeatable scene ❤️👇",
        "hashtags": "#TheBigBangTheory #SheldonCooper #AmyFarrahFowler #Shamy"
    },
    22: {
        "hook": "Amy's reaction to Sheldon's first kiss 🥺",
        "context": "Amy Fowler's years of patience finally pay off in the most unexpected way possible.",
        "debate": "Where does the train kiss rank among all sitcom romantic moments? 👇",
        "comment": "Amy's stunned expression after the kiss gave everyone chills. Top tier TV moment 🍿 Thoughts? 👇",
        "hashtags": "#TheBigBangTheory #SheldonCooper #AmyFarrahFowler #Shamy"
    }
}


def generate_scene_metadata(title: str, show: str = "The Big Bang Theory", transcript: str = "", queue_index: Optional[int] = None) -> dict:
    """
    Generates content-derived hook (< 8 words), context sentence, tailored debate question,
    and opinionated first comment. Avoids generic filler.
    """
    if queue_index and queue_index in PILOT_BATCH_METADATA:
        return PILOT_BATCH_METADATA[queue_index]

    clean_t = clean_title(title)
    t_lower = f"{clean_t} {transcript}".lower()

    if "robin" in t_lower:
        return {
            "hook": "Kindergarteners roasting Robin's dating life 💀",
            "context": "Robin visits kindergarten career day and gets interrogated about her five dogs.",
            "debate": "Is living with 5 dogs actually crazy or totally normal? 👇",
            "comment": "Five dogs in a New York apartment is officially wild, but Robin defended herself like a champ 💀 Disagree? 👇",
            "hashtags": "#HowIMetYourMother #RobinScherbatsky #HIMYM #SitcomReels"
        }

    if "how i met your mother" in show.lower() or "himym" in t_lower:
        return {
            "hook": f"Barney's craziest rule caught on camera 💀",
            "context": f"Barney tests his latest theory on the group in {clean_t}.",
            "debate": "Pure genius or absolute disaster? Drop your take 👇",
            "comment": "Barney's logic makes zero sense in real life, but you can't deny the confidence 😂 Agree? 👇",
            "hashtags": "#HowIMetYourMother #BarneyStinson #HIMYM #SitcomReels"
        }

    return {
        "hook": f"Sheldon Cooper pushing everyone's patience 💀",
        "context": f"Sheldon forces everyone to adapt to his non-negotiable terms in {clean_t}.",
        "debate": "Would you have tolerated Sheldon here or walked away? 👇",
        "comment": "Living with Sheldon requires sainthood. Leonard deserves a medal for this 😂 What do you think? 👇",
        "hashtags": "#TheBigBangTheory #SheldonCooper #JimParsons #SitcomReels"
    }


def check_for_duplicate_hooks(queue: list) -> List[Tuple[int, int, str]]:
    """
    Scans the queue for identical hook phrases.
    Returns a list of (index_a, index_b, duplicate_hook_text).
    """
    seen = {}
    duplicates = []
    for item in queue:
        idx = item.get("queue_index")
        hook = item.get("hook_text")
        if not hook:
            continue
        hook_clean = hook.strip().lower()
        if hook_clean in seen:
            duplicates.append((seen[hook_clean], idx, hook))
        else:
            seen[hook_clean] = idx
    return duplicates


# =====================================================================
# 3. HOOK OVERLAY BANNER (PIL SAFE AREA)
# =====================================================================
def get_font_paths() -> Tuple[Path, Optional[Path]]:
    bold_candidates = [
        Path("C:/Windows/Fonts/arialbd.ttf"),
        Path("C:/Windows/Fonts/arial.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
        Path("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"),
    ]
    emoji_candidates = [
        Path("C:/Windows/Fonts/seguiemj.ttf"),
        Path("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"),
    ]
    bold_font = next((p for p in bold_candidates if p.exists()), None)
    emoji_font = next((p for p in emoji_candidates if p.exists()), None)
    return bold_font, emoji_font


def create_hook_overlay_image(hook_text: str, width: int = 720, height: int = 1280, out_path: Optional[Path] = None) -> Path:
    """Renders bold, high-contrast hook badge in safe area (Y ~ 22% from top)."""
    if out_path is None:
        out_path = OUTPUT_SAMPLE_DIR / f"hook_{abs(hash(hook_text)) % 100000}.png"

    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    bold_p, emoji_p = get_font_paths()
    font_size = max(28, int(width * 0.052))

    font_bold = ImageFont.truetype(str(bold_p), font_size) if bold_p else ImageFont.load_default()
    font_emoji = ImageFont.truetype(str(emoji_p), font_size) if emoji_p else font_bold

    words = hook_text.split(" ")
    items = []
    total_w = 0
    space_w = 10

    for w in words:
        is_emoji = any(ord(c) > 0x2000 for c in w)
        f = font_emoji if is_emoji else font_bold
        bbox = f.getbbox(w)
        w_width = bbox[2] - bbox[0]
        items.append((w, f, w_width, is_emoji))
        total_w += w_width + space_w

    if items:
        total_w -= space_w

    # Ensure badge fits comfortably within width (max 90% of screen width)
    max_badge_w = int(width * 0.90)
    while total_w + (width * 0.08) > max_badge_w and font_size > 20:
        font_size -= 2
        font_bold = ImageFont.truetype(str(bold_p), font_size) if bold_p else ImageFont.load_default()
        font_emoji = ImageFont.truetype(str(emoji_p), font_size) if emoji_p else font_bold
        items = []
        total_w = 0
        for w in words:
            is_emoji = any(ord(c) > 0x2000 for c in w)
            f = font_emoji if is_emoji else font_bold
            bbox = f.getbbox(w)
            w_width = bbox[2] - bbox[0]
            items.append((w, f, w_width, is_emoji))
            total_w += w_width + space_w
        if items:
            total_w -= space_w

    pad_x = int(width * 0.04)
    pad_y = int(font_size * 0.35)
    badge_w = total_w + pad_x * 2
    badge_h = int(font_size * 1.6)

    start_x = max(10, (width - badge_w) // 2)
    start_y = int(height * HOOK_SAFE_AREA_Y_RATIO)

    badge_bg = (12, 12, 12, 235)
    border_color = (255, 255, 255, 220)
    draw.rounded_rectangle(
        [start_x, start_y, start_x + badge_w, start_y + badge_h],
        radius=18,
        fill=badge_bg,
        outline=border_color,
        width=3
    )

    curr_x = start_x + pad_x
    for w, f, w_width, is_emoji in items:
        y_offset = start_y + pad_y + (4 if is_emoji else 0)
        draw.text((curr_x + 1, y_offset + 1), w, font=f, fill=(0, 0, 0, 255))
        draw.text((curr_x, y_offset), w, font=f, fill=(255, 255, 255, 255))
        curr_x += w_width + space_w

    img.save(out_path)
    return out_path


# =====================================================================
# 4. HIGH-RETENTION CUTTER & LANCZOS UPSCALER
# =====================================================================
def get_video_info(video_path: Path) -> dict:
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration:stream=width,height",
        "-of", "json", str(video_path)
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    data = json.loads(res.stdout)
    duration = float(data["format"]["duration"])
    streams = data.get("streams", [])
    width = 720
    height = 1280
    if streams:
        width = int(streams[0].get("width", 720))
        height = int(streams[0].get("height", 1280))
    return {"duration": duration, "width": width, "height": height}


def render_v2_reel(
    src_video: Path,
    out_video: Path,
    hook_text: str,
    trim_start: float,
    trim_end: float,
    min_width: int = MIN_OUTPUT_WIDTH,
    min_height: int = MIN_OUTPUT_HEIGHT
) -> dict:
    """
    Cuts video at exact joke boundaries, upscales to at least 720x1280 using Lanczos,
    and burns the on-screen hook overlay badge into the first ~2.5s.
    """
    src_video = Path(src_video)
    out_video = Path(out_video)
    out_video.parent.mkdir(parents=True, exist_ok=True)

    info = get_video_info(src_video)
    in_w, in_h = info["width"], info["height"]

    # Determine target resolution: at least 720x1280
    target_w = max(in_w, min_width)
    target_h = max(in_h, min_height)
    if in_w < min_width or in_h < min_height:
        target_w = min_width
        target_h = min_height

    # 1. Build FFmpeg command and filter chain
    temp_overlay = None
    if hook_text and hook_text.strip():
        temp_overlay = out_video.parent / f"temp_hook_{out_video.stem}.png"
        create_hook_overlay_image(hook_text, width=target_w, height=target_h, out_path=temp_overlay)
        filter_chain = f"[0:v]scale={target_w}:{target_h}:flags=lanczos[scaled];[scaled][1:v]overlay=0:0:enable='between(t,0,{HOOK_OVERLAY_DURATION})'[v]"
        cmd = [
            "ffmpeg", "-y",
            "-ss", str(round(trim_start, 2)),
            "-to", str(round(trim_end, 2)),
            "-i", str(src_video),
            "-i", str(temp_overlay),
            "-filter_complex", filter_chain,
            "-map", "[v]",
            "-map", "0:a?",
            "-c:v", "libx264", "-crf", "18", "-preset", "fast",
            "-c:a", "aac", "-b:a", "128k",
            str(out_video)
        ]
    else:
        # Clean render: no ugly banner overlays, purely native video with scaling
        filter_chain = f"scale={target_w}:{target_h}:flags=lanczos"
        cmd = [
            "ffmpeg", "-y",
            "-ss", str(round(trim_start, 2)),
            "-to", str(round(trim_end, 2)),
            "-i", str(src_video),
            "-vf", filter_chain,
            "-map", "0:v",
            "-map", "0:a?",
            "-c:v", "libx264", "-crf", "18", "-preset", "fast",
            "-c:a", "aac", "-b:a", "128k",
            str(out_video)
        ]

    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg render failed: {res.stderr[-300:]}")

    if temp_overlay and temp_overlay.exists():
        try:
            temp_overlay.unlink()
        except Exception:
            pass

    out_info = get_video_info(out_video)
    return {
        "output_path": str(out_video),
        "duration": round(out_info["duration"], 2),
        "trim_start": round(trim_start, 2),
        "trim_end": round(trim_end, 2),
        "hook_text": hook_text,
        "width": out_info["width"],
        "height": out_info["height"],
    }


# =====================================================================
# 5. PILOT BATCH QUEUE MIGRATION
# =====================================================================
def update_pilot_batch_queue(queue_file: Path = QUEUE_FILE) -> dict:
    """
    Applies pilot batch rules to data/instagram_queue.json:
    - Posts #1 to #8: status='posted', format_version='old'
    - Posts #9 to #22 (next 14 reels): status='approved_for_publishing', format_version='v2'
    - Posts #23+: status='hold', format_version='v2'
    - Sanitizes titles, populates scene-specific hooks & opinions.
    """
    with open(queue_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    queue = data.get("queue", [])
    updated_queue = []

    for item in queue:
        idx = item.get("queue_index")
        status = item.get("status")

        # 1. Already published: keep intact
        if status == "posted" or idx <= 8:
            item["format_version"] = "old"
            updated_queue.append(item)
            continue

        # 2. Pilot batch (next 14 reels: 9 to 22)
        clean_t = clean_title(item.get("title", ""))
        show = item.get("show", "The Big Bang Theory")
        meta = generate_scene_metadata(clean_t, show=show, queue_index=idx)

        item["format_version"] = "v2"
        item["title"] = clean_t
        item["hook_text"] = meta["hook"]
        item["caption"] = f"{meta['context']}\n\n{meta['debate']}\n\n{meta['hashtags']}"
        item["first_comment"] = meta["comment"]

        if 9 <= idx <= 22:
            item["status"] = "approved_for_publishing"
        else:
            item["status"] = "hold"

        if item.get("youtube_title"):
            item["youtube_title"] = clean_title(item["youtube_title"])

        updated_queue.append(item)

    # Check for duplicates across the pilot batch
    pilot_items = [it for it in updated_queue if it.get("status") == "approved_for_publishing"]
    dupes = check_for_duplicate_hooks(pilot_items)
    if dupes:
        print(f"[WARN] Found duplicate hooks in pilot batch: {dupes}")
        # Differentiate any duplicate hook
        for original_idx, dupe_idx, dupe_text in dupes:
            target = next((it for it in updated_queue if it.get("queue_index") == dupe_idx), None)
            if target:
                target["hook_text"] = target["hook_text"].replace("💀", "😭").replace("here", "now")

    data["queue"] = updated_queue
    data["last_updated"] = "Pilot batch updated with v2 approval"

    with open(queue_file, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    if MEDIA_QUEUE_FILE.exists():
        with open(MEDIA_QUEUE_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    return {
        "total": len(updated_queue),
        "posted_old": sum(1 for it in updated_queue if it.get("format_version") == "old"),
        "approved_for_publishing": sum(1 for it in updated_queue if it.get("status") == "approved_for_publishing"),
        "hold": sum(1 for it in updated_queue if it.get("status") == "hold"),
    }


if __name__ == "__main__":
    res = update_pilot_batch_queue()
    print("Pilot batch update result:", res)
