"""
Animation Renderer for Minimalist Shorts Engine (Phase 2)
=========================================================
Renders 1080x1920 30 fps vertical animated video directly from Scene JSON:
- Pre-cached background plates
- Subtle character idle motions (breathing bob, scarf sway, natural eye blinks)
- Inner voice heavy cloud with violet neon glow pulsation
- Procedural particle systems (dust motes, night mist, river mist, sparks, dawn sparkles)
- Camera moves (slow push/pan/reveal with cubic easing)
- Instagram safe-area compliant captions with smooth ease-in/ease-out alpha
- Real-time streaming into FFmpeg pipe with synchronized synthetic NumPy audio
- Contact sheet generation for quality verification
"""

import math
import random
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from PIL import Image, ImageDraw, ImageFont, ImageFilter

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
    render_week_counter
)
from scripts.minimalist_shorts_engine.scene_schema import (
    StoryDefinition, SceneDefinition
)
from scripts.minimalist_shorts_engine.sfx_synth import generate_benchmark_soundtrack

BRAIN_DIR = Path(r"C:\Users\VICTUS\.gemini\antigravity\brain\bf5840ea-6324-46df-aad6-d6e9b73c7abb")


# =====================================================================
# EASING FUNCTIONS
# =====================================================================
def ease_cubic_in_out(t: float) -> float:
    t = max(0.0, min(1.0, t))
    if t < 0.5:
        return 4.0 * t * t * t
    else:
        return 1.0 - math.pow(-2.0 * t + 2.0, 3.0) / 2.0


def ease_cubic_out(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1.0 - math.pow(1.0 - t, 3.0)


def ease_cubic_in(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * t


def get_easing(name: str, t: float) -> float:
    if name == "cubic_in_out":
        return ease_cubic_in_out(t)
    elif name == "ease_out":
        return ease_cubic_out(t)
    elif name == "ease_in":
        return ease_cubic_in(t)
    return max(0.0, min(1.0, t))


# =====================================================================
# PROCEDURAL PARTICLE SYSTEM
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
                "speed_x": rng.uniform(-15, 15),
                "speed_y": rng.uniform(10, 35) if p_type in ["dust", "dawn_sparkle"] else rng.uniform(-8, 8),
                "size": rng.uniform(2.0, 5.5),
                "phase": rng.uniform(0, math.tau),
                "base_alpha": rng.randint(90, 210)
            })

    def draw(self, canvas: Image.Image, time_sec: float):
        if not self.particles:
            return
        overlay = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)

        for p in self.particles:
            cur_x = (p["x"] + p["speed_x"] * time_sec + math.sin(time_sec * 1.5 + p["phase"]) * 18) % WIDTH
            cur_y = (p["y"] + p["speed_y"] * time_sec) % (HEIGHT - 350) + 150
            alpha = int(p["base_alpha"] * (0.65 + 0.35 * math.sin(time_sec * 3.0 + p["phase"])))
            alpha = max(10, min(255, alpha))

            sz = p["size"]
            if self.p_type == "dust":
                # Desk light beam bounds roughly x: 260-840, y: 1100-1460
                in_beam = (300 <= cur_x <= 820) and (1100 <= cur_y <= 1460)
                if in_beam:
                    draw.ellipse([cur_x - sz, cur_y - sz, cur_x + sz, cur_y + sz], fill=(255, 230, 160, alpha))
            elif self.p_type == "night_mist":
                draw.ellipse([cur_x - sz * 3, cur_y - sz, cur_x + sz * 3, cur_y + sz], fill=(180, 190, 220, alpha // 3))
            elif self.p_type == "river_mist":
                draw.ellipse([cur_x - sz * 4, cur_y - sz, cur_x + sz * 4, cur_y + sz], fill=(160, 200, 230, alpha // 4))
            elif self.p_type == "sparks":
                # Upward fluttering golden ember sparks near workshop bench
                draw.ellipse([cur_x - sz, cur_y - sz, cur_x + sz, cur_y + sz], fill=(255, 185, 90, alpha))
            elif self.p_type == "dawn_sparkle":
                # Shimmering golden stars / sparkles in sunrise sky
                r = sz * 1.5
                draw.polygon([
                    (cur_x, cur_y - r), (cur_x + r * 0.3, cur_y - r * 0.3),
                    (cur_x + r, cur_y), (cur_x + r * 0.3, cur_y + r * 0.3),
                    (cur_x, cur_y + r), (cur_x - r * 0.3, cur_y + r * 0.3),
                    (cur_x - r, cur_y), (cur_x - r * 0.3, cur_y - r * 0.3)
                ], fill=(255, 235, 180, alpha))

        canvas.alpha_composite(overlay)


# =====================================================================
# ANIMATION ENGINE RENDERER
# =====================================================================
class AnimationRenderer:
    def __init__(self, story: StoryDefinition):
        self.story = story
        self.theme = THEMES[story.theme_key]
        self.character = MinimalistCharacter(theme_key=story.theme_key, trait="hair_tuft")
        self.shadow = InnerVoiceShadow(theme_key=story.theme_key)
        self.bg_cache: Dict[str, Image.Image] = {}
        self.cur_shadow_sprites = []
        self.cur_char_sprites = []
        self.cur_char_blink = None
        self.cur_badge_overlay: Optional[Image.Image] = None
        self.cur_caption_overlay: Optional[Image.Image] = None

    def get_background(self, bg_name: str) -> Image.Image:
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
            elif bg_name == "hill_sunrise":
                bg = render_hill_sunrise()
            else:
                bg = Image.new("RGBA", (WIDTH, HEIGHT), (14, 16, 22, 255))
            self.bg_cache[bg_name] = bg.copy()
        return self.bg_cache[bg_name].copy()

    def prepare_scene_sprites(self, scene: SceneDefinition):
        """Pre-renders high-quality supersampled sprites for the scene to achieve 200+ fps frame compositing."""
        # 1. Inner voice shadow sprites
        self.cur_shadow_sprites = []
        iv = scene.inner_voice
        if iv.enabled:
            for step in range(8):
                g_mod = 1.0 + (0.14 * math.sin(step * (math.tau / 8.0)) if iv.glow_pulse else 0.0)
                sp, ax, ay = self.shadow.render_and_anchor(
                    pose=iv.pose,
                    scale=iv.scale,
                    glow_intensity=iv.glow_intensity * g_mod,
                    facing=iv.facing
                )
                self.cur_shadow_sprites.append((sp, ax, ay))

        # 2. Character sprites
        self.cur_char_sprites = []
        self.cur_char_blink = None
        ch = scene.character
        if ch.enabled:
            if ch.pose == "walking":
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
            else:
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

        # 3. Screen-space UI overlays
        self.cur_badge_overlay = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        self.cur_badge_overlay = render_week_counter(
            self.cur_badge_overlay,
            week_num=scene.badge.week_num,
            position=scene.badge.position,
            progress=1.0,
            progress_bar_percent=scene.badge.progress_bar_percent
        )

        self.cur_caption_overlay = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        if scene.caption.text:
            self.cur_caption_overlay = render_caption(
                self.cur_caption_overlay,
                scene.caption.text,
                progress=1.0,
                y_pos=scene.caption.y_pos
            )

    def render_frame(
        self,
        scene: SceneDefinition,
        scene_frame: int,
        global_frame: int,
        particles: Optional[ProceduralParticles]
    ) -> Image.Image:
        """
        Renders a single frame of high-res animation.
        """
        fps = self.story.fps
        scene_time = scene_frame / float(fps)
        scene_progress = scene_frame / max(1, int(round(scene.duration * fps)) - 1)
        scene_progress = max(0.0, min(1.0, scene_progress))

        # 1. Base Plate
        frame = self.get_background(scene.background)

        # 1b. Lighting shift (e.g. sunrise brightening)
        if scene.effects.lighting_shift == "dawn_brightening":
            dawn_t = ease_cubic_out(scene_progress)
            dawn_glow = Image.new("RGBA", (WIDTH, HEIGHT), (255, 215, 140, int(35 * dawn_t)))
            frame.alpha_composite(dawn_glow)

        # 2. Inner Voice Shadow Cloud
        iv = scene.inner_voice
        if iv.enabled and self.cur_shadow_sprites:
            g_idx = int((scene_time * 2.4 / math.tau * len(self.cur_shadow_sprites))) % len(self.cur_shadow_sprites)
            sp_sh, ax_sh, ay_sh = self.cur_shadow_sprites[g_idx]
            hover_y = int(math.sin(scene_time * 1.8) * 8.0)
            frame.alpha_composite(sp_sh, (iv.pos[0] - ax_sh, iv.pos[1] + hover_y - ay_sh))

        # 3. Character with Idle Breathing, Scarf Flutter, and Natural Blinks
        ch = scene.character
        if ch.enabled and self.cur_char_sprites:
            bob_y = 0
            if ch.idle_enabled and ch.pose != "lying_in_bed":
                bob_y = int(math.sin(scene_time * 2.8) * (2.8 * ch.scale))

            cur_x = ch.start_pos[0]
            cur_y = ch.start_pos[1]
            if ch.end_pos:
                path_t = get_easing(scene.camera.easing, scene_progress)
                cur_x = int(ch.start_pos[0] + (ch.end_pos[0] - ch.start_pos[0]) * path_t)
                cur_y = int(ch.start_pos[1] + (ch.end_pos[1] - ch.start_pos[1]) * path_t)

            if ch.pose == "walking":
                walk_f = int(scene_frame * 0.4) % len(self.cur_char_sprites)
                sp_ch, ax_ch, ay_ch = self.cur_char_sprites[walk_f]
            else:
                cycle_t = scene_time % 3.5
                if cycle_t < 0.14 and self.cur_char_blink is not None:
                    sp_ch, ax_ch, ay_ch = self.cur_char_blink
                else:
                    flutter_idx = int((scene_time * 4.5 / math.tau * len(self.cur_char_sprites))) % len(self.cur_char_sprites)
                    sp_ch, ax_ch, ay_ch = self.cur_char_sprites[flutter_idx]

            frame.alpha_composite(sp_ch, (cur_x - ax_ch, cur_y - bob_y - ay_ch))

        # 4. Particles (world space)
        if particles:
            particles.draw(frame, scene_time)

        # 5. Camera Transformation (Subtle Zoom & Pan with Easing)
        cam = scene.camera
        cam_t = get_easing(cam.easing, scene_progress)
        zoom = cam.zoom_start + (cam.zoom_end - cam.zoom_start) * cam_t
        pan_x = cam.pan_start[0] + (cam.pan_end[0] - cam.pan_start[0]) * cam_t
        pan_y = cam.pan_start[1] + (cam.pan_end[1] - cam.pan_start[1]) * cam_t

        if abs(zoom - 1.0) > 0.002 or abs(pan_x) > 0.5 or abs(pan_y) > 0.5:
            # Crop around center with pan offset
            crop_w = int(WIDTH / zoom)
            crop_h = int(HEIGHT / zoom)
            center_x = (WIDTH // 2) + int(pan_x)
            center_y = (HEIGHT // 2) + int(pan_y)
            left = max(0, min(WIDTH - crop_w, center_x - crop_w // 2))
            top = max(0, min(HEIGHT - crop_h, center_y - crop_h // 2))
            cropped = frame.crop((left, top, left + crop_w, top + crop_h))
            frame = cropped.resize((WIDTH, HEIGHT), Image.Resampling.BILINEAR)

        # 6. Screen Space UI Elements (Anchored safely inside safe-areas)
        # Week Badge
        if self.cur_badge_overlay:
            frame.alpha_composite(self.cur_badge_overlay)

        # Caption with smooth cubic ease-in and ease-out
        cap = scene.caption
        if cap.text and self.cur_caption_overlay:
            cap_alpha_prog = 0.0
            if cap.fade_in_start <= scene_time < cap.fade_in_end:
                in_t = (scene_time - cap.fade_in_start) / max(0.01, (cap.fade_in_end - cap.fade_in_start))
                cap_alpha_prog = ease_cubic_out(in_t)
            elif cap.fade_in_end <= scene_time <= cap.fade_out_start:
                cap_alpha_prog = 1.0
            elif cap.fade_out_start < scene_time <= cap.fade_out_end:
                out_t = (scene_time - cap.fade_out_start) / max(0.01, (cap.fade_out_end - cap.fade_out_start))
                cap_alpha_prog = 1.0 - ease_cubic_in(out_t)

            if cap_alpha_prog >= 0.99:
                frame.alpha_composite(self.cur_caption_overlay)
            elif cap_alpha_prog > 0.01:
                alpha_ch = self.cur_caption_overlay.split()[3]
                mod_alpha = alpha_ch.point(lambda a: int(a * cap_alpha_prog))
                frame.paste(self.cur_caption_overlay, (0, 0), mask=mod_alpha)

        # 7. Transitions (Fade from black / Fade to black)
        trans_alpha = 0
        if scene.effects.transition_in == "fade_black" and scene_time < 0.6:
            # Fade in from black
            trans_alpha = int(255 * (1.0 - (scene_time / 0.6)))
        elif scene.effects.transition_out == "fade_black" and (scene.duration - scene_time) < 0.6:
            # Fade out to black
            trans_alpha = int(255 * (1.0 - ((scene.duration - scene_time) / 0.6)))

        if trans_alpha > 0:
            black_overlay = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, trans_alpha))
            frame.alpha_composite(black_overlay)

        return frame

    def render_story_video(self, output_mp4: Path, audio_wav: Path) -> Dict[str, Any]:
        """
        Renders complete story sequence and encodes to 1080x1920 MP4 via FFmpeg pipe.
        """
        output_mp4.parent.mkdir(parents=True, exist_ok=True)
        total_duration = self.story.total_duration
        total_frames = self.story.total_frames
        fps = self.story.fps

        print("=================================================================")
        print(f"   STARTING PHASE 2 ANIMATION RENDER: {self.story.title}")
        print(f"   Target: {WIDTH}x{HEIGHT} | {fps} fps | {total_duration:.1f}s ({total_frames} frames)")
        print(f"   Audio: {audio_wav}")
        print("=================================================================")

        # FFmpeg piped command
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

        contact_sheet_frames: List[Tuple[float, Image.Image]] = []
        # Target timestamps for 12 contact sheet captures
        capture_times = [
            1.2, 3.5, 5.2,        # Scene 1: Desk
            7.5, 9.8, 11.2,       # Scene 2: Rooftop
            13.5, 15.5, 17.2,     # Scene 3: Riverside
            19.5, 21.5, 23.2,     # Scene 4: Workshop
            25.5, 27.5, 29.2      # Scene 5: Sunrise (15 total, will pick 12)
        ]
        next_capture_idx = 0

        for s_idx, scene in enumerate(self.story.scenes):
            scene_n_frames = int(round(scene.duration * fps))
            print(f"--> Rendering Scene {s_idx + 1}/{len(self.story.scenes)}: {scene.scene_id} ({scene.duration}s, {scene_n_frames} frames)...")
            self.prepare_scene_sprites(scene)

            particles = None
            if scene.effects.particles:
                particles = ProceduralParticles(
                    scene.effects.particles,
                    count=scene.effects.particle_count,
                    seed=100 + s_idx
                )

            for f_idx in range(scene_n_frames):
                frame_img = self.render_frame(scene, f_idx, global_frame_idx, particles)
                current_time = global_frame_idx / float(fps)

                # Check contact sheet capture
                if next_capture_idx < len(capture_times):
                    target_t = capture_times[next_capture_idx]
                    if abs(current_time - target_t) < (0.5 / fps):
                        contact_sheet_frames.append((current_time, frame_img.copy()))
                        next_capture_idx += 1

                # Convert RGBA to RGB bytes and write directly to FFmpeg pipe
                rgb_img = frame_img.convert("RGB")
                proc.stdin.write(rgb_img.tobytes())

                global_frame_idx += 1
                if global_frame_idx % 90 == 0 or global_frame_idx == total_frames:
                    elapsed = time.time() - start_time
                    fps_rate = global_frame_idx / max(0.1, elapsed)
                    progress = (global_frame_idx / float(total_frames)) * 100
                    print(f"   [{progress:5.1f}%] Frame {global_frame_idx}/{total_frames} | Rate: {fps_rate:.1f} fps | Elapsed: {elapsed:.1f}s")

        proc.stdin.close()
        stderr_output = proc.stderr.read().decode("utf-8", errors="replace")
        proc.wait()

        render_duration = time.time() - start_time

        if proc.returncode != 0:
            print(f"[ERROR] FFmpeg failed with code {proc.returncode}:\n{stderr_output}")
            raise RuntimeError(f"FFmpeg render error: {stderr_output}")

        file_size_mb = output_mp4.stat().st_size / (1024 * 1024)
        print("-----------------------------------------------------------------")
        print(f"[SUCCESS] Benchmark Film Rendered: {output_mp4.name}")
        print(f"   Resolution: {WIDTH}x{HEIGHT} (9:16 Vertical)")
        print(f"   Duration:   {total_duration:.1f}s ({total_frames} frames @ {fps} fps)")
        print(f"   File Size:  {file_size_mb:.2f} MB")
        print(f"   Render Time: {render_duration:.1f}s ({total_frames / render_duration:.1f} fps render speed)")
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
            "render_time_sec": render_duration
        }

    def generate_contact_sheet(
        self,
        captured_frames: List[Tuple[float, Image.Image]],
        out_dir: Path
    ) -> Path:
        """
        Creates a high-resolution 4x3 contact sheet (12 frames) with timecodes.
        """
        print("--> Generating 12-Frame Film Contact Sheet...")
        # Take exactly 12 evenly distributed frames
        selected = captured_frames
        if len(selected) > 12:
            step = len(selected) / 12.0
            selected = [selected[int(i * step)] for i in range(12)]

        cols, rows = 4, 3
        thumb_w, thumb_h = 400, int(400 * (HEIGHT / WIDTH))  # 400x711
        pad_x, pad_y = 20, 20
        banner_h = 100

        sheet_w = cols * thumb_w + (cols + 1) * pad_x
        sheet_h = rows * thumb_h + (rows + 1) * pad_y + banner_h

        sheet = Image.new("RGBA", (sheet_w, sheet_h), (10, 12, 16, 255))
        draw = ImageDraw.Draw(sheet)

        font_banner = None
        font_sub = None
        font_tc = None
        if INTER_FONT_PATH.exists():
            try:
                font_banner = ImageFont.truetype(str(INTER_FONT_PATH), 34)
                font_sub = ImageFont.truetype(str(INTER_FONT_PATH), 20)
                font_tc = ImageFont.truetype(str(INTER_FONT_PATH), 18)
            except Exception:
                pass
        if not font_banner:
            font_banner = ImageFont.load_default()
            font_sub = ImageFont.load_default()
            font_tc = ImageFont.load_default()

        # Banner Title
        draw.text((pad_x + 10, 25), "MINIMALIST SHORTS ENGINE: 30-SECOND BENCHMARK FILM", font=font_banner, fill=(245, 215, 150))
        draw.text((pad_x + 10, 68), "Original Visual Identity (Warm Ochre Rig | Violet Shadow | 5 Scenes | 1080x1920 30fps H.264+AAC)", font=font_sub, fill=(180, 185, 200))

        for idx, (tc, frame_img) in enumerate(selected):
            r = idx // cols
            c = idx % cols
            x = pad_x + c * (thumb_w + pad_x)
            y = banner_h + pad_y + r * (thumb_h + pad_y)

            thumb = frame_img.resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
            sheet.alpha_composite(thumb, (x, y))

            # Border
            draw.rectangle([x, y, x + thumb_w, y + thumb_h], outline=(45, 50, 68), width=2)

            # Timecode pill overlay at bottom-right of thumbnail
            mins = int(tc // 60)
            secs = tc % 60
            tc_str = f"{mins:02d}:{secs:04.1f}s"
            draw.rounded_rectangle([x + thumb_w - 95, y + thumb_h - 32, x + thumb_w - 8, y + thumb_h - 8], radius=6, fill=(14, 16, 22, 220))
            draw.text((x + thumb_w - 90, y + thumb_h - 30), tc_str, font=font_tc, fill=(245, 245, 255))

        out_path = out_dir / "benchmark_story_contact_sheet.png"
        sheet.save(out_path)
        print(f"   Contact sheet saved to: {out_path}")
        return out_path


def main():
    json_path = REPO_ROOT / "data" / "benchmark_story_30s.json"
    audio_wav = OUTPUT_DIR / "benchmark_audio_30s.wav"
    output_mp4 = OUTPUT_DIR / "benchmark_story_30s.mp4"

    # 1. Synthesize audio if not already generated
    if not audio_wav.exists():
        generate_benchmark_soundtrack(audio_wav, duration=30.0)

    # 2. Load story definition
    story = StoryDefinition.load_json(json_path)

    # 3. Render video
    renderer = AnimationRenderer(story)
    metrics = renderer.render_story_video(output_mp4, audio_wav)

    # 4. Copy MP4 and contact sheet to Brain artifact directory
    if BRAIN_DIR.exists():
        for fname in [output_mp4.name, "benchmark_story_contact_sheet.png"]:
            src = OUTPUT_DIR / fname
            if src.exists():
                dest = BRAIN_DIR / fname
                shutil.copy2(src, dest)
                print(f"   Copied artifact to Brain: {dest.name}")

    print("=================================================================")
    print("[PHASE 2 COMPLETE] Benchmark short film rendering finished successfully!")
    print("=================================================================")


if __name__ == "__main__":
    main()
