"""
Render Key Stills & Contact Sheet (Step 2 Verification)
======================================================
Renders 1 still from each of the 9 key storyboard shots at 540x960 (half-res):
- shot_00: The Hook (Metro underpass rain, colossal cloud, collapsed figure)
- shot_05: Alley rain (Walking right, clutching plan pages, scarf fluttering)
- shot_18: Defeat storm (Metro underpass rain, waterlogged pages tearing)
- shot_20: Rock bottom hold (Collapsed curled up on knees against pillar)
- shot_24: Insert tying scarf (Close-up hands looping striped scarf)
- shot_32: Mountain ice blizzard (Slip arrest, ice axe pick braced on steep slope)
- shot_35: Knife-edge ridge (Hikes cliff rim carrying ice axe, above clouds)
- shot_41: Summit breakthrough (High-V victory payoff, cloud dissolves into light)
- shot_44: Golden dawn resolve (Reverse shot, peaceful sunrise breeze)

Assembles into a 3x3 contact sheet at 1620x2880:
`media_output/minimalist_shorts/long_film_stills_contact_sheet.png`
"""

import json
import math
import shutil
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from PIL import Image, ImageDraw, ImageFont, ImageFilter

from scripts.minimalist_shorts_engine.config import (
    WIDTH, HEIGHT, OUTPUT_DIR, INTER_FONT_PATH, THEMES, get_current_theme
)
from scripts.minimalist_shorts_engine.character import MinimalistCharacter, eval_ground_polyline, get_ground_slope_rad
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

BRAIN_DIR = Path(r"C:\Users\VICTUS\.gemini\antigravity\brain\bf5840ea-6324-46df-aad6-d6e9b73c7abb")
STILLS_DIR = OUTPUT_DIR / "stills"
STILLS_DIR.mkdir(parents=True, exist_ok=True)


def draw_rain(img: Image.Image, intensity: int = 120, seed: int = 101) -> Image.Image:
    """Overlays diagonal cool rain streaks."""
    rain_layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    r_draw = ImageDraw.Draw(rain_layer)
    import random
    rng = random.Random(seed)
    for _ in range(intensity):
        rx = rng.randint(-100, WIDTH + 100)
        ry = rng.randint(0, HEIGHT)
        rlen = rng.randint(25, 60)
        alpha = rng.randint(40, 110)
        r_draw.line([(rx, ry), (rx + int(rlen * 0.35), ry + rlen)], fill=(180, 200, 230, alpha), width=1)
    return Image.alpha_composite(img, rain_layer)


def draw_snow(img: Image.Image, intensity: int = 150, seed: int = 202) -> Image.Image:
    """Overlays horizontal driving blizzard streaks."""
    snow_layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    s_draw = ImageDraw.Draw(snow_layer)
    import random
    rng = random.Random(seed)
    for _ in range(intensity):
        sx = rng.randint(-100, WIDTH + 100)
        sy = rng.randint(0, HEIGHT)
        slen = rng.randint(30, 80)
        alpha = rng.randint(80, 210)
        s_draw.line([(sx, sy), (sx + slen, sy + int(slen * 0.25))], fill=(230, 240, 255, alpha), width=rng.choice([1, 2]))
    return Image.alpha_composite(img, snow_layer)


def render_metro_underpass_bg(ground_pts) -> Image.Image:
    """Industrial concrete underpass with archways, girders, and wet asphalt."""
    bg = create_gradient_canvas((14, 16, 22), (22, 26, 36))
    draw = ImageDraw.Draw(bg)
    ground_y = 1420

    # Concrete background columns
    for col_x in [160, 480, 800]:
        draw.rectangle([col_x - 45, 200, col_x + 45, ground_y], fill=(18, 22, 30), outline=(28, 34, 46), width=2)
    # Heavy overhead girders
    for gy in [280, 380, 500]:
        draw.rectangle([0, gy, WIDTH, gy + 32], fill=(12, 14, 18), outline=(24, 28, 38), width=2)

    # Wet asphalt ground
    draw.polygon([(0, ground_y), (WIDTH, ground_y), (WIDTH, HEIGHT), (0, HEIGHT)], fill=(15, 17, 23))
    draw.line([(0, ground_y), (WIDTH, ground_y)], fill=(32, 38, 52), width=3)
    # Reflections on wet ground
    for rx, rw, ralpha in [(220, 160, 40), (520, 200, 35), (820, 140, 30)]:
        draw.rectangle([rx, ground_y + 10, rx + rw, ground_y + 180], fill=(26, 32, 46, ralpha))

    bg = draw_rain(bg, intensity=110, seed=12)
    return apply_vignette(bg, 0.40)


def render_city_alley_bg(ground_pts) -> Image.Image:
    """Narrow brick alley at dawn with rain streaks."""
    bg = create_gradient_canvas((16, 18, 26), (28, 30, 40))
    draw = ImageDraw.Draw(bg)
    ground_y = 1380

    # Left and right brick walls
    draw.rectangle([0, 0, 240, ground_y], fill=(22, 20, 26), outline=(34, 30, 38), width=3)
    draw.rectangle([WIDTH - 220, 0, WIDTH, ground_y], fill=(22, 20, 26), outline=(34, 30, 38), width=3)
    # Distant streetlamp
    lx, ly = 720, 680
    draw.line([(lx, ly), (lx, ground_y)], fill=(35, 38, 48), width=4)
    draw.ellipse([lx - 12, ly - 12, lx + 12, ly + 12], fill=(255, 220, 140))
    lamp_glow = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    lg_draw = ImageDraw.Draw(lamp_glow)
    lg_draw.ellipse([lx - 140, ly - 140, lx + 140, ly + 140], fill=(255, 210, 120, 45))
    bg = Image.alpha_composite(bg, lamp_glow.filter(ImageFilter.GaussianBlur(35)))

    draw = ImageDraw.Draw(bg)
    draw.polygon([(0, ground_y), (WIDTH, ground_y), (WIDTH, HEIGHT), (0, HEIGHT)], fill=(18, 19, 24))
    draw.line([(0, ground_y), (WIDTH, ground_y)], fill=(38, 40, 50), width=3)
    bg = draw_rain(bg, intensity=90, seed=33)
    return apply_vignette(bg, 0.38)


def render_insert_scarf_bg() -> Image.Image:
    """Warm minimalist studio vignette for close-up scarf insert."""
    bg = create_gradient_canvas((24, 22, 30), (36, 32, 44))
    # Soft warm center spotlight
    spot = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    s_draw = ImageDraw.Draw(spot)
    s_draw.ellipse([WIDTH // 2 - 280, HEIGHT // 2 - 280, WIDTH // 2 + 280, HEIGHT // 2 + 280], fill=(245, 230, 210, 35))
    bg = Image.alpha_composite(bg, spot.filter(ImageFilter.GaussianBlur(60)))
    return apply_vignette(bg, 0.35)


def render_mountain_blizzard_bg(ground_pts) -> Image.Image:
    """Dark icy mountain couloir with steep rock crags and driving blizzard."""
    bg = create_gradient_canvas((15, 18, 28), (28, 34, 48))
    draw = ImageDraw.Draw(bg)

    # Jagged rock crags
    draw.polygon([(0, 600), (320, 850), (120, 1100), (0, 1200)], fill=(18, 20, 28))
    draw.polygon([(WIDTH, 500), (780, 800), (920, 1050), (WIDTH, 1150)], fill=(20, 22, 30))

    # Polyline icy ground: [[0, 1540], [400, 1440], [800, 1320], [1080, 1220]]
    poly_pts = [(0, 1540), (400, 1440), (800, 1320), (WIDTH, 1220), (WIDTH, HEIGHT), (0, HEIGHT)]
    draw.polygon(poly_pts, fill=(24, 28, 38))
    # Ice ridge rim line
    draw.line([(0, 1540), (400, 1440), (800, 1320), (WIDTH, 1220)], fill=(180, 210, 240), width=4)

    bg = draw_snow(bg, intensity=160, seed=77)
    return apply_vignette(bg, 0.35)


def render_mountain_cliffs_bg(ground_pts) -> Image.Image:
    """Indigo-violet alpine ridge at twilight with distant mountain tiers."""
    bg = create_gradient_canvas((24, 18, 36), (48, 32, 60))
    draw = ImageDraw.Draw(bg)

    # Distant peaks
    draw.polygon([(0, 950), (280, 820), (560, 900), (820, 780), (WIDTH, 880), (WIDTH, HEIGHT), (0, HEIGHT)], fill=(32, 22, 44))

    # Ridge crest polyline: [[0, 1400], [540, 1340], [1080, 1370]]
    ridge_poly = [(0, 1400), (540, 1340), (WIDTH, 1370), (WIDTH, HEIGHT), (0, HEIGHT)]
    draw.polygon(ridge_poly, fill=(16, 14, 20))
    draw.line([(0, 1400), (540, 1340), (WIDTH, 1370)], fill=(180, 150, 210), width=3)

    return apply_vignette(bg, 0.28)


from scripts.minimalist_shorts_engine.animation_renderer_60fps import (
    render_single_frame, NATIVE_W, NATIVE_H
)


def render_key_still(shot_id: str, shot_meta: dict) -> Image.Image:
    """Renders a single high-definition still frame for a key shot using the production 60fps renderer."""
    t_mid = shot_meta["duration"] * 0.5
    t_global = shot_meta["start_time"] + t_mid
    t_local = t_mid
    prog = 0.5

    char = MinimalistCharacter()
    cloud = InnerVoiceShadow()

    return render_single_frame(
        shot_id=shot_id,
        shot_meta=shot_meta,
        t_global=t_global,
        t_local=t_local,
        prog=prog,
        width=NATIVE_W,
        height=NATIVE_H,
        char=char,
        cloud=cloud
    )


def assemble_3x3_contact_sheet(stills_dict: dict) -> Image.Image:
    """Assembles the 9 half-res stills (540x960 each) into a 1620x2880 3x3 contact sheet."""
    grid_w = 540 * 3  # 1620
    grid_h = 960 * 3  # 2880
    sheet = Image.new("RGBA", (grid_w, grid_h), (12, 14, 18, 255))
    s_draw = ImageDraw.Draw(sheet)

    shot_order = [
        "shot_00", "shot_05", "shot_18",
        "shot_19", "shot_20", "shot_24",
        "shot_32", "shot_33", "shot_41"
    ]

    try:
        font = ImageFont.truetype(str(INTER_FONT_PATH), 28)
    except Exception:
        font = ImageFont.load_default()

    for idx, sid in enumerate(shot_order):
        row = idx // 3
        col = idx % 3
        px = col * 540
        py = row * 960

        still_half = stills_dict[sid].resize((540, 960), Image.Resampling.LANCZOS)
        sheet.alpha_composite(still_half, (px, py))

        # Border between cells
        s_draw.rectangle([px, py, px + 540, py + 960], outline=(60, 68, 86, 180), width=3)

    return sheet


def main():
    print("Loading storyboard JSON...")
    sb_path = Path("data/long_film_storyboard_cue_sheet.json")
    with open(sb_path, "r", encoding="utf-8") as f:
        sb = json.load(f)

    target_shots = ["shot_00", "shot_05", "shot_18", "shot_19", "shot_20", "shot_24", "shot_32", "shot_33", "shot_41"]
    shot_map = {}
    for ch in sb["chapters"]:
        for s in ch["shots"]:
            if s["shot_id"] in target_shots:
                shot_map[s["shot_id"]] = s

    stills = {}
    for sid in target_shots:
        print(f"Rendering {sid} ({shot_map[sid].get('location')})...")
        full_still = render_key_still(sid, shot_map[sid])
        # Save individual half-res still
        half_still = full_still.resize((540, 960), Image.Resampling.LANCZOS)
        half_path = STILLS_DIR / f"{sid}_half.png"
        half_still.save(half_path)
        stills[sid] = full_still
        stills[f"{sid}_meta"] = shot_map[sid]

    print("Assembling 3x3 contact sheet (1620x2880)...")
    contact_sheet = assemble_3x3_contact_sheet(stills)
    out_path = OUTPUT_DIR / "long_film_stills_contact_sheet.png"
    contact_sheet.save(out_path)
    print(f"Contact sheet saved to: {out_path}")

    # Copy to Brain directory
    brain_path = BRAIN_DIR / "long_film_stills_contact_sheet.png"
    shutil.copy2(out_path, brain_path)
    print(f"Copied to Brain: {brain_path}")


if __name__ == "__main__":
    main()
