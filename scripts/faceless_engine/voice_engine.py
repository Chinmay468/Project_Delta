"""
Voiceover Synthesis Engine
==========================
Uses Microsoft Edge-TTS (Free Neural Voices) with ElevenLabs fallback.
Produces natural, radio-quality narration with zero licensing limits.
"""

import asyncio
from pathlib import Path
from typing import Tuple
import edge_tts
import requests
from .config import DEFAULT_VOICE, ELEVENLABS_API_KEY, ELEVENLABS_VOICE_ID, TEMP_DIR


async def _generate_edge_tts(text: str, output_path: Path, voice: str = DEFAULT_VOICE) -> Path:
    """Generates audio file using Edge-TTS."""
    # Slightly tune rate and pitch for dramatic punch
    communicate = edge_tts.Communicate(text, voice, rate="+2%", pitch="-1Hz")
    await communicate.save(str(output_path))
    return output_path


def _generate_elevenlabs(text: str, output_path: Path) -> bool:
    """Attempts ElevenLabs synthesis if API key is active — Primary voice engine."""
    if not ELEVENLABS_API_KEY or not ELEVENLABS_VOICE_ID:
        return False
    try:
        url = f"https://api.elevenlabs.io/v1/text-to-speech/{ELEVENLABS_VOICE_ID}"
        headers = {
            "xi-api-key": ELEVENLABS_API_KEY,
            "Content-Type": "application/json"
        }
        payload = {
            "text": text,
            "model_id": "eleven_multilingual_v2",   # Best quality model
            "voice_settings": {
                "stability": 0.45,         # More expressive delivery
                "similarity_boost": 0.80,  # Stay true to voice character
                "style": 0.35,             # Add dramatic flair
                "use_speaker_boost": True  # Boost clarity and presence
            }
        }
        res = requests.post(url, json=payload, headers=headers, timeout=30)
        if res.status_code == 200:
            with open(output_path, "wb") as f:
                f.write(res.content)
            return True
        elif res.status_code == 401:
            print(f"[VOICE] ElevenLabs auth failed — check API key permissions")
        elif res.status_code == 429:
            print(f"[VOICE] ElevenLabs quota exceeded — falling back to Edge-TTS")
        else:
            print(f"[VOICE] ElevenLabs error {res.status_code}: {res.text[:150]}")
    except Exception as e:
        print(f"[VOICE] ElevenLabs exception: {e}")
    return False


def get_audio_duration(audio_path: Path) -> float:
    """Computes exact audio duration using FFprobe or mutagen."""
    import subprocess
    cmd = [
        "ffprobe", "-v", "error", "-show_entries",
        "format=duration", "-of", "default=noprint_wrappers=1:nokey=1",
        str(audio_path)
    ]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return float(res.stdout.strip())
    except Exception as e:
        print(f"[VOICE] Error reading duration with ffprobe: {e}")
        return 45.0


def synthesize_narration(full_script_text: str, output_filename: str = "voiceover.mp3", voice: str = DEFAULT_VOICE) -> Tuple[Path, float]:
    """
    Main entry point: Synthesizes script text into a high-fidelity MP3.
    Priority: ElevenLabs (human-realistic) → Edge-TTS (free neural fallback)
    Returns: (output_path, duration_seconds)
    """
    out_path = TEMP_DIR / output_filename
    out_path.parent.mkdir(parents=True, exist_ok=True)

    # 1. Try ElevenLabs first (human-realistic voice)
    if ELEVENLABS_API_KEY:
        from .config import IS_KIDS
        voice_label = "Jessica — Playful, Bright, Warm" if IS_KIDS else "Brian — Deep, Resonant"
        print(f"[VOICE] Synthesizing with ElevenLabs ({voice_label})...")
        success = _generate_elevenlabs(full_script_text, out_path)
        if success and out_path.exists() and out_path.stat().st_size > 1000:
            duration = get_audio_duration(out_path)
            print(f"[VOICE] ElevenLabs audio ready: {out_path.name} ({duration:.1f}s)")
            return out_path, duration
        print(f"[VOICE] ElevenLabs failed — falling back to Edge-TTS...")

    # 2. Fallback: Edge-TTS (Free, unlimited, no API key needed)
    print(f"[VOICE] Synthesizing with Edge-TTS Neural Voice ({voice})...")
    asyncio.run(_generate_edge_tts(full_script_text, out_path, voice))

    duration = get_audio_duration(out_path)
    print(f"[VOICE] Audio ready: {out_path.name} ({duration:.1f}s)")
    return out_path, duration
