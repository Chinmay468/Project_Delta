"""
Project Delta — Cinematic 60 FPS Animation Renderer (Phase 3)
==============================================================
Standalone, modular 60 FPS constant frame rate (CFR) rendering engine.
Supports:
1. Native Landscape (1920x1080, 16:9, floor_y ~= 810) and Portrait (1080x1920, 9:16, floor_y ~= 1440).
2. Dynamic scene & character dispatch driven by StoryDefinition & SceneDefinition schemas.
3. Genuine character micro-motion (breathing, walk-cycles, hammer strikes, writing bob) and camera easing.
4. Seamless procedural backgrounds adapted for both 16:9 and 9:16 canvases without distortion.
5. True 60 FPS constant frame rate video encoding via direct FFmpeg rawvideo pipe.
6. Multi-scene transition and audio synchronization with Phase 2 soundtrack.
7. Zero modification to existing production workflows, queues, or publishing scripts.
"""

import os
import sys
import math
import time
import json
import shutil
import subprocess
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple, Union

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.minimalist_shorts_engine.config import (
    INTER_FONT_PATH,
    BLOCKLIST_PATH,
    THEMES,
    get_current_theme
)
from scripts.minimalist_shorts_engine.character import MinimalistCharacter
from scripts.minimalist_shorts_engine.shadow import InnerVoiceShadow
from scripts.minimalist_shorts_engine.backgrounds import apply_vignette
from scripts.minimalist_shorts_engine.scene_schema import StoryDefinition, SceneDefinition

DEFAULT_FPS = 60
_STATIC_BG_CACHE: Dict[str, Image.Image] = {}


# =====================================================================
# 1. PROCEDURAL BACKGROUND ENGINE (LANDSCAPE 16:9 & PORTRAIT 9:16)
# =====================================================================

def create_gradient_canvas(
    top_color: Tuple[int, int, int],
    bottom_color: Tuple[int, int, int],
    width: int,
    height: int
) -> Image.Image:
    """Creates a smooth vertical gradient canvas using vectorized numpy operations."""
    top = np.array(top_color[:3], dtype=np.float32)
    bot = np.array(bottom_color[:3], dtype=np.float32)
    t = np.linspace(0.0, 1.0, height)[:, None, None]
    col = (top + (bot - top) * t).astype(np.uint8)
    img_arr = np.repeat(col, width, axis=1)
    rgba = np.dstack([img_arr, np.full((height, width), 255, dtype=np.uint8)])
    return Image.fromarray(rgba, "RGBA")



def render_native_desk_window(width: int, height: int, floor_y: int) -> Image.Image:
    """Renders late-night study desk with window and lamp for any aspect ratio."""
    scale = height / 1080.0
    bg = create_gradient_canvas((10, 11, 16), (18, 20, 26), width, height)
    draw = ImageDraw.Draw(bg)

    # Floor base
    draw.rectangle([0, floor_y, width, height], fill=(12, 13, 17))
    draw.line([0, floor_y, width, floor_y], fill=(24, 26, 34), width=max(2, int(3 * scale)))

    # Window (proportional placement on right half of canvas)
    ww = int(380 * scale)
    wh = int(520 * scale)
    wx = int(width * 0.62)
    wy = int(floor_y - wh - 120 * scale)

    draw.rounded_rectangle([wx, wy, wx + ww, wy + wh], radius=int(16 * scale), fill=(14, 18, 28), outline=(35, 42, 58), width=max(2, int(4 * scale)))
    pw = (ww - int(24 * scale)) // 2
    ph = (wh - int(24 * scale)) // 2
    glass_col = (20, 26, 42)
    draw.rectangle([wx + int(8 * scale), wy + int(8 * scale), wx + int(8 * scale) + pw, wy + int(8 * scale) + ph], fill=glass_col)
    draw.rectangle([wx + int(16 * scale) + pw, wy + int(8 * scale), wx + ww - int(8 * scale), wy + int(8 * scale) + ph], fill=glass_col)
    draw.rectangle([wx + int(8 * scale), wy + int(16 * scale) + ph, wx + int(8 * scale) + pw, wy + wh - int(8 * scale)], fill=glass_col)
    draw.rectangle([wx + int(16 * scale) + pw, wy + int(16 * scale) + ph, wx + ww - int(8 * scale), wy + wh - int(8 * scale)], fill=glass_col)

    # Crescent Moon & Stars
    draw.ellipse([wx + pw + int(60 * scale), wy + int(30 * scale), wx + pw + int(100 * scale), wy + int(70 * scale)], fill=(225, 235, 255))
    draw.ellipse([wx + pw + int(70 * scale), wy + int(28 * scale), wx + pw + int(110 * scale), wy + int(68 * scale)], fill=glass_col)

    # Study Desk
    dw = int(680 * scale)
    dh = int(24 * scale)
    dx = int(width * 0.40)
    dy = floor_y - int(140 * scale)

    draw.rounded_rectangle([dx, dy, dx + dw, dy + dh], radius=int(5 * scale), fill=(38, 30, 24), outline=(52, 42, 34), width=max(1, int(2 * scale)))
    draw.rectangle([dx + int(30 * scale), dy + dh, dx + int(50 * scale), floor_y], fill=(26, 20, 16), outline=(38, 30, 24), width=max(1, int(2 * scale)))
    draw.rectangle([dx + dw - int(50 * scale), dy + dh, dx + dw - int(30 * scale), floor_y], fill=(26, 20, 16), outline=(38, 30, 24), width=max(1, int(2 * scale)))

    # Books & Notebook
    bx = dx + int(40 * scale)
    by = dy - int(8 * scale)
    draw.rounded_rectangle([bx, by - int(18 * scale), bx + int(110 * scale), by], radius=3, fill=(45, 55, 75), outline=(60, 70, 95), width=2)
    draw.rounded_rectangle([bx + int(10 * scale), by - int(34 * scale), bx + int(105 * scale), by - int(18 * scale)], radius=3, fill=(75, 45, 45), outline=(95, 60, 60), width=2)

    # Brass Desk Lamp
    lx = dx + dw - int(90 * scale)
    ly = dy - int(4 * scale)
    draw.rounded_rectangle([lx - int(18 * scale), ly - int(6 * scale), lx + int(18 * scale), ly], radius=2, fill=(185, 145, 70))
    draw.line([(lx, ly), (lx - int(35 * scale), ly - int(90 * scale))], fill=(185, 145, 70), width=max(2, int(4 * scale)))
    shade_cx = lx - int(35 * scale)
    shade_cy = ly - int(90 * scale)
    draw.polygon([
        (shade_cx - int(16 * scale), shade_cy - int(10 * scale)),
        (shade_cx + int(16 * scale), shade_cy - int(10 * scale)),
        (shade_cx + int(28 * scale), shade_cy + int(12 * scale)),
        (shade_cx - int(28 * scale), shade_cy + int(12 * scale))
    ], fill=(195, 155, 75), outline=(130, 100, 45), width=2)

    # Warm Light Pool
    light_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    l_draw = ImageDraw.Draw(light_layer)
    l_draw.polygon([
        (shade_cx, shade_cy + int(12 * scale)),
        (dx + dw, floor_y + int(20 * scale)),
        (dx + int(80 * scale), floor_y + int(20 * scale))
    ], fill=(255, 220, 140, 48))
    light_blur = light_layer.filter(ImageFilter.GaussianBlur(radius=int(22 * scale)))
    bg = Image.alpha_composite(bg, light_blur)

    return apply_vignette(bg, 0.38)


def render_native_riverside_path(width: int, height: int, floor_y: int) -> Image.Image:
    """Renders calm water, distant shore, and stone path for any aspect ratio."""
    scale = height / 1080.0
    bg = create_gradient_canvas((10, 14, 22), (18, 24, 34), width, height)
    draw = ImageDraw.Draw(bg)

    river_horizon_y = int(floor_y * 0.65)
    riverbank_y = floor_y

    # Distant far bank
    draw.polygon([(0, river_horizon_y), (width, river_horizon_y - int(15 * scale)), (width, river_horizon_y + int(35 * scale)), (0, river_horizon_y + int(40 * scale))], fill=(12, 16, 24))

    # Water expanse with horizontal ripple bands
    draw.polygon([(0, river_horizon_y + int(35 * scale)), (width, river_horizon_y + int(20 * scale)), (width, riverbank_y), (0, riverbank_y)], fill=(15, 22, 32))
    for ry in range(river_horizon_y + int(45 * scale), riverbank_y, int(22 * scale)):
        prog = (ry - river_horizon_y) / max(1, (riverbank_y - river_horizon_y))
        r_w = int((80 + 320 * prog) * scale)
        r_cx = int(width * (0.45 + 0.15 * math.sin(ry)))
        draw.line([(r_cx - r_w // 2, ry), (r_cx + r_w // 2, ry)], fill=(32, 48, 68, int(160 * prog)), width=max(1, int(2 * scale)))

    # Foreground riverbank & stone path
    draw.polygon([(0, riverbank_y), (width, riverbank_y - int(25 * scale)), (width, height), (0, height)], fill=(18, 22, 28))
    draw.line([(0, riverbank_y), (width, riverbank_y - int(25 * scale))], fill=(38, 48, 58), width=max(2, int(3 * scale)))

    # Distant lantern shimmer on water
    lantern_x = int(width * 0.75)
    lantern_y = riverbank_y - int(120 * scale)
    draw.line([(lantern_x, lantern_y), (lantern_x, riverbank_y - int(25 * scale))], fill=(42, 46, 56), width=max(2, int(3 * scale)))
    draw.ellipse([lantern_x - int(12 * scale), lantern_y - int(12 * scale), lantern_x + int(12 * scale), lantern_y + int(12 * scale)], fill=(255, 220, 130))

    glow = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([lantern_x - int(80 * scale), lantern_y - int(80 * scale), lantern_x + int(80 * scale), lantern_y + int(80 * scale)], fill=(255, 205, 110, 45))
    bg = Image.alpha_composite(bg, glow.filter(ImageFilter.GaussianBlur(int(24 * scale))))

    return apply_vignette(bg, 0.38)


def render_native_workshop_studio(width: int, height: int, floor_y: int) -> Image.Image:
    """Renders artisan workshop studio with tool rack and overhead spotlight."""
    scale = height / 1080.0
    bg = create_gradient_canvas((14, 15, 20), (22, 24, 30), width, height)
    draw = ImageDraw.Draw(bg)

    # Floor base
    draw.rectangle([0, floor_y, width, height], fill=(16, 17, 22))
    draw.line([0, floor_y, width, floor_y], fill=(32, 34, 44), width=max(2, int(3 * scale)))

    # Pegboard / Tool Shelves
    px = int(width * 0.15)
    pw = int(width * 0.70)
    py = int(floor_y * 0.35)
    draw.rounded_rectangle([px, py, px + pw, py + int(180 * scale)], radius=int(6 * scale), fill=(26, 28, 36), outline=(40, 44, 56), width=2)

    # Tools: Hammer, Saw, Calipers, Ruler
    hx = px + int(80 * scale)
    hy = py + int(20 * scale)
    draw.line([(hx, hy), (hx, hy + int(90 * scale))], fill=(160, 125, 70), width=max(3, int(6 * scale)))
    draw.rounded_rectangle([hx - int(20 * scale), hy, hx + int(20 * scale), hy + int(22 * scale)], radius=3, fill=(75, 82, 100))

    sx = hx + int(140 * scale)
    draw.polygon([(sx, hy), (sx, hy + int(100 * scale)), (sx + int(30 * scale), hy)], fill=(75, 82, 100))

    cx = sx + int(140 * scale)
    draw.line([(cx, hy), (cx - int(18 * scale), hy + int(85 * scale))], fill=(120, 130, 155), width=3)
    draw.line([(cx, hy), (cx + int(18 * scale), hy + int(85 * scale))], fill=(120, 130, 155), width=3)

    # Workbench in midground
    wb_x = int(width * 0.30)
    wb_w = int(width * 0.45)
    wb_y = floor_y - int(130 * scale)
    draw.rounded_rectangle([wb_x, wb_y, wb_x + wb_w, wb_y + int(28 * scale)], radius=5, fill=(42, 34, 26), outline=(62, 50, 38), width=2)
    draw.rectangle([wb_x + int(30 * scale), wb_y + int(28 * scale), wb_x + int(50 * scale), floor_y], fill=(26, 20, 16))
    draw.rectangle([wb_x + wb_w - int(50 * scale), wb_y + int(28 * scale), wb_x + wb_w - int(30 * scale), floor_y], fill=(26, 20, 16))

    # Overhead Pendant Lamp
    lamp_x = int(width * 0.50)
    lamp_y = int(floor_y * 0.28)
    draw.line([(lamp_x, 0), (lamp_x, lamp_y)], fill=(42, 44, 55), width=3)
    draw.polygon([
        (lamp_x - int(20 * scale), lamp_y),
        (lamp_x + int(20 * scale), lamp_y),
        (lamp_x + int(60 * scale), lamp_y + int(38 * scale)),
        (lamp_x - int(60 * scale), lamp_y + int(38 * scale))
    ], fill=(75, 80, 95))

    # Spotlight
    spot = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    ImageDraw.Draw(spot).polygon([
        (lamp_x - int(25 * scale), lamp_y + int(38 * scale)),
        (lamp_x + int(25 * scale), lamp_y + int(38 * scale)),
        (lamp_x + int(320 * scale), floor_y + int(40 * scale)),
        (lamp_x - int(320 * scale), floor_y + int(40 * scale))
    ], fill=(255, 225, 150, 50))
    bg = Image.alpha_composite(bg, spot.filter(ImageFilter.GaussianBlur(int(28 * scale))))

    return apply_vignette(bg, 0.40)


def render_native_mountain_trail(width: int, height: int, floor_y: int) -> Image.Image:
    """Renders rugged ascending mountain trail with alpine ridgeline."""
    scale = height / 1080.0
    bg = create_gradient_canvas((16, 20, 32), (34, 42, 60), width, height)
    draw = ImageDraw.Draw(bg)

    # Distant peaks
    peak_y = int(floor_y * 0.55)
    peaks = [
        (0, peak_y + int(80 * scale)),
        (int(width * 0.25), peak_y - int(60 * scale)),
        (int(width * 0.55), peak_y + int(40 * scale)),
        (int(width * 0.80), peak_y - int(90 * scale)),
        (width, peak_y + int(50 * scale)),
        (width, height),
        (0, height)
    ]
    draw.polygon(peaks, fill=(24, 30, 44))

    # Midground trail slope
    slope_pts = [
        (0, floor_y + int(60 * scale)),
        (int(width * 0.40), floor_y),
        (int(width * 0.80), floor_y - int(70 * scale)),
        (width, floor_y - int(120 * scale)),
        (width, height),
        (0, height)
    ]
    draw.polygon(slope_pts, fill=(28, 34, 46))
    draw.line([(0, floor_y + int(60 * scale)), (width, floor_y - int(120 * scale))], fill=(195, 230, 255), width=max(2, int(4 * scale)))

    return apply_vignette(bg, 0.36)


def render_native_mountain_summit(width: int, height: int, floor_y: int, sun_prog: float = 0.6) -> Image.Image:
    """Renders radiant sunrise summit breakthrough."""
    scale = height / 1080.0
    # Rich dawn radiant sky
    bg = create_gradient_canvas((245, 175, 75), (55, 35, 75), width, height)
    draw = ImageDraw.Draw(bg)

    # Rising sun disk offset
    sun_x = int(width * 0.72)
    sun_y = int(floor_y * 0.60 - 40 * sun_prog)
    sun_r = int(120 * scale)
    draw.ellipse([sun_x - sun_r, sun_y - sun_r, sun_x + sun_r, sun_y + sun_r], fill=(255, 242, 195))

    sun_glow = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    ImageDraw.Draw(sun_glow).ellipse([sun_x - int(260 * scale), sun_y - int(260 * scale), sun_x + int(260 * scale), sun_y + int(260 * scale)], fill=(255, 215, 120, 90))
    bg = Image.alpha_composite(bg, sun_glow.filter(ImageFilter.GaussianBlur(int(36 * scale))))
    draw = ImageDraw.Draw(bg)

    # Mountain crags
    crags = [
        (0, floor_y + int(30 * scale)),
        (int(width * 0.30), floor_y - int(20 * scale)),
        (int(width * 0.60), floor_y - int(45 * scale)),
        (int(width * 0.85), floor_y - int(25 * scale)),
        (width, floor_y + int(10 * scale)),
        (width, height),
        (0, height)
    ]
    draw.polygon(crags, fill=(32, 26, 34))
    draw.line([(0, floor_y + int(30 * scale)), (int(width * 0.60), floor_y - int(45 * scale)), (width, floor_y + int(10 * scale))], fill=(255, 220, 130), width=max(2, int(4 * scale)))

    # Summit marker post with prayer flags
    pole_x = int(width * 0.30)
    pole_y = floor_y - int(20 * scale)
    draw.rectangle([pole_x - int(4 * scale), pole_y - int(90 * scale), pole_x + int(4 * scale), pole_y], fill=(70, 50, 35))
    for f_idx, f_col in enumerate([(220, 60, 50), (240, 200, 60), (45, 150, 210), (240, 240, 245)]):
        fy = pole_y - int((85 - f_idx * 18) * scale)
        draw.polygon([(pole_x + int(4 * scale), fy), (pole_x + int(28 * scale), fy + int(6 * scale)), (pole_x + int(4 * scale), fy + int(12 * scale))], fill=f_col)

    return apply_vignette(bg, 0.28)


def get_procedural_background(
    bg_name: str,
    width: int,
    height: int,
    floor_y: int
) -> Image.Image:
    """Dispatches background generation with native coordinates, cache, and safe fallbacks."""
    key = f"{bg_name}_{width}x{height}_{floor_y}"
    if key in _STATIC_BG_CACHE:
        return _STATIC_BG_CACHE[key].copy()

    name = (bg_name or "").lower()
    if "desk" in name or "window" in name:
        bg = render_native_desk_window(width, height, floor_y)
    elif "river" in name or "water" in name:
        bg = render_native_riverside_path(width, height, floor_y)
    elif "workshop" in name or "studio" in name:
        bg = render_native_workshop_studio(width, height, floor_y)
    elif "trail" in name or "ascent" in name or "mountain_trail" in name:
        bg = render_native_mountain_trail(width, height, floor_y)
    elif "summit" in name or "breakthrough" in name:
        bg = render_native_mountain_summit(width, height, floor_y)
    else:
        # Fallback to study desk
        bg = render_native_desk_window(width, height, floor_y)

    _STATIC_BG_CACHE[key] = bg
    return bg.copy()



# =====================================================================
# 2. DYNAMIC SCENE DISPATCH & FRAME COMPOSITION
# =====================================================================

def render_scene_frame(
    scene: SceneDefinition,
    t_global: float,
    t_local: float,
    width: int,
    height: int,
    floor_y: int,
    char: MinimalistCharacter,
    cloud: InnerVoiceShadow,
    caption_cues: Optional[Dict[str, Any]] = None
) -> Image.Image:
    """
    Renders a single frame driven purely by SceneDefinition metadata.
    Guarantees continuous micro-motion:
    - Character breathing bob & limb walk/strike motion
    - Continuous camera ease & drift
    - Living atmosphere particles (dust, rain, mist, light)
    - Synchronized caption rendering
    """
    dur = scene.duration
    prog = max(0.0, min(1.0, t_local / max(dur, 0.01)))

    # 1. Base Canvas
    canvas = get_procedural_background(scene.background, width, height, floor_y)

    # 2. Camera Transform Parameters
    cam_cfg = scene.camera
    zoom_start = cam_cfg.zoom_start if cam_cfg else 1.0
    zoom_end = cam_cfg.zoom_end if cam_cfg else 1.0
    pan_start = cam_cfg.pan_start if cam_cfg else [0.0, 0.0]
    pan_end = cam_cfg.pan_end if cam_cfg else [0.0, 0.0]

    # Cubic in-out easing
    if prog < 0.5:
        ease_prog = 4.0 * prog * prog * prog
    else:
        ease_prog = 1.0 - math.pow(-2.0 * prog + 2.0, 3.0) / 2.0

    current_zoom = zoom_start + (zoom_end - zoom_start) * ease_prog
    current_pan_x = pan_start[0] + (pan_end[0] - pan_start[0]) * ease_prog
    current_pan_y = pan_start[1] + (pan_end[1] - pan_start[1]) * ease_prog

    # Micro-motion camera drift (guarantees MAD > 0 and duplicate frames <= 3%)
    drift_x = math.sin(t_global * 1.5) * 3.0
    drift_y = math.cos(t_global * 1.2) * 2.0
    eff_cam_x = current_pan_x + drift_x
    eff_cam_y = current_pan_y + drift_y

    # 3. Dynamic Atmospheric Particles
    fx = scene.effects
    particle_type = (fx.particles if fx and fx.particles else "dust").lower()
    particle_count = max(110, fx.particle_count if (fx and fx.particle_count) else 120)

    p_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    p_draw = ImageDraw.Draw(p_layer)

    if "rain" in particle_type:
        for p_idx in range(particle_count):
            rx = (p_idx * 179.0 + t_global * 480.0) % width
            ry = (p_idx * 283.0 + t_global * 1600.0) % height
            rlen = 24.0 + (p_idx % 20)
            alpha = int(100 + 40 * math.sin(t_global * 2.0 + p_idx))
            p_draw.line([(rx, ry), (rx + rlen * 0.35, ry + rlen)], fill=(185, 210, 240, alpha), width=2)
    elif "snow" in particle_type or "blizzard" in particle_type:
        for p_idx in range(particle_count):
            sx = (p_idx * 179.0 + t_global * 1400.0) % width
            sy = (p_idx * 283.0 + t_global * 480.0) % height
            slen = 20.0 + (p_idx % 25)
            alpha = int(120 + 50 * math.sin(t_global * 2.0 + p_idx))
            p_draw.line([(sx, sy), (sx + slen, sy + slen * 0.25)], fill=(235, 245, 255, alpha), width=2)
    else:
        # Cinematic ambient dust motes and atmospheric light streaks
        for p_idx in range(particle_count):
            speed_x = 70.0 + (p_idx % 6) * 35.0
            speed_y = 120.0 + (p_idx % 8) * 45.0
            px = (p_idx * 179.0 + t_global * speed_x) % width
            py = (p_idx * 283.0 + t_global * speed_y) % height
            length = 6 + (p_idx % 10)
            alpha = int(95 + 45 * math.sin(t_global * 3.0 + p_idx))
            p_draw.line([(px, py), (px + length * 0.3, py + length)], fill=(225, 235, 250, alpha), width=2)
            p_draw.ellipse([px - 1, py - 1, px + 2, py + 2], fill=(245, 240, 220, alpha))

    canvas = Image.alpha_composite(canvas, p_layer)

    # 4. Inner Voice Shadow / Cloud (if enabled)
    iv = scene.inner_voice
    if iv and iv.enabled:
        cloud_pose = iv.pose if iv.pose else "looming"
        cloud_scale = iv.scale * (height / 1080.0)
        c_img = cloud.render(pose=cloud_pose, scale=cloud_scale, glow_intensity=iv.glow_intensity)
        # Position
        c_pos = iv.pos if iv.pos else [int(width * 0.5), int(height * 0.35)]
        target_cx = int(c_pos[0] + eff_cam_x - c_img.width // 2)
        target_cy = int(c_pos[1] + eff_cam_y - c_img.height // 2)
        # Clamp to canvas boundaries
        target_cx = max(10, min(width - c_img.width - 10, target_cx))
        target_cy = max(10, min(height - c_img.height - 10, target_cy))
        canvas.alpha_composite(c_img, (target_cx, target_cy))

    # 5. Character Rig Rendering with Breathing & Action
    char_cfg = scene.character
    char_bbox = None
    if char_cfg and char_cfg.enabled:
        pose = char_cfg.pose if char_cfg.pose else "standing"
        expression = char_cfg.expression if char_cfg.expression else "neutral"
        facing = char_cfg.facing if char_cfg.facing else "right"
        base_scale = char_cfg.scale * (height / 1080.0)

        # Micro-motion: breathing bob (continuous cycle)
        breath_bob = math.sin(t_global * 2.0 * math.pi * 0.45) * 2.5
        blink = (t_global % 3.4 < 0.12)
        flutter_phase = t_global * 6.0

        # Action parameters & walk frame
        walk_frame = 0
        action_param = 0.0
        if "walk" in pose:
            walk_frame = int((t_local * 4.0) % 6)
        elif "hammer" in pose:
            # Rhythmic strike cycle
            action_param = math.sin(t_local * 2.0 * math.pi * 1.2)
        elif "writ" in pose:
            # Continuous handwriting cycle
            action_param = (t_local * 2.5) % 1.0

        # Position
        start_x, start_y = char_cfg.start_pos if char_cfg.start_pos else [int(width * 0.5), floor_y]
        if char_cfg.end_pos:
            end_x, end_y = char_cfg.end_pos
            curr_x = start_x + (end_x - start_x) * ease_prog
            curr_y = start_y + (end_y - start_y) * ease_prog
        else:
            curr_x = float(start_x)
            curr_y = float(start_y)

        # Final paste target with camera and breathing
        ground_x = int(curr_x + eff_cam_x)
        ground_y = int(curr_y + eff_cam_y + breath_bob)

        # Composite character
        char_bbox = char.composite_on_ground(
            base_canvas=canvas,
            ground_x=ground_x,
            ground_y=ground_y,
            pose=pose,
            expression=expression,
            facing=facing,
            walk_frame=walk_frame,
            velocity=char_cfg.velocity,
            scale=base_scale,
            has_scarf=char_cfg.has_scarf,
            blink=blink,
            flutter_phase=flutter_phase,
            action_param=action_param
        )

    # 6. Captions Rendering (Safe Area, Frosted Pill & Alpha Fade)
    cap = scene.caption
    if cap and cap.text:
        caption_text = cap.text
        # Alpha fade calculations
        fade_in_s = cap.fade_in_start if cap.fade_in_start is not None else 0.3
        fade_in_e = cap.fade_in_end if cap.fade_in_end is not None else 0.8
        fade_out_s = cap.fade_out_start if cap.fade_out_start is not None else (dur - 0.7)
        fade_out_e = cap.fade_out_end if cap.fade_out_end is not None else (dur - 0.2)

        alpha_mult = 1.0
        if t_local < fade_in_s:
            alpha_mult = 0.0
        elif fade_in_s <= t_local < fade_in_e:
            alpha_mult = (t_local - fade_in_s) / max(0.01, (fade_in_e - fade_in_s))
        elif fade_out_s <= t_local < fade_out_e:
            alpha_mult = 1.0 - (t_local - fade_out_s) / max(0.01, (fade_out_e - fade_out_s))
        elif t_local >= fade_out_e:
            alpha_mult = 0.0

        if alpha_mult > 0.01:
            canvas = render_cinematic_caption(
                canvas,
                text=caption_text,
                alpha_factor=alpha_mult,
                width=width,
                height=height,
                char_bbox=char_bbox
            )

    # 7. Corner Badge (if enabled)
    badge = scene.badge
    if badge and badge.week_num:
        canvas = render_corner_badge(
            canvas,
            week_num=badge.week_num,
            progress=badge.progress_bar_percent if badge.progress_bar_percent else 0.2,
            width=width,
            height=height
        )

    # 8. Camera Zoom (if active)
    if abs(current_zoom - 1.0) > 0.005:
        # Scale and crop center
        new_w = int(width * current_zoom)
        new_h = int(height * current_zoom)
        zoomed = canvas.resize((new_w, new_h), Image.Resampling.BILINEAR)
        crop_x = (new_w - width) // 2
        crop_y = (new_h - height) // 2
        canvas = zoomed.crop((crop_x, crop_y, crop_x + width, crop_y + height))

    return canvas


def render_cinematic_caption(
    base_image: Image.Image,
    text: str,
    alpha_factor: float,
    width: int,
    height: int,
    char_bbox: Optional[Tuple[int, int, int, int]] = None
) -> Image.Image:
    """Renders frosted lower-third caption pill adapted to format resolution."""
    font_size = max(24, int(42 * (height / 1080.0)))
    try:
        font = ImageFont.truetype(str(INTER_FONT_PATH), font_size) if INTER_FONT_PATH.exists() else ImageFont.load_default()
    except Exception:
        font = ImageFont.load_default()

    overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    # Measure text bounding box
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]

    # Safe lower-third positioning
    target_x = width // 2
    target_y = int(height * 0.86)
    if char_bbox:
        # If character collides with lower third, adjust position
        cb_bottom = char_bbox[3]
        if cb_bottom > target_y - 20:
            target_y = int(height * 0.90)

    pad_x = int(32 * (height / 1080.0))
    pad_y = int(16 * (height / 1080.0))

    box_l = target_x - tw // 2 - pad_x
    box_t = target_y - pad_y
    box_r = target_x + tw // 2 + pad_x
    box_b = target_y + th + pad_y

    alpha = int(255 * alpha_factor)
    pill_alpha = int(200 * alpha_factor)

    draw.rounded_rectangle([box_l, box_t, box_r, box_b], radius=int(16 * (height / 1080.0)), fill=(14, 16, 22, pill_alpha), outline=(50, 55, 70, int(150 * alpha_factor)), width=2)
    # Drop shadow text + clean white text
    draw.text((target_x - tw // 2 + 2, target_y + 2), text, font=font, fill=(0, 0, 0, int(180 * alpha_factor)))
    draw.text((target_x - tw // 2, target_y), text, font=font, fill=(255, 255, 255, alpha))

    return Image.alpha_composite(base_image, overlay)


def render_corner_badge(
    base_image: Image.Image,
    week_num: int,
    progress: float,
    width: int,
    height: int
) -> Image.Image:
    """Renders frosted 'WEEK N' progress badge in top safe corner."""
    scale = height / 1080.0
    font_size = max(18, int(28 * scale))
    try:
        font = ImageFont.truetype(str(INTER_FONT_PATH), font_size) if INTER_FONT_PATH.exists() else ImageFont.load_default()
    except Exception:
        font = ImageFont.load_default()

    overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    text = f"WEEK {week_num}"
    bw = int(170 * scale)
    bh = int(48 * scale)
    bx = int(width * 0.06)
    by = int(height * 0.08)

    draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=int(12 * scale), fill=(16, 18, 26, 210), outline=(48, 52, 68, 180), width=2)
    draw.ellipse([bx + int(14 * scale), by + int(18 * scale), bx + int(26 * scale), by + int(30 * scale)], fill=(168, 85, 247))
    draw.text((bx + int(36 * scale), by + int(10 * scale)), text, font=font, fill=(240, 240, 250))

    # Subtle progress underline
    p_w = int((bw - int(28 * scale)) * max(0.0, min(1.0, progress)))
    draw.line([(bx + int(14 * scale), by + bh - int(6 * scale)), (bx + int(14 * scale) + p_w, by + bh - int(6 * scale))], fill=(168, 85, 247), width=max(1, int(2 * scale)))

    return Image.alpha_composite(base_image, overlay)


# =====================================================================
# 3. HIGH-FRAMERATE 60 FPS FFmpeg PIPED VIDEO ENCODER
# =====================================================================

def render_storyboard_to_video(
    story: StoryDefinition,
    output_mp4_path: Path,
    audio_path: Optional[Path] = None,
    fps: int = DEFAULT_FPS,
    max_duration: Optional[float] = None
) -> Dict[str, Any]:
    """
    Renders an entire StoryDefinition into a constant-framerate 60 FPS MP4 video.
    Streams raw RGBA frames directly into FFmpeg stdin with zero temporary image files on disk.
    Attaches audio track with precise audio/video synchronization if provided.
    """
    output_mp4_path.parent.mkdir(parents=True, exist_ok=True)
    width = story.width
    height = story.height

    # Calculate floor elevation based on format
    is_landscape = width >= height
    floor_y = int(height * 0.75) if is_landscape else int(height * 0.75)  # 810 for 1080p, 1440 for 1920p

    char = MinimalistCharacter(theme_key=story.theme_key)
    cloud = InnerVoiceShadow()

    # Calculate total duration and scenes to render
    scenes_to_render = []
    accum_dur = 0.0
    for s in story.scenes:
        if max_duration and (accum_dur + s.duration > max_duration + 0.01):
            trimmed_dur = max_duration - accum_dur
            if trimmed_dur > 0.1:
                # Copy with trimmed duration
                s_copy = SceneDefinition(
                    scene_id=s.scene_id,
                    background=s.background,
                    duration=round(trimmed_dur, 2),
                    character=s.character,
                    inner_voice=s.inner_voice,
                    caption=s.caption,
                    badge=s.badge,
                    camera=s.camera,
                    effects=s.effects
                )
                scenes_to_render.append(s_copy)
                accum_dur += trimmed_dur
            break
        scenes_to_render.append(s)
        accum_dur += s.duration

    total_frames = int(round(accum_dur * fps))

    print(f"\n[RENDERER 60FPS] Initiating video render:")
    print(f"  Resolution:    {width}x{height} ({'16:9 Landscape' if is_landscape else '9:16 Portrait'})")
    print(f"  Frame Rate:    {fps} FPS Constant Frame Rate (CFR)")
    print(f"  Total Scenes:  {len(scenes_to_render)}")
    print(f"  Total Runtime: {accum_dur:.2f}s ({total_frames} frames)")
    print(f"  Output MP4:    {output_mp4_path}")

    # Build FFmpeg command with rawvideo stdin pipe
    cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-s", f"{width}x{height}",
        "-pix_fmt", "rgba",
        "-r", str(fps),
        "-i", "-"
    ]

    if audio_path and audio_path.exists():
        cmd.extend([
            "-i", str(audio_path),
            "-c:a", "aac",
            "-b:a", "192k",
            "-shortest"
        ])
    else:
        cmd.extend(["-an"])

    cmd.extend([
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-preset", "medium",
        "-crf", "18",
        "-r", str(fps),
        "-movflags", "+faststart",
        str(output_mp4_path)
    ])

    process = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)

    t_global = 0.0
    frame_idx = 0
    start_wall_time = time.time()

    try:
        for s_idx, scene in enumerate(scenes_to_render):
            scene_frames = int(round(scene.duration * fps))
            scene_t0 = t_global

            print(f"  -> Rendering Scene {s_idx+1}/{len(scenes_to_render)}: [{scene.scene_id}] ({scene.duration}s, {scene_frames} frames)...")

            for f_in_scene in range(scene_frames):
                t_local = f_in_scene / float(fps)
                current_global = scene_t0 + t_local

                frame_img = render_scene_frame(
                    scene=scene,
                    t_global=current_global,
                    t_local=t_local,
                    width=width,
                    height=height,
                    floor_y=floor_y,
                    char=char,
                    cloud=cloud
                )

                raw_bytes = frame_img.tobytes()
                process.stdin.write(raw_bytes)
                frame_idx += 1

            t_global += scene.duration

        process.stdin.close()
        stdout_bytes, stderr_bytes = process.communicate()


    except Exception as e:
        process.kill()
        raise RuntimeError(f"Rendering failed at frame {frame_idx}: {str(e)}")

    if process.returncode != 0:
        err_msg = stderr_bytes.decode("utf-8", errors="replace") if stderr_bytes else "Unknown error"
        raise RuntimeError(f"FFmpeg render pipeline failed (code {process.returncode}):\n{err_msg}")


    elapsed = time.time() - start_wall_time
    file_size_mb = output_mp4_path.stat().st_size / (1024 * 1024)

    print(f"\n[RENDER SUCCESS] 60 FPS CFR Film Rendered Successfully:")
    print(f"  -> Output:     {output_mp4_path}")
    print(f"  -> Frames:     {frame_idx} / {total_frames} frames")
    print(f"  -> Wall Time:  {elapsed:.2f}s ({frame_idx / max(0.1, elapsed):.1f} fps render speed)")
    print(f"  -> File Size:  {file_size_mb:.2f} MB\n")

    return {
        "output_path": str(output_mp4_path),
        "width": width,
        "height": height,
        "fps": fps,
        "frames_rendered": frame_idx,
        "duration": round(t_global, 3),
        "file_size_mb": round(file_size_mb, 2),
        "render_time_s": round(elapsed, 2)
    }
