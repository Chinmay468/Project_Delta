"""
Configuration & Constants for Minimalist Animated Motivational Shorts Engine
=============================================================================
Output dimensions: 1080x1920 (9:16 Vertical Video)
Config-driven color themes, accessories, inner voice styles, and safe areas.
Zero legacy or clone themes.
"""

from pathlib import Path

# Paths
REPO_ROOT = Path(__file__).resolve().parent.parent.parent
ASSETS_DIR = REPO_ROOT / "assets"
FONTS_DIR = ASSETS_DIR / "fonts"
BLOCKLIST_PATH = ASSETS_DIR / "caption_blocklist.txt"
OUTPUT_DIR = REPO_ROOT / "media_output" / "minimalist_shorts"
TEMP_DIR = REPO_ROOT / "scratch" / "anim_temp"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
TEMP_DIR.mkdir(parents=True, exist_ok=True)

# Primary Font
INTER_FONT_PATH = FONTS_DIR / "Inter-Variable.ttf"

# Video Specifications
WIDTH = 1080
HEIGHT = 1920
FPS = 30
DEFAULT_DURATION = 35  # seconds

# Instagram Vertical Safe Areas (Avoid native UI overlays)
# Top: Profile header & search bar
# Bottom: Reel audio ticker, caption text, like/comment buttons
SAFE_AREA = {
    "top": 220,
    "bottom": 1620,
    "left": 90,
    "right": 990,
    "width": 900,
    "height": 1400
}

# =====================================================================
# CONFIG-DRIVEN VISUAL IDENTITY & THEMES (100% Original)
# =====================================================================
THEMES = {
    # 1. Warm Ochre + Ethereal Violet (Default: Human warmth vs mystical inner shadow)
    # Scarf is light high-contrast ivory-cream with warm golden tone, popping on phone screens
    "warm_ochre_violet": {
        "name": "Warm Ochre & Violet",
        "character_body": (228, 186, 110),        # Warm Ochre
        "character_shadow": (195, 155, 85),
        "character_outline": (30, 26, 20),
        "character_eye": (25, 22, 18),
        "accessory_primary": (47, 167, 160),       # High-Contrast Bright Teal Scarf (#2FA7A0)
        "accessory_stripe": (240, 230, 210),       # Center Ivory Silk Stripe (#F0E6D2)
        "accessory_trail": (36, 134, 128),         # Teal inner fold / secondary tail tone
        "inner_voice_body": (12, 10, 16),          # Midnight Void
        "inner_voice_glow": (168, 85, 247),        # Ethereal Violet Bloom
        "inner_voice_eye": (225, 160, 255),        # Glowing Violet Eye Slit
        "counter_dot": (168, 85, 247),             # Violet status dot
    },
    # 2. Soft Teal + Amber (Calm contemplation vs smoldering doubt)
    "soft_teal_amber": {
        "name": "Soft Teal & Amber",
        "character_body": (126, 200, 190),        # Soft Teal
        "character_shadow": (95, 160, 150),
        "character_outline": (18, 30, 28),
        "character_eye": (15, 25, 24),
        "accessory_primary": (255, 248, 228),      # High-Contrast Pale Saffron Scarf
        "accessory_trail": (232, 220, 190),
        "inner_voice_body": (12, 11, 10),
        "inner_voice_glow": (245, 158, 11),        # Amber Bloom
        "inner_voice_eye": (255, 200, 75),
        "counter_dot": (245, 158, 11),
    },
    # 3. Pale Lavender + Electric Blue (Dreamlike introspection vs cold electric critique)
    "pale_lavender_electric_blue": {
        "name": "Pale Lavender & Electric Blue",
        "character_body": (212, 196, 232),        # Pale Lavender
        "character_shadow": (175, 160, 198),
        "character_outline": (25, 20, 32),
        "character_eye": (20, 16, 28),
        "accessory_primary": (255, 252, 245),      # High-Contrast Pure Light Scarf
        "accessory_trail": (225, 222, 235),
        "inner_voice_body": (8, 10, 14),
        "inner_voice_glow": (0, 210, 255),         # Electric Blue Bloom
        "inner_voice_eye": (130, 240, 255),
        "counter_dot": (0, 210, 255),
    }
}

# Active Global Style Configuration
ACTIVE_THEME = "warm_ochre_violet"
INNER_VOICE_STYLE = "heavy_cloud"
ACCESSORY_STYLE = "scarf"
CHARACTER_TRAIT = "hair_tuft"  # Distinctive silhouette trait: "hair_tuft"

def get_current_theme():
    """Returns the color dictionary for the active theme."""
    return THEMES.get(ACTIVE_THEME, THEMES["warm_ochre_violet"])

# Universal Scenery & Atmosphere Colors (Dark Minimalist Aesthetic)
COLORS = {
    # Environment Bases
    "bg_pitch": (10, 11, 14),
    "bg_charcoal": (16, 17, 22),
    "bg_twilight": (22, 23, 30),
    
    # Lighting Accents
    "lamp_warm_glow": (255, 220, 150),
    "lamp_brass": (180, 140, 75),
    "river_water_deep": (11, 15, 24),
    "river_water_mid": (18, 25, 38),
    "river_reflection": (70, 85, 115),
    "rooftop_dusk_top": (18, 20, 32),
    "rooftop_dusk_mid": (48, 36, 58),
    "rooftop_dusk_horizon": (115, 68, 76),
    "sunrise_sky_top": (15, 16, 26),
    "sunrise_sky_mid": (75, 38, 62),
    "sunrise_sky_glow": (210, 95, 45),
    "sunrise_gold": (255, 195, 75),
    
    # UI & Text
    "text_white": (255, 255, 255),
    "text_subtle": (180, 180, 190),
    "pill_bg": (16, 18, 24, 205),
    "pill_border": (45, 48, 62, 180),
}
