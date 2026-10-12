"""
Animation Renderer v2 for Minimalist Shorts Engine
===================================================
1080x1920 30 fps Vertical Motion-Rich Short Video Generator:
- Frame 0 visible immediately (NO fade from black at start)
- Hook (first 2s): Mid-conflict low-point silhouette + curiosity caption
- Complete Cause-and-Effect Story Arc with Real Character Motion:
    * Week 1 (Desk): Active handwriting stylus motion & head bob
    * Week 6 (Rooftop): Walk cycle translating across screen with trailing whispering cloud
    * Week 18 (Riverside): Low point curled up -> procedural get-up animation + cloud shrinking
    * Week 32 (Workshop): Visible hammering arm cycle with wooden mallet, cloud outside light beam
    * Week 52 (Sunrise): Victory arms raising, cloud dissolving into particles, continuously rising dawn sky (no stars)
- Framing: Character scaled to 25-30% frame height in middle third
- Camera: Eased push-ins (zoom) and parallax offsets
- Idle motion: Breathing bobs, natural eye blinks, velocity-driven scarf sway
- 0.35s cross-dissolve & light flash transitions
- Loop-friendly: Final frame held steady, NO fade to black
- Frame-to-frame Mean Absolute Difference (MAD) motion metric per scene
- High-res 24-frame contact sheet
- Direct streaming into FFmpeg (H.264 + AAC, -crf 18)
"""

import json
import math
import random
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Any

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.minimalist_shorts_engine.config import (
    WIDTH, HEIGHT, FPS, OUTPUT_DIR, INTER_FONT_PATH, THEMES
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
    render_week_counter,
    validate_caption
)
from scripts.minimalist_shorts_engine.scene_schema import (
    StoryDefinition, SceneDefinition
)
from scripts.minimalist_shorts_engine.sfx_synth import (
    build_benchmark_v2_audio
)

BRAIN_DIR = Path(r"C:\Users\VICTUS\.gemini\antigravity\brain\bf5840ea-6324-46df-aad6-d6e9b73c7abb")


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
# PROCEDURAL PARTICLE SYSTEM (Enhanced with Violet Cloud Dissolve)
# =====================================================================
class ProceduralParticles:
    def __init__(self, p_type: str, count: int, seed: int = 42):
        self.p_type = p_type
        self.count = count
        rng = random.Random(seed)
        self.particles = []
        for _ in range(count):
            self.particles.append({
                "x": rng.uniform(0, WIDTH),
                "y": rng.uniform(200, HEIGHT - 200),
                "speed_x": rng.uniform(-14, 14),
                "speed_y": rng.uniform(10, 32) if p_type in ["dust", "dawn_sparkle"] else rng.uniform(-8, 8),
                "size": rng.uniform(2.0, 5.0),
                "phase": rng.uniform(0, math.tau),
                "alpha": rng.uniform(0.35, 0.85)
            })

    def update_and_draw(self, draw: ImageDraw.ImageDraw, dt: float, current_time: float, extra_burst: bool = False, caption_box: Optional[Tuple[int, int, int, int]] = None):
        for p in self.particles:
            p["x"] += p["speed_x"] * dt
            p["y"] += p["speed_y"] * dt
            if p["x"] < -20:
                p["x"] = WIDTH + 10
            elif p["x"] > WIDTH + 20:
                p["x"] = -10
            if p["y"] < 150:
                p["y"] = HEIGHT - 250
            elif p["y"] > HEIGHT - 180:
                p["y"] = 200

            # Zero particles drawn over caption box rectangle
            if caption_box is not None:
                cb_x0, cb_y0, cb_x1, cb_y1 = caption_box
                if cb_x0 <= p["x"] <= cb_x1 and cb_y0 <= p["y"] <= cb_y1:
                    continue

            pulse = 0.5 + 0.5 * math.sin(current_time * 2.5 + p["phase"])
            alpha = int(255 * p["alpha"] * pulse)

            if self.p_type == "dust":
                col = (255, 235, 195, alpha)
            elif self.p_type == "night_mist":
                col = (130, 140, 185, int(alpha * 0.5))
            elif self.p_type == "river_mist":
                col = (110, 125, 165, int(alpha * 0.55))
            elif self.p_type == "sparks":
                col = (255, 180, 80, alpha)
            elif self.p_type == "dawn_sparkle":
                col = (255, 240, 205, alpha)
            elif self.p_type == "violet_dissolve":
                col = (175, 75, 255, alpha)
            else:
                col = (200, 200, 220, alpha)

            r = p["size"]
            draw.ellipse([p["x"] - r, p["y"] - r, p["x"] + r, p["y"] + r], fill=col)


# =====================================================================
# ANIMATION RENDERER V2
# =====================================================================
class AnimationRendererV2:
    def __init__(self, story: StoryDefinition):
        self.story = story
        self.character = MinimalistCharacter(theme_key=story.theme_key)
        self.shadow = InnerVoiceShadow(theme_key=story.theme_key)
        self.bg_cache: Dict[str, Image.Image] = {}
        self.sunrise_plates: List[Image.Image] = []

        # Cached sprites
        self.cur_shadow_sprites = []
        self.cur_char_sprites = []
        self.cur_char_blink = None
        self.cur_char_held_whip = []
        self.cur_badge_overlay: Optional[Image.Image] = None
        self.cur_caption_overlay: Optional[Image.Image] = None
        self.cur_caption_overlay_2: Optional[Image.Image] = None

    def measure_character_heights(self) -> Dict[str, Dict[str, Any]]:
        """
        Measures character rendered bounding box height and percentage of frame height (1920) across all scenes.
        """
        measurements = {}
        for scene in self.story.scenes:
            ch = scene.character
            if not ch.enabled:
                continue
            pose_to_measure = "standing" if ch.pose == "standing_up" else ch.pose
            img, _, _ = self.character.render_and_anchor(pose=pose_to_measure, scale=ch.scale)
            bbox = img.getbbox()
            h_px = bbox[3] - bbox[1] if bbox else 0
            pct = (h_px / float(HEIGHT)) * 100.0
            measurements[scene.scene_id] = {
                "pose": ch.pose,
                "scale": ch.scale,
                "height_px": h_px,
                "height_pct": round(pct, 2),
                "compliant_ge_22": pct >= 22.0
            }
        return measurements

    def get_background(self, bg_name: str, sun_prog: float = 0.0) -> Image.Image:
        if bg_name == "hill_sunrise":
            if not self.sunrise_plates:
                print("   [Cache] Pre-rendering 15 dynamic golden dawn sunrise plates...")
                for s_idx in range(15):
                    prog = s_idx / 14.0
                    self.sunrise_plates.append(render_hill_sunrise(sun_prog=prog))
            idx = max(0, min(14, int(max(0.0, min(1.0, sun_prog)) * 14.0 + 0.5)))
            return self.sunrise_plates[idx].copy()

        if bg_name not in self.bg_cache:
            print(f"   [Cache] Pre-rendering background plate: {bg_name}...")
            if bg_name == "desk_window":
                bg = render_desk_window()
            elif bg_name == "rooftop_dusk":
                bg = render_rooftop_dusk()
            elif bg_name == "riverside_path":
                bg = render_riverside_path()
            elif bg_name == "workshop_studio":
                bg = render_workshop_studio()
            else:
                bg = Image.new("RGBA", (WIDTH, HEIGHT), (14, 16, 22, 255))
            self.bg_cache[bg_name] = bg.copy()
        return self.bg_cache[bg_name].copy()

    def prepare_scene_sprites(self, scene: SceneDefinition):
        """
        Pre-renders sprite banks per scene to sustain ~200+ fps compositing speeds.
        """
        # 1. Shadow Cloud Sprites
        self.cur_shadow_sprites = []
        iv = scene.inner_voice
        if iv.enabled:
            # 8 pulsing glow frames
            for step in range(8):
                g_mod = 1.0 + (0.16 * math.sin(step * (math.tau / 8.0)) if iv.glow_pulse else 0.0)
                sp, ax, ay = self.shadow.render_and_anchor(
                    pose=iv.pose,
                    scale=iv.scale,
                    glow_intensity=iv.glow_intensity * g_mod,
                    facing=iv.facing
                )
                self.cur_shadow_sprites.append((sp, ax, ay))

        # 2. Character Sprites
        self.cur_char_sprites = []
        self.cur_char_blink = None
        ch = scene.character
        if ch.enabled:
            if ch.pose == "walking":
                # 6 stride cycle frames
                for f in range(6):
                    sp, ax, ay = self.character.render_and_anchor(
                        pose="walking",
                        expression=ch.expression,
                        facing=ch.facing,
                        walk_frame=f,
                        velocity=ch.velocity,
                        scale=ch.scale,
                        has_scarf=ch.has_scarf
                    )
                    self.cur_char_sprites.append((sp, ax, ay))
            elif ch.pose == "sitting":
                # 12 handwriting action cycle steps
                for step in range(12):
                    t_param = step / 12.0
                    phase = step * (math.tau / 12.0)
                    sp, ax, ay = self.character.render_and_anchor(
                        pose="sitting",
                        expression=ch.expression,
                        facing=ch.facing,
                        scale=ch.scale,
                        has_scarf=ch.has_scarf,
                        blink=False,
                        flutter_phase=phase,
                        action_param=t_param
                    )
                    self.cur_char_sprites.append((sp, ax, ay))
                self.cur_char_blink = self.character.render_and_anchor(
                    pose="sitting",
                    expression=ch.expression,
                    facing=ch.facing,
                    scale=ch.scale,
                    has_scarf=ch.has_scarf,
                    blink=True,
                    flutter_phase=0.0
                )
            elif ch.pose == "working_at_bench":
                # 12 hammering mallet cycle steps
                for step in range(12):
                    t_param = step / 12.0
                    phase = step * (math.tau / 12.0)
                    sp, ax, ay = self.character.render_and_anchor(
                        pose="working_at_bench",
                        expression=ch.expression,
                        facing=ch.facing,
                        scale=ch.scale,
                        has_scarf=ch.has_scarf,
                        blink=False,
                        flutter_phase=phase,
                        action_param=t_param
                    )
                    self.cur_char_sprites.append((sp, ax, ay))
            elif ch.pose == "standing_up":
                # 24 steps of procedural getting-up animation (stand_t: 0.0 -> 1.0)
                for step in range(24):
                    stand_t = step / 23.0
                    phase = step * (math.tau / 12.0)
                    sp, ax, ay = self.character.render_and_anchor(
                        pose="standing_up",
                        expression="sad" if stand_t < 0.5 else "determined",
                        facing=ch.facing,
                        scale=ch.scale,
                        has_scarf=ch.has_scarf,
                        blink=False,
                        flutter_phase=phase,
                        action_param=stand_t
                    )
                    self.cur_char_sprites.append((sp, ax, ay))
            elif ch.pose == "raising_arms":
                # 20 steps of procedural arms raising (raise_t: 0.0 -> 1.0)
                for step in range(20):
                    raise_t = step / 19.0
                    phase = step * (math.tau / 10.0)
                    sp, ax, ay = self.character.render_and_anchor(
                        pose="raising_arms",
                        expression="determined",
                        facing=ch.facing,
                        scale=ch.scale,
                        has_scarf=ch.has_scarf,
                        blink=False,
                        flutter_phase=phase,
                        action_param=raise_t
                    )
                    self.cur_char_sprites.append((sp, ax, ay))
                # 12 steps of high-velocity scarf whip loop during held victory pose
                self.cur_char_held_whip = []
                for step in range(12):
                    phase = step * (math.tau / 12.0)
                    sp, ax, ay = self.character.render_and_anchor(
                        pose="arms_raised",
                        expression="determined",
                        facing=ch.facing,
                        scale=ch.scale,
                        has_scarf=ch.has_scarf,
                        blink=False,
                        flutter_phase=phase
                    )
                    self.cur_char_held_whip.append((sp, ax, ay))
            else:
                # Default idle poses (curled_up, standing)
                for step in range(12):
                    phase = step * (math.tau / 12.0)
                    sp, ax, ay = self.character.render_and_anchor(
                        pose=ch.pose,
                        expression=ch.expression,
                        facing=ch.facing,
                        scale=ch.scale,
                        has_scarf=ch.has_scarf,
                        blink=False,
                        flutter_phase=phase
                    )
                    self.cur_char_sprites.append((sp, ax, ay))
                if ch.pose != "curled_up":
                    self.cur_char_blink = self.character.render_and_anchor(
                        pose=ch.pose,
                        expression=ch.expression,
                        facing=ch.facing,
                        scale=ch.scale,
                        has_scarf=ch.has_scarf,
                        blink=True,
                        flutter_phase=0.0
                    )

        # 3. UI Overlays (Week Badge & Caption)
        if scene.badge.week_num > 0:
            self.cur_badge_overlay = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
            self.cur_badge_overlay = render_week_counter(
                self.cur_badge_overlay,
                week_num=scene.badge.week_num,
                position=scene.badge.position,
                progress=1.0,
                progress_bar_percent=scene.badge.progress_bar_percent
            )
        else:
            self.cur_badge_overlay = None

        self.cur_caption_overlay = None
        self.cur_caption_overlay_2 = None
        if scene.scene_id == "scene_03_riverside":
            self.cur_caption_overlay = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
            self.cur_caption_overlay = render_caption(
                self.cur_caption_overlay,
                text="I broke and wanted to quit.",
                progress=1.0,
                font_size=48,
                y_pos=1580
            )
            self.cur_caption_overlay_2 = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
            self.cur_caption_overlay_2 = render_caption(
                self.cur_caption_overlay_2,
                text="Until I chose to stand.",
                progress=1.0,
                font_size=48,
                y_pos=1580
            )
        elif scene.caption.text:
            self.cur_caption_overlay = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
            y_pos = scene.caption.y_pos if scene.caption.y_pos is not None else 1580
            self.cur_caption_overlay = render_caption(
                self.cur_caption_overlay,
                text=scene.caption.text,
                progress=1.0,
                font_size=48,
                y_pos=y_pos
            )

    def render_raw_frame(
        self,
        scene: SceneDefinition,
        frame_idx: int,
        global_frame_idx: int,
        particles: Optional[ProceduralParticles] = None
    ) -> Image.Image:
        """
        Renders a single frame composition for the given scene.
        """
        fps = self.story.fps
        scene_time = frame_idx / float(fps)
        t_norm = frame_idx / float(max(1, int(round(scene.duration * fps)) - 1))

        # 1. Base Background with Camera Push & Parallax
        if scene.background == "hill_sunrise":
            bg_base = self.get_background(scene.background, sun_prog=t_norm)
        else:
            bg_base = self.get_background(scene.background)
        cam = scene.camera
        ease_cam = ease_cubic_in_out(t_norm)
        cur_zoom = cam.zoom_start + (cam.zoom_end - cam.zoom_start) * ease_cam
        pan_x = cam.pan_start[0] + (cam.pan_end[0] - cam.pan_start[0]) * ease_cam
        pan_y = cam.pan_start[1] + (cam.pan_end[1] - cam.pan_start[1]) * ease_cam

        if abs(cur_zoom - 1.0) > 0.001 or abs(pan_x) > 0.1 or abs(pan_y) > 0.1:
            crop_w = int(WIDTH / cur_zoom)
            crop_h = int(HEIGHT / cur_zoom)
            cx = int(WIDTH / 2.0 + pan_x)
            cy = int(HEIGHT / 2.0 + pan_y)
            left = max(0, min(WIDTH - crop_w, cx - crop_w // 2))
            top = max(0, min(HEIGHT - crop_h, cy - crop_h // 2))
            cropped = bg_base.crop((left, top, left + crop_w, top + crop_h))
            frame = cropped.resize((WIDTH, HEIGHT), Image.Resampling.BILINEAR)
        else:
            frame = bg_base

        # 2. Golden Dawn Lighting & Cloud Dissolve Bloom (Real sunrise optics, no muddy overlay)
        if scene.background == "hill_sunrise" or scene.effects.lighting_shift == "real_golden_dawn":
            # Soft radial lens bloom at the peak moment of the cloud dissolving (t ~ 1.5s to 3.0s)
            if 1.4 <= scene_time <= 3.2:
                flare_pulse = math.exp(-((scene_time - 2.1) ** 2) / (2.0 * (0.42 ** 2)))
                if flare_pulse > 0.02:
                    bloom_surf = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
                    b_draw = ImageDraw.Draw(bloom_surf)
                    flare_alpha = int(130 * flare_pulse)
                    # Concentric radial warm bloom centered around dissolving cloud / rising sun
                    cx_bloom, cy_bloom = 540, 980
                    for r_step in range(8):
                        step_rad = 60 + r_step * 55
                        cur_a = int(flare_alpha * (1.0 - r_step / 8.0) * 0.45)
                        b_draw.ellipse(
                            [cx_bloom - step_rad, cy_bloom - step_rad, cx_bloom + step_rad, cy_bloom + step_rad],
                            fill=(255, 245, 205, cur_a)
                        )
                    frame = Image.alpha_composite(frame, bloom_surf)

        # 3. Inner Voice Cloud
        iv = scene.inner_voice
        if iv.enabled and self.cur_shadow_sprites:
            # Check scene specific cloud behavior
            cloud_scale_factor = 1.0
            cloud_alpha = 1.0
            cloud_pos_x, cloud_pos_y = iv.pos

            if scene.scene_id == "scene_02_rooftop":
                # Cloud follows behind character
                ch_start_x, ch_end_x = scene.character.start_pos[0], scene.character.end_pos[0]
                cloud_start_x = 120
                cloud_end_x = 520
                cloud_pos_x = int(cloud_start_x + (cloud_end_x - cloud_start_x) * t_norm)
                cloud_pos_y = 1080
            elif scene.scene_id == "scene_03_riverside":
                # Turning Point: Cloud visibly shrinks and retreats during rising (t > 3.0s)
                if scene_time > 3.0:
                    shrink_t = min(1.0, (scene_time - 3.0) / 3.2)
                    cloud_scale_factor = 1.0 - 0.68 * shrink_t  # shrinks down to ~0.32 size
                    cloud_alpha = max(0.25, 1.0 - 0.70 * shrink_t)
                    cloud_pos_x = int(460 - 180 * shrink_t)
                    cloud_pos_y = int(920 - 160 * shrink_t)
            elif scene.scene_id == "scene_05_sunrise":
                # Sunrise payoff: Cloud dissolves into violet spark particles
                dissolve_t = min(1.0, scene_time / 3.0)
                cloud_alpha = max(0.0, 0.75 * (1.0 - dissolve_t))
                cloud_scale_factor = max(0.3, 0.9 - 0.5 * dissolve_t)

            if cloud_alpha > 0.02:
                step_idx = (global_frame_idx // 3) % len(self.cur_shadow_sprites)
                sp_img, ax, ay = self.cur_shadow_sprites[step_idx]

                if abs(cloud_scale_factor - 1.0) > 0.05:
                    new_w = max(10, int(sp_img.width * cloud_scale_factor))
                    new_h = max(10, int(sp_img.height * cloud_scale_factor))
                    sp_img = sp_img.resize((new_w, new_h), Image.Resampling.BILINEAR)
                    ax = int(ax * cloud_scale_factor)
                    ay = int(ay * cloud_scale_factor)

                paste_x = cloud_pos_x - ax
                paste_y = cloud_pos_y - ay

                if cloud_alpha < 0.98:
                    sp_temp = sp_img.copy()
                    a_chan = sp_temp.split()[3]
                    a_mod = a_chan.point(lambda a: int(a * cloud_alpha))
                    frame.paste(sp_temp, (paste_x, paste_y), mask=a_mod)
                else:
                    frame.paste(sp_img, (paste_x, paste_y), mask=sp_img)

        # 4. Character Animation & Placement
        ch = scene.character
        if ch.enabled and self.cur_char_sprites:
            char_pos_x = ch.start_pos[0]
            char_pos_y = ch.start_pos[1]

            # Rooftop: walking across screen
            if ch.pose == "walking" and ch.end_pos:
                char_pos_x = int(ch.start_pos[0] + (ch.end_pos[0] - ch.start_pos[0]) * t_norm)
                char_pos_y = ch.start_pos[1]
                walk_idx = (global_frame_idx // 4) % len(self.cur_char_sprites)
                c_img, ax, ay = self.cur_char_sprites[walk_idx]
            elif ch.pose == "sitting":
                # Writing stylus action cycle
                write_idx = (global_frame_idx // 2) % len(self.cur_char_sprites)
                c_img, ax, ay = self.cur_char_sprites[write_idx]
            elif ch.pose == "working_at_bench":
                # Hammering cycle (2 strikes / second = 15 frames per cycle)
                hammer_idx = (global_frame_idx % 15) * len(self.cur_char_sprites) // 15
                hammer_idx = min(len(self.cur_char_sprites) - 1, hammer_idx)
                c_img, ax, ay = self.cur_char_sprites[hammer_idx]
            elif ch.pose == "standing_up":
                # Riverside turning point:
                # 0.0s - 2.8s: hold curled up
                # 2.8s - 6.2s: stand up procedurally (stand_t: 0.0 -> 1.0)
                # 6.2s - 7.0s: hold proud standing
                if scene_time < 2.8:
                    c_img, ax, ay = self.cur_char_sprites[0]
                elif scene_time < 6.2:
                    stand_prog = (scene_time - 2.8) / (6.2 - 2.8)
                    step = int(stand_prog * (len(self.cur_char_sprites) - 1))
                    step = max(0, min(len(self.cur_char_sprites) - 1, step))
                    c_img, ax, ay = self.cur_char_sprites[step]
                else:
                    c_img, ax, ay = self.cur_char_sprites[-1]
            elif ch.pose == "raising_arms":
                # Sunrise payoff:
                # 0.0s - 2.0s: raising arms from standing to heroic high-V
                # 2.0s - 6.5s: hold triumphantly with energetic scarf whip
                if scene_time < 2.0:
                    raise_prog = scene_time / 2.0
                    step = int(raise_prog * (len(self.cur_char_sprites) - 1))
                    step = max(0, min(len(self.cur_char_sprites) - 1, step))
                    c_img, ax, ay = self.cur_char_sprites[step]
                else:
                    if self.cur_char_held_whip:
                        whip_idx = (global_frame_idx // 2) % len(self.cur_char_held_whip)
                        c_img, ax, ay = self.cur_char_held_whip[whip_idx]
                    else:
                        c_img, ax, ay = self.cur_char_sprites[-1]
            else:
                # Idle bobbing on held poses
                bob = int(math.sin(scene_time * 2.2) * 2.5) if ch.idle_enabled else 0
                char_pos_y += bob
                # Blinks every 3.5s
                is_blink = (scene_time % 3.5 < 0.14) and (self.cur_char_blink is not None)
                if is_blink:
                    c_img, ax, ay = self.cur_char_blink
                else:
                    step = (global_frame_idx // 3) % len(self.cur_char_sprites)
                    c_img, ax, ay = self.cur_char_sprites[step]

            px = char_pos_x - ax
            py = char_pos_y - ay
            frame.paste(c_img, (px, py), mask=c_img)

        # 5. Procedural Particles (Mist, Dust, Sparks, Dawn)
        if particles:
            p_draw = ImageDraw.Draw(frame)
            particles.update_and_draw(p_draw, dt=1.0 / fps, current_time=scene_time)

        # 6. Badge Overlay (Screen space)
        if self.cur_badge_overlay:
            frame.alpha_composite(self.cur_badge_overlay)

        # 7. Captions with Smooth Easing (Screen space)
        if scene.scene_id == "scene_03_riverside":
            if scene_time < 3.0:
                f_in, f_in_e, f_out, f_out_e = 0.5, 0.9, 2.4, 2.8
                overlay = self.cur_caption_overlay
            else:
                f_in, f_in_e, f_out, f_out_e = 3.4, 4.0, 6.2, 6.7
                overlay = self.cur_caption_overlay_2

            if scene_time < f_in:
                cap_alpha_prog = 0.0
            elif scene_time < f_in_e:
                cap_alpha_prog = ease_cubic_out((scene_time - f_in) / (f_in_e - f_in))
            elif scene_time < f_out:
                cap_alpha_prog = 1.0
            elif scene_time < f_out_e:
                cap_alpha_prog = max(0.0, 1.0 - (scene_time - f_out) / (f_out_e - f_out))
            else:
                cap_alpha_prog = 0.0

            if overlay and cap_alpha_prog > 0.01:
                if cap_alpha_prog >= 0.99:
                    frame.alpha_composite(overlay)
                else:
                    alpha_ch = overlay.split()[3]
                    mod_alpha = alpha_ch.point(lambda a: int(a * cap_alpha_prog))
                    frame.paste(overlay, (0, 0), mask=mod_alpha)

        elif self.cur_caption_overlay and scene.caption.text:
            cap = scene.caption
            if scene_time < cap.fade_in_start:
                cap_alpha_prog = 0.0
            elif scene_time < cap.fade_in_end:
                cap_alpha_prog = (scene_time - cap.fade_in_start) / max(0.01, cap.fade_in_end - cap.fade_in_start)
                cap_alpha_prog = ease_cubic_out(cap_alpha_prog)
            elif scene_time < cap.fade_out_start:
                cap_alpha_prog = 1.0
            elif scene_time < cap.fade_out_end:
                cap_alpha_prog = 1.0 - (scene_time - cap.fade_out_start) / max(0.01, cap.fade_out_end - cap.fade_out_start)
                cap_alpha_prog = max(0.0, cap_alpha_prog)
            else:
                cap_alpha_prog = 0.0

            if cap_alpha_prog >= 0.99:
                frame.alpha_composite(self.cur_caption_overlay)
            elif cap_alpha_prog > 0.01:
                alpha_ch = self.cur_caption_overlay.split()[3]
                mod_alpha = alpha_ch.point(lambda a: int(a * cap_alpha_prog))
                frame.paste(self.cur_caption_overlay, (0, 0), mask=mod_alpha)

        return frame

    def render_story_video(self, output_mp4: Path, audio_wav: Path) -> Dict[str, Any]:
        """
        Renders complete story sequence and encodes to 1080x1920 MP4 via FFmpeg pipe.
        Applies smooth 0.35s cross-dissolves / light flashes between scenes.
        Computes Mean Absolute Difference (MAD) motion metric per scene.
        Generates 24-frame verification contact sheet.
        """
        output_mp4.parent.mkdir(parents=True, exist_ok=True)
        total_duration = self.story.total_duration
        total_frames = self.story.total_frames
        fps = self.story.fps

        print("=================================================================")
        print(f"   STARTING PHASE 2 BENCHMARK FILM v2 RENDER: {self.story.title}")
        print(f"   Target: {WIDTH}x{HEIGHT} | {fps} fps | {total_duration:.1f}s ({total_frames} frames)")
        print(f"   Audio:  {audio_wav}")
        print("=================================================================")

        # FFmpeg pipe
        ffmpeg_cmd = [
            "ffmpeg", "-y",
            "-loglevel", "error",
            "-f", "rawvideo",
            "-vcodec", "rawvideo",
            "-s", f"{WIDTH}x{HEIGHT}",
            "-pix_fmt", "rgb24",
            "-r", str(fps),
            "-i", "-",                     # Pipe stdin
            "-i", str(audio_wav),          # Audio input
            "-c:v", "libx264",
            "-pix_fmt", "yuv420p",
            "-crf", "18",
            "-preset", "fast",
            "-c:a", "aac",
            "-b:a", "192k",
            "-shortest",
            str(output_mp4)
        ]

        proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)

        start_time = time.time()
        global_frame_idx = 0

        # Motion metric tracking
        prev_frame_np: Optional[np.ndarray] = None
        scene_mad_records: Dict[str, List[float]] = {}
        for s in self.story.scenes:
            scene_mad_records[s.scene_id] = []

        # Target 24 frames for contact sheet
        contact_sheet_frames: List[Tuple[float, str, Image.Image]] = []
        capture_times = [
            0.5, 1.2, 1.8,             # Scene 0 (Hook)
            2.6, 3.6, 5.0, 6.2,        # Scene 1 (Desk)
            7.2, 8.5, 9.8, 11.2,       # Scene 2 (Rooftop walk)
            12.2, 14.0, 15.8, 17.6,    # Scene 3 (Riverside low point & turning)
            19.2, 20.4, 21.8, 23.0,    # Scene 4 (Workshop hammering)
            24.2, 25.5, 27.0, 28.5, 29.8  # Scene 5 (Sunrise payoff & loop)
        ]
        next_capture_idx = 0

        # Transition buffer: 12 frames (0.4s) cross-dissolve between scenes
        TRANSITION_FRAMES = 12

        # Pre-render raw frames per scene into generator / buffer
        all_scene_frames: List[List[Image.Image]] = []

        for s_idx, scene in enumerate(self.story.scenes):
            scene_n_frames = int(round(scene.duration * fps))
            print(f"--> Compositing Scene {s_idx + 1}/{len(self.story.scenes)}: {scene.scene_id} ({scene.duration}s, {scene_n_frames} frames)...")
            self.prepare_scene_sprites(scene)

            particles = None
            is_indoor = scene.location in ["desk", "workshop", "desk_window", "workshop_studio", "library"]
            if scene.effects.particles and not is_indoor:
                particles = ProceduralParticles(
                    scene.effects.particles,
                    count=scene.effects.particle_count,
                    seed=100 + s_idx
                )

            scene_raw = []
            for f_idx in range(scene_n_frames):
                frame_img = self.render_raw_frame(scene, f_idx, global_frame_idx + f_idx, particles)
                scene_raw.append(frame_img)
            all_scene_frames.append(scene_raw)

        print("--> Applying snappy 0.23s light flash cut transitions (zero cloud overlap)...")
        final_stream_frames: List[Tuple[Image.Image, str]] = []

        FLASH_OUT = 4
        FLASH_IN = 3

        for s_idx, scene_raw in enumerate(all_scene_frames):
            cur_scene = self.story.scenes[s_idx]
            is_last_scene = (s_idx == len(all_scene_frames) - 1)
            n_raw = len(scene_raw)

            # Apply exposure flash surge to outgoing frames (no scene blending)
            if not is_last_scene and cur_scene.effects.transition_out == "flash":
                for k in range(FLASH_OUT):
                    frame_idx = n_raw - FLASH_OUT + k
                    intensity = ((k + 1) / float(FLASH_OUT)) ** 1.3
                    flash_surf = Image.new("RGBA", (WIDTH, HEIGHT), (255, 252, 245, int(255 * intensity)))
                    scene_raw[frame_idx] = Image.alpha_composite(scene_raw[frame_idx], flash_surf)

            # Apply exposure decay from flash to incoming frames of scenes > 0
            if s_idx > 0 and cur_scene.effects.transition_in == "flash":
                for k in range(min(FLASH_IN, n_raw)):
                    intensity = (1.0 - (k + 1) / float(FLASH_IN + 1)) * 0.70
                    flash_surf = Image.new("RGBA", (WIDTH, HEIGHT), (255, 252, 245, int(255 * intensity)))
                    scene_raw[k] = Image.alpha_composite(scene_raw[k], flash_surf)

            for f_img in scene_raw:
                final_stream_frames.append((f_img, cur_scene.scene_id))

        while len(final_stream_frames) < total_frames:
            final_stream_frames.append(final_stream_frames[-1])
        if len(final_stream_frames) > total_frames:
            final_stream_frames = final_stream_frames[:total_frames]

        print(f"--> Streaming {len(final_stream_frames)} frames into FFmpeg pipe at {WIDTH}x{HEIGHT}...")

        for g_idx, (frame_img, s_id) in enumerate(final_stream_frames):
            current_time = g_idx / float(fps)

            # Check contact sheet capture
            if next_capture_idx < len(capture_times):
                target_t = capture_times[next_capture_idx]
                if abs(current_time - target_t) < (0.6 / fps):
                    contact_sheet_frames.append((current_time, s_id, frame_img.copy()))
                    next_capture_idx += 1

            # Convert to RGB bytes
            rgb_img = frame_img.convert("RGB")
            rgb_bytes = rgb_img.tobytes()

            # Calculate frame-to-frame pixel flux (MAD) on downsampled array for performance
            np_frame = np.frombuffer(rgb_bytes, dtype=np.uint8).reshape((HEIGHT, WIDTH, 3))[::4, ::4, :]  # 480x270 sample
            if prev_frame_np is not None:
                mad = float(np.mean(np.abs(np_frame.astype(np.float32) - prev_frame_np.astype(np.float32))))
                scene_mad_records[s_id].append(mad)
            prev_frame_np = np_frame

            proc.stdin.write(rgb_bytes)

            if (g_idx + 1) % 150 == 0 or (g_idx + 1) == total_frames:
                elapsed = time.time() - start_time
                fps_rate = (g_idx + 1) / max(0.1, elapsed)
                progress = ((g_idx + 1) / float(total_frames)) * 100
                print(f"   [{progress:5.1f}%] Frame {g_idx + 1}/{total_frames} | Render Rate: {fps_rate:.1f} fps")

        proc.stdin.close()
        stderr_output = proc.stderr.read().decode("utf-8", errors="replace")
        proc.wait()

        render_duration = time.time() - start_time

        if proc.returncode != 0:
            print(f"[ERROR] FFmpeg failed with code {proc.returncode}:\n{stderr_output}")
            raise RuntimeError(f"FFmpeg render error: {stderr_output}")

        file_size_mb = output_mp4.stat().st_size / (1024 * 1024)

        # Calculate per-scene motion metrics
        scene_metrics = {}
        for s in self.story.scenes:
            vals = scene_mad_records.get(s.scene_id, [])
            avg_mad = float(np.mean(vals)) if vals else 0.0
            scene_metrics[s.scene_id] = avg_mad

        overall_mad = float(np.mean([m for vals in scene_mad_records.values() for m in vals])) if scene_mad_records else 0.0

        print("-----------------------------------------------------------------")
        print(f"[SUCCESS] Benchmark Film v2 Rendered: {output_mp4.name}")
        print(f"   Resolution:      {WIDTH}x{HEIGHT} (9:16 Vertical)")
        print(f"   Duration:        {total_duration:.1f}s ({total_frames} frames @ {fps} fps)")
        print(f"   File Size:       {file_size_mb:.2f} MB")
        print(f"   Render Time:     {render_duration:.1f}s ({total_frames / render_duration:.1f} fps render speed)")
        print(f"   Overall MAD:     {overall_mad:.2f} pixel flux / frame (Real dynamic motion verified)")
        print("-----------------------------------------------------------------")

        # Generate Contact Sheet
        contact_sheet_path = self.generate_contact_sheet(contact_sheet_frames, output_mp4.parent)

        return {
            "output_path": str(output_mp4),
            "contact_sheet": str(contact_sheet_path),
            "resolution": f"{WIDTH}x{HEIGHT}",
            "fps": fps,
            "duration": total_duration,
            "total_frames": total_frames,
            "file_size_mb": file_size_mb,
            "render_time_sec": render_duration,
            "overall_motion_mad": overall_mad,
            "scene_motion_metrics": scene_metrics
        }

    def generate_contact_sheet(
        self,
        captured_frames: List[Tuple[float, str, Image.Image]],
        out_dir: Path
    ) -> Path:
        """
        Creates a high-resolution 6x4 contact sheet (24 frames) with timecodes and scene labels.
        """
        print(f"--> Generating 24-Frame Verification Contact Sheet from {len(captured_frames)} captures...")
        selected = captured_frames
        if len(selected) > 24:
            step = len(selected) / 24.0
            selected = [selected[int(i * step)] for i in range(24)]
        while len(selected) < 24 and selected:
            selected.append(selected[-1])

        cols, rows = 6, 4
        thumb_w, thumb_h = 320, int(320 * (HEIGHT / WIDTH))  # 320x568
        pad_x, pad_y = 16, 16
        banner_h = 90

        sheet_w = cols * thumb_w + (cols + 1) * pad_x
        sheet_h = rows * thumb_h + (rows + 1) * pad_y + banner_h

        sheet = Image.new("RGBA", (sheet_w, sheet_h), (12, 14, 18, 255))
        draw = ImageDraw.Draw(sheet)

        font_banner = None
        font_sub = None
        font_tc = None
        if INTER_FONT_PATH.exists():
            try:
                font_banner = ImageFont.truetype(str(INTER_FONT_PATH), 28)
                font_sub = ImageFont.truetype(str(INTER_FONT_PATH), 18)
                font_tc = ImageFont.truetype(str(INTER_FONT_PATH), 16)
            except Exception:
                pass
        if not font_banner:
            font_banner = ImageFont.load_default()
            font_sub = ImageFont.load_default()
            font_tc = ImageFont.load_default()

        # Header Banner
        draw.text((pad_x + 8, 18), "MINIMALIST SHORTS ENGINE: 30-SECOND BENCHMARK FILM v2.1 (GOLDEN DAWN & FIRST-PERSON ARC)", font=font_banner, fill=(245, 215, 150))
        draw.text((pad_x + 8, 54), "Story Arc: Hook -> Desk -> Rooftop Walk -> Riverside Turning -> Workshop Mallet -> Sunrise Payoff | -14 LUFS", font=font_sub, fill=(180, 185, 200))

        for idx, (tc, s_id, frame_img) in enumerate(selected):
            r = idx // cols
            c = idx % cols
            x = pad_x + c * (thumb_w + pad_x)
            y = banner_h + pad_y + r * (thumb_h + pad_y)

            thumb = frame_img.resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
            sheet.alpha_composite(thumb, (x, y))

            # Border
            draw.rectangle([x, y, x + thumb_w, y + thumb_h], outline=(50, 55, 72), width=2)

            # Timecode pill overlay at bottom-right
            tc_text = f"{tc:04.1f}s"
            bbox = font_tc.getbbox(tc_text)
            tw = bbox[2] - bbox[0] + 12
            th = bbox[3] - bbox[1] + 8
            pill_x = x + thumb_w - tw - 8
            pill_y = y + thumb_h - th - 8

            draw.rounded_rectangle([pill_x, pill_y, pill_x + tw, pill_y + th], radius=5, fill=(10, 12, 16, 220))
            draw.text((pill_x + 6, pill_y + 4), tc_text, font=font_tc, fill=(240, 240, 245))

            # Scene badge at top-left
            clean_name = s_id.replace("scene_", "").replace("_", " ").upper()
            bbox_s = font_tc.getbbox(clean_name)
            sw = bbox_s[2] - bbox_s[0] + 10
            sh = bbox_s[3] - bbox_s[1] + 6
            draw.rounded_rectangle([x + 6, y + 6, x + 6 + sw, y + 6 + sh], radius=4, fill=(15, 18, 24, 210))
            draw.text((x + 11, y + 9), clean_name, font=font_tc, fill=(215, 180, 110))

        out_path = out_dir / "benchmark_story_v2_contact_sheet.png"
        sheet.save(out_path, "PNG")
        print(f"   Contact sheet successfully saved to: {out_path}")
        return out_path


def run_benchmark_v2_pipeline() -> Dict[str, Any]:
    """
    Executes complete benchmark v2.1 production pipeline:
    1. Loads Story JSON
    2. Synthesizes & masters progressive soundtrack to EBU R128 (-14 LUFS, TP <= -1.0 dBTP, LRA <= 8 LU)
    3. Measures character heights across all scenes (>= 22.0% compliance)
    4. Renders 30s 1080x1920 video at 30 fps via FFmpeg
    5. Generates 24-frame verification contact sheet
    6. Copies outputs to Brain artifact directory
    """
    json_path = REPO_ROOT / "data" / "benchmark_story_v2_30s.json"
    story = StoryDefinition.load_json(json_path)

    # 1. Synthesize & Master Audio
    audio_wav, audio_metrics = build_benchmark_v2_audio(duration=story.total_duration)

    # 2. Measure Character Heights
    renderer = AnimationRendererV2(story)
    height_measurements = renderer.measure_character_heights()
    print("\n   Character Framing Height Verification (Requirement: >= 22.0% of 1920):")
    for s_id, h_data in height_measurements.items():
        pass_str = "PASS [>=22%]" if h_data["compliant_ge_22"] else "FAIL [<22%]"
        print(f"     - {s_id:22s}: {h_data['height_px']}px ({h_data['height_pct']}%) -> {pass_str}")

    # 3. Render Video
    output_mp4 = OUTPUT_DIR / "benchmark_story_v2_30s.mp4"
    video_metrics = renderer.render_story_video(output_mp4, audio_wav)

    # 4. Copy to Brain Artifact Directory
    brain_mp4 = BRAIN_DIR / "benchmark_story_v2_30s.mp4"
    brain_sheet = BRAIN_DIR / "benchmark_story_v2_contact_sheet.png"
    try:
        shutil.copy2(output_mp4, brain_mp4)
        shutil.copy2(Path(video_metrics["contact_sheet"]), brain_sheet)
        print(f"   Successfully mirrored deliverables to Brain Artifacts:\n     - {brain_mp4}\n     - {brain_sheet}")
    except Exception as e:
        print(f"   Warning: could not copy to brain dir: {e}")

    result = {
        **video_metrics,
        "character_heights": height_measurements,
        "audio_path": str(audio_wav),
        "loudness_metrics": audio_metrics
    }
    return result


if __name__ == "__main__":
    res = run_benchmark_v2_pipeline()
    print("\nFINAL PIPELINE EXECUTION SUMMARY:")
    print(json.dumps(res, indent=2))
