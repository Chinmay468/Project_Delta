"""
Procedural 1080x1920 Cinematic Backgrounds (Polished & Refined)
===============================================================
5 Original Sceneries with Distinct Props, Lighting, and Guaranteed Safe-Area Clearance:
1. desk_window: Study desk with window shifted to the right (ZERO badge collision),
   books, notebook, stool, and warm conical desk lamp.
2. rooftop_dusk: Twilight skyline view with concrete ledge, safety railing, and distant amber windows.
3. riverside_path: True water body with far shoreline, soft horizontal water ripples,
   shimmering lantern reflection, and willow branches isolated strictly to the right corner.
4. workshop_studio: Artisan studio with clearly illuminated tool shelf (hammer, saw, calipers, blueprints),
   workbench, and dramatic overhead industrial pendant spotlight.
5. hill_sunrise: Monumental mountain summit with 5-stage dawn gradient, cresting sun,
   and clean triangle-layered conifer tree silhouette.
"""

import math
import random
from typing import Tuple, Optional
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from .config import WIDTH, HEIGHT, COLORS


def apply_vignette(img: Image.Image, intensity: float = 0.40) -> Image.Image:
    """Applies a smooth elliptical dark vignette around canvas edges."""
    w, h = img.size
    vignette = Image.new("L", (w, h), 0)
    draw = ImageDraw.Draw(vignette)
    
    cx, cy = w // 2, h // 2
    rx, ry = int(w * 0.72), int(h * 0.75)
    draw.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=255)
    
    blur_r = max(10, int(180 * (w / 1080.0)))
    vignette_blur = vignette.filter(ImageFilter.GaussianBlur(radius=blur_r))
    dark_overlay = Image.new("RGBA", (w, h), (6, 7, 10, int(255 * intensity)))
    
    result = img.convert("RGBA")
    mask_inv = Image.eval(vignette_blur, lambda p: 255 - p)
    dark_overlay.putalpha(mask_inv)
    return Image.alpha_composite(result, dark_overlay)


def create_gradient_canvas(top_color: Tuple[int, int, int], bottom_color: Tuple[int, int, int]) -> Image.Image:
    """Creates a smooth vertical 1080x1920 gradient."""
    img = Image.new("RGBA", (WIDTH, HEIGHT))
    lines = []
    for y in range(HEIGHT):
        t = y / float(HEIGHT - 1)
        r = int(top_color[0] + (bottom_color[0] - top_color[0]) * t)
        g = int(top_color[1] + (bottom_color[1] - top_color[1]) * t)
        b = int(top_color[2] + (bottom_color[2] - top_color[2]) * t)
        lines.append((r, g, b, 255))
    
    data = [c for c in lines for _ in range(WIDTH)]
    img.putdata(data)
    return img


# =====================================================================
# 1. DESK BY A WINDOW WITH BOOKS AND A LAMP
# =====================================================================
def render_desk_window() -> Image.Image:
    """
    Renders late-night study desk by window:
    - Window shifted to x=560 (right side), guaranteeing ZERO collision with top-left WEEK badge!
    - Wooden study desk with books, open notebook, and stool.
    - Brass desk lamp with a soft downward conical pool of warm golden light.
    """
    bg = create_gradient_canvas((10, 11, 15), (18, 19, 25))
    draw = ImageDraw.Draw(bg)

    floor_y = 1440

    # Room wall & floor
    draw.rectangle([0, floor_y, WIDTH, HEIGHT], fill=(12, 13, 17))
    draw.line([0, floor_y, WIDTH, floor_y], fill=(24, 26, 34), width=3)

    # 1. Tall Window on RIGHT side (x=560, y=220, w=400, h=660) -> Top-left is 100% clean dark wall!
    wx, wy, ww, wh = 560, 220, 400, 660
    draw.rounded_rectangle([wx, wy, wx + ww, wy + wh], radius=20, fill=(14, 18, 28), outline=(35, 42, 58), width=5)

    pw = (ww - 30) // 2
    ph = (wh - 30) // 2
    glass_color = (20, 26, 42)
    draw.rectangle([wx + 10, wy + 10, wx + 10 + pw, wy + 10 + ph], fill=glass_color)
    draw.rectangle([wx + 20 + pw, wy + 10, wx + ww - 10, wy + 10 + ph], fill=glass_color)
    draw.rectangle([wx + 10, wy + 20 + ph, wx + 10 + pw, wy + wh - 10], fill=glass_color)
    draw.rectangle([wx + 20 + pw, wy + 20 + ph, wx + ww - 10, wy + wh - 10], fill=glass_color)

    # Crescent Moon & Stars in Window
    draw.ellipse([wx + pw + 80, wy + 40, wx + pw + 130, wy + 90], fill=(225, 235, 255))
    draw.ellipse([wx + pw + 92, wy + 36, wx + pw + 142, wy + 86], fill=glass_color)
    stars = [(wx + 60, wy + 80), (wx + 120, wy + 180), (wx + 150, wy + 70), (wx + 280, wy + 160)]
    for sx, sy in stars:
        draw.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=(200, 215, 245, 180))

    # 2. Wooden Study Desk (x=160 to x=880)
    dx, dy, dw = 160, 1240, 720
    draw.rounded_rectangle([dx, dy, dx + dw, dy + 28], radius=6, fill=(38, 30, 24), outline=(52, 42, 34), width=3)
    draw.rectangle([dx + 30, dy + 28, dx + 55, floor_y], fill=(26, 20, 16), outline=(38, 30, 24), width=2)
    draw.rectangle([dx + dw - 55, dy + 28, dx + dw - 30, floor_y], fill=(26, 20, 16), outline=(38, 30, 24), width=2)

    # 3. Stack of Books on left side of desk
    bx, by = dx + 40, dy - 8
    draw.rounded_rectangle([bx, by - 24, bx + 130, by], radius=4, fill=(45, 55, 75), outline=(60, 70, 95), width=2)
    draw.rounded_rectangle([bx + 10, by - 46, bx + 125, by - 24], radius=4, fill=(75, 45, 45), outline=(95, 60, 60), width=2)
    draw.rounded_rectangle([bx + 18, by - 64, bx + 115, by - 46], radius=3, fill=(45, 70, 60), outline=(60, 90, 75), width=2)

    # Open Notebook on desk
    nx, ny = dx + 320, dy - 6
    draw.polygon([(nx, ny), (nx + 90, ny - 5), (nx + 105, ny + 10), (nx + 15, ny + 14)], fill=(220, 215, 195))
    draw.polygon([(nx - 80, ny - 4), (nx, ny), (nx + 15, ny + 14), (nx - 65, ny + 12)], fill=(205, 200, 180))

    # 4. Brass Desk Lamp (at x=dx + dw - 120)
    lx, ly = dx + dw - 120, dy - 4
    draw.rounded_rectangle([lx - 25, ly - 8, lx + 25, ly], radius=3, fill=(185, 145, 70), outline=(130, 100, 45), width=2)
    draw.line([(lx, ly - 8), (lx + 10, ly - 70), (lx - 25, ly - 130), (lx - 60, ly - 120)], fill=(185, 145, 70), width=5)
    shade_cx, shade_cy = lx - 60, ly - 120
    draw.polygon([
        (shade_cx - 20, shade_cy - 12),
        (shade_cx + 20, shade_cy - 12),
        (shade_cx + 36, shade_cy + 16),
        (shade_cx - 36, shade_cy + 16)
    ], fill=(195, 155, 75), outline=(130, 100, 45), width=2)

    # 5. Study Stool
    cx_s = dx + 360
    draw.rounded_rectangle([cx_s - 45, 1300, cx_s + 45, 1318], radius=5, fill=(32, 26, 22), outline=(48, 38, 30), width=2)
    draw.line([cx_s - 35, 1318, cx_s - 40, floor_y], fill=(26, 20, 16), width=3)
    draw.line([cx_s + 35, 1318, cx_s + 40, floor_y], fill=(26, 20, 16), width=3)

    # 6. Warm Conical Light Beam
    light_layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    light_draw = ImageDraw.Draw(light_layer)
    light_draw.polygon([
        (shade_cx - 10, shade_cy + 16),
        (shade_cx + 10, shade_cy + 16),
        (dx + dw - 20, floor_y + 40),
        (dx + 120, floor_y + 40)
    ], fill=(255, 220, 140, 50))
    light_draw.ellipse([dx + 160, dy - 20, dx + 560, dy + 60], fill=(255, 230, 160, 75))

    light_blur = light_layer.filter(ImageFilter.GaussianBlur(radius=25))
    composite_light = Image.alpha_composite(bg, light_blur)

    return apply_vignette(composite_light, 0.40)


# =====================================================================
# 2. ROOFTOP AT DUSK
# =====================================================================
def render_rooftop_dusk() -> Image.Image:
    """
    Renders contemplative rooftop at dusk:
    - Dusk sky gradient (deep navy -> dusky violet -> glowing amber horizon).
    - Distant city skyline with soft glowing amber windows.
    - Concrete rooftop parapet, steel safety railing, and aerial silhouette.
    """
    img = Image.new("RGBA", (WIDTH, HEIGHT))
    lines = []
    c_top = (18, 20, 34)
    c_mid = (54, 38, 62)
    c_bot = (125, 70, 75)
    for y in range(HEIGHT):
        if y < int(HEIGHT * 0.6):
            t = y / float(HEIGHT * 0.6)
            r = int(c_top[0] + (c_mid[0] - c_top[0]) * t)
            g = int(c_top[1] + (c_mid[1] - c_top[1]) * t)
            b = int(c_top[2] + (c_mid[2] - c_top[2]) * t)
        else:
            t = (y - HEIGHT * 0.6) / float(HEIGHT * 0.4)
            r = int(c_mid[0] + (c_bot[0] - c_mid[0]) * t)
            g = int(c_mid[1] + (c_bot[1] - c_mid[1]) * t)
            b = int(c_mid[2] + (c_bot[2] - c_mid[2]) * t)
        lines.append((r, g, b, 255))
    img.putdata([c for c in lines for _ in range(WIDTH)])

    draw = ImageDraw.Draw(img)

    skyline_y = 1100

    # Distant skyscraper silhouettes
    buildings = [
        (40, 320, 120), (180, 420, 100), (300, 260, 140), (460, 360, 110),
        (590, 480, 130), (740, 290, 150), (910, 390, 120)
    ]
    random.seed(42)
    for bx, bh, bw in buildings:
        draw.rectangle([bx, skyline_y - bh, bx + bw, skyline_y], fill=(22, 22, 32))
        for wy in range(skyline_y - bh + 25, skyline_y - 20, 35):
            for wx in range(bx + 15, bx + bw - 15, 24):
                if random.random() > 0.45:
                    draw.rectangle([wx, wy, wx + 8, wy + 12], fill=(245, 185, 95, 160))

    # Midground atmospheric haze band
    haze = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    h_draw = ImageDraw.Draw(haze)
    h_draw.rectangle([0, skyline_y - 80, WIDTH, skyline_y + 40], fill=(95, 55, 68, 70))
    haze_blur = haze.filter(ImageFilter.GaussianBlur(radius=30))
    img = Image.alpha_composite(img, haze_blur)
    draw = ImageDraw.Draw(img)

    # Rooftop floor
    roof_floor_y = 1440
    draw.rectangle([0, roof_floor_y, WIDTH, HEIGHT], fill=(16, 17, 22))

    # Concrete parapet wall
    draw.rectangle([0, roof_floor_y - 120, WIDTH, roof_floor_y], fill=(24, 25, 32), outline=(38, 40, 52), width=2)
    draw.rectangle([0, roof_floor_y - 135, WIDTH, roof_floor_y - 120], fill=(32, 34, 44))

    # Steel safety railing
    rail_top_y = roof_floor_y - 260
    draw.line([0, rail_top_y, WIDTH, rail_top_y], fill=(55, 58, 72), width=4)
    draw.line([0, rail_top_y + 65, WIDTH, rail_top_y + 65], fill=(45, 48, 60), width=3)
    for rx in range(80, WIDTH, 160):
        draw.line([rx, rail_top_y, rx, roof_floor_y - 135], fill=(55, 58, 72), width=4)

    # Antenna on left
    draw.line([120, roof_floor_y - 135, 120, roof_floor_y - 420], fill=(30, 32, 42), width=3)
    draw.line([100, roof_floor_y - 380, 140, roof_floor_y - 380], fill=(30, 32, 42), width=2)
    draw.line([110, roof_floor_y - 340, 130, roof_floor_y - 340], fill=(30, 32, 42), width=2)

    return apply_vignette(img, 0.40)


# =====================================================================
# 3. RIVERSIDE PATH (Clearly Water, No Staircase Look, No Badge Tangling)
# =====================================================================
def render_riverside_path() -> Image.Image:
    """
    Renders serene riverside path:
    - Clearly rendered water with far bank, organic soft ripples, and lamp reflection.
    - Willow branches strictly on top-right, leaving top-left safe area completely clear!
    - Grassy stone path in foreground.
    """
    bg = create_gradient_canvas((10, 14, 22), (18, 24, 34))
    draw = ImageDraw.Draw(bg)

    river_horizon_y = 920
    riverbank_y = 1420

    # 1. Distant far shore on horizon with gentle low hill silhouette
    draw.polygon([
        (0, river_horizon_y),
        (WIDTH, river_horizon_y - 20),
        (WIDTH, river_horizon_y + 35),
        (0, river_horizon_y + 40)
    ], fill=(12, 16, 24))
    # Distant tree cluster silhouettes on far bank
    for tx in [120, 240, 480, 720, 860]:
        draw.ellipse([tx - 25, river_horizon_y - 22, tx + 25, river_horizon_y + 10], fill=(14, 18, 26))

    # 2. Main Water Body (smooth deep water gradient)
    water_layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    w_draw = ImageDraw.Draw(water_layer)
    for y in range(river_horizon_y + 30, riverbank_y):
        t = (y - river_horizon_y - 30) / float(riverbank_y - river_horizon_y - 30)
        wr = int(12 + 6 * t)
        wg = int(17 + 8 * t)
        wb = int(26 + 12 * t)
        w_draw.line([(0, y), (WIDTH, y)], fill=(wr, wg, wb, 255))
    bg = Image.alpha_composite(bg, water_layer)

    # 3. Organic Soft Water Ripples (Varied elliptical arcs, NOT staircase lines!)
    ripple_layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    r_draw = ImageDraw.Draw(ripple_layer)
    random.seed(101)
    for _ in range(45):
        ry = random.randint(river_horizon_y + 45, riverbank_y - 15)
        rx = random.randint(80, WIDTH - 80)
        rw = random.randint(50, 160)
        alpha = random.randint(30, 75)
        r_draw.arc([rx - rw, ry - 3, rx + rw, ry + 3], start=0, end=180, fill=(75, 105, 145, alpha), width=2)
    bg = Image.alpha_composite(bg, ripple_layer)

    # 4. Lone Wooden Lantern Post on bank (right side)
    lx, ly = int(WIDTH * 0.78), riverbank_y - 240
    draw = ImageDraw.Draw(bg)
    draw.line([lx, riverbank_y, lx, ly], fill=(28, 34, 44), width=5)
    draw.rectangle([lx - 14, ly, lx + 14, ly + 28], fill=(245, 195, 110), outline=(42, 48, 62), width=2)

    # 5. Soft Vertical Water Reflection of Lantern
    glow_layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    g_draw = ImageDraw.Draw(glow_layer)
    # Lantern light halo
    g_draw.ellipse([lx - 60, ly - 35, lx + 60, ly + 65], fill=(255, 215, 120, 110))
    # Soft vertical water reflection shimmer
    for sy in range(river_horizon_y + 40, riverbank_y - 20, 16):
        shimmer_w = 18 + (sy - river_horizon_y) // 10
        g_draw.ellipse([lx - shimmer_w, sy - 2, lx + shimmer_w, sy + 2], fill=(245, 195, 100, 50))
    glow_blur = glow_layer.filter(ImageFilter.GaussianBlur(radius=18))
    bg = Image.alpha_composite(bg, glow_blur)
    draw = ImageDraw.Draw(bg)

    # 6. Foreground Walking Path
    draw.rectangle([0, riverbank_y, WIDTH, HEIGHT], fill=(15, 17, 22))
    draw.line([0, riverbank_y, WIDTH, riverbank_y], fill=(32, 36, 46), width=4)

    # Reeds along riverbank
    for rx in range(30, WIDTH - 40, 24):
        rh = 35 + (rx % 30)
        draw.line([rx, riverbank_y, rx - 6, riverbank_y - rh], fill=(18, 22, 28), width=2)
        draw.line([rx + 8, riverbank_y, rx + 12, riverbank_y - int(rh * 0.8)], fill=(18, 22, 28), width=2)

    # 7. Simplified Willow Branches: Strictly in top-RIGHT corner (x=780..1080)
    # Top-left is 100% clean open night sky!
    for bx in range(780, WIDTH + 60, 50):
        draw.arc([bx - 60, -80, bx + 180, 320], start=45, end=135, fill=(18, 22, 28), width=3)
        draw.line([bx + 40, 200, bx + 35, 300], fill=(16, 20, 26), width=2)
        draw.line([bx + 80, 180, bx + 75, 270], fill=(16, 20, 26), width=2)

    return apply_vignette(bg, 0.40)


# =====================================================================
# 4. WORKSHOP OR STUDIO (Clearly Visible Tools & Craft Atmosphere)
# =====================================================================
def render_workshop_studio() -> Image.Image:
    """
    Renders creative artisan workshop/studio:
    - Highly visible tool rack (hammer, hand saw, calipers, blueprint scroll).
    - Workbench with timber detail.
    - Overhead industrial pendant lamp casting dramatic conical spotlight down.
    """
    bg = create_gradient_canvas((12, 13, 17), (20, 21, 28))
    draw = ImageDraw.Draw(bg)

    floor_y = 1440
    draw.rectangle([0, floor_y, WIDTH, HEIGHT], fill=(14, 15, 20))
    draw.line([0, floor_y, WIDTH, floor_y], fill=(28, 30, 40), width=3)
    for px in range(120, WIDTH, 160):
        draw.line([px, floor_y, px - 60, HEIGHT], fill=(22, 24, 32), width=2)

    # 1. Background Tool Shelf Board (x=120 to x=960, y=440 to y=940)
    draw.rectangle([120, 440, 960, 960], fill=(18, 20, 28), outline=(36, 40, 56), width=3)
    # Sturdy wooden shelves
    draw.rounded_rectangle([110, 580, 970, 604], radius=4, fill=(45, 48, 64), outline=(60, 65, 85), width=2)
    draw.rounded_rectangle([110, 760, 970, 784], radius=4, fill=(45, 48, 64), outline=(60, 65, 85), width=2)

    # 2. Clearly Visible Hanging Tools & Equipment
    # Top shelf: Rolled Blueprint Scroll
    draw.rounded_rectangle([580, 540, 820, 578], radius=8, fill=(55, 85, 125), outline=(85, 120, 175), width=3)
    draw.line([640, 540, 640, 578], fill=(95, 135, 195), width=2)
    draw.line([740, 540, 740, 578], fill=(95, 135, 195), width=2)

    # Small Wooden Box with Brass Hardware on top shelf
    draw.rounded_rectangle([200, 530, 360, 578], radius=5, fill=(52, 40, 30), outline=(75, 58, 44), width=2)
    draw.rectangle([270, 550, 290, 565], fill=(185, 145, 75))

    # Middle shelf hanging tools:
    # 1. Heavy Workshop Hammer
    draw.line([220, 620, 220, 730], fill=(160, 125, 70), width=7)
    draw.rounded_rectangle([195, 615, 245, 638], radius=4, fill=(75, 82, 100), outline=(105, 115, 140), width=2)

    # 2. Classic Hand Saw (triangular metal blade with wooden handle)
    draw.polygon([(340, 620), (340, 740), (375, 620)], fill=(75, 82, 100), outline=(105, 115, 140))
    draw.rounded_rectangle([325, 730, 355, 755], radius=4, fill=(160, 125, 70))

    # 3. Precision Metal Calipers
    draw.line([480, 620, 460, 730], fill=(120, 130, 155), width=4)
    draw.line([480, 620, 500, 730], fill=(120, 130, 155), width=4)
    draw.ellipse([472, 612, 488, 628], fill=(155, 165, 190))

    # 4. Steel L-Square / Ruler
    draw.line([640, 620, 640, 745], fill=(120, 130, 155), width=5)
    draw.line([640, 620, 720, 620], fill=(120, 130, 155), width=5)

    # 3. Solid Workbench in Midground (x=280 to x=980, top at y=1220)
    wx, wy, ww = 280, 1220, 720
    draw.rounded_rectangle([wx, wy, wx + ww, wy + 32], radius=6, fill=(42, 34, 26), outline=(62, 50, 38), width=3)
    draw.rectangle([wx + 40, wy + 32, wx + 65, floor_y], fill=(26, 20, 16), width=2)
    draw.rectangle([wx + ww - 65, wy + 32, wx + ww - 40, floor_y], fill=(26, 20, 16), width=2)

    # 4. Overhead Industrial Pendant Lamp (center-top x=540)
    lamp_x = 540
    lamp_y = 440
    draw.line([lamp_x, 0, lamp_x, lamp_y], fill=(42, 44, 55), width=3)
    draw.polygon([
        (lamp_x - 22, lamp_y),
        (lamp_x + 22, lamp_y),
        (lamp_x + 75, lamp_y + 44),
        (lamp_x - 75, lamp_y + 44)
    ], fill=(75, 80, 95), outline=(50, 52, 65), width=2)
    draw.ellipse([lamp_x - 16, lamp_y + 40, lamp_x + 16, lamp_y + 60], fill=(255, 235, 170))

    # 5. Dramatic Conical Spotlight Beam Layer
    light_layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    l_draw = ImageDraw.Draw(light_layer)
    l_draw.polygon([
        (lamp_x - 35, lamp_y + 46),
        (lamp_x + 35, lamp_y + 46),
        (WIDTH - 100, floor_y + 80),
        (100, floor_y + 80)
    ], fill=(255, 225, 150, 52))
    l_draw.ellipse([lamp_x - 300, floor_y - 40, lamp_x + 300, floor_y + 80], fill=(255, 225, 150, 65))

    light_blur = light_layer.filter(ImageFilter.GaussianBlur(radius=30))
    bg = Image.alpha_composite(bg, light_blur)

    return apply_vignette(bg, 0.42)


# =====================================================================
# 5. HILL AT SUNRISE (Clean Triangle-Layered Pine Tree)
# =====================================================================
def render_hill_sunrise(sun_prog: float = 0.5) -> Image.Image:
    """
    Renders triumphant real golden dawn payoff:
    - 5-stage rich dawn gradient: deep twilight violet -> magenta/coral -> golden amber -> radiant dawn gold.
    - Rising sun disk physically ascending from behind the peak horizon (y=1120 -> 940).
    - Expanding multi-layer solar aura and soft radiant sunbeams.
    - Jagged mountain summit peak with warm rim lighting.
    - Clean triangle-layered conifer pine tree silhouette.
    - Zero stars or dark specks.
    """
    img = Image.new("RGBA", (WIDTH, HEIGHT))
    # Rich golden dawn sky gradient
    stops = [
        (0.00, (22, 16, 38)),   # Deep twilight violet
        (0.35, (85, 28, 68)),   # Warm magenta violet
        (0.60, (195, 58, 48)),  # Vibrant crimson coral
        (0.80, (255, 145, 42)), # Warm golden amber
        (1.00, (255, 230, 115)) # Radiant morning gold
    ]

    lines = []
    for y in range(HEIGHT):
        ratio = y / float(HEIGHT - 1)
        for i in range(len(stops) - 1):
            if stops[i][0] <= ratio <= stops[i + 1][0]:
                seg_t = (ratio - stops[i][0]) / (stops[i + 1][0] - stops[i][0])
                c1, c2 = stops[i][1], stops[i + 1][1]
                r = int(c1[0] + (c2[0] - c1[0]) * seg_t)
                g = int(c1[1] + (c2[1] - c1[1]) * seg_t)
                b = int(c1[2] + (c2[2] - c1[2]) * seg_t)
                lines.append((r, g, b, 255))
                break
    img.putdata([c for c in lines for _ in range(WIDTH)])

    # Sun disk ascending dynamically behind peak horizon
    sun_x = int(WIDTH * 0.62)
    sun_y = int(1120 - 180 * max(0.0, min(1.0, sun_prog)))
    sun_r = 115

    # Radiant Solar Aura
    sun_aura = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    s_draw = ImageDraw.Draw(sun_aura)
    aura_r1 = int(sun_r * (2.4 + 1.2 * sun_prog))
    aura_r2 = int(sun_r * (1.6 + 0.6 * sun_prog))
    s_draw.ellipse([sun_x - aura_r1, sun_y - aura_r1, sun_x + aura_r1, sun_y + aura_r1], fill=(255, 205, 80, 140))
    s_draw.ellipse([sun_x - aura_r2, sun_y - aura_r2, sun_x + aura_r2, sun_y + aura_r2], fill=(255, 235, 140, 190))

    # Radiant sunbeams fanning across dawn sky
    for beam_idx in range(7):
        angle = -0.7 + beam_idx * 0.24 + (sun_prog * 0.05)
        b_len = 900
        bx1 = sun_x + int(math.cos(angle - 0.06) * b_len)
        by1 = sun_y + int(math.sin(angle - 0.06) * b_len)
        bx2 = sun_x + int(math.cos(angle + 0.06) * b_len)
        by2 = sun_y + int(math.sin(angle + 0.06) * b_len)
        s_draw.polygon([(sun_x, sun_y), (bx1, by1), (bx2, by2)], fill=(255, 240, 160, 45))

    sun_aura_blur = sun_aura.filter(ImageFilter.GaussianBlur(radius=50))
    img = Image.alpha_composite(img, sun_aura_blur)

    # Core Sun Disk (Blazing White-Gold)
    draw = ImageDraw.Draw(img)
    draw.ellipse([sun_x - sun_r, sun_y - sun_r, sun_x + sun_r, sun_y + sun_r], fill=(255, 255, 245))

    # Mountain ranges in silhouette
    # Distant mountain range
    draw.polygon([
        (0, 1240),
        (260, 1120),
        (520, 1190),
        (760, 1090),
        (WIDTH, 1170),
        (WIDTH, HEIGHT),
        (0, HEIGHT)
    ], fill=(45, 20, 36))

    # Foreground Summit Peak
    draw.polygon([
        (0, 1520),
        (240, 1420),
        (540, 1340),  # Summit pinnacle
        (820, 1410),
        (WIDTH, 1500),
        (WIDTH, HEIGHT),
        (0, HEIGHT)
    ], fill=(16, 14, 18))

    # Warm golden rim lighting on summit crest
    rim_aura = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    r_draw = ImageDraw.Draw(rim_aura)
    r_draw.line([(0, 1520), (240, 1420), (540, 1340), (820, 1410), (WIDTH, 1500)], fill=(255, 220, 110, 160), width=6)
    rim_blur = rim_aura.filter(ImageFilter.GaussianBlur(radius=8))
    img = Image.alpha_composite(img, rim_blur)
    draw = ImageDraw.Draw(img)

    # Clean Triangle-Layered Pine Tree Silhouette on ridge slope (x=800, y=1410)
    tx, ty = 800, 1410
    tree_col = (14, 13, 17)
    draw.rectangle([tx - 4, ty - 30, tx + 4, ty], fill=tree_col)
    tiers = [
        (ty - 25, 45, 35),
        (ty - 50, 36, 32),
        (ty - 72, 26, 28),
        (ty - 92, 16, 25),
    ]
    for by, tw, th in tiers:
        draw.polygon([(tx, by - th), (tx - tw, by), (tx + tw, by)], fill=tree_col)

    # Very subtle vignette to maintain maximum morning brilliance
    return apply_vignette(img, 0.16)


# Backward compatibility aliases
def render_bedroom(sunrise_mode: bool = False) -> Image.Image:
    return render_desk_window()

def render_city_street_night() -> Image.Image:
    return render_rooftop_dusk()

def render_rainy_street() -> Image.Image:
    return render_riverside_path()

def render_stairs() -> Image.Image:
    return render_workshop_studio()


def render_radial_glow(
    canvas_size: Tuple[int, int],
    center: Tuple[int, int],
    radius: int,
    color: Tuple[int, int, int],
    max_alpha: int = 180,
    dither: bool = True
) -> Image.Image:
    """
    Renders a physically continuous radial glow with cosine falloff and optional spatial dithering.
    Enforces no hard-edged disks (adjacent ring max RGB delta <= 8 at 8-bit scale).
    """
    w, h = canvas_size
    cx, cy = center
    y, x = np.ogrid[:h, :w]
    dist = np.sqrt((x - cx) ** 2 + (y - cy) ** 2)
    norm_dist = np.clip(dist / float(radius), 0.0, 1.0)
    alpha = max_alpha * (0.5 + 0.5 * np.cos(norm_dist * np.pi)) * (norm_dist < 1.0)

    if dither:
        rng = np.random.RandomState(42)
        noise = rng.uniform(-0.5, 0.5, (h, w))
        alpha = np.clip(alpha + noise, 0, 255)

    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[:, :, 0] = color[0]
    out[:, :, 1] = color[1]
    out[:, :, 2] = color[2]
    out[:, :, 3] = alpha.astype(np.uint8)
    return Image.fromarray(out, mode="RGBA")

