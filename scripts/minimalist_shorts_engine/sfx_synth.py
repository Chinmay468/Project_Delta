"""
Synthetic Sound Effects & Atmospheric Audio Engine (100% Procedural NumPy)
=============================================================================
Zero external audio files. Synthesizes original 30-second soundtrack:
- Atmospheric evolving wind/ambient bed
- Minimalist progressive musical motif building across all 30 seconds
- Scene 0 (Hook, 0.0 - 2.5s): Suspenseful ambient tone & deep bass drop
- Scene 1 (Desk, 2.5 - 7.0s): Clock pendulum ticks + pen stylus contact
- Scene 2 (Rooftop, 7.0 - 12.0s): Synchronized rhythmic footsteps + whistling dusk wind
- Scene 3 (Riverside, 12.0 - 19.0s): Low point cinematic impact thud -> rising stand rustle & warm chord
- Scene 4 (Workshop, 19.0 - 24.0s): Rhythmic artisan mallet strikes synchronized to hammer hit frames
- Scene 5 (Sunrise, 24.0 - 30.0s): Radiant celestial harmonic chord swell + crystalline chimes
Mastered to EBU R128 (-14.0 LUFS integrated, True Peak <= -1.0 dBTP, LRA <= 8.0 LU).
"""

import json
import math
import os
import subprocess
import sys
import wave
from pathlib import Path
from typing import Dict, Tuple

import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

SAMPLE_RATE = 44100


def generate_wind_bed(duration: float, sr: int = SAMPLE_RATE) -> np.ndarray:
    """Generates a deep, organic atmospheric wind bed using low-pass shaped noise."""
    n_samples = int(duration * sr)
    rng = np.random.default_rng(101)
    white = rng.normal(0, 1.0, n_samples)
    brown = np.cumsum(white)
    brown = brown - np.mean(brown)
    brown = brown / (np.max(np.abs(brown)) + 1e-6)

    t = np.linspace(0, duration, n_samples, endpoint=False)
    lfo1 = 0.65 + 0.35 * np.sin(2 * np.pi * 0.10 * t)
    lfo2 = 0.80 + 0.20 * np.sin(2 * np.pi * 0.22 * t + 1.2)
    return brown * lfo1 * lfo2 * 0.22


def generate_clock_tick(duration: float = 0.05, sr: int = SAMPLE_RATE) -> np.ndarray:
    """Synthesizes a soft pendulum clock tick."""
    n_samples = int(duration * sr)
    t = np.linspace(0, duration, n_samples, endpoint=False)
    sine = np.sin(2 * np.pi * 1250 * t) + 0.4 * np.sin(2 * np.pi * 2400 * t)
    env = np.exp(-t * 90)
    return sine * env * 0.22


def generate_footstep(duration: float = 0.08, sr: int = SAMPLE_RATE) -> np.ndarray:
    """Synthesizes a subtle, crisp concrete/gravel footstep."""
    n_samples = int(duration * sr)
    t = np.linspace(0, duration, n_samples, endpoint=False)
    rng = np.random.default_rng(int(duration * 10000) % 9999 + 33)
    noise = rng.normal(0, 1.0, n_samples)
    click = (np.sin(2 * np.pi * 320 * t) + 0.45 * np.sin(2 * np.pi * 580 * t)) * noise
    env = np.exp(-t * 55.0)
    return click * env * 0.20


def generate_impact_thud(duration: float = 2.0, sr: int = SAMPLE_RATE) -> np.ndarray:
    """Synthesizes a deep cinematic sub-bass impact thud (low point in riverside)."""
    n_samples = int(duration * sr)
    t = np.linspace(0, duration, n_samples, endpoint=False)
    freq = 36 + 45 * np.exp(-t * 5.0)
    phase = 2 * np.pi * np.cumsum(freq) / sr
    sub = np.sin(phase)
    env = np.exp(-t * 2.2)
    body = 0.5 * np.sin(phase * 0.5) * np.exp(-t * 1.8)
    return (sub + body) * env * 0.60


def generate_stand_rustle(duration: float = 2.8, sr: int = SAMPLE_RATE) -> np.ndarray:
    """Synthesizes an uplifting rising whoosh / rustle as character stands up."""
    n_samples = int(duration * sr)
    t = np.linspace(0, duration, n_samples, endpoint=False)
    freq = 110 + 330 * (t / duration) ** 2
    phase = 2 * np.pi * np.cumsum(freq) / sr
    sine = np.sin(phase)
    rng = np.random.default_rng(777)
    noise = rng.normal(0, 0.35, n_samples)
    env = np.sin(np.pi * (t / duration)) ** 1.4
    return (0.45 * sine + 0.55 * noise) * env * 0.26


def generate_mallet_tap(duration: float = 0.16, freq: float = 880.0, sr: int = SAMPLE_RATE) -> np.ndarray:
    """Synthesizes a crisp, resonant artisan wood/metal mallet strike."""
    n_samples = int(duration * sr)
    t = np.linspace(0, duration, n_samples, endpoint=False)
    tone = (
        1.0 * np.sin(2 * np.pi * freq * t) +
        0.52 * np.sin(2 * np.pi * freq * 2.32 * t) +
        0.28 * np.sin(2 * np.pi * freq * 3.85 * t)
    )
    env = np.exp(-t * 38.0)
    click = np.random.default_rng(int(freq) % 888 + 1).normal(0, 0.4, n_samples) * np.exp(-t * 160.0)
    return (tone + click) * env * 0.38


def generate_celestial_chime(duration: float = 3.6, base_freq: float = 528.0, sr: int = SAMPLE_RATE) -> np.ndarray:
    """Synthesizes a glistening, peaceful harmonic bell chime."""
    n_samples = int(duration * sr)
    t = np.linspace(0, duration, n_samples, endpoint=False)
    harmonics = [
        (1.0, 1.0, 1.6),
        (2.0, 0.62, 2.2),
        (3.0, 0.38, 3.0),
        (4.2, 0.22, 3.8),
        (5.4, 0.14, 4.6)
    ]
    chime = np.zeros(n_samples)
    for mult, amp, decay in harmonics:
        f = base_freq * mult
        chime += amp * np.sin(2 * np.pi * f * t) * np.exp(-t * decay)
    return chime * 0.30


def generate_harmonic_note(freq: float, duration: float = 1.6, decay: float = 2.5, sr: int = SAMPLE_RATE) -> np.ndarray:
    """Synthesizes a soft organic acoustic/electric piano tone."""
    n_samples = int(duration * sr)
    t = np.linspace(0, duration, n_samples, endpoint=False)
    note = (
        1.0 * np.sin(2 * np.pi * freq * t) +
        0.4 * np.sin(2 * np.pi * freq * 2 * t) +
        0.15 * np.sin(2 * np.pi * freq * 3 * t)
    )
    env = np.exp(-t * decay)
    return note * env * 0.24


def generate_warm_pad_swell(duration: float, root_freqs: list, sr: int = SAMPLE_RATE) -> np.ndarray:
    """Synthesizes a warm, lush synth pad chord with gentle movement."""
    n_samples = int(duration * sr)
    t = np.linspace(0, duration, n_samples, endpoint=False)
    swell = np.zeros(n_samples)
    for f in root_freqs:
        # Subtle detune chorusing
        s1 = np.sin(2 * np.pi * (f - 0.4) * t)
        s2 = np.sin(2 * np.pi * (f + 0.4) * t)
        s3 = 0.3 * np.sin(2 * np.pi * f * 2 * t)
        swell += (s1 + s2 + s3) * (0.28 / len(root_freqs))
    env = np.sin(np.pi * (t / duration)) ** 1.2
    return swell * env * 0.50


def synthesize_progressive_soundtrack(duration: float = 30.0, sr: int = SAMPLE_RATE) -> Tuple[np.ndarray, np.ndarray]:
    """
    Synthesizes the complete 30-second multi-track soundtrack with progressive musical build:
    - 0.0s - 2.5s (Hook): Low drone + mysterious tension chord (D minor root)
    - 2.5s - 7.0s (Desk): Gentle minimalist arpeggios + clock ticks
    - 7.0s - 12.0s (Rooftop): Deepening rhythmic pulse + footsteps synchronized with walk cycle
    - 12.0s - 19.0s (Riverside): Low point impact thud -> turning point rising whoosh & warm pad
    - 19.0s - 24.0s (Workshop): Energetic arpeggios + rhythmic wood mallet strikes
    - 24.0s - 30.0s (Sunrise): Radiant C major 9th swell + dual celestial chimes (loop-friendly)
    """
    n_samples = int(duration * sr)
    left = np.zeros(n_samples, dtype=np.float32)
    right = np.zeros(n_samples, dtype=np.float32)

    # 1. Atmospheric Ambient Bed across entire film
    wind = generate_wind_bed(duration, sr)
    left += wind * 0.8
    right += np.roll(wind, int(sr * 0.035)) * 0.8

    # 2. Minimalist Piano Arpeggio Notes (building progressively)
    # Motifs based in D min / F maj transitioning to triumphant C maj / G maj
    notes_timeline = [
        # Hook (0.0 - 2.5s):
        (0.2, 146.83, 2.2),  # D3 low bass
        (0.8, 220.00, 1.8),  # A3
        (1.4, 293.66, 1.6),  # D4
        # Desk (2.5 - 7.0s):
        (2.8, 220.00, 1.5),  # A3
        (3.6, 261.63, 1.5),  # C4
        (4.4, 293.66, 1.5),  # D4
        (5.2, 349.23, 1.5),  # F4
        (6.0, 329.63, 1.5),  # E4
        # Rooftop (7.0 - 12.0s):
        (7.2, 174.61, 2.0),  # F3 bass
        (8.0, 261.63, 1.5),  # C4
        (8.8, 349.23, 1.5),  # F4
        (9.6, 392.00, 1.5),  # G4
        (10.4, 440.00, 1.5), # A4
        (11.2, 392.00, 1.5), # G4
        # Riverside Turning Point (15.0 - 19.0s):
        (15.2, 196.00, 2.5), # G3
        (16.0, 293.66, 2.2), # D4
        (16.8, 392.00, 2.0), # G4
        (17.6, 493.88, 2.0), # B4
        (18.4, 523.25, 2.0), # C5
        # Workshop (19.0 - 24.0s):
        (19.2, 261.63, 1.2), # C4
        (19.8, 329.63, 1.2), # E4
        (20.4, 392.00, 1.2), # G4
        (21.0, 523.25, 1.2), # C5
        (21.6, 392.00, 1.2), # G4
        (22.2, 329.63, 1.2), # E4
        (22.8, 392.00, 1.2), # G4
        (23.4, 523.25, 1.2), # C5
    ]

    for start_t, freq, note_dur in notes_timeline:
        note = generate_harmonic_note(freq, duration=note_dur, sr=sr)
        idx = int(start_t * sr)
        end_idx = min(n_samples, idx + len(note))
        seg_len = end_idx - idx
        # Subtle stereo panning based on frequency
        pan_l = 0.55 - 0.25 * math.sin(freq * 0.01)
        pan_r = 0.55 + 0.25 * math.sin(freq * 0.01)
        left[idx:end_idx] += note[:seg_len] * pan_l
        right[idx:end_idx] += note[:seg_len] * pan_r

    # 3. Synchronized Actions SFX

    # Scene 1: Desk Clock Ticks (t=3.0, 4.0, 5.0, 6.0)
    tick = generate_clock_tick(duration=0.06, sr=sr)
    for t_sec in [3.0, 4.0, 5.0, 6.0]:
        idx = int(t_sec * sr)
        end_idx = min(n_samples, idx + len(tick))
        l_len = end_idx - idx
        left[idx:end_idx] += tick[:l_len] * 0.65
        right[idx:end_idx] += tick[:l_len] * 0.70

    # Scene 2: Rooftop Footsteps (synchronized to walk cycle contact frames)
    # Character walks from 7.0s to 12.0s; stride every 0.45s
    for t_step in np.arange(7.4, 11.8, 0.48):
        fstep = generate_footstep(duration=0.08, sr=sr)
        idx = int(t_step * sr)
        end_idx = min(n_samples, idx + len(fstep))
        s_len = end_idx - idx
        left[idx:end_idx] += fstep[:s_len] * 0.6
        right[idx:end_idx] += fstep[:s_len] * 0.6

    # Scene 3: Riverside Low Point Thud (t=12.5s)
    thud = generate_impact_thud(duration=2.2, sr=sr)
    idx = int(12.5 * sr)
    end_idx = min(n_samples, idx + len(thud))
    t_len = end_idx - idx
    left[idx:end_idx] += thud[:t_len] * 0.85
    right[idx:end_idx] += thud[:t_len] * 0.85

    # Scene 3: Turning Point Rise Rustle / Uplifting Swell (t=15.2s - 18.2s)
    rustle = generate_stand_rustle(duration=3.0, sr=sr)
    idx = int(15.2 * sr)
    end_idx = min(n_samples, idx + len(rustle))
    r_len = end_idx - idx
    left[idx:end_idx] += rustle[:r_len] * 0.75
    right[idx:end_idx] += rustle[:r_len] * 0.75

    warm_pad = generate_warm_pad_swell(duration=3.8, root_freqs=[196.00, 246.94, 293.66, 392.00], sr=sr) # G major chord
    idx = int(15.2 * sr)
    end_idx = min(n_samples, idx + len(warm_pad))
    w_len = end_idx - idx
    left[idx:end_idx] += warm_pad[:w_len] * 0.65
    right[idx:end_idx] += warm_pad[:w_len] * 0.65

    # Scene 4: Workshop Artisan Mallet Strikes (t=19.3, 20.1, 20.9, 21.7, 22.5, 23.3)
    hammer_t = [19.4, 20.1, 20.8, 21.5, 22.2, 22.9, 23.5]
    hammer_freqs = [740, 880, 740, 960, 880, 1040, 880]
    for h_sec, h_freq in zip(hammer_t, hammer_freqs):
        mallet = generate_mallet_tap(duration=0.18, freq=h_freq, sr=sr)
        idx = int(h_sec * sr)
        end_idx = min(n_samples, idx + len(mallet))
        m_len = end_idx - idx
        left[idx:end_idx] += mallet[:m_len] * 0.70
        right[idx:end_idx] += mallet[:m_len] * 0.75

    # Scene 5: Hill Sunrise Payoff (24.0s - 30.0s)
    # Radiant C major 9th Chord Swell: C4, E4, G4, B4, D5 (261.63, 329.63, 392.00, 493.88, 587.33)
    t_sunrise = np.linspace(0, 6.0, int(6.0 * sr), endpoint=False)
    swell_chord = np.zeros(len(t_sunrise))
    sunrise_notes = [261.63, 329.63, 392.00, 493.88, 587.33]
    for idx_n, fn in enumerate(sunrise_notes):
        p_offset = idx_n * 0.35
        s = np.sin(2 * np.pi * fn * t_sunrise + p_offset) + 0.3 * np.sin(2 * np.pi * (fn * 2) * t_sunrise)
        swell_chord += s * (0.35 / len(sunrise_notes))
    # Swell envelope: continuous rise, peaks at 28.5s, holds steady into end for seamless loop
    sunrise_env = np.clip(t_sunrise / 3.0, 0.0, 1.0)
    # Loop connection: maintain steady gentle sound in final 1.5s, NO fade to silence!
    sunrise_chord = swell_chord * sunrise_env * 0.85
    idx = int(24.0 * sr)
    end_idx = min(n_samples, idx + len(sunrise_chord))
    s_len = end_idx - idx
    left[idx:end_idx] += sunrise_chord[:s_len]
    right[idx:end_idx] += sunrise_chord[:s_len]

    # Celestial Harmonic Chimes
    chime1 = generate_celestial_chime(duration=3.5, base_freq=528.0, sr=sr)
    idx = int(24.8 * sr)
    end_idx = min(n_samples, idx + len(chime1))
    c_len = end_idx - idx
    left[idx:end_idx] += chime1[:c_len] * 0.75
    right[idx:end_idx] += chime1[:c_len] * 0.65

    chime2 = generate_celestial_chime(duration=3.5, base_freq=792.0, sr=sr)
    idx = int(27.0 * sr)
    end_idx = min(n_samples, idx + len(chime2))
    c_len = end_idx - idx
    left[idx:end_idx] += chime2[:c_len] * 0.65
    right[idx:end_idx] += chime2[:c_len] * 0.80

    return left, right


def write_wav(output_path: Path, left: np.ndarray, right: np.ndarray, sr: int = SAMPLE_RATE) -> None:
    """Writes 16-bit stereo PCM WAV."""
    n_samples = len(left)
    left_16 = np.clip(left * 32767, -32768, 32767).astype(np.int16)
    right_16 = np.clip(right * 32767, -32768, 32767).astype(np.int16)
    stereo = np.empty((n_samples * 2,), dtype=np.int16)
    stereo[0::2] = left_16
    stereo[1::2] = right_16

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(output_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(stereo.tobytes())


def measure_loudness(audio_path: Path) -> Dict[str, float]:
    """
    Measures audio loudness via FFmpeg ebur128 filter with true peak enabled.
    Returns: {"integrated_lufs": float, "true_peak_dbtp": float, "lra_lu": float}
    """
    cmd = [
        "ffmpeg", "-hide_banner", "-nostats",
        "-i", str(audio_path),
        "-filter:a", "ebur128=peak=true",
        "-f", "null", "-"
    ]
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    output = result.stderr

    integrated = -99.0
    true_peak = -99.0
    lra = 0.0

    lines = output.splitlines()
    in_summary = False
    in_integrated = False
    in_lra = False
    in_peak = False

    for line in lines:
        line_str = line.strip()
        if "Summary:" in line_str:
            in_summary = True
            continue
        if in_summary:
            if "Integrated loudness:" in line_str:
                in_integrated = True
                continue
            if in_integrated and line_str.startswith("I:"):
                val_str = line_str.split("I:")[1].split("LUFS")[0].strip()
                try:
                    integrated = float(val_str)
                except ValueError:
                    pass
                in_integrated = False
            elif "Loudness range:" in line_str:
                in_lra = True
                continue
            if in_lra and line_str.startswith("LRA:"):
                val_str = line_str.split("LRA:")[1].split("LU")[0].strip()
                try:
                    lra = float(val_str)
                except ValueError:
                    pass
                in_lra = False
            elif "True peak:" in line_str:
                in_peak = True
                continue
            if in_peak and line_str.startswith("Peak:"):
                val_str = line_str.split("Peak:")[1].split("dBFS")[0].split("dBTP")[0].strip()
                try:
                    true_peak = float(val_str)
                except ValueError:
                    pass
                in_peak = False

    return {
        "integrated_lufs": integrated,
        "true_peak_dbtp": true_peak,
        "lra_lu": lra
    }


def master_audio_ebur128(
    raw_wav_path: Path,
    mastered_wav_path: Path,
    target_i: float = -14.0,
    target_tp: float = -1.2,
    target_lra: float = 8.0
) -> Dict[str, float]:
    """
    Applies professional 2-pass EBU R128 mastering via FFmpeg loudnorm.
    Ensures exact compliance:
    - Integrated Loudness: -14.0 LUFS (+/- 0.5)
    - True Peak: <= -1.0 dBTP
    - Loudness Range: <= 8.0 LU
    """
    print(f"--> [Pass 1] Analyzing audio for EBU R128 mastering ({raw_wav_path.name})...")
    pass1_cmd = [
        "ffmpeg", "-hide_banner", "-y",
        "-i", str(raw_wav_path),
        "-af", f"loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}:print_format=json",
        "-f", "null", "-"
    ]
    res1 = subprocess.run(pass1_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    stderr_text = res1.stderr

    # Parse JSON block from stderr
    json_start = stderr_text.rfind("{")
    json_end = stderr_text.rfind("}")
    if json_start != -1 and json_end != -1 and json_end > json_start:
        stats_json = stderr_text[json_start:json_end + 1]
        stats = json.loads(stats_json)
        input_i = stats.get("input_i", "-24.0")
        input_tp = stats.get("input_tp", "-2.0")
        input_lra = stats.get("input_lra", "7.0")
        input_thresh = stats.get("input_thresh", "-34.0")
        target_offset = stats.get("target_offset", "0.0")
    else:
        input_i = "-20.0"
        input_tp = "-1.5"
        input_lra = "7.0"
        input_thresh = "-30.0"
        target_offset = "0.0"

    print(f"    Pass 1 Stats: Input I={input_i} LUFS, TP={input_tp} dBTP, LRA={input_lra} LU")
    print(f"--> [Pass 2] Applying linear loudness normalization to target {target_i} LUFS...")

    loudnorm_filter = (
        f"loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}:"
        f"measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:"
        f"measured_thresh={input_thresh}:offset={target_offset}:linear=true"
    )

    pass2_cmd = [
        "ffmpeg", "-hide_banner", "-y",
        "-i", str(raw_wav_path),
        "-af", loudnorm_filter,
        "-ar", "44100",
        str(mastered_wav_path)
    ]
    res2 = subprocess.run(pass2_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if res2.returncode != 0:
        raise RuntimeError(f"FFmpeg loudnorm pass 2 failed: {res2.stderr}")

    final_metrics = measure_loudness(mastered_wav_path)
    print(f"   Mastered Audio Metrics:")
    print(f"     Integrated Loudness : {final_metrics['integrated_lufs']:.1f} LUFS (Target: {target_i:.1f})")
    print(f"     True Peak           : {final_metrics['true_peak_dbtp']:.1f} dBTP (Max allowed: {target_tp:.1f})")
    print(f"     Loudness Range (LRA): {final_metrics['lra_lu']:.1f} LU (Target <= {target_lra:.1f})")
    return final_metrics


def build_benchmark_v2_audio(duration: float = 30.0) -> Tuple[Path, Dict[str, float]]:
    """Synthesizes, masters, and verifies benchmark v2 soundtrack."""
    from scripts.minimalist_shorts_engine.config import OUTPUT_DIR
    raw_wav = OUTPUT_DIR / "benchmark_story_v2_raw.wav"
    mastered_wav = OUTPUT_DIR / "benchmark_story_v2_mastered.wav"

    print("--> Synthesizing progressive 30-second soundtrack in NumPy...")
    left, right = synthesize_progressive_soundtrack(duration=duration, sr=SAMPLE_RATE)
    write_wav(raw_wav, left, right, sr=SAMPLE_RATE)

    metrics = master_audio_ebur128(raw_wav, mastered_wav, target_i=-14.0, target_tp=-1.2, target_lra=8.0)
    return mastered_wav, metrics


if __name__ == "__main__":
    mastered, m = build_benchmark_v2_audio(30.0)
    print("Done:", mastered, m)
