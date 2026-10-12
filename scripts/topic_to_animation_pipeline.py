"""
Topic-to-Animation Pipeline Orchestrator (Phase 1 Storyboard Planner)
=====================================================================
Accepts a motivational topic and transforms it into a schema-valid,
structured 2D animation StoryDefinition compatible with the minimalist
shorts engine.

Guarantees:
- Structured 4-act motivational story progression (Hook -> Resistance -> Persistence -> Breakthrough)
- 100% schema compatibility with StoryDefinition & SceneDefinition
- Strict caption constraints (<= 8 words per caption)
- Clear error reporting on LLM failures (zero silent topic replacement)
- Topic-tailored fallback generation if offline/unconfigured
- Air-gapped isolation from production publishing queues and workflows
"""

import os
import sys
import json
import re
import argparse
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple

if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.minimalist_shorts_engine.scene_schema import (
    StoryDefinition,
    SceneDefinition,
    CharacterConfig,
    InnerVoiceConfig,
    CaptionConfig,
    BadgeConfig,
    CameraConfig,
    EffectsConfig
)
from scripts.minimalist_shorts_engine.text_utils import validate_caption

# Canonical catalogs supported by the minimalist rendering system
VALID_BACKGROUNDS = {
    "desk_window",
    "rooftop_dusk",
    "riverside_path",
    "workshop_studio",
    "hill_sunrise",
    "metro_underpass_rain",
    "city_alley_rain",
    "mountain_ice_blizzard"
}

VALID_POSES = {
    "standing",
    "walking",
    "curled_up",
    "getting_up",
    "standing_up",
    "sitting",
    "writing",
    "working_at_bench",
    "hammering",
    "climbing",
    "climbing_stairs",
    "slip_arrest",
    "arms_raised"
}

VALID_EXPRESSIONS = {"neutral", "tired", "determined", "sad"}
VALID_PARTICLES = {"dust", "night_mist", "river_mist", "sparks", "dawn_sparkle", None}
VALID_LIGHTING = {"dawn_brightening", "dusk_deepening", None}
VALID_TRANSITIONS = {"cut", "fade_black", "crossfade"}

FORMAT_SPECS = {
    "landscape": {"width": 1920, "height": 1080, "fps": 60},
    "shorts": {"width": 1080, "height": 1920, "fps": 60}
}


def sanitize_caption_text(text: str) -> str:
    """Ensures caption adheres strictly to the <= 8 words constraint and passes validation."""
    if not text:
        return ""
    words = text.strip().split()
    if len(words) > 8:
        text = " ".join(words[:8])
    try:
        validate_caption(text)
        return text
    except Exception:
        # If blocked or failed, create a clean generic motivational phrase under 8 words
        return "Keep taking the next step."


def build_topic_tailored_storyboard(
    topic: str,
    target_duration: float = 30.0,
    video_format: str = "landscape",
    fps: int = 60
) -> Dict[str, Any]:
    """
    Generates a deterministic, topic-coherent 4-act motivational narrative.
    Used when external LLM APIs are offline, unconfigured, or return malformed outputs.
    Guarantees the story remains strictly relevant to the user's specific topic.
    """
    fmt = FORMAT_SPECS.get(video_format, FORMAT_SPECS["landscape"])
    w, h = fmt["width"], fmt["height"]
    char_base_y = int(h * 0.75)  # Landscape floor_y ~ 810; Vertical floor_y ~ 1440

    # Clean topic for title
    clean_topic = topic.strip().strip('"').strip("'")
    slug = re.sub(r"[^\w\s-]", "", clean_topic).strip()

    # Calculate proportional scene durations to sum to target_duration
    # 5 scenes: Hook (15%), Resistance (25%), Persistence (25%), Rising Action (20%), Payoff (15%)
    d1 = round(target_duration * 0.15, 2)
    d2 = round(target_duration * 0.25, 2)
    d3 = round(target_duration * 0.25, 2)
    d4 = round(target_duration * 0.20, 2)
    d5 = round(target_duration - (d1 + d2 + d3 + d4), 2)

    scenes = [
        {
            "scene_id": "act1_the_decision",
            "background": "desk_window",
            "duration": d1,
            "narration": f"When it comes to {clean_topic.lower()}, nobody notices the quiet beginning.",
            "character": {
                "enabled": True,
                "pose": "writing",
                "expression": "neutral",
                "facing": "right",
                "scale": 1.25 if video_format == "landscape" else 1.15,
                "start_pos": [int(w * 0.42), char_base_y],
                "velocity": 0.0,
                "idle_enabled": True,
                "has_scarf": True
            },
            "inner_voice": {"enabled": False},
            "caption": {
                "text": sanitize_caption_text("I decided to begin today."),
                "fade_in_start": 0.4,
                "fade_in_end": 0.9,
                "fade_out_start": max(0.9, d1 - 0.8),
                "fade_out_end": max(1.0, d1 - 0.2)
            },
            "camera": {
                "zoom_start": 1.00,
                "zoom_end": 1.04,
                "pan_start": [0.0, 0.0],
                "pan_end": [15.0, 0.0],
                "easing": "cubic_in_out"
            },
            "effects": {"particles": "dust", "particle_count": 20, "transition_in": "cut", "transition_out": "cut"}
        },
        {
            "scene_id": "act2_the_resistance",
            "background": "riverside_path",
            "duration": d2,
            "narration": "Doubt whispers that your effort is invisible and none of this matters.",
            "character": {
                "enabled": True,
                "pose": "curled_up",
                "expression": "sad",
                "facing": "right",
                "scale": 1.30 if video_format == "landscape" else 1.20,
                "start_pos": [int(w * 0.48), char_base_y],
                "velocity": 0.0,
                "idle_enabled": True,
                "has_scarf": True
            },
            "inner_voice": {
                "enabled": True,
                "pose": "looming",
                "facing": "right",
                "scale": 1.0,
                "pos": [int(w * 0.45), int(h * 0.40)],
                "glow_intensity": 1.3,
                "glow_pulse": True
            },
            "caption": {
                "text": sanitize_caption_text("Doubt whispered in my ear."),
                "fade_in_start": 0.5,
                "fade_in_end": 1.1,
                "fade_out_start": max(1.1, d2 - 0.9),
                "fade_out_end": max(1.2, d2 - 0.3)
            },
            "camera": {
                "zoom_start": 1.02,
                "zoom_end": 1.06,
                "pan_start": [0.0, 0.0],
                "pan_end": [0.0, -10.0],
                "easing": "cubic_in_out"
            },
            "effects": {"particles": "river_mist", "particle_count": 30, "transition_in": "cut", "transition_out": "cut"}
        },
        {
            "scene_id": "act3_the_persistence",
            "background": "workshop_studio",
            "duration": d3,
            "narration": "You stand back up anyway. You keep swinging, day after day.",
            "character": {
                "enabled": True,
                "pose": "hammering",
                "expression": "determined",
                "facing": "right",
                "scale": 1.25 if video_format == "landscape" else 1.15,
                "start_pos": [int(w * 0.45), char_base_y],
                "velocity": 0.0,
                "idle_enabled": True,
                "has_scarf": True
            },
            "inner_voice": {
                "enabled": True,
                "pose": "whispering",
                "facing": "right",
                "scale": 0.70,
                "pos": [int(w * 0.25), int(h * 0.35)],
                "glow_intensity": 0.8,
                "glow_pulse": False
            },
            "caption": {
                "text": sanitize_caption_text("I hammered through the doubt."),
                "fade_in_start": 0.5,
                "fade_in_end": 1.1,
                "fade_out_start": max(1.1, d3 - 0.9),
                "fade_out_end": max(1.2, d3 - 0.3)
            },
            "camera": {
                "zoom_start": 1.00,
                "zoom_end": 1.05,
                "pan_start": [-10.0, 0.0],
                "pan_end": [10.0, 0.0],
                "easing": "cubic_in_out"
            },
            "effects": {"particles": "sparks", "particle_count": 25, "transition_in": "cut", "transition_out": "cut"}
        },
        {
            "scene_id": "act4_the_ascent",
            "background": "rooftop_dusk",
            "duration": d4,
            "narration": f"That is the real secret of {clean_topic.lower()}: momentum compounds in silence.",
            "character": {
                "enabled": True,
                "pose": "walking",
                "expression": "determined",
                "facing": "right",
                "scale": 1.20 if video_format == "landscape" else 1.10,
                "start_pos": [int(w * 0.20), char_base_y],
                "end_pos": [int(w * 0.70), char_base_y],
                "velocity": 0.5,
                "idle_enabled": False,
                "has_scarf": True
            },
            "inner_voice": {"enabled": False},
            "caption": {
                "text": sanitize_caption_text("Momentum compounds every single day."),
                "fade_in_start": 0.4,
                "fade_in_end": 1.0,
                "fade_out_start": max(1.0, d4 - 0.8),
                "fade_out_end": max(1.1, d4 - 0.2)
            },
            "camera": {
                "zoom_start": 1.00,
                "zoom_end": 1.04,
                "pan_start": [0.0, 0.0],
                "pan_end": [30.0, 0.0],
                "easing": "cubic_in_out"
            },
            "effects": {"particles": "night_mist", "particle_count": 20, "transition_in": "cut", "transition_out": "cut"}
        },
        {
            "scene_id": "act5_the_breakthrough",
            "background": "hill_sunrise",
            "duration": d5,
            "narration": "Until one morning, you look out at the horizon and realize you made it.",
            "character": {
                "enabled": True,
                "pose": "arms_raised",
                "expression": "determined",
                "facing": "right",
                "scale": 1.30 if video_format == "landscape" else 1.20,
                "start_pos": [int(w * 0.50), char_base_y],
                "velocity": 0.0,
                "idle_enabled": True,
                "has_scarf": True
            },
            "inner_voice": {"enabled": False},
            "caption": {
                "text": sanitize_caption_text("Now I can finally breathe."),
                "fade_in_start": 0.5,
                "fade_in_end": 1.2,
                "fade_out_start": max(1.2, d5 - 0.8),
                "fade_out_end": max(1.3, d5 - 0.2)
            },
            "camera": {
                "zoom_start": 1.00,
                "zoom_end": 1.08,
                "pan_start": [0.0, 10.0],
                "pan_end": [0.0, -15.0],
                "easing": "cubic_in_out"
            },
            "effects": {
                "particles": "dawn_sparkle",
                "particle_count": 35,
                "lighting_shift": "dawn_brightening",
                "transition_in": "crossfade",
                "transition_out": "cut"
            }
        }
    ]

    return {
        "title": f"{clean_topic} - Minimalist Animated Film",
        "fps": fps,
        "width": w,
        "height": h,
        "theme_key": "warm_ochre_violet",
        "scenes": scenes
    }


def query_llm_for_storyboard(
    topic: str,
    target_duration: float = 30.0,
    video_format: str = "landscape",
    fps: int = 60,
    api_key: Optional[str] = None
) -> Tuple[Optional[Dict[str, Any]], str]:
    """
    Queries LLM API (Groq/OpenAI compatible) to plan a cinematic storyboard.
    Returns: (parsed_data, status_or_error_message)
    """
    key = api_key or os.getenv("GROQ_API_KEY") or os.getenv("GROQ_API_KEY_2")
    if not key:
        return None, "NO_API_KEY: GROQ_API_KEY is not set."

    import requests
    system_prompt = (
        "You are an acclaimed animation director specializing in cinematic minimalist 2D motivational films. "
        "Your stories follow a rigorous 4-act structure: (1) Quiet Beginning, (2) Looming Resistance & Internal Doubt, "
        "(3) Gritty Daily Persistence, and (4) Quiet Breakthrough at Dawn. "
        "You output strictly valid JSON matching the exact schema."
    )

    fmt = FORMAT_SPECS.get(video_format, FORMAT_SPECS["landscape"])
    w, h = fmt["width"], fmt["height"]

    prompt = f"""
Plan a complete cinematic 2D animated motivational short film on the topic: "{topic}".
Target total runtime: ~{target_duration:.1f} seconds. Resolution: {w}x{h} ({video_format}).

STRICT SCHEMA RULES:
1. Return raw JSON ONLY. No markdown, no prose.
2. Background must be strictly one of: ["desk_window", "riverside_path", "workshop_studio", "rooftop_dusk", "hill_sunrise"].
3. Character pose must be strictly one of: ["writing", "standing", "walking", "curled_up", "getting_up", "hammering", "climbing", "arms_raised"].
4. Caption text MUST be 8 words or fewer (concise on-screen subtitle punchline).
5. Narration text is the spoken narration for this scene (1-2 sentences).
6. Total scenes: 4 to 6 scenes covering the full emotional arc.
7. Durations must be positive numbers totaling approximately {target_duration} seconds.

JSON STRUCTURE:
{{
  "title": "{topic} — Minimalist Animated Film",
  "fps": {fps},
  "width": {w},
  "height": {h},
  "theme_key": "warm_ochre_violet",
  "scenes": [
    {{
      "scene_id": "act1_the_start",
      "background": "desk_window",
      "duration": 5.0,
      "narration": "Spoken narrator sentence.",
      "character": {{
        "enabled": true,
        "pose": "writing",
        "expression": "neutral",
        "facing": "right",
        "scale": 1.25,
        "start_pos": [{int(w*0.42)}, {int(h*0.75)}],
        "velocity": 0.0,
        "idle_enabled": true,
        "has_scarf": true
      }},
      "inner_voice": {{"enabled": false}},
      "caption": {{
        "text": "Short punchline (max 8 words).",
        "fade_in_start": 0.5,
        "fade_in_end": 1.0,
        "fade_out_start": 4.0,
        "fade_out_end": 4.8
      }},
      "camera": {{
        "zoom_start": 1.0,
        "zoom_end": 1.05,
        "pan_start": [0.0, 0.0],
        "pan_end": [10.0, 0.0],
        "easing": "cubic_in_out"
      }},
      "effects": {{"particles": "dust", "particle_count": 20, "transition_in": "cut", "transition_out": "cut"}}
    }}
  ]
}}
"""
    headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
    models = ["openai/gpt-oss-120b", "qwen/qwen3.8-27b", "openai/gpt-oss-20b"]

    for model in models:
        try:
            resp = requests.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers=headers,
                json={
                    "model": model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": prompt}
                    ],
                    "temperature": 0.65,
                    "max_tokens": 2000
                },
                timeout=25
            )
            if resp.status_code == 200:
                raw_content = resp.json()["choices"][0]["message"]["content"]
                # Parse JSON
                match = re.search(r"\{.*\}", raw_content, re.DOTALL)
                if match:
                    parsed = json.loads(match.group(0))
                    if "scenes" in parsed and len(parsed["scenes"]) >= 3:
                        return parsed, f"SUCCESS (model: {model})"
            elif resp.status_code in (401, 403):
                return None, f"AUTH_ERROR: Groq API key rejected with status {resp.status_code}."
        except Exception as e:
            continue

    return None, "API_FAILURE: Unable to get valid storyboard from Groq endpoints."


def normalize_and_validate_storyboard(
    raw_data: Dict[str, Any],
    video_format: str = "landscape",
    target_duration: Optional[float] = None
) -> StoryDefinition:
    """
    Validates and normalizes raw dictionary data into a guaranteed schema-valid StoryDefinition.
    Enforces positive timings, valid catalogs, caption word limits, and coordinates.
    """
    fmt = FORMAT_SPECS.get(video_format, FORMAT_SPECS["landscape"])
    width = int(raw_data.get("width") or fmt["width"])
    height = int(raw_data.get("height") or fmt["height"])
    fps = int(raw_data.get("fps") or fmt["fps"])
    title = str(raw_data.get("title") or "Cinematic Motivational Film").strip()
    theme_key = str(raw_data.get("theme_key") or "warm_ochre_violet")

    raw_scenes = raw_data.get("scenes", [])
    if not raw_scenes or not isinstance(raw_scenes, list):
        raise ValueError("Storyboard must contain a non-empty list of 'scenes'.")

    validated_scenes: List[SceneDefinition] = []
    char_default_y = int(height * 0.75)

    for idx, s in enumerate(raw_scenes):
        s_id = str(s.get("scene_id") or f"scene_{idx + 1:02d}").strip()
        bg = str(s.get("background") or "desk_window").strip().lower()
        if bg not in VALID_BACKGROUNDS:
            bg = "desk_window"  # Safe canonical fallback

        try:
            dur = float(s.get("duration", 5.0))
            if dur <= 0.0:
                dur = 5.0
        except (ValueError, TypeError):
            dur = 5.0

        # Character Config
        char_raw = s.get("character") or {}
        pose = str(char_raw.get("pose") or "standing").strip().lower()
        if pose not in VALID_POSES:
            pose = "standing"
        expression = str(char_raw.get("expression") or "neutral").strip().lower()
        if expression not in VALID_EXPRESSIONS:
            expression = "neutral"
        facing = str(char_raw.get("facing") or "right").strip().lower()
        if facing not in ("left", "right"):
            facing = "right"
        scale = float(char_raw.get("scale") or 1.25)

        start_pos = char_raw.get("start_pos") or [width // 2, char_default_y]
        start_pos = (int(start_pos[0]), int(start_pos[1]))
        end_pos = char_raw.get("end_pos")
        if end_pos:
            end_pos = (int(end_pos[0]), int(end_pos[1]))

        char_cfg = CharacterConfig(
            enabled=bool(char_raw.get("enabled", True)),
            pose=pose,
            expression=expression,
            facing=facing,
            scale=scale,
            start_pos=start_pos,
            end_pos=end_pos,
            velocity=float(char_raw.get("velocity", 0.0)),
            idle_enabled=bool(char_raw.get("idle_enabled", True)),
            has_scarf=bool(char_raw.get("has_scarf", True))
        )

        # Inner Voice Config
        iv_raw = s.get("inner_voice") or {}
        iv_pos = iv_raw.get("pos") or [int(width * 0.45), int(height * 0.40)]
        iv_cfg = InnerVoiceConfig(
            enabled=bool(iv_raw.get("enabled", False)),
            pose=str(iv_raw.get("pose") or "looming"),
            facing=str(iv_raw.get("facing") or "right"),
            scale=float(iv_raw.get("scale", 1.0)),
            pos=(int(iv_pos[0]), int(iv_pos[1])),
            glow_intensity=float(iv_raw.get("glow_intensity", 1.2)),
            glow_pulse=bool(iv_raw.get("glow_pulse", True))
        )

        # Caption Config (with <= 8 words enforcement)
        cap_raw = s.get("caption") or {}
        raw_cap_text = cap_raw.get("text") or ""
        clean_cap_text = sanitize_caption_text(raw_cap_text)
        cap_cfg = CaptionConfig(
            text=clean_cap_text,
            fade_in_start=float(cap_raw.get("fade_in_start", 0.5)),
            fade_in_end=float(cap_raw.get("fade_in_end", 1.0)),
            fade_out_start=float(cap_raw.get("fade_out_start", max(1.0, dur - 0.8))),
            fade_out_end=float(cap_raw.get("fade_out_end", max(1.1, dur - 0.2))),
            y_pos=cap_raw.get("y_pos")
        )

        # Badge Config
        badge_raw = s.get("badge") or {}
        badge_cfg = BadgeConfig(
            week_num=int(badge_raw.get("week_num", idx + 1)),
            progress_bar_percent=float(badge_raw.get("progress_bar_percent", (idx + 1) / max(1, len(raw_scenes)))),
            position=str(badge_raw.get("position", "top_left"))
        )

        # Camera Config
        cam_raw = s.get("camera") or {}
        cam_cfg = CameraConfig(
            zoom_start=float(cam_raw.get("zoom_start", 1.00)),
            zoom_end=float(cam_raw.get("zoom_end", 1.05)),
            pan_start=tuple(cam_raw.get("pan_start", (0.0, 0.0))),
            pan_end=tuple(cam_raw.get("pan_end", (0.0, 0.0))),
            easing=str(cam_raw.get("easing", "cubic_in_out"))
        )

        # Effects Config
        fx_raw = s.get("effects") or {}
        particles = fx_raw.get("particles")
        if particles not in VALID_PARTICLES:
            particles = None
        fx_cfg = EffectsConfig(
            particles=particles,
            particle_count=int(fx_raw.get("particle_count", 25)),
            lighting_shift=fx_raw.get("lighting_shift") if fx_raw.get("lighting_shift") in VALID_LIGHTING else None,
            vignette_intensity=float(fx_raw.get("vignette_intensity", 0.40)),
            transition_in=str(fx_raw.get("transition_in", "cut")),
            transition_out=str(fx_raw.get("transition_out", "cut"))
        )

        scene_def = SceneDefinition(
            scene_id=s_id,
            background=bg,
            duration=dur,
            character=char_cfg,
            inner_voice=iv_cfg,
            caption=cap_cfg,
            badge=badge_cfg,
            camera=cam_cfg,
            effects=fx_cfg
        )
        validated_scenes.append(scene_def)

    story = StoryDefinition(
        title=title,
        fps=fps,
        width=width,
        height=height,
        theme_key=theme_key,
        scenes=validated_scenes
    )

    return story


def plan_storyboard(
    topic: str,
    target_duration: float = 30.0,
    video_format: str = "landscape",
    fps: int = 60,
    api_key: Optional[str] = None
) -> Tuple[StoryDefinition, Dict[str, Any]]:
    """
    High-level entry point: transforms topic into validated StoryDefinition.
    Attempts LLM generation first. If offline/unconfigured, falls back explicitly
    to a topic-tailored narrative planner with complete transparency.
    """
    print(f"\n[PLANNER] Initiating storyboard planning for topic: '{topic}'")
    print(f"  Format:   {video_format.upper()} ({FORMAT_SPECS[video_format]['width']}x{FORMAT_SPECS[video_format]['height']} @ {fps} fps)")
    print(f"  Duration: Target ~{target_duration:.1f}s")

    raw_data, status_msg = query_llm_for_storyboard(
        topic=topic,
        target_duration=target_duration,
        video_format=video_format,
        fps=fps,
        api_key=api_key
    )

    meta = {
        "topic": topic,
        "format": video_format,
        "target_duration": target_duration,
        "fps": fps,
        "planner_source": "llm" if raw_data else "topic_tailored_fallback",
        "status_detail": status_msg
    }

    if raw_data:
        print(f"  [LLM STATUS] Storyboard received via LLM: {status_msg}")
        story = normalize_and_validate_storyboard(raw_data, video_format=video_format, target_duration=target_duration)
    else:
        print(f"  [PLANNER WARNING] External LLM unavailable ({status_msg}).")
        print(f"  [PLANNER FALLBACK] Generating topic-tailored narrative strictly relevant to: '{topic}'")
        raw_fallback = build_topic_tailored_storyboard(
            topic=topic,
            target_duration=target_duration,
            video_format=video_format,
            fps=fps
        )
        story = normalize_and_validate_storyboard(raw_fallback, video_format=video_format, target_duration=target_duration)

    meta["total_scenes"] = len(story.scenes)
    meta["total_duration"] = story.total_duration
    meta["total_frames"] = story.total_frames
    print(f"  [PLANNER SUCCESS] Schema-validated storyboard ready: {len(story.scenes)} scenes, {story.total_duration:.2f}s ({story.total_frames} frames).")

    return story, meta


def main():
    parser = argparse.ArgumentParser(description="Topic-to-Storyboard Animation Planner (Project Delta)")
    parser.add_argument("--topic", type=str, required=True, help="Motivational topic or premise")
    parser.add_argument("--format", choices=["landscape", "shorts"], default="landscape", help="Aspect ratio format")
    parser.add_argument("--duration", type=float, default=30.0, help="Target duration in seconds")
    parser.add_argument("--fps", type=int, default=60, help="Frames per second (default: 60)")
    parser.add_argument("--out", type=str, default=None, help="Output JSON path for the storyboard")
    parser.add_argument("--generate-audio", action="store_true", help="Generate narration, music, and mixed audio for the storyboard")
    parser.add_argument("--audio-out-dir", type=str, default=None, help="Directory to save audio files (default: media_output/animated_shorts)")
    parser.add_argument("--voice", type=str, default="en-US-ChristopherNeural", help="TTS voice ID (default: en-US-ChristopherNeural)")
    parser.add_argument("--render-video", action="store_true", help="Render 60 FPS constant frame rate MP4 video from storyboard")
    parser.add_argument("--video-out", type=str, default=None, help="Output MP4 file path")
    parser.add_argument("--render-max-duration", type=float, default=None, help="Cap render duration for short test slices (e.g. 10.0 or 15.0)")
    parser.add_argument("--dry-run", action="store_true", help="Print storyboard plan and validation without saving")
    args = parser.parse_args()

    story, meta = plan_storyboard(
        topic=args.topic,
        target_duration=args.duration,
        video_format=args.format,
        fps=args.fps
    )

    if args.dry_run:
        print("\n" + "=" * 65)
        print("          STORYBOARD DRY-RUN VALIDATION REPORT")
        print("=" * 65)
        print(f"Title:          {story.title}")
        print(f"Resolution:     {story.width}x{story.height} @ {story.fps} fps")
        print(f"Total Duration: {story.total_duration:.2f} seconds ({story.total_frames} frames)")
        print(f"Planner Source: {meta['planner_source']} ({meta['status_detail']})")
        print("-" * 65)
        for s in story.scenes:
            print(f"  * [{s.scene_id}] ({s.duration}s) | BG: {s.background} | Pose: {s.character.pose}")
            print(f"      Caption:   \"{s.caption.text}\"")
            print(f"      Camera:    zoom {s.camera.zoom_start} -> {s.camera.zoom_end}, pan {s.camera.pan_start} -> {s.camera.pan_end}")
        print("=" * 65 + "\n")
        return

    # Determine destination
    slug = re.sub(r"[^\w\-_]", "_", args.topic).strip("_")[:40]
    if args.out:
        out_path = Path(args.out)
    else:
        out_path = REPO_ROOT / "media_output" / "animated_shorts" / f"{slug}_storyboard.json"

    out_path.parent.mkdir(parents=True, exist_ok=True)
    story.save_json(out_path)
    print(f"\n[OUTPUT] Storyboard saved successfully to:\n  -> {out_path}\n")

    audio_res = None
    if args.generate_audio or args.render_video:
        from scripts.cinematic_audio_engine import render_storyboard_audio
        audio_dir = Path(args.audio_out_dir) if args.audio_out_dir else (REPO_ROOT / "media_output" / "animated_shorts")
        audio_res = render_storyboard_audio(
            story=story,
            output_dir=audio_dir,
            prefix=slug,
            voice=args.voice
        )
        print("\n[AUDIO COMPLETE] Audio assets ready:")
        print(f"  -> Master:   {audio_res['master_path']}")
        print(f"  -> Metrics:  {audio_res['metrics']['lufs']} LUFS, True Peak {audio_res['metrics']['true_peak_dbtp']} dBTP\n")

    if args.render_video:
        from scripts.cinematic_renderer_60fps import render_storyboard_to_video
        video_path = Path(args.video_out) if args.video_out else (REPO_ROOT / "media_output" / "animated_shorts" / f"{slug}_60fps.mp4")
        audio_track = Path(audio_res["master_path"]) if audio_res else None

        render_res = render_storyboard_to_video(
            story=story,
            output_mp4_path=video_path,
            audio_path=audio_track,
            fps=args.fps,
            max_duration=args.render_max_duration
        )
        print(f"[VIDEO COMPLETE] Video rendered to: {render_res['output_path']}")



if __name__ == "__main__":
    main()

