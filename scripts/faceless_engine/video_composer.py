"""
Video Composer & Final Renderer
================================
Assembles:
1. Video B-roll sequence
2. High-fidelity voiceover
3. Ambient background music (ducked at -24dB)
4. Dynamic word-by-word burning subtitles
Produces a polished 1080x1920 (9:16 portrait) MP4.
"""

import subprocess
from pathlib import Path
from typing import List, Optional
from .config import TEMP_DIR, OUTPUT_DIR, MUSIC_DIR, VIDEO_WIDTH, VIDEO_HEIGHT, VIDEO_FPS, IS_KIDS


def _escape_filter_path(path: Path) -> str:
    """Escapes path for FFmpeg filter syntax on Windows."""
    p_str = str(path.resolve()).replace("\\", "/")
    # Windows drive letter colon escaping (e.g. D: -> D\\:)
    if len(p_str) > 1 and p_str[1] == ":":
        p_str = p_str[0] + "\\:" + p_str[2:]
    return p_str


def create_ambient_synth_track(output_path: Path, duration: float):
    """Generates ambient background music if none is present (sweet chime for kids, dark drone for wealth)."""
    if IS_KIDS:
        cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-f", "lavfi",
            "-i", f"sine=frequency=523.25:duration={duration}",
            "-af", "volume=0.015,tremolo=f=2:d=0.4",
            "-c:a", "aac",
            str(output_path)
        ]
    else:
        cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-f", "lavfi",
            "-i", f"sine=frequency=80:duration={duration}",
            "-af", "volume=0.04,lowpass=f=200",
            "-c:a", "aac",
            str(output_path)
        ]
    try:
        subprocess.run(cmd, check=True)
    except Exception:
        pass


def render_short(
    clips: List[Path],
    audio_path: Path,
    subtitles_path: Optional[Path],
    output_path: Path,
    total_duration: float,
    sfx_path: Optional[Path] = None
) -> Path:
    """
    Renders the final composed vertical Short MP4 with layered voice, music, and sound effects.
    """
    print(f"\n[COMPOSER] Starting render for {output_path.name} ({total_duration:.1f}s)...")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # 1. Create concat file list for FFmpeg
    concat_list_file = TEMP_DIR / "concat_list.txt"
    with open(concat_list_file, "w", encoding="utf-8") as f:
        for c in clips:
            c_esc = str(c.resolve()).replace("\\", "/")
            f.write(f"file '{c_esc}'\n")

    # 2. Check for background music
    music_files = list(MUSIC_DIR.glob("*.mp3")) + list(MUSIC_DIR.glob("*.wav"))
    bg_music_path = None
    if music_files:
        bg_music_path = music_files[0]
        print(f"[COMPOSER] Using background music: {bg_music_path.name}")
    else:
        ambient_file = TEMP_DIR / "ambient_drone.aac"
        create_ambient_synth_track(ambient_file, total_duration)
        if ambient_file.exists():
            bg_music_path = ambient_file

    # 3. Build FFmpeg command inputs and audio mixing
    inputs = [
        "-f", "concat", "-safe", "0", "-i", str(concat_list_file),  # Input 0: Videos
        "-i", str(audio_path)                                        # Input 1: Voiceover
    ]

    audio_sources = ["[1:a]volume=1.0[v_aud]"]
    mix_inputs = ["[v_aud]"]
    input_idx = 2

    if bg_music_path and bg_music_path.exists():
        inputs.extend(["-stream_loop", "-1", "-i", str(bg_music_path)])
        audio_sources.append(f"[{input_idx}:a]volume=0.08[m_aud]")
        mix_inputs.append("[m_aud]")
        input_idx += 1

    if sfx_path and sfx_path.exists():
        inputs.extend(["-i", str(sfx_path)])
        audio_sources.append(f"[{input_idx}:a]volume=0.35[s_aud]")
        mix_inputs.append("[s_aud]")
        input_idx += 1

    audio_filter = f"{';'.join(audio_sources)};{''.join(mix_inputs)}amix=inputs={len(mix_inputs)}:duration=first[out_a]"

    # Video filters: ensure exact FPS and burn subtitles if present
    sub_filter = ""
    if subtitles_path and subtitles_path.exists():
        sub_esc = _escape_filter_path(subtitles_path)
        sub_filter = f",ass='{sub_esc}'"

    filter_complex = f"[0:v]fps={VIDEO_FPS}{sub_filter}[out_v];{audio_filter}"

    cmd = [
        "ffmpeg", "-y",
        "-threads", "2",
        *inputs,
        "-filter_complex", filter_complex,
        "-map", "[out_v]",
        "-map", "[out_a]",
        "-c:v", "libx264",
        "-preset", "faster",
        "-crf", "20",
        "-c:a", "aac",
        "-b:a", "192k",
        "-pix_fmt", "yuv420p",
        "-t", f"{total_duration:.2f}",
        str(output_path)
    ]

    print(f"[COMPOSER] Running FFmpeg rendering engine...")
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"[COMPOSER ERROR] FFmpeg failed:\n{res.stderr[-1000:]}")
        raise RuntimeError("FFmpeg rendering failed")

    print(f"[COMPOSER SUCCESS] Rendered final Short: {output_path}")
    print(f"                  Size: {output_path.stat().st_size / (1024*1024):.1f} MB")
    return output_path
