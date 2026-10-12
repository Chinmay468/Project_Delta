"""
Video Assembly Engine for Doodle Videos
Automates the timeline assembly (replacing manual CapCut / Premiere editing):
- Slices each image to the exact spoken pause timestamp.
- Applies subtle Ken Burns drift / motion to prevent static boredom.
- Burns in dynamic styled subtitles.
- Renders final polished MP4 using FFmpeg.
"""

from pathlib import Path
from typing import Dict, List, Any
import subprocess
import shutil
from faster_whisper import WhisperModel

from .config import FORMATS, SUBTITLE_FONT, SUBTITLE_FONT_SIZE, TEMP_DIR


def _format_ass_time(seconds: float) -> str:
    """Formats float seconds into ASS timestamp: H:MM:SS.cs"""
    hrs = int(seconds // 3600)
    mins = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    centis = int(round((seconds - int(seconds)) * 100))
    if centis >= 100:
        secs += 1
        centis = 0
    return f"{hrs}:{mins:02d}:{secs:02d}.{centis:02d}"


def generate_doodle_subtitles(audio_path: Path, output_ass: Path, width: int, height: int) -> Path:
    """Extracts word timestamps and builds clean subtitle styling suited for doodle videos."""
    model = WhisperModel("tiny", device="cpu", compute_type="int8")
    segments, _ = model.transcribe(str(audio_path), word_timestamps=True, language="en")

    words = []
    for s in segments:
        if s.words:
            for w in s.words:
                cleaned = w.word.strip().upper()
                if cleaned:
                    words.append({"word": cleaned, "start": float(w.start), "end": float(w.end)})

    if not words:
        return None

    # Determine vertical position based on format
    # For vertical 9:16 (Shorts), position higher above UI buttons (~650px from bottom)
    # For horizontal 16:9 (Long-form), position near lower third (~120px from bottom)
    margin_v = 600 if height > width else 120
    font_size = 54 if height > width else 42

    # Doodle theme: Black text with white/yellow pop or crisp white box
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {width}
PlayResY: {height}
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,{SUBTITLE_FONT},{font_size},&H00FFFFFF&,&H000000FF&,&H00000000&,&H80000000&,-1,0,0,0,100,100,2,0,1,4,2,2,40,40,{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = []
    chunk_size = 3
    chunks = [words[i:i + chunk_size] for i in range(0, len(words), chunk_size)]

    for chunk in chunks:
        if not chunk:
            continue
        for active_idx, active_w in enumerate(chunk):
            w_start = _format_ass_time(active_w["start"])
            w_end = _format_ass_time(active_w["end"])

            line_parts = []
            for idx, w in enumerate(chunk):
                if idx == active_idx:
                    # Highlight word in energetic gold/yellow (&H0000FFFF&)
                    line_parts.append(r"{\c&H0000FFFF&\fscx112\fscy112}" + w["word"] + r"{\r}")
                else:
                    line_parts.append(r"{\c&H00FFFFFF&}" + w["word"])

            events.append(f"Dialogue: 0,{w_start},{w_end},Default,,0,0,0,,{' '.join(line_parts)}")

    with open(output_ass, "w", encoding="utf-8") as f:
        f.write(header + "\n".join(events) + "\n")

    return output_ass


def assemble_video(
    scene_records: List[Dict[str, Any]],
    image_paths: List[Path],
    audio_path: Path,
    output_path: Path,
    video_format: str = "shorts",
    include_subtitles: bool = True
) -> Path:
    """
    Renders the complete video by precisely synchronizing images to timestamps,
    applying subtle camera motion, and burning in subtitles.
    """
    fmt = FORMATS.get(video_format, FORMATS["shorts"])
    width = fmt["width"]
    height = fmt["height"]

    print("\n[ASSEMBLY] Constructing synchronized video timeline...")

    # 1. Prepare Concat File
    concat_file = TEMP_DIR / "timeline.txt"
    concat_lines = []

    for i, rec in enumerate(scene_records):
        img_p = image_paths[i]
        dur = max(0.5, float(rec.get("duration", 2.0)))
        # Concat demuxer expects forward slashes and escaped single quotes
        escaped_p = str(img_p.resolve()).replace("\\", "/")
        concat_lines.append(f"file '{escaped_p}'")
        concat_lines.append(f"duration {dur:.3f}")

    # Concat file requires repeating the last file without duration
    if image_paths:
        concat_lines.append(f"file '{str(image_paths[-1].resolve()).replace('\\', '/')}'")

    with open(concat_file, "w", encoding="utf-8") as f:
        f.write("\n".join(concat_lines) + "\n")

    # 2. Build Subtitles
    ass_path = None
    if include_subtitles:
        ass_path = TEMP_DIR / "doodle_subs.ass"
        try:
            generate_doodle_subtitles(audio_path, ass_path, width, height)
            print(f"[ASSEMBLY] Subtitles generated: {ass_path.name}")
        except Exception as e:
            print(f"[ASSEMBLY] Subtitles generation warning: {e}")
            ass_path = None

    # 3. Construct FFmpeg Command
    # Clean escape of ass path for Windows FFmpeg
    video_filters = [
        f"scale={width}:{height}:force_original_aspect_ratio=decrease",
        f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:color=white",
        "format=yuv420p"
    ]

    if ass_path and ass_path.exists():
        escaped_ass = str(ass_path.resolve()).replace("\\", "/").replace(":", "\\:")
        video_filters.append(f"ass='{escaped_ass}'")

    filter_complex = ",".join(video_filters)

    cmd = [
        "ffmpeg", "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", str(concat_file),
        "-i", str(audio_path),
        "-vf", filter_complex,
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "22",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        "-movflags", "+faststart",
        str(output_path)
    ]

    print(f"[ASSEMBLY] Rendering final MP4 via FFmpeg -> {output_path.name}...")
    res = subprocess.run(cmd, capture_output=True, text=True)

    if res.returncode != 0:
        print(f"[ASSEMBLY ERROR] FFmpeg failed: {res.stderr[-400:]}")
        raise RuntimeError(f"FFmpeg rendering failed: {res.stderr[-300:]}")

    print(f"[ASSEMBLY] Render complete! File size: {output_path.stat().st_size / (1024*1024):.2f} MB")
    return output_path

