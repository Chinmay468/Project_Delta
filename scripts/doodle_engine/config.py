"""
Configuration for Doodle / Stick Figure Video Engine
Supports both Shorts (9:16, 1080x1920) and Long-Form (16:9, 1920x1080)
"""

import os
from pathlib import Path
from dotenv import load_dotenv

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
CONFIG_DIR = REPO_ROOT / "config"
ENV_FILE = CONFIG_DIR / ".env"
if ENV_FILE.exists():
    load_dotenv(ENV_FILE)
else:
    load_dotenv()

# API Keys
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_API_KEY_2 = os.getenv("GROQ_API_KEY_2", "")
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY", "")
ELEVENLABS_VOICE_ID = os.getenv("ELEVENLABS_VOICE_ID", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# Directory Paths
OUTPUT_DIR = REPO_ROOT / "media_output" / "doodle_videos"
TEMP_DIR = REPO_ROOT / "scratch" / "doodle_temp"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
TEMP_DIR.mkdir(parents=True, exist_ok=True)

# Formats
FORMATS = {
    "shorts": {
        "width": 1080,
        "height": 1920,
        "aspect_ratio": "9:16",
        "target_scenes": (8, 12),
        "target_words": (130, 160),
    },
    "longform": {
        "width": 1920,
        "height": 1080,
        "aspect_ratio": "16:9",
        "target_scenes": (25, 45),
        "target_words": (450, 750),
    }
}

# Voices
DEFAULT_EDGE_VOICE = "en-US-ChristopherNeural"  # Authoritative, engaging storytelling voice
ALTERNATIVE_VOICES = {
    "storyteller": "en-US-ChristopherNeural",
    "relatable_guy": "en-US-GuyNeural",
    "expressive_female": "en-US-JennyNeural",
    "deep_documentary": "en-GB-RyanNeural",
    "hindi_story": "hi-IN-MadhurNeural"
}

# Doodle Image Visual Style Prompt Template
# Minimalist, hand-drawn stick figure aesthetic matching viral YouTube channels
DOODLE_STYLE_PREFIX = (
    "Minimalist black and white hand-drawn stick figure doodle, clean off-white paper background, "
    "rough expressive pencil sketch, simple bold line art, funny cute meme style, high contrast: "
)
DOODLE_STYLE_SUFFIX = ", clean minimalist line drawing, no colors, no photographic textures"

# Font settings for burned-in subtitles
SUBTITLE_FONT = "Impact"
SUBTITLE_FONT_SIZE = 58
