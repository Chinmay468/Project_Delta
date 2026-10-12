"""
Voiceover Synthesis & Whisper Pause Detection Engine
Implements 'Voiceover first, scene second' philosophy:
Synthesizes speech, transcribes with faster-whisper, and detects
exact natural speech pauses to define scene cuts.
"""

import asyncio
from pathlib import Path
from typing import Dict, List, Tuple, Any
import edge_tts
from faster_whisper import WhisperModel
import requests

from .config import (
    DEFAULT_EDGE_VOICE,
    ELEVENLABS_API_KEY,
    ELEVENLABS_VOICE_ID,
    TEMP_DIR
)


async def _synthesize_edge_tts(text: str, output_path: Path, voice: str = DEFAULT_EDGE_VOICE) -> Path:
    """Synthesizes high-quality narration using Edge-TTS neural voices."""
    communicate = edge_tts.Communicate(text, voice, rate="+2%", pitch="-1Hz")
    await communicate.save(str(output_path))
    return output_path


def _synthesize_elevenlabs(text: str, output_path: Path) -> bool:
    """Fallback to ElevenLabs if key is configured."""
    if not ELEVENLABS_API_KEY or not ELEVENLABS_VOICE_ID:
        return False
    try:
        url = f"https://api.elevenlabs.io/v1/text-to-speech/{ELEVENLABS_VOICE_ID}"
        headers = {"xi-api-key": ELEVENLABS_API_KEY, "Content-Type": "application/json"}
        payload = {
            "text": text,
            "model_id": "eleven_multilingual_v2",
            "voice_settings": {"stability": 0.50, "similarity_boost": 0.80}
        }
        res = requests.post(url, json=payload, headers=headers, timeout=30)
        if res.status_code == 200:
            with open(output_path, "wb") as f:
                f.write(res.content)
            return True
    except Exception:
        pass
    return False


def generate_voiceover(text: str, output_path: Path, voice: str = DEFAULT_EDGE_VOICE) -> Path:
    """Generates voiceover audio file, trying ElevenLabs first if enabled, then Edge-TTS."""
    # If ElevenLabs requested or key valid:
    if ELEVENLABS_API_KEY and _synthesize_elevenlabs(text, output_path):
        print(f"[VOICE] Synthesized via ElevenLabs: {output_path.name}")
        return output_path

    # Standard Edge-TTS (Free, reliable, unlimited)
    asyncio.run(_synthesize_edge_tts(text, output_path, voice=voice))
    print(f"[VOICE] Synthesized via Edge-TTS ({voice}): {output_path.name}")
    return output_path


def align_scenes_to_pauses(audio_path: Path, script_scenes: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Transcribes audio with faster-whisper to extract exact sentence timestamps and pauses.
    Maps script scenes onto exact acoustic timeline so visual transitions lock to voice pauses.
    """
    print("[TRANSCRIBE] Loading faster-whisper model (int8 CPU)...")
    model = WhisperModel("tiny", device="cpu", compute_type="int8")
    segments_gen, info = model.transcribe(str(audio_path), word_timestamps=True, language="en")
    segments = list(segments_gen)

    print(f"[TRANSCRIBE] Audio duration: {info.duration:.2f}s across {len(segments)} spoken segments.")

    aligned_scenes = []

    # If the number of segments roughly matches script scenes
    if segments:
        num_target = len(script_scenes)
        num_actual = len(segments)

        # Build raw sentence segments from whisper
        whisper_units = []
        for i, seg in enumerate(segments):
            next_start = segments[i + 1].start if i + 1 < len(segments) else info.duration
            pause = max(0.0, next_start - seg.end)
            # Cut point is placed right at the beginning of the pause or next speech onset
            cut_point = round(min(seg.end + (pause * 0.5), next_start), 3)

            whisper_units.append({
                "start": round(seg.start, 3),
                "end": round(seg.end, 3),
                "cut_point": cut_point,
                "text": seg.text.strip(),
                "pause_after": round(pause, 3)
            })

        # Match script scene visual actions with whisper timing
        for idx in range(num_target):
            # Proportional mapping if segment count differs
            seg_idx = min(int((idx / max(1, num_target)) * num_actual), num_actual - 1)
            w_unit = whisper_units[seg_idx]

            action = script_scenes[idx].get("visual_action") or script_scenes[idx].get("sentence")
            text = script_scenes[idx].get("sentence") or w_unit["text"]

            # Compute actual time window for this scene
            if idx == 0:
                scene_start = 0.0
            else:
                scene_start = aligned_scenes[-1]["cut_point"]

            if idx == num_target - 1:
                scene_end = round(info.duration, 3)
            else:
                next_seg_idx = min(int(((idx + 1) / max(1, num_target)) * num_actual), num_actual - 1)
                scene_end = whisper_units[next_seg_idx]["start"]
                if scene_end <= scene_start:
                    scene_end = round(scene_start + (info.duration / num_target), 3)

            aligned_scenes.append({
                "scene_index": idx + 1,
                "text": text,
                "visual_action": action,
                "start_time": scene_start,
                "end_time": scene_end,
                "duration": round(scene_end - scene_start, 3),
                "cut_point": scene_end
            })
    else:
        # Fallback to even distribution if transcription returned empty
        dur_per_scene = round(10.0 / len(script_scenes), 2)
        for idx, s in enumerate(script_scenes):
            aligned_scenes.append({
                "scene_index": idx + 1,
                "text": s.get("sentence", ""),
                "visual_action": s.get("visual_action", ""),
                "start_time": round(idx * dur_per_scene, 2),
                "end_time": round((idx + 1) * dur_per_scene, 2),
                "duration": dur_per_scene,
                "cut_point": round((idx + 1) * dur_per_scene, 2)
            })

    # Ensure last scene reaches audio end
    if aligned_scenes:
        aligned_scenes[-1]["end_time"] = round(info.duration, 3)
        aligned_scenes[-1]["duration"] = round(aligned_scenes[-1]["end_time"] - aligned_scenes[-1]["start_time"], 3)

    return aligned_scenes
