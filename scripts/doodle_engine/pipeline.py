"""
Autonomous Doodle Video Generation Pipeline
Executes the complete end-to-end workflow inspired by the viral stickman tutorial:
1. Viral Topic & Script Generation
2. Voiceover Synthesis (Edge-TTS / ElevenLabs)
3. Whisper Pause Detection & Sentence Segmentation
4. Stick-Figure Scene Prompt Building
5. Free Batch AI Image Generation
6. Precision Timeline Assembly & Subtitle Burn-in
7. Viral Metadata & 5-Variant Thumbnail Generation
"""

import sys
import io
import time
import argparse
import re
from pathlib import Path

# Force UTF-8 stdout on Windows
if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

from .config import OUTPUT_DIR, TEMP_DIR, DEFAULT_EDGE_VOICE, FORMATS
from .script_generator import generate_topic_ideas, generate_script
from .voice_transcriber import generate_voiceover, align_scenes_to_pauses
from .prompt_builder import build_scene_prompts
from .image_generator import batch_generate_images
from .video_assembler import assemble_video
from .metadata_generator import generate_metadata_and_thumbnails


def run_doodle_pipeline(
    topic: str = None,
    video_format: str = "shorts",
    voice: str = DEFAULT_EDGE_VOICE,
    no_subs: bool = False
) -> Path:
    """Executes the full automated doodle video generation pipeline."""
    start_time = time.time()
    print("=" * 70)
    print("       VIRAL STICKMAN / DOODLE VIDEO ENGINE (0 TO 100)")
    print("=" * 70)
    print(f"Format: {video_format.upper()} ({FORMATS.get(video_format, FORMATS['shorts'])['aspect_ratio']})")
    print(f"Voice:  {voice}")

    # 1. Topic selection
    if not topic:
        print("\n[STEP 1/7] No topic specified. Generating 5 viral topic ideas...")
        ideas = generate_topic_ideas(5)
        for itm in ideas:
            print(f"  [{itm.get('id', 1)}] {itm.get('title')}")
            print(f"      Hook: {itm.get('hook')}")
        selected_idea = ideas[0]
        topic = selected_idea["title"]
        print(f"\n-> Auto-selected Top Idea: \"{topic}\"")
    else:
        print(f"\n[STEP 1/7] Target Topic: \"{topic}\"")

    # Safe folder name
    safe_slug = re.sub(r"[^\w\-_]", "_", topic).strip("_")[:40]
    project_dir = OUTPUT_DIR / f"{int(time.time())}_{safe_slug}"
    project_dir.mkdir(parents=True, exist_ok=True)

    # 2. Generate Storytelling Script
    print("\n[STEP 2/7] Generating viral stick figure storytelling script...")
    script_data = generate_script(topic, video_format=video_format)
    print(f"Title: {script_data.get('title')}")
    print(f"Hook:  {script_data.get('hook')}")
    print(f"Total Story Scenes: {len(script_data.get('scenes', []))}")

    # 3. Voiceover First
    print("\n[STEP 3/7] Synthesizing voiceover (Voiceover first, scenes second)...")
    audio_path = project_dir / "voiceover.mp3"
    generate_voiceover(script_data.get("full_script", ""), audio_path, voice=voice)

    # 4. Whisper Pause Alignment
    print("\n[STEP 4/7] Detecting acoustic pauses and sentence cut-points via faster-whisper...")
    aligned_scenes = align_scenes_to_pauses(audio_path, script_data.get("scenes", []))
    print(f"Aligned {len(aligned_scenes)} scenes directly to spoken pauses.")
    for s in aligned_scenes[:4]:
        print(f"  Scene #{s['scene_index']:02d} [{s['start_time']:.2f}s - {s['end_time']:.2f}s] ({s['duration']:.2f}s): {s['text'][:35]}...")

    # 5. Build Doodle Prompts
    print("\n[STEP 5/7] Building high-contrast doodle visual prompts...")
    prompt_records = build_scene_prompts(aligned_scenes, project_dir)

    # 6. Batch Generate Scene Images
    print("\n[STEP 6/7] Batch generating stickman illustration images...")
    image_paths = batch_generate_images(prompt_records, project_dir, video_format=video_format)

    # 7. Video Assembly & Subtitles
    print("\n[STEP 7/7] Assembling timeline and rendering video...")
    final_video_path = project_dir / f"{safe_slug}.mp4"
    assemble_video(
        scene_records=prompt_records,
        image_paths=image_paths,
        audio_path=audio_path,
        output_path=final_video_path,
        video_format=video_format,
        include_subtitles=not no_subs
    )

    # 8. Metadata and 5 High-CTR Thumbnails
    generate_metadata_and_thumbnails(
        script_data=script_data,
        scene_records=prompt_records,
        output_dir=project_dir,
        video_format=video_format
    )

    elapsed = time.time() - start_time
    print("\n" + "=" * 70)
    print(f"🎉 DOODLE VIDEO PIPELINE COMPLETED IN {elapsed:.1f} SECONDS!")
    print(f"📁 Output Directory: {project_dir}")
    print(f"🎬 Video File:       {final_video_path}")
    print(f"🖼️ Thumbnails:       {project_dir / 'thumbnails'}")
    print(f"📝 Prompts Manifest: {project_dir / 'prompts.txt'}")
    print(f"📊 Metadata:         {project_dir / 'metadata.json'}")
    print("=" * 70 + "\n")

    return final_video_path


def main():
    parser = argparse.ArgumentParser(description="Viral Doodle / Stick Figure Video Engine")
    parser.add_argument("--topic", type=str, default=None, help="Video topic or story premise")
    parser.add_argument("--format", choices=["shorts", "longform"], default="shorts", help="Video aspect ratio/format")
    parser.add_argument("--voice", type=str, default=DEFAULT_EDGE_VOICE, help="TTS voice key")
    parser.add_argument("--no-subs", action="store_true", help="Disable burned-in subtitles")
    args = parser.parse_args()

    run_doodle_pipeline(
        topic=args.topic,
        video_format=args.format,
        voice=args.voice,
        no_subs=args.no_subs
    )


if __name__ == "__main__":
    main()
