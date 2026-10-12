"""
Animation Renderer 60 FPS (Step 4 High-Framerate Multiprocessing Engine)
=========================================================================
Features:
- Native 60 fps (or 24 fps for --preview), all motion 100% time-based
- Micro-motion on all holds (camera drift, breathing bob, particles) => duplicate frames <= 3%
- Static layer caching per scene/location
- Multiprocessing (--workers N, default CPU count - 1)
- Raw RGBA frame piping directly into FFmpeg stdin (ZERO PNG sequences on disk)
- Per-scene/per-shot segment caching with --resume
- Flags: --preview (540x960, 24 fps), --scene N, --from/--to (seconds), --shots shot_00,shot_05,...,
         --no-audio, --dry-run, --benchmark, --workers N, --resume, --out PATH
- FFmpeg Encode: H.264, yuv420p, +faststart, 1080x1920 (or 540x960), 60 fps, AAC 192k
"""

import argparse
import hashlib
import json
import math
import multiprocessing as mp
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Any

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.minimalist_shorts_engine.config import (
    WIDTH as NATIVE_W, HEIGHT as NATIVE_H, OUTPUT_DIR, INTER_FONT_PATH, BLOCKLIST_PATH, THEMES
)
from scripts.minimalist_shorts_engine.character import MinimalistCharacter
from scripts.minimalist_shorts_engine.shadow import InnerVoiceShadow
from scripts.minimalist_shorts_engine.backgrounds import (
    render_desk_window,
    render_rooftop_dusk,
    render_riverside_path,
    render_workshop_studio,
    render_hill_sunrise,
    apply_vignette,
    create_gradient_canvas
)
from scripts.minimalist_shorts_engine.text_utils import render_caption, render_week_counter
from scripts.minimalist_shorts_engine.audio_engine import generate_soundtrack

CACHE_DIR = REPO_ROOT / "tmp" / "render_segments"
CACHE_DIR.mkdir(parents=True, exist_ok=True)
STORYBOARD_PATH = REPO_ROOT / "data" / "long_film_storyboard_cue_sheet.json"
ENGINE_VERSION = "2.1.0"


def get_codebase_hash() -> str:
    """Calculates SHA256 of all engine source files and assets to invalidate stale renders."""
    hasher = hashlib.sha256()
    hasher.update(ENGINE_VERSION.encode("utf-8"))
    files_to_hash = [
        Path(__file__).resolve(),
        REPO_ROOT / "scripts" / "minimalist_shorts_engine" / "character.py",
        REPO_ROOT / "scripts" / "minimalist_shorts_engine" / "backgrounds.py",
        REPO_ROOT / "scripts" / "minimalist_shorts_engine" / "shadow.py",
        REPO_ROOT / "scripts" / "minimalist_shorts_engine" / "text_utils.py",
        REPO_ROOT / "scripts" / "minimalist_shorts_engine" / "config.py",
        INTER_FONT_PATH,
        BLOCKLIST_PATH
    ]
    for p in files_to_hash:
        if p.exists():
            hasher.update(p.read_bytes())
    return hasher.hexdigest()


def compute_shot_cache_key(shot_meta: dict, width: int, height: int, fps: int) -> str:
    """Computes deterministic 16-character SHA256 cache key for a shot."""
    hasher = hashlib.sha256()
    hasher.update(shot_meta["shot_id"].encode("utf-8"))
    hasher.update(json.dumps(shot_meta, sort_keys=True).encode("utf-8"))
    hasher.update(f"{width}x{height}@{fps}@{ENGINE_VERSION}".encode("utf-8"))
    hasher.update(get_codebase_hash().encode("utf-8"))
    return hasher.hexdigest()[:16]


def clean_cache() -> int:
    """Removes all cached segment and stitched files from CACHE_DIR."""
    count = 0
    if CACHE_DIR.exists():
        for p in CACHE_DIR.glob("*"):
            if p.is_file() and (p.name.startswith("segment_") or p.name.startswith("stitched_") or p.name == "concat_list.txt"):
                try:
                    p.unlink()
                    count += 1
                except Exception:
                    pass
    return count


def ease_cubic_in_out(t: float) -> float:
    t = max(0.0, min(1.0, t))
    if t < 0.5:
        return 4.0 * t * t * t
    else:
        return 1.0 - math.pow(-2.0 * t + 2.0, 3.0) / 2.0


def ease_cubic_out(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1.0 - math.pow(1.0 - t, 3.0)


# =====================================================================
# 1. PROCEDURAL BACKGROUND RENDERERS & LAYER CACHE
# =====================================================================
class BackgroundCache:
    _cache: Dict[str, Image.Image] = {}

    @classmethod
    def get_static_bg(cls, location: str, width: int, height: int, shot_id: str = "") -> Image.Image:
        key = f"{location}_{shot_id}_{width}x{height}"
        if key in cls._cache:
            return cls._cache[key].copy()

        # Generate base canvas tailored to shot composition
        if shot_id == "shot_00":
            bg = cls._render_underpass_shot00(width, height)
        elif shot_id == "shot_18":
            bg = cls._render_underpass_shot18(width, height)
        elif shot_id == "shot_20":
            bg = cls._render_underpass_shot20(width, height)
        elif "metro_underpass" in location:
            bg = cls._render_underpass(width, height)
        elif "city_alley" in location:
            bg = cls._render_alley(width, height)
        elif "mountain_ice_blizzard" in location:
            bg = cls._render_blizzard_base(width, height)
        elif "insert_drop_plan_pages" in location:
            bg = cls._render_drop_pages_base(width, height)
        elif "insert_tying_scarf" in location:
            bg = cls._render_tying_scarf_base(width, height)
        elif "insert_ice_axe_arrest" in location:
            bg = cls._render_axe_crevice_base(width, height)
        elif "mountain_summit" in location or "summit" in location or shot_id == "shot_41":
            bg = cls._render_summit_base(width, height)
        elif "workshop" in location:
            base = render_workshop_studio()
            bg = base.resize((width, height), Image.Resampling.LANCZOS)
        elif "riverside" in location:
            base = render_riverside_path()
            bg = base.resize((width, height), Image.Resampling.LANCZOS)
        else:
            base = render_desk_window()
            bg = base.resize((width, height), Image.Resampling.LANCZOS)

        cls._cache[key] = bg
        return bg.copy()

    @staticmethod
    def _render_underpass_shot00(w: int, h: int) -> Image.Image:
        """Composition 1: Low-angle view looking up into cavernous tunnel arch, low horizon."""
        scale = w / 1080.0
        bg = create_gradient_canvas((8, 10, 16), (22, 26, 38)).resize((w, h))
        draw = ImageDraw.Draw(bg)
        gy = int(1640 * scale)

        # Deep receding ceiling arches overhead
        for arch_r, arch_y in [(int(420 * scale), int(420 * scale)), (int(360 * scale), int(560 * scale)), (int(300 * scale), int(700 * scale))]:
            draw.arc([w // 2 - arch_r, arch_y - arch_r, w // 2 + arch_r, arch_y + arch_r], start=180, end=0, fill=(16, 20, 30), width=int(18 * scale))

        # Tunnel portal glow at distant low horizon
        portal = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        p_draw = ImageDraw.Draw(portal)
        p_draw.ellipse([w // 2 - int(240 * scale), gy - int(180 * scale), w // 2 + int(240 * scale), gy + int(100 * scale)], fill=(40, 52, 75, 70))
        bg = Image.alpha_composite(bg, portal.filter(ImageFilter.GaussianBlur(int(35 * scale))))
        draw = ImageDraw.Draw(bg)

        # Peripheral columns only (none blocking center)
        for col_x in [int(70 * scale), w - int(70 * scale)]:
            cw = int(55 * scale)
            draw.rectangle([col_x - cw, int(200 * scale), col_x + cw, gy], fill=(18, 22, 32), outline=(28, 34, 48), width=2)

        # High ceiling industrial girders
        for g_y in [int(160 * scale), int(280 * scale)]:
            draw.rectangle([0, g_y, w, g_y + int(28 * scale)], fill=(12, 14, 20), outline=(24, 30, 42), width=2)

        # High ceiling lamp casting broad diffused cone
        lamp_x, lamp_y = w // 2, int(160 * scale)
        lamp_glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(lamp_glow).polygon([(lamp_x, lamp_y), (int(80 * scale), gy), (w - int(80 * scale), gy)], fill=(255, 215, 130, 24))
        bg = Image.alpha_composite(bg, lamp_glow.filter(ImageFilter.GaussianBlur(int(40 * scale))))
        draw = ImageDraw.Draw(bg)

        # Wet asphalt ground at bottom
        draw.polygon([(0, gy), (w, gy), (w, h), (0, h)], fill=(14, 16, 22))
        draw.line([(0, gy), (w, gy)], fill=(38, 46, 62), width=3)
        # Wet ground reflections
        draw.ellipse([int(180 * scale), gy + int(20 * scale), int(880 * scale), h + int(40 * scale)], fill=(20, 26, 38), outline=(42, 54, 76), width=2)
        return apply_vignette(bg, 0.40)

    @staticmethod
    def _render_underpass_shot18(w: int, h: int) -> Image.Image:
        """Composition 2: High 3/4 angle looking down, high ground line, angled retaining wall & puddle."""
        scale = w / 1080.0
        bg = create_gradient_canvas((12, 14, 22), (24, 28, 38)).resize((w, h))
        draw = ImageDraw.Draw(bg)
        gy = int(1180 * scale)

        # Diagonal concrete retaining wall / abutment slicing across upper frame
        draw.polygon([(0, int(620 * scale)), (w, int(1020 * scale)), (w, gy), (0, gy)], fill=(20, 24, 34), outline=(32, 38, 52), width=2)
        for joint_x in range(int(100 * scale), w, int(180 * scale)):
            draw.line([(joint_x, int(620 * scale) + int(joint_x * 0.4)), (joint_x, gy)], fill=(28, 34, 46), width=2)

        # Column on far left
        col_x = int(140 * scale)
        cw = int(50 * scale)
        draw.rectangle([col_x - cw, int(200 * scale), col_x + cw, gy], fill=(22, 26, 36), outline=(34, 40, 54), width=2)
        for sy in range(int(700 * scale), gy, int(35 * scale)):
            draw.polygon([(col_x - cw, sy), (col_x + cw, sy + int(18 * scale)), (col_x + cw, sy + int(28 * scale)), (col_x - cw, sy + int(10 * scale))], fill=(190, 155, 30, 160))

        # Angled streetlamp on wall throwing diagonal beam onto puddle zone
        lx, ly = int(220 * scale), int(560 * scale)
        spot = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(spot).polygon([(lx, ly), (int(260 * scale), int(1650 * scale)), (int(780 * scale), int(1550 * scale))], fill=(255, 210, 120, 32))
        bg = Image.alpha_composite(bg, spot.filter(ImageFilter.GaussianBlur(int(36 * scale))))
        draw = ImageDraw.Draw(bg)

        # Vast wet asphalt ground expanse from gy downwards
        draw.polygon([(0, gy), (w, gy), (w, h), (0, h)], fill=(16, 18, 25))
        draw.line([(0, gy), (w, gy)], fill=(42, 50, 68), width=3)

        # Granite drainage curb & wide puddle pool where pages land
        curb_y = gy + int(60 * scale)
        draw.rectangle([0, curb_y, w, curb_y + int(22 * scale)], fill=(28, 32, 44), outline=(45, 52, 68), width=2)
        draw.ellipse([int(260 * scale), curb_y + int(40 * scale), int(820 * scale), curb_y + int(360 * scale)], fill=(18, 24, 36), outline=(50, 66, 92), width=2)
        return apply_vignette(bg, 0.38)

    @staticmethod
    def _render_underpass_shot20(w: int, h: int) -> Image.Image:
        """Composition 3: Wide pull-back shot with prominent central pillar, hazard stripes and sodium lamp."""
        scale = w / 1080.0
        bg = create_gradient_canvas((10, 12, 18), (20, 24, 34)).resize((w, h))
        draw = ImageDraw.Draw(bg)
        gy = int(1400 * scale)

        # Symmetrical recessed arches flanking left and right
        for ax in [int(180 * scale), int(900 * scale)]:
            draw.arc([ax - int(100 * scale), int(340 * scale), ax + int(100 * scale), int(700 * scale)], start=180, end=0, fill=(16, 20, 28), width=int(12 * scale))

        # Heavy steel ceiling truss girders
        for g_y in [int(220 * scale), int(340 * scale), int(460 * scale)]:
            draw.rectangle([0, g_y, w, g_y + int(32 * scale)], fill=(14, 16, 22), outline=(28, 34, 46), width=2)

        # PROMINENT CENTRAL COLUMN with hazard warning stripes
        col_x = int(540 * scale)
        cw = int(68 * scale)
        draw.rectangle([col_x - cw, int(180 * scale), col_x + cw, gy], fill=(24, 28, 38), outline=(38, 44, 58), width=3)
        for sy in range(int(850 * scale), gy, int(38 * scale)):
            draw.polygon([(col_x - cw, sy), (col_x + cw, sy + int(22 * scale)), (col_x + cw, sy + int(34 * scale)), (col_x - cw, sy + int(12 * scale))], fill=(210, 165, 25, 200))

        # Overhead industrial sodium lamp fixture right above central pillar
        lamp_x, lamp_y = col_x, int(220 * scale)
        draw.rectangle([lamp_x - int(32 * scale), lamp_y - int(10 * scale), lamp_x + int(32 * scale), lamp_y + int(10 * scale)], fill=(55, 60, 72))
        draw.ellipse([lamp_x - int(16 * scale), lamp_y + int(4 * scale), lamp_x + int(16 * scale), lamp_y + int(20 * scale)], fill=(255, 215, 120))
        lamp_glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(lamp_glow).polygon([(lamp_x, lamp_y + int(16 * scale)), (lamp_x - int(240 * scale), gy), (lamp_x + int(240 * scale), gy)], fill=(255, 205, 110, 36))
        bg = Image.alpha_composite(bg, lamp_glow.filter(ImageFilter.GaussianBlur(int(26 * scale))))
        draw = ImageDraw.Draw(bg)

        # Wet asphalt ground
        draw.polygon([(0, gy), (w, gy), (w, h), (0, h)], fill=(15, 18, 24))
        draw.line([(0, gy), (w, gy)], fill=(40, 48, 64), width=3)
        # Wet ground puddle pool at base of pillar
        draw.ellipse([int(300 * scale), gy + int(30 * scale), int(780 * scale), gy + int(240 * scale)], fill=(18, 24, 35), outline=(48, 62, 85), width=2)
        return apply_vignette(bg, 0.42)

    @staticmethod
    def _render_underpass(w: int, h: int) -> Image.Image:
        scale = w / 1080.0
        bg = create_gradient_canvas((10, 12, 18), (20, 24, 34)).resize((w, h))
        draw = ImageDraw.Draw(bg)
        gy = int(1420 * scale)
        for ax in [int(220 * scale), int(540 * scale), int(860 * scale)]:
            draw.arc([ax - int(110 * scale), int(340 * scale), ax + int(110 * scale), int(700 * scale)], start=180, end=0, fill=(16, 20, 28), width=int(12 * scale))
        for col_x in [int(160 * scale), int(480 * scale), int(800 * scale)]:
            cw = int(48 * scale)
            draw.rectangle([col_x - cw, int(180 * scale), col_x + cw, gy], fill=(22, 26, 36), outline=(32, 38, 50), width=2)
        draw.polygon([(0, gy), (w, gy), (w, h), (0, h)], fill=(16, 18, 24))
        draw.line([(0, gy), (w, gy)], fill=(40, 48, 62), width=3)
        return apply_vignette(bg, 0.40)

    @staticmethod
    def _render_alley(w: int, h: int) -> Image.Image:
        scale = w / 1080.0
        bg = create_gradient_canvas((14, 16, 24), (26, 28, 38)).resize((w, h))
        draw = ImageDraw.Draw(bg)
        gy = int(1380 * scale)
        for bx, bw, bh in [(int(280 * scale), int(120 * scale), int(620 * scale)),
                           (int(420 * scale), int(150 * scale), int(540 * scale)),
                           (int(590 * scale), int(140 * scale), int(670 * scale))]:
            draw.rectangle([bx, bh, bx + bw, gy], fill=(18, 20, 28))
        draw.rectangle([0, 0, int(250 * scale), gy], fill=(24, 22, 28), outline=(36, 32, 40), width=3)
        draw.rectangle([w - int(240 * scale), 0, w, gy], fill=(24, 22, 28), outline=(36, 32, 40), width=3)
        for my in range(int(100 * scale), gy, int(35 * scale)):
            draw.line([(0, my), (int(250 * scale), my)], fill=(32, 28, 36), width=1)
            draw.line([(w - int(240 * scale), my), (w, my)], fill=(32, 28, 36), width=1)
        lx, ly = int(720 * scale), int(660 * scale)
        draw.line([(lx, ly), (lx, gy)], fill=(38, 42, 52), width=5)
        draw.ellipse([lx - 14, ly - 14, lx + 14, ly + 14], fill=(255, 230, 150))
        glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse([lx - int(160 * scale), ly - int(160 * scale), lx + int(160 * scale), ly + int(160 * scale)], fill=(255, 215, 120, 50))
        bg = Image.alpha_composite(bg, glow.filter(ImageFilter.GaussianBlur(int(36 * scale))))
        draw = ImageDraw.Draw(bg)
        draw.polygon([(0, gy), (w, gy), (w, h), (0, h)], fill=(18, 20, 26))
        return apply_vignette(bg, 0.38)

    @staticmethod
    def _render_blizzard_base(w: int, h: int) -> Image.Image:
        scale = w / 1080.0
        bg = create_gradient_canvas((16, 20, 32), (32, 40, 58)).resize((w, h))
        draw = ImageDraw.Draw(bg)
        draw.polygon([(0, int(980 * scale)), (int(280 * scale), int(720 * scale)), (int(560 * scale), int(880 * scale)), (int(820 * scale), int(680 * scale)), (w, int(840 * scale)), (w, h), (0, h)], fill=(24, 30, 44))
        draw.polygon([(0, int(640 * scale)), (int(280 * scale), int(880 * scale)), (int(120 * scale), int(1180 * scale)), (0, int(1300 * scale))], fill=(20, 24, 34))
        draw.polygon([(w - int(240 * scale), int(880 * scale)), (w - int(120 * scale), int(640 * scale)), (w, int(760 * scale)), (w, int(1200 * scale)), (w - int(180 * scale), int(1100 * scale))], fill=(40, 60, 84))
        slope_rock = [(0, int(1540 * scale)), (int(380 * scale), int(1440 * scale)), (int(760 * scale), int(1310 * scale)), (w, int(1200 * scale)), (w, h), (0, h)]
        draw.polygon(slope_rock, fill=(28, 32, 42))
        ice_wedge = [(0, int(1540 * scale)), (int(380 * scale), int(1440 * scale)), (int(760 * scale), int(1310 * scale)), (w, int(1200 * scale)),
                     (w, int(1260 * scale)), (int(760 * scale), int(1360 * scale)), (int(380 * scale), int(1490 * scale)), (0, int(1580 * scale))]
        draw.polygon(ice_wedge, fill=(78, 145, 185, 220))
        draw.line([(0, int(1540 * scale)), (int(380 * scale), int(1440 * scale)), (int(760 * scale), int(1310 * scale)), (w, int(1200 * scale))], fill=(195, 230, 255), width=5)
        flag_x, flag_y = int(680 * scale), int(1290 * scale)
        draw.line([(flag_x, flag_y + int(45 * scale)), (flag_x, flag_y - int(65 * scale))], fill=(195, 180, 140), width=3)
        draw.polygon([(flag_x, flag_y - int(65 * scale)), (flag_x + int(48 * scale), flag_y - int(48 * scale)), (flag_x, flag_y - int(32 * scale))], fill=(225, 42, 38))
        return apply_vignette(bg, 0.35)

    @staticmethod
    def _render_drop_pages_base(w: int, h: int) -> Image.Image:
        scale = w / 1080.0
        bg = create_gradient_canvas((10, 12, 18), (18, 22, 32)).resize((w, h))
        draw = ImageDraw.Draw(bg)
        # Wet asphalt ground texture
        draw.rectangle([0, 0, w, h], fill=(12, 14, 20))
        # Large central reflective puddle pool
        puddle_y0, puddle_y1 = int(620 * scale), int(1580 * scale)
        draw.ellipse([int(100 * scale), puddle_y0, w - int(100 * scale), puddle_y1], fill=(16, 22, 34), outline=(42, 54, 76), width=3)
        draw.ellipse([int(180 * scale), puddle_y0 + int(80 * scale), w - int(180 * scale), puddle_y1 - int(80 * scale)], outline=(65, 84, 115, 120), width=2)
        return apply_vignette(bg, 0.45)

    @staticmethod
    def _render_tying_scarf_base(w: int, h: int) -> Image.Image:
        """Close-up insert room background: window light shaft and subtle desk & chair silhouettes."""
        scale = w / 1080.0
        bg = create_gradient_canvas((20, 18, 28), (40, 32, 48)).resize((w, h))
        draw = ImageDraw.Draw(bg)

        # Room hints: wooden desk edge in lower-left
        draw.polygon([(0, int(1440 * scale)), (int(360 * scale), int(1440 * scale)), (int(300 * scale), h), (0, h)], fill=(18, 16, 22))
        draw.line([(0, int(1440 * scale)), (int(360 * scale), int(1440 * scale))], fill=(60, 48, 38), width=3)

        # Room hints: chair spindle / back in midground right
        chair_x = w - int(180 * scale)
        draw.rectangle([chair_x, int(880 * scale), chair_x + int(32 * scale), int(1650 * scale)], fill=(16, 14, 20))
        draw.line([(chair_x - int(40 * scale), int(960 * scale)), (chair_x + int(80 * scale), int(960 * scale))], fill=(32, 26, 36), width=3)

        # Window-light shaft: diagonal warm sunbeam from upper-left across room
        shaft = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        s_draw = ImageDraw.Draw(shaft)
        s_draw.polygon([(int(60 * scale), 0), (int(420 * scale), 0), (w, int(1600 * scale)), (int(640 * scale), h)], fill=(255, 225, 160, 42))
        bg = Image.alpha_composite(bg, shaft.filter(ImageFilter.GaussianBlur(int(42 * scale))))
        return apply_vignette(bg, 0.32)

    @staticmethod
    def _render_axe_crevice_base(w: int, h: int) -> Image.Image:
        scale = w / 1080.0
        bg = create_gradient_canvas((18, 20, 28), (34, 38, 52)).resize((w, h))
        draw = ImageDraw.Draw(bg)
        draw.polygon([(0, 0), (int(530 * scale), 0), (int(470 * scale), h), (0, h)], fill=(22, 24, 32))
        draw.polygon([(int(570 * scale), 0), (w, 0), (w, h), (int(510 * scale), h)], fill=(28, 32, 42))
        draw.polygon([(int(515 * scale), 0), (int(565 * scale), 0), (int(505 * scale), h), (int(465 * scale), h)], fill=(55, 120, 160))
        draw.line([(int(535 * scale), 0), (int(480 * scale), h)], fill=(8, 10, 14), width=int(18 * scale))
        return apply_vignette(bg, 0.38)

    @staticmethod
    def _render_summit_base(w: int, h: int) -> Image.Image:
        """Summit dawn scene: Sun offset to side, bottom filled with rock crags & snow (no flat brown)."""
        scale = w / 1080.0
        # Layer 1: Golden dawn radiant sky
        bg = create_gradient_canvas((245, 175, 75), (55, 35, 75)).resize((w, h))
        draw = ImageDraw.Draw(bg)

        # Prop 3: Radiant rising sun disc OFFSET TO SIDE (x = 780, y = 780), NOT behind character
        sun_x, sun_y = int(780 * scale), int(780 * scale)
        sun_r = int(135 * scale)
        draw.ellipse([sun_x - sun_r, sun_y - sun_r, sun_x + sun_r, sun_y + sun_r], fill=(255, 242, 195))
        sun_glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(sun_glow).ellipse([sun_x - int(280 * scale), sun_y - int(280 * scale), sun_x + int(280 * scale), sun_y + int(280 * scale)], fill=(255, 215, 120, 95))
        # Sunbeams streaming across from right to left
        ImageDraw.Draw(sun_glow).polygon([(sun_x, sun_y), (0, int(1100 * scale)), (0, int(1700 * scale))], fill=(255, 225, 150, 26))
        bg = Image.alpha_composite(bg, sun_glow.filter(ImageFilter.GaussianBlur(int(42 * scale))))
        draw = ImageDraw.Draw(bg)

        # Layer 2: Sea of clouds (inversion blanket)
        for cloud_x in range(0, w + int(120 * scale), int(100 * scale)):
            draw.ellipse([cloud_x - int(90 * scale), int(1060 * scale), cloud_x + int(90 * scale), int(1220 * scale)], fill=(235, 225, 240, 180))

        # Layer 3 & 4: SOFTENED & TEXTURED ROCK CRAGS & ALPINE SNOW CREVICES (NO flat brown, no floating flat tiles)
        # Base jagged basalt rock tier (dark charcoal-violet)
        crags_1 = [(0, int(1440 * scale)), (int(260 * scale), int(1370 * scale)), (int(480 * scale), int(1340 * scale)),
                   (int(740 * scale), int(1320 * scale)), (w, int(1390 * scale)), (w, h), (0, h)]
        draw.polygon(crags_1, fill=(32, 26, 34))

        # Deep rock fissures & shadow crevices
        for fx, fy0, fy1 in [(int(280 * scale), int(1380 * scale), int(1650 * scale)),
                             (int(520 * scale), int(1360 * scale), int(1720 * scale)),
                             (int(780 * scale), int(1340 * scale), int(1680 * scale))]:
            draw.line([(fx, fy0), (fx + int(25 * scale), fy1)], fill=(14, 12, 16), width=int(10 * scale))

        # Foreground rugged pinnacle crag tier
        crags_2 = [(0, int(1560 * scale)), (int(340 * scale), int(1440 * scale)), (int(660 * scale), int(1410 * scale)),
                   (w, int(1490 * scale)), (w, h), (0, h)]
        draw.polygon(crags_2, fill=(24, 20, 28))

        # Softened alpine snow drifts with feathered organic edges (blended into rock contours, no flat tiles)
        snow_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        s_draw = ImageDraw.Draw(snow_layer)
        s_draw.polygon([
            (int(80 * scale), int(1440 * scale)), (int(160 * scale), int(1405 * scale)), (int(280 * scale), int(1380 * scale)),
            (int(340 * scale), int(1400 * scale)), (int(290 * scale), int(1460 * scale)), (int(120 * scale), int(1480 * scale))
        ], fill=(238, 246, 255, 235))
        s_draw.polygon([
            (int(520 * scale), int(1355 * scale)), (int(640 * scale), int(1335 * scale)), (int(760 * scale), int(1330 * scale)),
            (int(730 * scale), int(1390 * scale)), (int(580 * scale), int(1400 * scale)), (int(500 * scale), int(1380 * scale))
        ], fill=(238, 246, 255, 235))
        s_draw.polygon([
            (int(200 * scale), int(1540 * scale)), (int(360 * scale), int(1480 * scale)), (int(500 * scale), int(1470 * scale)),
            (int(460 * scale), int(1550 * scale)), (int(280 * scale), int(1580 * scale)), (int(180 * scale), int(1570 * scale))
        ], fill=(215, 232, 250, 220))
        s_draw.polygon([
            (int(700 * scale), int(1470 * scale)), (w, int(1530 * scale)), (w, int(1590 * scale)), (int(660 * scale), int(1530 * scale))
        ], fill=(235, 244, 255, 230))
        # Soften snow boundaries so edges feather smoothly into rock hollows
        snow_layer = snow_layer.filter(ImageFilter.GaussianBlur(int(4 * scale)))
        bg = Image.alpha_composite(bg, snow_layer)
        draw = ImageDraw.Draw(bg)

        # Subtle procedural mineral speckle noise on rock base
        rng_tex = np.random.default_rng(108)
        noise_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        n_draw = ImageDraw.Draw(noise_layer)
        for _ in range(int(350 * scale)):
            nx = int(rng_tex.uniform(0, w))
            ny = int(rng_tex.uniform(1340 * scale, h))
            n_alpha = int(rng_tex.uniform(25, 65))
            n_draw.point((nx, ny), fill=(210, 220, 235, n_alpha))
        bg = Image.alpha_composite(bg, noise_layer)
        draw = ImageDraw.Draw(bg)

        # Brilliant golden dawn rim light on rock and snow crests
        draw.line([(0, int(1440 * scale)), (int(260 * scale), int(1370 * scale)), (int(480 * scale), int(1340 * scale)),
                   (int(740 * scale), int(1320 * scale)), (w, int(1390 * scale))], fill=(255, 220, 130), width=4)
        draw.line([(0, int(1560 * scale)), (int(340 * scale), int(1440 * scale)), (int(660 * scale), int(1410 * scale)),
                   (w, int(1490 * scale))], fill=(255, 210, 110), width=3)

        # Summit marker post with prayer flags
        pole_x, pole_y = int(260 * scale), int(1370 * scale)
        draw.rectangle([pole_x - int(6 * scale), pole_y - int(120 * scale), pole_x + int(6 * scale), pole_y], fill=(70, 50, 35), outline=(40, 28, 18), width=1)
        for flag_i, f_col in enumerate([(220, 60, 50), (240, 200, 60), (45, 150, 210), (240, 240, 245)]):
            fy = pole_y - int((115 - flag_i * 22) * scale)
            draw.polygon([(pole_x + int(6 * scale), fy), (pole_x + int(36 * scale), fy + int(8 * scale)), (pole_x + int(6 * scale), fy + int(16 * scale))], fill=f_col)

        # Summit stone cairn
        cairn_x, cairn_y = int(880 * scale), int(1380 * scale)
        for c_dy, c_w, c_h in [(0, 44, 18), (-15, 34, 16), (-28, 24, 14), (-38, 15, 10)]:
            draw.rounded_rectangle([cairn_x - int(c_w * scale), cairn_y + int(c_dy * scale) - int(c_h * scale), cairn_x + int(c_w * scale), cairn_y + int(c_dy * scale)], radius=int(3 * scale), fill=(48, 38, 48), outline=(170, 130, 80), width=2)

        return apply_vignette(bg, 0.28)


# Global procedural rain and snow positions
_RNG_RAIN = np.random.default_rng(42)
_RAIN_SEEDS = [
    (_RNG_RAIN.uniform(0, NATIVE_W), _RNG_RAIN.uniform(0, NATIVE_H), _RNG_RAIN.uniform(30, 65), int(_RNG_RAIN.uniform(60, 140)))
    for _ in range(110)
]
_RNG_SNOW = np.random.default_rng(84)
_SNOW_SEEDS = [
    (_RNG_SNOW.uniform(0, NATIVE_W), _RNG_SNOW.uniform(0, NATIVE_H), _RNG_SNOW.uniform(35, 80), int(_RNG_SNOW.uniform(90, 200)))
    for _ in range(130)
]
_CLOUD_CACHE: Dict[str, Image.Image] = {}


def get_cached_cloud(cloud: InnerVoiceShadow, pose: str, scale: float, glow: float) -> Image.Image:
    k = f"{pose}_{scale:.2f}_{glow:.2f}"
    if k not in _CLOUD_CACHE:
        _CLOUD_CACHE[k] = cloud.render(pose=pose, scale=scale, glow_intensity=glow)
    return _CLOUD_CACHE[k]


# =====================================================================
# 2. FRAME RENDERING WITH TIME-BASED MICRO-MOTION
# =====================================================================
def render_single_frame(
    shot_id: str,
    shot_meta: dict,
    t_global: float,
    t_local: float,
    prog: float,
    width: int,
    height: int,
    char: MinimalistCharacter,
    cloud: InnerVoiceShadow
) -> Image.Image:
    loc = shot_meta.get("location", "")
    ground = shot_meta.get("ground")
    week = shot_meta.get("week_counter", 0)
    caption = shot_meta.get("caption", "")

    # Base background from cache (native 1080x1920) tailored to shot composition
    canvas = BackgroundCache.get_static_bg(loc, NATIVE_W, NATIVE_H, shot_id=shot_id)

    # Continuous Physical Rain/Snow Motion (moves every single frame)
    if "rain" in loc:
        rain_layer = Image.new("RGBA", (NATIVE_W, NATIVE_H), (0, 0, 0, 0))
        r_draw = ImageDraw.Draw(rain_layer)
        for x0, y0, rlen, alpha in _RAIN_SEEDS:
            rx = (x0 + 450.0 * t_global) % NATIVE_W
            ry = (y0 + 1600.0 * t_global) % NATIVE_H
            r_draw.line([(rx, ry), (rx + rlen * 0.35, ry + rlen)], fill=(180, 205, 235, alpha), width=2)
        canvas = Image.alpha_composite(canvas, rain_layer)
    elif "blizzard" in loc or "axe_arrest" in loc:
        snow_layer = Image.new("RGBA", (NATIVE_W, NATIVE_H), (0, 0, 0, 0))
        s_draw = ImageDraw.Draw(snow_layer)
        for x0, y0, slen, alpha in _SNOW_SEEDS:
            sx = (x0 + 1900.0 * t_global) % NATIVE_W
            sy = (y0 + 480.0 * t_global) % NATIVE_H
            s_draw.line([(sx, sy), (sx + slen, sy + slen * 0.25)], fill=(235, 245, 255, alpha), width=2)
        canvas = Image.alpha_composite(canvas, snow_layer)

    # Time-based Micro-Motion camera drift
    cam_dx = math.sin(t_global * 1.5) * 3.5
    cam_dy = math.cos(t_global * 1.2) * 2.5
    if shot_id == "shot_19" and t_local < 0.6:  # impact punch camera shake
        decay = math.exp(-t_local / 0.25)
        cam_dx += math.sin(t_local * 50.0) * 12.0 * decay
        cam_dy += math.cos(t_local * 45.0) * 9.0 * decay

    # Camera moves: 3 distinct camera moves for Shots 00, 18, 20
    if shot_id == "shot_00":
        # Low-angle push-in towards subject
        cam_dx += math.sin(t_global * 1.5) * 3.0 + prog * 10.0
        cam_dy += math.cos(t_global * 1.2) * 2.0 - prog * 15.0
    elif shot_id == "shot_18":
        # High 3/4 angle tracking right
        cam_dx += math.sin(t_global * 1.5) * 3.0 + prog * 45.0
        cam_dy += math.cos(t_global * 1.2) * 2.0
    elif shot_id == "shot_20":
        # Wide pull-back camera moving away over 6.75s
        cam_dx += math.sin(t_global * 1.5) * 3.0
        cam_dy += math.cos(t_global * 1.2) * 2.0 + (1.0 - prog) * 35.0

    def composite_cloud_in_frame(dest_img: Image.Image, c_img: Image.Image, target_x: int, target_y: int):
        """Guarantees cloud bounding box remains strictly inside [0, 1080] and [0, 1920]."""
        cw, ch = c_img.width, c_img.height
        clamped_x = max(10, min(NATIVE_W - cw - 10, target_x))
        clamped_y = max(10, min(NATIVE_H - ch - 10, target_y))
        dest_img.alpha_composite(c_img, (int(clamped_x), int(clamped_y)))

    # Inner Voice Cloud: Positioned and scaled per shot, strictly inside frame boundaries
    cloud_scale_mod = shot_meta.get("cloud_scale", 1.0)
    cloud_state = shot_meta.get("cloud_state", "")
    if shot_id == "shot_00":
        # Low angle: cloud filling the upper frame without clipping
        c_img = get_cached_cloud(cloud, "looming", 0.72 * cloud_scale_mod, 1.20)
        composite_cloud_in_frame(canvas, c_img, (NATIVE_W - c_img.width) // 2 + int(cam_dx), int(120 + cam_dy))
    elif shot_id == "shot_18":
        # High 3/4 angle: cloud upper-left
        c_img = get_cached_cloud(cloud, "looming", 0.50 * cloud_scale_mod, 1.15)
        composite_cloud_in_frame(canvas, c_img, int(80 + cam_dx), int(480 + cam_dy))
    elif shot_id == "shot_20":
        # Wide pull-back: cloud side-right beside central pillar
        c_img = get_cached_cloud(cloud, "looming", 0.50 * cloud_scale_mod, 1.20)
        composite_cloud_in_frame(canvas, c_img, int(540 + cam_dx), int(680 + cam_dy))
    elif "looming" in cloud_state or shot_id == "shot_32":
        c_img = get_cached_cloud(cloud, "looming", 0.50 * cloud_scale_mod, 1.10)
        composite_cloud_in_frame(canvas, c_img, int(540 + cam_dx), int(520 + cam_dy))
    elif "whispering" in cloud_state or shot_id == "shot_05":
        c_img = get_cached_cloud(cloud, "whispering", 0.45 * cloud_scale_mod, 1.0)
        composite_cloud_in_frame(canvas, c_img, int(540 + cam_dx), int(480 + cam_dy))

    # Character Positioning & Action
    breath_bob = math.sin(t_global * 2.0 * math.pi * 0.45) * 2.5
    char_bbox = None
    if shot_id == "shot_00":
        # Composition 1: Low-angle close-up; curled figure >= 25% frame height (scale 3.55 => 490 px)
        char_bbox = char.composite_on_ground(canvas, ground_x=int(380 + cam_dx), ground_y=int(1650 + cam_dy), pose="curled_up", expression="sad", scale=3.55)
    elif shot_id == "shot_05":
        # Walk cycle across alley (scale 1.30 => 376 px >= 18% frame height)
        w_step = int((t_local * (80.0 / 60.0) * 4) % 6)
        walk_x = int((380 + prog * 180) + cam_dx)
        char_bbox = char.composite_on_ground(canvas, ground_x=walk_x, ground=ground, pose="walking", walk_frame=w_step, velocity=0.6, scale=1.30)
    elif shot_id == "shot_18":
        # Composition 2: High 3/4 angle looking down; figure >= 12% frame height (scale 1.70 => 235 px) facing puddle
        char_bbox = char.composite_on_ground(canvas, ground_x=int(640 + cam_dx), ground_y=int(1360 + cam_dy), pose="curled_up", expression="sad", scale=1.70)
        # Wet waterlogged tearing plan pages in puddle
        p_draw = ImageDraw.Draw(canvas)
        p_cx, p_cy = int(420 + cam_dx), int(1420 + cam_dy)
        p_draw.rectangle([p_cx - 50, p_cy - 24, p_cx + 50, p_cy + 24], fill=(195, 190, 175), outline=(90, 85, 75), width=2)
        p_draw.line([p_cx - 35, p_cy - 10, p_cx + 25, p_cy - 10], fill=(55, 65, 85), width=2)
    elif shot_id == "shot_19":
        # Shot 19 Failure Beat: Plan pages in puddle, ink bleeds, rain ripples, and trailing scarf end in water
        draw = ImageDraw.Draw(canvas)
        p_cx, p_cy = int(NATIVE_W // 2 + cam_dx), int(1060 + cam_dy)

        # Concentric rain ripples expanding continuously over the 3s
        for rip_idx, (rx_off, ry_off, r_speed) in enumerate([(0, 0, 1.2), (-140, 120, 1.0), (160, -90, 1.4), (-80, -130, 0.9)]):
            cycle_t = (t_local * r_speed + rip_idx * 0.35) % 1.5
            rip_r = int(30 + cycle_t * 150)
            rip_alpha = int(max(0, 175 * (1.0 - cycle_t / 1.5)))
            draw.ellipse([p_cx + rx_off - rip_r, p_cy + ry_off - rip_r // 2, p_cx + rx_off + rip_r, p_cy + ry_off + rip_r // 2],
                         outline=(150, 185, 225, rip_alpha), width=2)

        # Multiple waterlogged plan pages lying submerged at angles
        # Page 1 (angled -14 deg)
        draw.polygon([(p_cx - 160, p_cy - 40), (p_cx + 40, p_cy - 90), (p_cx + 70, p_cy + 70), (p_cx - 130, p_cy + 120)],
                     fill=(215, 210, 195), outline=(100, 95, 85), width=2)
        # Page 2 (angled +10 deg, partially overlapping)
        draw.polygon([(p_cx - 50, p_cy - 110), (p_cx + 170, p_cy - 70), (p_cx + 130, p_cy + 90), (p_cx - 90, p_cy + 50)],
                     fill=(200, 195, 180), outline=(95, 90, 80), width=2)
        # Blueprint grid and schematic lines
        draw.line([(p_cx - 130, p_cy), (p_cx + 20, p_cy - 40)], fill=(70, 85, 115), width=2)
        draw.line([(p_cx - 110, p_cy + 40), (p_cx + 40, p_cy)], fill=(70, 85, 115), width=2)
        draw.line([(p_cx - 20, p_cy - 70), (p_cx + 140, p_cy - 30)], fill=(65, 80, 110), width=2)

        # Ink bleeding outward into water (dark plumes dissolving outward over 3s)
        bleed_r = int(35 + prog * 85)
        bleed_overlay = Image.new("RGBA", (NATIVE_W, NATIVE_H), (0, 0, 0, 0))
        b_draw = ImageDraw.Draw(bleed_overlay)
        b_draw.ellipse([p_cx - 40 - bleed_r, p_cy - 20 - bleed_r // 2, p_cx - 40 + bleed_r, p_cy - 20 + bleed_r // 2], fill=(22, 28, 44, int(140 * min(1.0, prog + 0.3))))
        b_draw.ellipse([p_cx + 60 - int(bleed_r * 0.8), p_cy + 10 - int(bleed_r * 0.4), p_cx + 60 + int(bleed_r * 0.8), p_cy + 10 + int(bleed_r * 0.4)], fill=(18, 24, 38, int(130 * min(1.0, prog + 0.3))))
        canvas = Image.alpha_composite(canvas, bleed_overlay.filter(ImageFilter.GaussianBlur(14)))
        draw = ImageDraw.Draw(canvas)

        # Scarf tail dropping into frame and lying submerged in puddle
        scarf_pts = [(920, 540), (840, 780), (760, 980), (680, 1140), (600, 1220), (520, 1250)]
        for s_idx in range(len(scarf_pts) - 1):
            p0 = scarf_pts[s_idx]
            p1 = scarf_pts[s_idx + 1]
            draw.line([p0, p1], fill=(47, 167, 160), width=18)
            draw.line([p0, p1], fill=(240, 230, 210), width=6)
        # Frayed tassel fringe soaking in water
        draw.line([(520, 1250), (490, 1260)], fill=(47, 167, 160), width=4)
        draw.line([(520, 1250), (495, 1270)], fill=(240, 230, 210), width=3)
        draw.ellipse([510, 1240, 530, 1260], outline=(140, 175, 215, 120), width=1)
    elif shot_id == "shot_20":
        # Composition 3: Wide pull-back; curled figure >= 12% frame height (scale 1.70 => 235 px) against central pillar
        char_bbox = char.composite_on_ground(canvas, ground_x=int(520 + cam_dx), ground_y=int(1400 + cam_dy), pose="curled_up", expression="sad", scale=1.70, has_scarf=False)
    elif shot_id == "shot_24":
        # Close-up insert: hands and knot filling ~50% of frame height (scale 3.65), knot and hands centered
        tie_param = t_local * 0.9 if t_local < 1.1 else (1.0 + (t_local - 1.1) * 0.8 if t_local < 2.1 else 1.8 + (t_local - 2.1) * 0.4)
        char_bbox = char.composite_on_ground(canvas, ground_x=int(540 + cam_dx), ground_y=int(2200 + breath_bob), pose="tying_scarf", scale=3.65, has_scarf=True, action_param=tie_param)
    elif shot_id == "shot_32":
        # Slip arrest on blizzard slope: figure >= 12% (scale 1.60 => 235 px), technical ice axe length >= 220 px firmly planted
        char_bbox = char.composite_on_ground(canvas, ground_x=int(520 + cam_dx), ground=ground, pose="slip_arrest", scale=1.60)
        draw = ImageDraw.Draw(canvas)
        axe_x = int(580 + cam_dx)
        axe_y = int(1410 + cam_dy)
        from scripts.minimalist_shorts_engine.character import draw_ice_axe
        draw_ice_axe(draw, x=axe_x, y=axe_y, angle_deg=118.0, length=240.0, scale=1.10, has_strap=True)
        # Ice chips spraying from pick bite
        for chip_dx, chip_dy in [(-15, -10), (-25, -20), (-10, -30), (12, -18), (-35, -5)]:
            draw.rectangle([axe_x + chip_dx - 2, axe_y + chip_dy - 2, axe_x + chip_dx + 2, axe_y + chip_dy + 2], fill=(225, 245, 255))
    elif shot_id == "shot_33":
        # Close-up: technical ice axe pick biting into granite crack with ice chips and flexing shaft
        draw = ImageDraw.Draw(canvas)
        axe_impact_x = int(520 + cam_dx)
        axe_impact_y = int(840 + cam_dy + breath_bob)
        # Radiating stress fracture lines from crack
        for f_angle, f_len in [(30, 90), (65, 130), (145, 110), (-40, 80), (-85, 120)]:
            fr = math.radians(f_angle)
            draw.line([(axe_impact_x, axe_impact_y), (axe_impact_x + int(math.cos(fr) * f_len), axe_impact_y + int(math.sin(fr) * f_len))], fill=(40, 48, 62), width=3)
        # Exploding ice chips & spindrift particles
        import random
        rng_chips = random.Random(101 + int(t_local * 12))
        for _ in range(24):
            cx_chip = axe_impact_x + rng_chips.randint(-120, 140)
            cy_chip = axe_impact_y + rng_chips.randint(-100, 120)
            c_sz = rng_chips.randint(2, 6)
            draw.polygon([(cx_chip, cy_chip - c_sz), (cx_chip + c_sz, cy_chip), (cx_chip, cy_chip + c_sz), (cx_chip - c_sz, cy_chip)], fill=(225, 245, 255))
        # Draw technical ice axe with pick wedged in rock fissure
        from scripts.minimalist_shorts_engine.character import draw_ice_axe
        draw_ice_axe(draw, x=axe_impact_x, y=axe_impact_y, angle_deg=124.0, length=290.0, scale=1.25, has_strap=True)
    elif shot_id == "shot_41":
        # Summit breakthrough: figure raised to >= 18% frame height (scale 1.35 => 378 px), golden dawn payoff
        char_bbox = char.composite_on_ground(canvas, ground_x=int(480 + cam_dx), ground_y=int(1350 + cam_dy), pose="arms_raised", expression="determined", scale=1.35)
        # Golden sparkle bloom from offset sun on right
        sun_glow = Image.new("RGBA", (NATIVE_W, NATIVE_H), (0, 0, 0, 0))
        glow_draw = ImageDraw.Draw(sun_glow)
        glow_r = int(240 + math.sin(t_global * 3.0) * 30)
        glow_draw.ellipse([780 - glow_r, 780 - glow_r, 780 + glow_r, 780 + glow_r], fill=(255, 225, 140, 60))
        canvas = Image.alpha_composite(canvas, sun_glow.filter(ImageFilter.GaussianBlur(38)))
    else:
        char_bbox = char.composite_on_ground(canvas, ground_x=int(540 + cam_dx), ground=ground, pose="standing", scale=1.30)

    # Safe Area UI: Caption & Week Counter (Step 6b: Safe-Zone Solver moves caption to free zone if collision)
    if caption:
        canvas = render_caption(canvas, caption, char_bbox=char_bbox)
    canvas = render_week_counter(canvas, week_num=week, progress_bar_percent=min(1.0, week / 52.0))

    if (width, height) != (NATIVE_W, NATIVE_H):
        canvas = canvas.resize((width, height), Image.Resampling.BILINEAR)

    return canvas


# =====================================================================
# 3. WORKER FUNCTION & MULTIPROCESSING SEGMENT RENDERING
# =====================================================================
def _worker_render_shot(args: Tuple) -> str:
    if len(args) == 7:
        shot_meta, fps, width, height, segment_path, resume, cache_key = args
    else:
        shot_meta, fps, width, height, segment_path, resume = args
        cache_key = compute_shot_cache_key(shot_meta, width, height, fps)

    shot_id = shot_meta["shot_id"]
    duration = shot_meta["duration"]
    start_time = shot_meta["start_time"]
    total_frames = int(round(duration * fps))

    # Resume check: verify existing segment
    if resume and segment_path.exists():
        try:
            cmd_check = ["ffprobe", "-v", "error", "-show_entries", "stream=nb_frames,duration", "-of", "json", str(segment_path)]
            r = subprocess.run(cmd_check, capture_output=True, text=True)
            if r.returncode == 0:
                data = json.loads(r.stdout)
                streams = data.get("streams", [])
                if streams:
                    dur_file = float(streams[0].get("duration", 0.0))
                    if abs(dur_file - duration) < 0.2:
                        return f"[{shot_id}] KEY={cache_key} CACHE=HIT (CACHED)  -> REUSING cached segment"
        except Exception:
            pass

    char = MinimalistCharacter()
    cloud = InnerVoiceShadow()

    cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-s", f"{width}x{height}",
        "-pix_fmt", "rgba",
        "-r", str(fps),
        "-i", "-",
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-preset", "veryfast",
        "-crf", "18",
        str(segment_path)
    ]

    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    try:
        for f_idx in range(total_frames):
            t_local = f_idx / fps
            t_global = start_time + t_local
            prog = t_local / max(0.001, duration)

            frame = render_single_frame(shot_id, shot_meta, t_global, t_local, prog, width, height, char, cloud)
            proc.stdin.write(frame.tobytes())
    finally:
        proc.stdin.close()
        proc.wait()

    return f"[{shot_id}] KEY={cache_key} CACHE=MISS -> RENDERED {total_frames} frames ({duration:.2f}s)"


# =====================================================================
# 4. MAIN RENDER PIPELINE ORCHESTRATOR
# =====================================================================
def run_render_pipeline(
    preview: bool = False,
    scene_filter: Optional[int] = None,
    from_sec: Optional[float] = None,
    to_sec: Optional[float] = None,
    shots_filter: Optional[List[str]] = None,
    no_audio: bool = False,
    dry_run: bool = False,
    benchmark: bool = False,
    workers: Optional[int] = None,
    resume: bool = True,
    no_cache: bool = False,
    clean_cache_first: bool = False,
    out_path: Optional[Path] = None
) -> Dict[str, Any]:
    if clean_cache_first:
        cleaned = clean_cache()
        print(f"[CACHE] Cleaned {cleaned} cached files before render.")

    if no_cache:
        resume = False

    with open(STORYBOARD_PATH, "r", encoding="utf-8") as f:
        stb = json.load(f)

    all_shots = [s for c in stb["chapters"] for s in c["shots"]]

    # Filtering shots
    selected_shots = []
    for s in all_shots:
        # Chapter / Scene filter
        ch_num = next(c["chapter_num"] for c in stb["chapters"] if s in c["shots"])
        if scene_filter is not None and ch_num != scene_filter:
            continue
        # Shots list filter
        if shots_filter is not None and s["shot_id"] not in shots_filter:
            continue
        # Time range filter
        if from_sec is not None and s["end_time"] <= from_sec:
            continue
        if to_sec is not None and s["start_time"] >= to_sec:
            continue
        selected_shots.append(s)

    if not selected_shots:
        raise ValueError("No shots match the given filter criteria!")

    fps = 24 if preview else 60
    width = 540 if preview else NATIVE_W
    height = 960 if preview else NATIVE_H

    total_duration = sum(s["duration"] for s in selected_shots)
    total_frames = sum(int(round(s["duration"] * fps)) for s in selected_shots)

    # Benchmark test mode: render 2 seconds to measure empirical FPS
    bench_fps_estimate = 12.0  # default baseline
    if benchmark:
        print("Running 2-second benchmark render at 540x960...")
        bench_shot = selected_shots[0].copy()
        bench_shot["duration"] = 2.0
        bench_target = CACHE_DIR / "benchmark_test_2s.mp4"
        t0 = time.time()
        _worker_render_shot((bench_shot, 24, 540, 960, bench_target, False))
        elapsed = time.time() - t0
        measured_fps = 48.0 / max(0.001, elapsed)
        bench_fps_estimate = measured_fps
        print(f"Benchmark: 48 frames rendered in {elapsed:.2f}s ({measured_fps:.1f} fps)")

    est_render_time_sec = (total_frames / (bench_fps_estimate * max(1, (workers or 4))))

    if dry_run:
        print("=" * 80)
        print("MINIMALIST SHORTS RENDER PIPELINE - DRY RUN REPORT")
        print("=" * 80)
        print(f"Format:             {width}x{height} @ {fps} fps ({'PREVIEW' if preview else 'NATIVE 60 FPS'})")
        print(f"Selected Shots:     {len(selected_shots)} shots")
        print(f"Total Runtime:      {total_duration:.2f} seconds")
        print(f"Total Frames:       {total_frames} frames")
        print(f"Workers:            {workers or max(1, (os.cpu_count() or 4) - 1)} threads")
        print(f"Est. Render Speed:  {bench_fps_estimate:.1f} frames/sec/worker")
        print(f"Est. Render Time:   {est_render_time_sec / 60.0:.2f} minutes ({est_render_time_sec:.1f} s)")
        print("-" * 80)
        print("Shot ID | Start -> End (Dur)  | Frames | Location")
        print("-" * 80)
        for s in selected_shots:
            f_count = int(round(s["duration"] * fps))
            print(f"{s['shot_id']:7s} | {s['start_time']:5.1f}s -> {s['end_time']:5.1f}s ({s['duration']:4.1f}s) | {f_count:6d} | {s['location']}")
        print("=" * 80)
        return {
            "selected_shots": len(selected_shots),
            "total_duration": total_duration,
            "total_frames": total_frames,
            "estimated_sec": est_render_time_sec
        }

    # Multiprocessing execution
    if workers is None:
        workers = max(1, (os.cpu_count() or 4) - 1)

    print(f"Starting Render: {len(selected_shots)} shots, {total_frames} frames, {width}x{height} @ {fps}fps, workers={workers}...")
    tasks = []
    segment_paths = []
    for s in selected_shots:
        cache_key = compute_shot_cache_key(s, width, height, fps)
        seg_p = CACHE_DIR / f"segment_{s['shot_id']}_{width}x{height}_{fps}fps_{cache_key}.mp4"
        segment_paths.append(seg_p)
        tasks.append((s, fps, width, height, seg_p, resume, cache_key))

    t_start = time.time()
    with mp.Pool(processes=workers) as pool:
        for msg in pool.imap(_worker_render_shot, tasks):
            print(f"  * {msg}")

    # Stitch segments via FFmpeg concat demuxer
    concat_list_file = CACHE_DIR / "concat_list.txt"
    with open(concat_list_file, "w", encoding="utf-8") as f:
        for p in segment_paths:
            f.write(f"file '{p.resolve().as_posix()}'\n")

    stitched_video = CACHE_DIR / f"stitched_{fps}fps_{width}x{height}.mp4"
    cmd_concat = [
        "ffmpeg", "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", str(concat_list_file),
        "-c", "copy",
        str(stitched_video)
    ]
    subprocess.run(cmd_concat, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # Audio generation & muxing
    if out_path is None:
        out_path = OUTPUT_DIR / f"film_{fps}fps_{width}x{height}.mp4"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    if not no_audio:
        print("Generating audio track for selected shot sequence...")
        selected_ids = [s["shot_id"] for s in selected_shots]
        audio_res = generate_soundtrack(shot_ids=selected_ids, output_prefix=f"audio_{out_path.stem}", output_dir=CACHE_DIR)
        final_wav = audio_res["wav_path"]

        cmd_mux = [
            "ffmpeg", "-y",
            "-i", str(stitched_video),
            "-i", str(final_wav),
            "-c:v", "copy",
            "-c:a", "aac",
            "-b:a", "192k",
            "-movflags", "+faststart",
            str(out_path)
        ]
        subprocess.run(cmd_mux, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        shutil.copy2(stitched_video, out_path)

    elapsed = time.time() - t_start
    print(f"Render Complete! File written to: {out_path} ({elapsed:.1f}s, {total_frames / max(0.1, elapsed):.1f} fps)")

    return {
        "out_path": out_path,
        "total_frames": total_frames,
        "duration": total_duration,
        "elapsed_sec": elapsed
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="60 FPS Minimalist Shorts Renderer")
    parser.add_argument("--preview", action="store_true", help="Render at 540x960 24 fps")
    parser.add_argument("--scene", type=int, default=None, help="Render only scene N")
    parser.add_argument("--from", dest="from_sec", type=float, default=None, help="Start time in seconds")
    parser.add_argument("--to", dest="to_sec", type=float, default=None, help="End time in seconds")
    parser.add_argument("--shots", type=str, default=None, help="Comma separated shot IDs")
    parser.add_argument("--no-audio", action="store_true", help="Skip audio muxing")
    parser.add_argument("--dry-run", action="store_true", help="Print dry run plan without rendering")
    parser.add_argument("--benchmark", action="store_true", help="Run 2-second speed benchmark")
    parser.add_argument("--workers", type=int, default=None, help="Number of worker processes")
    parser.add_argument("--resume", action="store_true", default=True, help="Resume from cached segments")
    parser.add_argument("--no-cache", action="store_true", help="Bypass cache and force re-rendering all shots")
    parser.add_argument("--clean-cache", action="store_true", help="Delete cached segments and exit (or before render)")
    parser.add_argument("--out", type=str, default=None, help="Output video file path")

    args = parser.parse_args()
    if args.clean_cache and not args.out and not args.shots and not args.scene and not args.preview:
        count = clean_cache()
        print(f"[CACHE] Cleaned {count} segment files from cache.")
        sys.exit(0)

    shots_list = [s.strip() for s in args.shots.split(",")] if args.shots else None
    out_p = Path(args.out) if args.out else None

    run_render_pipeline(
        preview=args.preview,
        scene_filter=args.scene,
        from_sec=args.from_sec,
        to_sec=args.to_sec,
        shots_filter=shots_list,
        no_audio=args.no_audio,
        dry_run=args.dry_run,
        benchmark=args.benchmark,
        workers=args.workers,
        resume=args.resume,
        no_cache=args.no_cache,
        clean_cache_first=args.clean_cache,
        out_path=out_p
    )
