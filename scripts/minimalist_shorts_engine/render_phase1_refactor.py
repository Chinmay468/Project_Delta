"""
Render Script for Phase 1 Refactor (Polished & Verified)
=========================================================
Generates:
1. phase1_refactor_before_after.png - Side-by-side comparison on the same pose.
2. phase1_refactor_pose_sheet.png   - 3x3 contact sheet of all 9 core poses.
3. phase1_refactor_walk_cycle.png   - 6-frame walking cycle strip showing front/back leg depth.
4. 5 Polished Scene Stills (1080x1920):
   - Scene 01: Desk by Window (Week 1)
   - Scene 02: Rooftop at Dusk (Week 6)
   - Scene 03: Riverside Path (Week 18)
   - Scene 04: Workshop Studio (Week 32)
   - Scene 05: Hill at Sunrise (Week 52)
"""

import sys
import shutil
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

# Add repo root to sys.path
REPO_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO_ROOT))

from scripts.minimalist_shorts_engine.config import (
    WIDTH, HEIGHT, OUTPUT_DIR, INTER_FONT_PATH
)
from scripts.minimalist_shorts_engine.character import MinimalistCharacter
from scripts.minimalist_shorts_engine.shadow import InnerVoiceShadow
from scripts.minimalist_shorts_engine.backgrounds import (
    render_desk_window,
    render_rooftop_dusk,
    render_riverside_path,
    render_workshop_studio,
    render_hill_sunrise
)
from scripts.minimalist_shorts_engine.text_utils import (
    render_caption,
    render_counter,
    render_week_counter
)

# Brain conversation directory for direct artifact access
BRAIN_DIR = Path(r"C:\Users\VICTUS\.gemini\antigravity\brain\bf5840ea-6324-46df-aad6-d6e9b73c7abb")


def get_font(size: int):
    if INTER_FONT_PATH.exists():
        try:
            return ImageFont.truetype(str(INTER_FONT_PATH), size)
        except Exception:
            pass
    return ImageFont.load_default()


# =====================================================================
# 1. BEFORE / AFTER COMPARISON IMAGE (Same Pose)
# =====================================================================
def render_before_after():
    print("--> Rendering Before / After Comparison...")
    w, h = 1920, 1080
    comp = Image.new("RGBA", (w, h), (12, 13, 17, 255))
    draw = ImageDraw.Draw(comp)

    font_title = get_font(40)
    font_sub = get_font(26)
    font_badge = get_font(22)

    # Dividing vertical line
    draw.line([w // 2, 80, w // 2, h - 80], fill=(38, 42, 54), width=2)

    left_cx = w // 4
    right_cx = int(w * 0.75)
    ground_y = int(h * 0.78)

    # Left: WITHOUT SIGNATURE TRAITS (No hair tuft, standard scarf)
    char_before = MinimalistCharacter(theme_key="warm_ochre_violet", trait="none")
    img_before, ax_b, ay_b = char_before.render_and_anchor(
        pose="standing", expression="neutral", scale=1.45, has_scarf=True
    )
    comp.alpha_composite(img_before, (left_cx - ax_b, ground_y - ay_b))

    draw.text((left_cx - 210, 100), "BEFORE: STANDARD RIG", font=font_title, fill=(200, 205, 215))
    draw.text((left_cx - 220, 160), "Bald head  |  Generic stick circle", font=font_sub, fill=(160, 165, 175))
    draw.text((left_cx - 200, 200), "No distinct silhouette anchor", font=font_sub, fill=(130, 135, 145))
    draw.line([80, ground_y, w // 2 - 80, ground_y], fill=(28, 30, 40), width=3)

    # Right: WITH SIGNATURE TRAITS (Crown Hair Tuft + Torso-Length High-Contrast Silk Scarf)
    char_after = MinimalistCharacter(theme_key="warm_ochre_violet", trait="hair_tuft")
    img_after, ax_a, ay_a = char_after.render_and_anchor(
        pose="standing", expression="neutral", scale=1.45, has_scarf=True
    )
    comp.alpha_composite(img_after, (right_cx - ax_a, ground_y - ay_a))

    draw.text((right_cx - 240, 100), "AFTER: OUR DISTINCT SILHOUETTE", font=font_title, fill=(245, 215, 150))
    draw.text((right_cx - 250, 160), "Crown Hair Tuft  |  Torso-Length Silk Scarf", font=font_sub, fill=(215, 185, 130))
    draw.text((right_cx - 240, 200), "High-Contrast Ivory  |  Phone-Size Pop", font=font_sub, fill=(185, 165, 125))
    draw.line([w // 2 + 80, ground_y, w - 80, ground_y], fill=(28, 30, 40), width=3)

    # Right badge sample: WEEK 1
    draw.rounded_rectangle([right_cx - 95, ground_y + 40, right_cx + 95, ground_y + 90], radius=25, fill=(18, 20, 28), outline=(65, 70, 95), width=2)
    draw.ellipse([right_cx - 75, ground_y + 60, right_cx - 63, ground_y + 72], fill=(168, 85, 247))
    draw.text((right_cx - 50, ground_y + 53), "WEEK 1", font=font_badge, fill=(255, 255, 255))

    out_path = OUTPUT_DIR / "phase1_refactor_before_after.png"
    comp.save(out_path)
    print(f"   Saved: {out_path}")
    return out_path


# =====================================================================
# 2. 9-POSE CONTACT SHEET
# =====================================================================
def render_pose_sheet():
    print("--> Rendering Refactored 9-Pose Sheet...")
    sheet_size = 1200
    sheet = Image.new("RGBA", (sheet_size, sheet_size), (12, 13, 17, 255))
    draw = ImageDraw.Draw(sheet)

    font_title = get_font(34)
    font_label = get_font(22)

    # Title Banner
    draw.text((sheet_size // 2 - 280, 40), "NEW CHARACTER RIG: 9 CORE POSES", font=font_title, fill=(245, 215, 150))
    draw.text((sheet_size // 2 - 270, 85), "Crown Hair Tuft  |  Torso-Length Silk Scarf  |  Clean Outer Strokes", font=get_font(20), fill=(180, 165, 140))

    poses = [
        ("Standing", "standing", "neutral", 0),
        ("Sitting", "sitting", "neutral", 0),
        ("Resting in Bed", "lying_in_bed", "tired", 0),
        ("Curled Up (Hugging Knees)", "curled_up", "sad", 0),
        ("Walking (Stride Contact)", "walking", "neutral", 0),
        ("Sprint Running", "running", "determined", 0),
        ("Climbing", "climbing_stairs", "determined", 0),
        ("Working at Bench", "working_at_bench", "determined", 0),
        ("Arms Raised Victory", "arms_raised", "determined", 0),
    ]

    cols, rows = 3, 3
    pad_top = 130
    cell_w = sheet_size // cols
    cell_h = (sheet_size - pad_top) // rows

    char = MinimalistCharacter(theme_key="warm_ochre_violet", trait="hair_tuft")

    for idx, (label, pose_name, expr, wf) in enumerate(poses):
        r = idx // cols
        c = idx % cols

        cell_x = c * cell_w
        cell_y = pad_top + r * cell_h

        # Cell border
        draw.rounded_rectangle(
            [cell_x + 12, cell_y + 10, cell_x + cell_w - 12, cell_y + cell_h - 10],
            radius=14,
            fill=(16, 18, 24),
            outline=(32, 35, 46),
            width=2
        )

        local_ground_y = cell_y + cell_h - 65
        draw.line([cell_x + 25, local_ground_y, cell_x + cell_w - 25, local_ground_y], fill=(28, 30, 40), width=2)

        char_img, ax, ay = char.render_and_anchor(
            pose=pose_name,
            expression=expr,
            facing="right",
            walk_frame=wf,
            scale=0.70
        )
        paste_x = (cell_x + cell_w // 2) - ax
        paste_y = local_ground_y - ay
        sheet.alpha_composite(char_img, (paste_x, paste_y))

        bbox = draw.textbbox((0, 0), label, font=font_label)
        lw = bbox[2] - bbox[0]
        draw.text(((cell_x + cell_w // 2) - lw // 2, cell_y + cell_h - 45), label, font=font_label, fill=(210, 215, 225))

    out_path = OUTPUT_DIR / "phase1_refactor_pose_sheet.png"
    sheet.save(out_path)
    print(f"   Saved: {out_path}")
    return out_path


# =====================================================================
# 3. 6-FRAME WALKING CYCLE STRIP & 2-SECOND LOOPING GIF
# =====================================================================
def render_walk_cycle():
    print("--> Rendering 6-Frame Walking Cycle Strip (at scene size scale=1.15)...")
    strip_w = 2160
    strip_h = 560
    strip = Image.new("RGBA", (strip_w, strip_h), (12, 13, 17, 255))
    draw = ImageDraw.Draw(strip)

    font_title = get_font(28)
    font_frame = get_font(21)

    draw.text((60, 25), "6-FRAME WALKING CYCLE (Scene Size Scale 1.15 | Clear Stride & Foot Clearance | Opposing Swing)", font=font_title, fill=(245, 215, 150))

    frame_labels = [
        "Frame 0: Contact (R heel / L toe)",
        "Frame 1: Recoil (R absorbs / L lifts)",
        "Frame 2: Passing (L knee high / peak)",
        "Frame 3: Contact (L heel / R toe)",
        "Frame 4: Recoil (L absorbs / R lifts)",
        "Frame 5: Passing (R knee high / peak)",
    ]

    char = MinimalistCharacter(theme_key="warm_ochre_violet", trait="hair_tuft")
    cell_w = strip_w // 6
    ground_y = strip_h - 75

    draw.line([30, ground_y, strip_w - 30, ground_y], fill=(36, 40, 54), width=2)

    for f_idx in range(6):
        cell_cx = f_idx * cell_w + cell_w // 2
        char_img, ax, ay = char.render_and_anchor(
            pose="walking",
            expression="neutral",
            walk_frame=f_idx,
            scale=1.15
        )
        strip.alpha_composite(char_img, (cell_cx - ax, ground_y - ay))

        lbl = frame_labels[f_idx]
        bbox = draw.textbbox((0, 0), lbl, font=font_frame)
        lw = bbox[2] - bbox[0]
        draw.text((cell_cx - lw // 2, ground_y + 22), lbl, font=font_frame, fill=(190, 195, 210))

    out_strip = OUTPUT_DIR / "phase1_refactor_walk_cycle.png"
    strip.save(out_strip)
    print(f"   Saved: {out_strip}")

    # Generate 2-second looping GIF (12 frames = 2 full cycles at 166ms per frame = ~2.0s)
    print("--> Rendering 2-Second Looping Walking GIF...")
    gif_w, gif_h = 420, 520
    gif_frames = []
    # 2 full walk cycles: 0,1,2,3,4,5, 0,1,2,3,4,5
    for f_idx in list(range(6)) * 2:
        frame_canvas = Image.new("RGBA", (gif_w, gif_h), (14, 16, 22, 255))
        f_draw = ImageDraw.Draw(frame_canvas)
        g_y = gif_h - 60
        f_draw.line([30, g_y, gif_w - 30, g_y], fill=(36, 40, 54), width=2)
        
        c_img, ax, ay = char.render_and_anchor(
            pose="walking",
            expression="neutral",
            walk_frame=f_idx,
            scale=1.15
        )
        frame_canvas.alpha_composite(c_img, (gif_w // 2 - ax, g_y - ay))
        # Convert to P mode for GIF with adaptive palette
        rgb_frame = frame_canvas.convert("RGB")
        gif_frames.append(rgb_frame)

    out_gif = OUTPUT_DIR / "phase1_walk_cycle.gif"
    gif_frames[0].save(
        out_gif,
        save_all=True,
        append_images=gif_frames[1:],
        duration=166,
        loop=0,
        optimize=True
    )
    print(f"   Saved: {out_gif}")

    return out_strip, out_gif


# =====================================================================
# 4. 5 NEW SCENE STILLS (1080x1920)
# =====================================================================
def render_new_scenes():
    char = MinimalistCharacter(theme_key="warm_ochre_violet", trait="hair_tuft")
    shadow = InnerVoiceShadow(theme_key="warm_ochre_violet")

    scenes_info = []

    # -------------------------------------------------------------
    # Scene 1: Desk by Window (Week 1)
    # -------------------------------------------------------------
    print("--> Rendering Scene 1: Desk by Window (Week 1)...")
    s1 = render_desk_window()
    shadow.composite_on_ground(s1, ground_x=740, ground_y=720, pose="looming", scale=0.88, glow_intensity=1.1, facing="left")
    char.composite_on_ground(s1, ground_x=520, ground_y=1440, pose="sitting", expression="tired", scale=1.12)
    s1 = render_week_counter(s1, week_num=1, position="top_left", progress=1.0, progress_bar_percent=0.02)
    s1 = render_caption(s1, "Midnight pages write tomorrow's strength.", progress=1.0)
    p1 = OUTPUT_DIR / "phase1_refactor_scene_01_desk_window.png"
    s1.save(p1)
    scenes_info.append(p1)

    # -------------------------------------------------------------
    # Scene 2: Rooftop at Dusk (Week 6)
    # -------------------------------------------------------------
    print("--> Rendering Scene 2: Rooftop at Dusk (Week 6)...")
    s2 = render_rooftop_dusk()
    # Character moved up to ground_y=1350 for massive clearance above caption
    char.composite_on_ground(s2, ground_x=540, ground_y=1350, pose="standing", expression="neutral", scale=1.12)
    shadow.composite_on_ground(s2, ground_x=280, ground_y=1040, pose="whispering", scale=0.92, glow_intensity=1.05, facing="right")
    s2 = render_week_counter(s2, week_num=6, position="top_left", progress=1.0, progress_bar_percent=0.12)
    # Caption placed at y_pos=1540 (pill box sits 1520-1590, 170px clear below character feet!)
    s2 = render_caption(s2, "Doubt speaks loudest before the climb.", progress=1.0, y_pos=1540)
    p2 = OUTPUT_DIR / "phase1_refactor_scene_02_rooftop_dusk.png"
    s2.save(p2)
    scenes_info.append(p2)

    # -------------------------------------------------------------
    # Scene 3: Riverside Path (Week 18)
    # -------------------------------------------------------------
    print("--> Rendering Scene 3: Riverside Path (Week 18)...")
    s3 = render_riverside_path()
    shadow.composite_on_ground(s3, ground_x=340, ground_y=1120, pose="looming", scale=0.95, glow_intensity=1.15, facing="right")
    # Character curled up (seated hugging knees) at readable scale (scale=1.18)
    char.composite_on_ground(s3, ground_x=540, ground_y=1420, pose="curled_up", expression="sad", scale=1.18)
    s3 = render_week_counter(s3, week_num=18, position="top_left", progress=1.0, progress_bar_percent=0.35)
    s3 = render_caption(s3, "Rest if needed, but stay unbroken.", progress=1.0)
    p3 = OUTPUT_DIR / "phase1_refactor_scene_03_riverside_path.png"
    s3.save(p3)
    scenes_info.append(p3)

    # -------------------------------------------------------------
    # Scene 4: Workshop Studio (Week 32)
    # -------------------------------------------------------------
    print("--> Rendering Scene 4: Workshop Studio (Week 32)...")
    s4 = render_workshop_studio()
    char.composite_on_ground(s4, ground_x=520, ground_y=1440, pose="working_at_bench", expression="determined", scale=1.15)
    s4 = render_week_counter(s4, week_num=32, position="top_left", progress=1.0, progress_bar_percent=0.62)
    s4 = render_caption(s4, "Steady hands shape every lasting work.", progress=1.0)
    p4 = OUTPUT_DIR / "phase1_refactor_scene_04_workshop_studio.png"
    s4.save(p4)
    scenes_info.append(p4)

    # -------------------------------------------------------------
    # Scene 5: Hill at Sunrise (Week 52)
    # -------------------------------------------------------------
    print("--> Rendering Scene 5: Hill at Sunrise (Week 52)...")
    s5 = render_hill_sunrise()
    char.composite_on_ground(s5, ground_x=540, ground_y=1340, pose="arms_raised", expression="determined", scale=1.15)
    s5 = render_week_counter(s5, week_num=52, position="top_left", progress=1.0, progress_bar_percent=1.0)
    s5 = render_caption(s5, "The summit belongs to the persistent.", progress=1.0)
    p5 = OUTPUT_DIR / "phase1_refactor_scene_05_hill_sunrise.png"
    s5.save(p5)
    scenes_info.append(p5)

    return scenes_info


def cleanup_obsolete_old_files():
    """Removes all legacy cream/crimson still images and legacy scripts."""
    print("--> Cleaning up obsolete old-theme files...")
    old_files = [
        OUTPUT_DIR / "phase1_scene_01_bedroom.png",
        OUTPUT_DIR / "phase1_scene_02_city_street.png",
        OUTPUT_DIR / "phase1_scene_03_rainy_street.png",
        OUTPUT_DIR / "phase1_scene_04_stairs.png",
        OUTPUT_DIR / "phase1_scene_05_hill_sunset.png",
        OUTPUT_DIR / "phase1_character_pose_sheet.png",
        REPO_ROOT / "scripts" / "minimalist_shorts_engine" / "render_phase1_kit.py"
    ]
    for p in old_files:
        if p.exists():
            try:
                p.unlink()
                print(f"   Deleted legacy file: {p.name}")
            except Exception as e:
                print(f"   Failed to delete {p.name}: {e}")

    # Also clean up from brain dir
    if BRAIN_DIR.exists():
        for fname in [
            "phase1_scene_01_bedroom.png",
            "phase1_scene_02_city_street.png",
            "phase1_scene_03_rainy_street.png",
            "phase1_scene_04_stairs.png",
            "phase1_scene_05_hill_sunset.png",
            "phase1_character_pose_sheet.png"
        ]:
            bp = BRAIN_DIR / fname
            if bp.exists():
                try:
                    bp.unlink()
                    print(f"   Deleted legacy artifact: {bp.name}")
                except Exception as e:
                    pass


def main():
    print("=================================================================")
    print("   MINIMALIST SHORTS ENGINE: PHASE 1 POLISHED VISUALS")
    print("=================================================================")

    cleanup_obsolete_old_files()

    ba_path = render_before_after()
    pose_path = render_pose_sheet()
    walk_strip, walk_gif = render_walk_cycle()
    scene_paths = render_new_scenes()

    all_files = [ba_path, pose_path, walk_strip, walk_gif] + scene_paths
    if BRAIN_DIR.exists():
        for f in all_files:
            dest = BRAIN_DIR / f.name
            shutil.copy2(f, dest)
            print(f"   Copied to artifact: {dest.name}")

    print("-----------------------------------------------------------------")
    print("[SUCCESS] All Phase 1 Polished Visuals Rendered Successfully!")
    print("=================================================================")


if __name__ == "__main__":
    main()
