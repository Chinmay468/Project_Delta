"""
Configuration & Environment Settings for Faceless Shorts Engine
"""
import os
import sys
from pathlib import Path
from dotenv import dotenv_values

# Channel profile: "wealth" (The Asset Vault, default) or "kids" (Tiny Tales TV)
PROFILE = os.getenv("ENGINE_PROFILE", "wealth").lower()
IS_KIDS = PROFILE == "kids"
_SLUG = "kids_shorts" if IS_KIDS else "wealth_shorts"

# Root paths
ENGINE_DIR = Path(__file__).resolve().parent
REPO_ROOT = ENGINE_DIR.parent.parent
CONFIG_DIR = REPO_ROOT / "config"
DATA_DIR = REPO_ROOT / "data" / _SLUG
ASSETS_DIR = REPO_ROOT / "assets"
BROLL_DIR = ASSETS_DIR / ("broll_kids" if IS_KIDS else "broll")
MUSIC_DIR = ASSETS_DIR / ("music_kids" if IS_KIDS else "music")
SFX_DIR = ASSETS_DIR / "sfx"
OUTPUT_DIR = REPO_ROOT / "media_output" / _SLUG
TEMP_DIR = REPO_ROOT / "temp_render"

# Create directories
for d in [DATA_DIR, ASSETS_DIR, BROLL_DIR, MUSIC_DIR, SFX_DIR, OUTPUT_DIR, TEMP_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# Load environment
ENV_FILE = CONFIG_DIR / ".env"
ENV_VARS = dotenv_values(str(ENV_FILE)) if ENV_FILE.exists() else {}

# API Keys
PEXELS_API_KEY = ENV_VARS.get("PEXELS_API_KEY", os.getenv("PEXELS_API_KEY", ""))
PIXABAY_API_KEY = ENV_VARS.get("PIXABAY_API_KEY", os.getenv("PIXABAY_API_KEY", ""))
FREESOUND_API_KEY = ENV_VARS.get("FREESOUND_API_KEY", os.getenv("FREESOUND_API_KEY", ""))
GROQ_API_KEY = ENV_VARS.get("GROQ_API_KEY", os.getenv("GROQ_API_KEY", ""))
GROQ_API_KEY_2 = ENV_VARS.get("GROQ_API_KEY_2", os.getenv("GROQ_API_KEY_2", ""))
GEMINI_API_KEY = ENV_VARS.get("GEMINI_API_KEY", os.getenv("GEMINI_API_KEY", ""))
ELEVENLABS_API_KEY = ENV_VARS.get("ELEVENLABS_API_KEY", os.getenv("ELEVENLABS_API_KEY", ""))
ELEVENLABS_VOICE_ID = ENV_VARS.get("ELEVENLABS_VOICE_ID", os.getenv("ELEVENLABS_VOICE_ID", ""))

# Voice settings (Edge-TTS default: deep, articulate male narrator)
DEFAULT_VOICE = "en-US-ChristopherNeural"
ALTERNATIVE_VOICES = [
    "en-US-GuyNeural",
    "en-US-AndrewNeural",
    "en-US-EricNeural",
    "en-US-BrianNeural"
]

# Per-channel identity
if IS_KIDS:
    ELEVENLABS_VOICE_ID = "cgSgspJ2msm6clMCkdW9"  # Jessica - Playful, Bright, Warm
    DEFAULT_VOICE = "en-US-JennyNeural"
    CHANNEL_NAME = ENV_VARS.get("KIDS_EN_CHANNEL_NAME") or "Tiny Tales TV"
    CHANNEL_HANDLE = ENV_VARS.get("KIDS_EN_HANDLE") or "@TinyTalesTV1230"
    QUEUE_FILENAME = "kids_shorts_queue.json"
    NICHE = "Kids Moral Stories"
else:
    CHANNEL_NAME = ENV_VARS.get("YOUTUBE_CHANNEL_NAME") or "The Asset Vault"
    CHANNEL_HANDLE = ENV_VARS.get("YOUTUBE_HANDLE") or "@theassetvault000"
    QUEUE_FILENAME = "wealth_shorts_queue.json"
    NICHE = "Wealth & Money Psychology"

# Video settings
VIDEO_WIDTH = 1080
VIDEO_HEIGHT = 1920
VIDEO_FPS = 30
MAX_SHORT_DURATION = 58  # Max seconds (keep under 60 for YouTube Shorts & Reels)
MIN_SHORT_DURATION = 35

# Subtitle styling (Alex Hormozi / High-Retention style)
SUBTITLE_FONT = "Arial"
SUBTITLE_FONT_SIZE = 75
SUBTITLE_PRIMARY_COLOR = "&H00FFFFFF&"      # Bright White
SUBTITLE_HIGHLIGHT_COLOR = "&H002BF7FF&"    # Vibrant Electric Gold / Yellow
SUBTITLE_OUTLINE_COLOR = "&H00000000&"      # Solid Black Outline
SUBTITLE_OUTLINE_WIDTH = 5
SUBTITLE_SHADOW_OFFSET = 3
