"""
Instagram Reels Video & Formatting Configuration
=================================================
Allows fine-tuning duration constraints, safe area placement, and hook timings.
"""

from pathlib import Path

# Duration constraints (in seconds)
MIN_CLIP_DURATION: float = 15.0
MAX_CLIP_DURATION: float = 30.0
TARGET_CLIP_DURATION: float = 25.0

# On-screen curiosity hook overlay settings
HOOK_OVERLAY_DURATION: float = 2.5  # duration in seconds to display on screen
HOOK_SAFE_AREA_Y_RATIO: float = 0.22  # vertical ratio from top (22%), avoiding IG header UI and bottom subtitles

# Visual Styling
BADGE_BG_COLOR = (12, 12, 12, 235)       # High-contrast dark badge
BADGE_BORDER_COLOR = (255, 255, 255, 220) # Bright crisp border
TEXT_COLOR = (255, 255, 255, 255)
SHADOW_COLOR = (0, 0, 0, 255)

# Primary & Fallback Fonts
WINDOWS_FONT_BOLD = Path("C:/Windows/Fonts/arialbd.ttf")
WINDOWS_FONT_EMOJI = Path("C:/Windows/Fonts/seguiemj.ttf")
LINUX_FONT_BOLD = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
LINUX_FONT_EMOJI = Path("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
