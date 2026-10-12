"""
Autonomous Faceless Shorts Generation Pipeline
==============================================
Fully automated 0 to 100 execution:
1. Script Generation (Viral hook + Scene cues)
2. Voiceover Synthesis (Edge-TTS Neural / ElevenLabs)
3. B-Roll Media Retrieval (Pexels / Pixabay / Cinematic fallback)
4. Dynamic Word-by-Word Subtitle Animation (faster-whisper)
5. Multi-Track Video Assembly & FFmpeg Rendering
6. Queue Registration (ready for YouTube & Instagram)
"""

import sys
import io
import time
import argparse
from pathlib import Path

# Force UTF-8 on Windows
if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

from .config import OUTPUT_DIR, DEFAULT_VOICE, REPO_ROOT, IS_KIDS, CHANNEL_NAME, CHANNEL_HANDLE
from .script_writer import get_or_generate_script
from .voice_engine import synthesize_narration
from .media_fetcher import get_broll_for_scenes
from .subtitle_engine import create_subtitles
from .sfx_engine import build_sfx_track
from .video_composer import render_short
from .queue_manager import add_item_to_queue


def generate_short(topic: str = None, voice: str = DEFAULT_VOICE, auto_queue: bool = True) -> dict:
    """
    Executes the entire 0 to 100 faceless short creation pipeline.
    Returns: Dictionary with metadata, paths, and status.
    """
    start_time = time.time()
    print("=" * 65)
    print("      AUTONOMOUS FACELESS SHORTS ENGINE (0 TO 100)")
    print("=" * 65)

    # 1. Generate Script
    print("\n[STEP 1/5] Generating High-Retention Script...")
    script_data = get_or_generate_script(topic)
    title = script_data.get("title", "The Hidden Truth About Wealth")
    hook = script_data.get("hook", "")
    scenes = script_data.get("scenes", [])
    tags = script_data.get("tags", ["#wealth #money #mindset #shorts"])
    print(f"Title: {title}")
    print(f"Hook:  {hook}")
    print(f"Total Scenes: {len(scenes)}")

    full_narration_text = " ".join(s["text"] for s in scenes)

    # 2. Voiceover Synthesis
    print("\n[STEP 2/5] Synthesizing Ultra-Realistic Voiceover...")
    safe_slug = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in title)[:30].strip("_")
    voice_file_name = f"voice_{safe_slug}_{int(time.time())}.mp3"
    audio_path, total_duration = synthesize_narration(full_narration_text, output_filename=voice_file_name, voice=voice)
    print(f"Total Duration: {total_duration:.2f} seconds")

    # Calculate proportional duration per scene
    total_chars = sum(len(s["text"]) for s in scenes)
    scene_durations = [(len(s["text"]) / max(1, total_chars)) * total_duration for s in scenes]

    # 3. Retrieve and Standardize B-Roll
    print("\n[STEP 3/5] Sourcing Vertical 9:16 B-Roll Clips...")
    broll_clips = get_broll_for_scenes(scenes, scene_durations)
    print(f"Prepared {len(broll_clips)} video clips.")

    # 4. Generate Dynamic Subtitles
    print("\n[STEP 4/6] Transcribing and Animating Word-by-Word Subtitles...")
    sub_file_name = f"sub_{safe_slug}_{int(time.time())}.ass"
    subtitles_path = create_subtitles(audio_path, output_filename=sub_file_name)

    # 5. Layer Cinematic Sound Effects
    print("\n[STEP 5/6] Generating Synchronized Cinematic Sound Effects...")
    sfx_path = build_sfx_track(scene_durations, total_duration)

    # 6. Composite and Render Final MP4
    print("\n[STEP 6/6] Assembling Full Video & Rendering in FFmpeg...")
    final_output_path = OUTPUT_DIR / f"{safe_slug}.mp4"
    render_short(
        clips=broll_clips,
        audio_path=audio_path,
        subtitles_path=subtitles_path,
        output_path=final_output_path,
        total_duration=total_duration,
        sfx_path=sfx_path
    )

    elapsed = time.time() - start_time
    print("\n" + "=" * 65)
    print(f"🎉 RENDER COMPLETE in {elapsed:.1f}s!")
    print(f"📁 Video Location: {final_output_path}")
    print(f"📊 Duration:       {total_duration:.1f}s")
    print("=" * 65)

    if IS_KIDS:
        moral = script_data.get("moral", "")
        desc = f"{title}\n\n{hook}\n\nMoral of the story: {moral}\n\nSubscribe to {CHANNEL_HANDLE} for daily magical stories & adventures!\n\n{' '.join(tags)}"
        item_id = f"kids_{int(time.time())}"
    else:
        desc = f"{title}\n\n{hook}\n\nSubscribe for daily wealth and psychology secrets!\n\n{' '.join(tags)}"
        item_id = f"wealth_{int(time.time())}"

    item_data = {
        "id": item_id,
        "title": title,
        "description": desc,
        "tags": tags,
        "local_path": str(final_output_path),
        "duration": round(total_duration, 2),
        "status": "rendered"
    }

    if auto_queue:
        add_item_to_queue(item_data)

    return item_data


def main():
    parser = argparse.ArgumentParser(description="Autonomous Faceless Shorts Engine")
    parser.add_argument("--profile", type=str, default=None, choices=["wealth", "kids"], help="Engine profile: wealth or kids")
    parser.add_argument("--topic", type=str, default=None, help="Custom topic for the video")
    parser.add_argument("--voice", type=str, default=None, help="Voice name to use")
    parser.add_argument("--batch", type=int, default=1, help="Number of shorts to generate in batch")
    args = parser.parse_args()

    if args.profile:
        import os
        os.environ["ENGINE_PROFILE"] = args.profile

    voice_to_use = args.voice or DEFAULT_VOICE

    for i in range(args.batch):
        print(f"\n>>> Running Job {i + 1}/{args.batch} <<<")
        generate_short(topic=args.topic, voice=voice_to_use)


if __name__ == "__main__":
    main()
