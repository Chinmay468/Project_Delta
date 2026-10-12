"""
Dynamic Subtitle Engine (Alex Hormozi / Viral Shorts Style)
==========================================================
Uses faster-whisper to extract millisecond-accurate word timestamps.
Generates styled ASS (Advanced SubStation Alpha) subtitles with:
- Word-by-word active highlight (Vibrant Gold / Yellow)
- Bold, capitalized, punchy typography
- Positioned perfectly above YouTube Shorts & Instagram UI overlays
"""

from pathlib import Path
from typing import List, Tuple
from faster_whisper import WhisperModel
from .config import (
    SUBTITLE_FONT,
    SUBTITLE_FONT_SIZE,
    SUBTITLE_PRIMARY_COLOR,
    SUBTITLE_HIGHLIGHT_COLOR,
    SUBTITLE_OUTLINE_COLOR,
    SUBTITLE_OUTLINE_WIDTH,
    SUBTITLE_SHADOW_OFFSET,
    TEMP_DIR,
    VIDEO_WIDTH,
    VIDEO_HEIGHT
)


def format_ass_time(seconds: float) -> str:
    """Formats float seconds into ASS timestamp format: H:MM:SS.cs"""
    hrs = int(seconds // 3600)
    mins = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    centis = int(round((seconds - int(seconds)) * 100))
    if centis == 100:
        secs += 1
        centis = 0
    return f"{hrs}:{mins:02d}:{secs:02d}.{centis:02d}"


def transcribe_words(audio_path: Path) -> List[dict]:
    """Transcribes audio using faster-whisper and returns word-level timestamps."""
    print("[SUBTITLES] Loading faster-whisper model (int8 CPU)...")
    model = WhisperModel("tiny", device="cpu", compute_type="int8")
    segments, info = model.transcribe(str(audio_path), word_timestamps=True, language="en")

    words = []
    for segment in segments:
        if segment.words:
            for w in segment.words:
                cleaned = w.word.strip().upper()
                if cleaned:
                    words.append({
                        "word": cleaned,
                        "start": float(w.start),
                        "end": float(w.end)
                    })
    print(f"[SUBTITLES] Extracted {len(words)} word timestamps.")
    return words


def generate_hormozi_ass(words: List[dict], output_path: Path) -> Path:
    """
    Creates an ASS subtitle file where words are shown in chunks of 3-4 words,
    and each word is highlighted in vibrant yellow as it is spoken.
    """
    ass_header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {VIDEO_WIDTH}
PlayResY: {VIDEO_HEIGHT}
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,{SUBTITLE_FONT},{SUBTITLE_FONT_SIZE},{SUBTITLE_PRIMARY_COLOR},&H000000FF&,{SUBTITLE_OUTLINE_COLOR},&H80000000&,-1,0,0,0,100,100,2,0,1,{SUBTITLE_OUTLINE_WIDTH},{SUBTITLE_SHADOW_OFFSET},2,40,40,550,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = []

    # Group words into chunks of 3 words (or 4 max)
    chunk_size = 3
    chunks = [words[i:i + chunk_size] for i in range(0, len(words), chunk_size)]

    for chunk in chunks:
        if not chunk:
            continue

        # For each word in the chunk, generate an event where THAT word is highlighted
        for active_idx, active_word in enumerate(chunk):
            w_start = format_ass_time(active_word["start"])
            w_end = format_ass_time(active_word["end"])

            # Build line text: surrounding words in white, active word in gold
            line_parts = []
            for idx, w in enumerate(chunk):
                if idx == active_idx:
                    # Highlight color
                    line_parts.append(r"{\c" + SUBTITLE_HIGHLIGHT_COLOR + r"\fscx110\fscy110}" + w["word"] + r"{\r}")
                else:
                    line_parts.append(r"{\c" + SUBTITLE_PRIMARY_COLOR + r"}" + w["word"])

            line_text = " ".join(line_parts)
            events.append(f"Dialogue: 0,{w_start},{w_end},Default,,0,0,0,,{line_text}")

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(ass_header + "\n".join(events) + "\n")

    print(f"[SUBTITLES] Generated viral ASS subtitles: {output_path.name}")
    return output_path


def create_subtitles(audio_path: Path, output_filename: str = "subtitles.ass") -> Path:
    """Main entrypoint for subtitle generation."""
    out_path = TEMP_DIR / output_filename
    words = transcribe_words(audio_path)
    if not words:
        print("[SUBTITLES] Warning: No words detected in audio.")
        return None
    return generate_hormozi_ass(words, out_path)
