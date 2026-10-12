"""
Tiny Tales TV (@TinyTalesTV1230) — Kids Moral Stories Short Generator
=====================================================================
Automated original kids moral story generation pipeline:
- Playful / gentle narration (ElevenLabs Jessica / Edge-TTS Jenny)
- Curated cute cartoon animation B-roll (Pixabay / Pexels)
- Dynamic colorful ASS subtitles
- Sparkle & pop sound design
- Automatic queueing into data/kids_shorts/kids_shorts_queue.json
"""

import os
import sys
import io
import argparse

from pathlib import Path

# Add repo root to sys.path
REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

# Set environment profile before importing engine modules
os.environ["ENGINE_PROFILE"] = "kids"

# Force UTF-8 on Windows
if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

from scripts.faceless_engine.pipeline import generate_short


def main():
    parser = argparse.ArgumentParser(description="Tiny Tales TV — Kids Shorts Generator")
    parser.add_argument("--topic", type=str, default=None, help="Theme/character for the story")
    parser.add_argument("--batch", type=int, default=1, help="Number of shorts to generate")
    args = parser.parse_args()

    print("=" * 70)
    print("      TINY TALES TV (@TinyTalesTV1230) — KIDS SHORTS ENGINE")
    print("=" * 70)

    for i in range(args.batch):
        print(f"\n>>> Generating Story {i + 1}/{args.batch} <<<")
        generate_short(topic=args.topic)


if __name__ == "__main__":
    main()
