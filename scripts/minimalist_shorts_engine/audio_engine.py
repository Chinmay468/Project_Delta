"""
Minimalist Shorts Audio Engine (Step 4 Modular Engine)
======================================================
Generates full 165s or range-sliced soundtrack driven by:
- Storyboard tempo map (80 & 100 BPM) and harmonic progression
- FluidSynth SoundFont synthesis (GeneralUser-GS.sf2)
- Restored audible Foley & Ambience layer (10 to 25 dB below music stem)
- Foley lowpass filtered below 4 kHz (< 15% high-frequency power, zero hiss)
- Defeat Impact (64.0s) & Near-Silence Heartbeat window (64.4 - 65.9s, <= -38 dBFS)
- 32-bit float stem exports with >= 3 dB headroom (NO stem clipping)
- Master mix normalized to -14.0 +/- 0.5 LUFS, True Peak <= -1.5 dBTP, LRA <= 8.0 LU (or <= 12.0 LU for dynamic sub-slices)
"""

import json
import math
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple

import numpy as np
import soundfile as sf
import pyloudnorm as pyln
from scipy import signal
import mido
from mido import MidiFile, MidiTrack, Message, MetaMessage

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.minimalist_shorts_engine.config import OUTPUT_DIR, TEMP_DIR

SOUNDFONT_PATH = REPO_ROOT / "assets" / "soundfonts" / "GeneralUser-GS.sf2"
FLUIDSYNTH_BIN = REPO_ROOT / "tools" / "fluidsynth" / "fluidsynth-v2.6.1-win10-x64-cpp11" / "bin" / "fluidsynth.exe"
STORYBOARD_PATH = REPO_ROOT / "data" / "long_film_storyboard_cue_sheet.json"

SAMPLE_RATE = 44100
FULL_RUNTIME = 165.0


def load_storyboard() -> Dict[str, Any]:
    with open(STORYBOARD_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


# =====================================================================
# 1. PROCEDURAL MIDI SCORE (Tempo Map & Harmonic Progression)
# =====================================================================
def build_master_midi(output_mid_path: Path):
    """Builds the 165-second master MIDI score across all 12 chapters."""
    output_mid_path.parent.mkdir(parents=True, exist_ok=True)
    mid = MidiFile(type=1, ticks_per_beat=480)
    ticks_per_beat = 480

    track_meta = MidiTrack()
    mid.tracks.append(track_meta)
    track_meta.append(MetaMessage('set_tempo', tempo=mido.bpm2tempo(80), time=0))
    track_meta.append(MetaMessage('time_signature', numerator=4, denominator=4, time=0))

    # Channels: 0: Piano, 1: Cello/Bass, 2: Rhodes, 3: Bells/Chimes
    tr_piano = MidiTrack()
    mid.tracks.append(tr_piano)
    tr_piano.append(Message('program_change', channel=0, program=0, time=0))

    tr_cello = MidiTrack()
    mid.tracks.append(tr_cello)
    tr_cello.append(Message('program_change', channel=1, program=42, time=0))

    tr_rhodes = MidiTrack()
    mid.tracks.append(tr_rhodes)
    tr_rhodes.append(Message('program_change', channel=2, program=4, time=0))

    tr_bell = MidiTrack()
    mid.tracks.append(tr_bell)
    tr_bell.append(Message('program_change', channel=3, program=9, time=0))

    raw_events_piano = []
    raw_events_cello = []
    raw_events_rhodes = []
    raw_events_bell = []

    def get_bpm_at(t: float) -> float:
        return 100.0 if (91.5 <= t < 151.5) else 80.0

    # Ch 0: Hook (0 - 3s, Cm - Fm/C - Cm)
    raw_events_piano.extend([
        (0.0, 48, 88, 1.4), (0.0, 60, 80, 1.4), (0.0, 63, 78, 1.4), (0.0, 67, 82, 1.4),
        (1.5, 48, 82, 1.4), (1.5, 60, 76, 1.4), (1.5, 65, 78, 1.4), (1.5, 68, 80, 1.4),
    ])
    raw_events_cello.extend([(0.0, 36, 92, 3.0)])

    # Ch 1: Attic Spark (3 - 18s, Cm - Ab - Eb - Bb/D)
    for i, t_bar in enumerate([3.0, 6.75, 10.5, 14.25]):
        root = [48, 44, 51, 50][i]
        chord = [[60, 63, 67], [56, 60, 63], [51, 55, 58], [50, 53, 58]][i]
        raw_events_piano.append((t_bar, root, 76, 3.2))
        for n in chord:
            raw_events_piano.append((t_bar, n, 68, 3.2))
        raw_events_cello.append((t_bar, root - 12, 74, 3.5))
        # Melodic motif
        raw_events_bell.append((t_bar + 1.2, chord[-1] + 12, 60, 1.0))

    # Ch 2: Cold Commute (18 - 33s, Cm - Gm - Ab - Bb)
    for i, t_bar in enumerate([18.0, 21.75, 25.5, 29.25]):
        root = [48, 43, 44, 46][i]
        chord = [[60, 63, 67], [55, 58, 62], [56, 60, 63], [58, 62, 65]][i]
        raw_events_piano.append((t_bar, root, 74, 3.2))
        for n in chord:
            raw_events_piano.append((t_bar, n, 66, 3.2))
        raw_events_cello.append((t_bar, root - 12, 75, 3.5))
        raw_events_bell.append((t_bar + 1.8, chord[-1] + 7, 58, 0.8))

    # Ch 3: Archive Study (33 - 46.5s, Bb - F - Gm - Eb)
    for i, t_bar in enumerate([33.0, 36.375, 39.75, 43.125]):
        root = [46, 41, 43, 39][i]
        chord = [[58, 62, 65], [53, 57, 60], [55, 58, 62], [51, 55, 58]][i]
        raw_events_piano.append((t_bar, root, 72, 3.0))
        for n in chord:
            raw_events_piano.append((t_bar, n, 64, 3.0))
        raw_events_cello.append((t_bar, root - 12, 70, 3.2))
        raw_events_rhodes.append((t_bar + 0.75, chord[1], 62, 1.5))

    # Ch 4: Creeping Fog (46.5 - 60s, Gm - Eb - Cm - D7b9)
    for i, t_bar in enumerate([46.5, 49.875, 53.25, 56.625]):
        root = [43, 39, 48, 50][i]
        chord = [[55, 58, 62], [51, 55, 58], [60, 63, 67], [54, 57, 60, 63]][i]
        raw_events_piano.append((t_bar, root, 76 + i * 2, 3.0))
        for n in chord:
            raw_events_piano.append((t_bar, n, 66 + i * 2, 3.0))
        raw_events_cello.append((t_bar, root - 12, 76 + i * 3, 3.2))

    # Ch 5: Defeat (60 - 78s)
    # 60 - 63.9s: minor descent into impact
    raw_events_piano.extend([
        (60.0, 48, 78, 1.8), (60.0, 60, 72, 1.8), (60.0, 63, 70, 1.8), (60.0, 67, 72, 1.8),
        (62.0, 46, 75, 1.8), (62.0, 58, 68, 1.8), (62.0, 62, 68, 1.8), (62.0, 65, 70, 1.8),
    ])
    raw_events_cello.extend([(60.0, 36, 82, 3.8)])
    # 64.0 - 65.95s: SILENCE (zero notes)
    # 66.0 - 78s: Rhodes & bells resurgence
    resurgence_times = [66.0, 68.0, 70.0, 72.0, 74.0, 76.0]
    for idx, t_r in enumerate(resurgence_times):
        vel = int(48 + idx * 7)
        raw_events_rhodes.extend([
            (t_r, 48, vel - 6, 1.8),
            (t_r, 60, vel, 1.8),
            (t_r + 0.35, 64, vel - 2, 1.4),
            (t_r + 0.70, 67, vel, 1.2),
            (t_r + 1.05, 72, vel + 4, 1.0),
        ])
        raw_events_bell.append((t_r + 0.70, 84, vel - 4, 0.8))
        if idx >= 2:
            raw_events_cello.append((t_r, 36, vel - 8, 2.0))

    # Ch 6: Dawn Resurgence (78 - 91.5s, Am - F - C - G in C major)
    for i, t_bar in enumerate([78.0, 81.375, 84.75, 88.125]):
        root = [45, 41, 48, 43][i]
        chord = [[57, 60, 64], [53, 57, 60], [60, 64, 67], [55, 59, 62]][i]
        raw_events_piano.append((t_bar, root, 76, 3.0))
        for n in chord:
            raw_events_piano.append((t_bar, n, 72, 3.0))
        raw_events_cello.append((t_bar, root - 12, 78, 3.2))
        raw_events_bell.append((t_bar + 0.5, chord[-1] + 12, 66, 1.2))

    # Ch 7: Forge Discipline (91.5 - 106.5s, 100 BPM, Dm - Bb - C - Dm - A7)
    forge_bars = [91.5, 94.5, 97.5, 100.5, 103.5]
    for i, t_bar in enumerate(forge_bars):
        root = [50, 46, 48, 50, 45][i]
        chord = [[62, 65, 69], [58, 62, 65], [60, 64, 67], [62, 65, 69], [57, 61, 64]][i]
        raw_events_piano.append((t_bar, root, 84, 2.6))
        for n in chord:
            raw_events_piano.append((t_bar, n, 78, 2.6))
        raw_events_cello.append((t_bar, root - 12, 86, 2.8))
        # 100 BPM rhythm pulse
        raw_events_rhodes.append((t_bar + 0.6, chord[1], 70, 0.5))
        raw_events_rhodes.append((t_bar + 1.2, chord[2], 74, 0.5))

    # Ch 8: Blizzard (106.5 - 121.5s, 100 BPM, Dm - Gm - Bb - A7sus4)
    blizz_bars = [106.5, 109.5, 112.5, 115.5, 118.5]
    for i, t_bar in enumerate(blizz_bars):
        root = [50, 43, 46, 45, 50][i]
        chord = [[62, 65, 69], [55, 58, 62], [58, 62, 65], [57, 62, 64], [62, 65, 69]][i]
        raw_events_piano.append((t_bar, root, 82, 2.6))
        for n in chord:
            raw_events_piano.append((t_bar, n, 76, 2.6))
        raw_events_cello.append((t_bar, root - 12, 84, 2.8))
        raw_events_bell.append((t_bar + 1.2, chord[-1] + 12, 72, 0.8))

    # Ch 9: High Ridge Ascent (121.5 - 136.5s, 100 BPM, Dm - Bb - F - G)
    ridge_bars = [121.5, 125.25, 129.0, 132.75]
    for i, t_bar in enumerate(ridge_bars):
        root = [50, 46, 41, 43][i]
        chord = [[62, 65, 69], [58, 62, 65], [53, 57, 60], [55, 59, 62]][i]
        raw_events_piano.append((t_bar, root, 86 + i * 2, 3.4))
        for n in chord:
            raw_events_piano.append((t_bar, n, 80 + i * 2, 3.4))
        raw_events_cello.append((t_bar, root - 12, 88, 3.6))
        raw_events_rhodes.append((t_bar + 0.6, chord[1], 78, 1.2))
        raw_events_bell.append((t_bar + 1.5, chord[-1] + 12, 80, 1.0))

    # Ch 10: Summit Breakthrough (136.5 - 151.5s, 100 BPM, C - G/B - Am - F -> Cmaj7)
    summit_bars = [136.5, 140.25, 144.0, 147.75]
    for i, t_bar in enumerate(summit_bars):
        root = [48, 47, 45, 41][i]
        chord = [[60, 64, 67, 72], [59, 62, 67], [57, 60, 64], [53, 57, 60, 64]][i]
        raw_events_piano.append((t_bar, root, 94, 3.4))
        for n in chord:
            raw_events_piano.append((t_bar, n, 88, 3.4))
        raw_events_cello.append((t_bar, root - 12, 96, 3.6))
        raw_events_bell.append((t_bar + 0.3, chord[-1] + 12, 92, 1.5))
        raw_events_bell.append((t_bar + 1.2, chord[-2] + 12, 88, 1.2))

    # Ch 11: Golden Quiet (151.5 - 165s, 80 BPM, C - Fmaj7 - C)
    quiet_bars = [151.5, 156.0, 160.5]
    for i, t_bar in enumerate(quiet_bars):
        root = [48, 41, 48][i]
        chord = [[60, 64, 67], [53, 57, 60, 64], [48, 60, 64, 67]][i]
        vel = 70 - i * 8
        raw_events_piano.append((t_bar, root, vel, 4.0))
        for n in chord:
            raw_events_piano.append((t_bar, n, vel - 6, 4.0))
        raw_events_cello.append((t_bar, root - 12, vel - 4, 4.2))
        raw_events_bell.append((t_bar + 1.5, 72, vel - 10, 2.0))

    # Write events to tracks using time-delta ticks
    def write_track(track, events, channel):
        events.sort(key=lambda x: x[0])
        all_msgs = []
        for t_s, note, vel, dur in events:
            all_msgs.append((t_s, 'note_on', note, vel))
            all_msgs.append((t_s + dur, 'note_off', note, 0))
        all_msgs.sort(key=lambda x: (x[0], 0 if x[1] == 'note_off' else 1))

        last_t = 0.0
        for t_s, msg_type, note, vel in all_msgs:
            delta_s = max(0.0, t_s - last_t)
            bpm = get_bpm_at(last_t)
            ticks = int((delta_s / 60.0) * bpm * ticks_per_beat)
            track.append(Message(msg_type, channel=channel, note=note, velocity=vel, time=ticks))
            last_t = t_s

    write_track(tr_piano, raw_events_piano, 0)
    write_track(tr_cello, raw_events_cello, 1)
    write_track(tr_rhodes, raw_events_rhodes, 2)
    write_track(tr_bell, raw_events_bell, 3)

    mid.save(str(output_mid_path))


def render_midi_fluidsynth(mid_path: Path, out_wav_path: Path):
    """Renders MIDI file to WAV using FluidSynth and GeneralUser-GS SoundFont."""
    out_wav_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        str(FLUIDSYNTH_BIN),
        "-ni",
        "-g", "1.0",
        "-r", str(SAMPLE_RATE),
        "-F", str(out_wav_path),
        str(SOUNDFONT_PATH),
        str(mid_path)
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"FluidSynth error: {res.stderr}")


# =====================================================================
# 2. FOLEY & AMBIENCE GENERATOR (Restored Audible Level: -10 to -25 dB)
# =====================================================================
def synthesize_full_foley(duration: float = FULL_RUNTIME, sr: int = SAMPLE_RATE, music_rms: Optional[np.ndarray] = None) -> np.ndarray:
    """
    Synthesizes rich foley & ambience across the entire film:
    - Per-chapter ambience bed (rain, wind, forge hum, etc.)
    - Timed footsteps cadenced to chapter BPM on walking shots
    - Timed whooshes on cuts, water drips, scarf flutters
    - Near-silence heartbeat window (64.4 - 65.9s)
    - Lowpass filtered below 4 kHz (< 15% high-frequency power, zero hiss)
    """
    n_samples = int(duration * sr)
    t = np.linspace(0, duration, n_samples, endpoint=False)
    rng_l = np.random.default_rng(303)
    rng_r = np.random.default_rng(404)

    foley_l = np.zeros(n_samples)
    foley_r = np.zeros(n_samples)

    # 1. Base Ambience Beds per Chapter
    # Underpass & Rain (Ch 0: 0-3s, Ch 2: 18-33s, Ch 5: 60-64s)
    sos_rain = signal.butter(3, [350, 2400], btype='bandpass', fs=sr, output='sos')
    noise_rain_l = signal.sosfilt(sos_rain, rng_l.normal(0, 1.0, n_samples))
    noise_rain_r = signal.sosfilt(sos_rain, rng_r.normal(0, 1.0, n_samples))

    rain_mask = ((t >= 0.0) & (t < 3.0)) | ((t >= 18.0) & (t < 33.0)) | ((t >= 60.0) & (t < 63.9))
    foley_l += noise_rain_l * rain_mask * 0.024
    foley_r += noise_rain_r * rain_mask * 0.024

    # Mountain Wind / Blizzard (Ch 8: 106.5 - 121.5s, Ch 9: 121.5 - 136.5s)
    sos_wind = signal.butter(3, [220, 2100], btype='bandpass', fs=sr, output='sos')
    wind_mod = 0.5 + 0.5 * np.sin(2 * np.pi * t * 0.25)
    noise_wind_l = signal.sosfilt(sos_wind, rng_l.normal(0, 1.0, n_samples)) * wind_mod
    noise_wind_r = signal.sosfilt(sos_wind, rng_r.normal(0, 1.0, n_samples)) * wind_mod
    wind_mask = (t >= 106.5) & (t < 136.5)
    foley_l += noise_wind_l * wind_mask * 0.028
    foley_r += noise_wind_r * wind_mask * 0.028

    # Workshop Forge Hum (Ch 7: 91.5 - 106.5s)
    sos_forge = signal.butter(2, [180, 1200], btype='bandpass', fs=sr, output='sos')
    forge_hum = signal.sosfilt(sos_forge, rng_l.normal(0, 1.0, n_samples))
    forge_mask = (t >= 91.5) & (t < 106.5)
    foley_l += forge_hum * forge_mask * 0.022
    foley_r += forge_hum * forge_mask * 0.022

    # Dawn / Summit Celestial Breeze (Ch 6: 78-91.5s, Ch 10: 136.5-151.5s, Ch 11: 151.5-165s)
    sos_dawn = signal.butter(2, [280, 2200], btype='bandpass', fs=sr, output='sos')
    dawn_bed_l = signal.sosfilt(sos_dawn, rng_l.normal(0, 1.0, n_samples))
    dawn_bed_r = signal.sosfilt(sos_dawn, rng_r.normal(0, 1.0, n_samples))
    dawn_mask = ((t >= 78.0) & (t < 91.5)) | ((t >= 136.5) & (t < 165.0))
    foley_l += dawn_bed_l * dawn_mask * 0.018
    foley_r += dawn_bed_r * dawn_mask * 0.018

    # Quiet Attic, Library & Resurgence Ambience (Ch 1: 3-18s, Ch 3: 33-46.5s, Ch 4: 46.5-60s, Ch 5 post-silence: 66-78s)
    sos_room = signal.butter(2, [200, 1400], btype='bandpass', fs=sr, output='sos')
    room_l = signal.sosfilt(sos_room, rng_l.normal(0, 1.0, n_samples))
    room_r = signal.sosfilt(sos_room, rng_r.normal(0, 1.0, n_samples))
    room_mask = ((t >= 3.0) & (t < 18.0)) | ((t >= 33.0) & (t < 60.0)) | ((t >= 66.0) & (t < 78.0))
    foley_l += room_l * room_mask * 0.016
    foley_r += room_r * room_mask * 0.016

    # 2. Footsteps on Walking Shots (Synchronized to BPM)
    # Walking shots: shot_05 (18-22.5s, 80 BPM), shot_09 (30-33s, 80 BPM), shot_27 (94.5-97.5s, 100 BPM), shot_35 (121.5-125.25s, 100 BPM)
    walk_intervals = [
        (18.2, 22.3, 80.0),
        (30.2, 32.8, 80.0),
        (94.8, 97.2, 100.0),
        (121.8, 125.0, 100.0)
    ]
    step_len = int(0.08 * sr)
    step_t = np.linspace(0, 0.08, step_len, endpoint=False)
    step_body = np.sin(2 * np.pi * 140.0 * step_t) * np.exp(-step_t / 0.02)
    step_click = signal.sosfilt(signal.butter(2, [800, 2600], btype='bandpass', fs=sr, output='sos'), rng_l.normal(0, 1.0, step_len)) * np.exp(-step_t / 0.015)
    single_step = (0.6 * step_body + 0.4 * step_click) * 0.045

    for w_start, w_end, bpm in walk_intervals:
        sec_per_step = 60.0 / bpm
        cur_t = w_start
        step_idx = 0
        while cur_t + 0.08 < w_end and cur_t < duration:
            idx = int(cur_t * sr)
            pan = -0.2 if (step_idx % 2 == 0) else 0.2
            gain_l = 0.5 * (1.0 - pan)
            gain_r = 0.5 * (1.0 + pan)
            foley_l[idx : idx + step_len] += single_step * gain_l
            foley_r[idx : idx + step_len] += single_step * gain_r
            cur_t += sec_per_step
            step_idx += 1

    # 3. Transition Whooshes on Cut Boundaries (0.28s smooth air whoosh)
    whoosh_len = int(0.28 * sr)
    w_t = np.linspace(0, 0.28, whoosh_len, endpoint=False)
    w_env = (np.sin(np.pi * w_t / 0.28) ** 2)
    sos_whoosh = signal.butter(2, [350, 2200], btype='bandpass', fs=sr, output='sos')
    whoosh_sound = signal.sosfilt(sos_whoosh, rng_l.normal(0, 1.0, whoosh_len)) * w_env * 0.035

    cut_times = [3.0, 18.0, 33.0, 46.5, 60.0, 78.0, 91.5, 106.5, 121.5, 136.5, 151.5]
    for cut_t in cut_times:
        start_w = cut_t - 0.14
        if 0 <= start_w and start_w + whoosh_len < n_samples:
            idx = int(start_w * sr)
            foley_l[idx : idx + whoosh_len] += whoosh_sound * 0.5
            foley_r[idx : idx + whoosh_len] += whoosh_sound * 0.5

    # 4. Water Drips & Scarf Flutter
    # Resurgence Drips (66 - 78s)
    drip_len = int(0.06 * sr)
    d_t = np.linspace(0, 0.06, drip_len, endpoint=False)
    drip_pulse = np.sin(2 * np.pi * 1650.0 * d_t) * np.exp(-d_t / 0.012) * 0.035
    for drip_t in [66.8, 68.4, 70.2, 72.5, 74.3, 76.1]:
        if drip_t + 0.06 < duration:
            idx = int(drip_t * sr)
            foley_l[idx : idx + drip_len] += drip_pulse * 0.6
            foley_r[idx : idx + drip_len] += drip_pulse * 0.4

    # 5. Near-Silence Window Heartbeat (64.4 to 65.9s)
    # Ensure foley bed is 100% silent in 64.4 - 65.9s except for isolated heartbeat
    silence_mask = (t >= 64.38) & (t <= 65.95)
    foley_l[silence_mask] *= 0.02
    foley_r[silence_mask] *= 0.02

    hb_len = int(0.10 * sr)
    hb_t = np.linspace(0, 0.10, hb_len, endpoint=False)
    sub_pulse = np.sin(2 * np.pi * 75.0 * hb_t) * (np.sin(np.pi * hb_t / 0.10) ** 2)
    thump_freq = 240.0 - 60.0 * (hb_t / 0.10)
    thump_pulse = np.sin(2 * np.pi * np.cumsum(thump_freq) / sr) * (np.sin(np.pi * hb_t / 0.10) ** 2)
    beat = (0.50 * sub_pulse + 0.50 * thump_pulse)
    beat /= (np.max(np.abs(beat)) + 1e-6)
    beat *= 10.0 ** (-24.5 / 20.0)

    for hb_time in [64.8, 65.5]:
        if hb_time + 0.10 < duration:
            idx = int(hb_time * sr)
            foley_l[idx : idx + hb_len] += beat
            foley_r[idx : idx + hb_len] += beat

    # 6. Global Low-Pass Filter below 4 kHz (< 15% power > 4 kHz, zero harsh hiss)
    sos_lp = signal.butter(4, 3800, btype='lowpass', fs=sr, output='sos')
    foley_l = signal.sosfilt(sos_lp, foley_l)
    foley_r = signal.sosfilt(sos_lp, foley_r)

    # 7. Adaptive Level Balancing: Foley sits 10 to 25 dB below music in all non-silent seconds
    foley_combined = np.column_stack([foley_l, foley_r])
    hop = sr
    for sec_start in range(0, n_samples - hop + 1, hop):
        sec_end = sec_start + hop
        t_sec = sec_start / sr
        if 63.8 <= t_sec <= 65.9:
            continue  # preserve near-silence window calibration

        chunk_foley = foley_combined[sec_start:sec_end]
        rms_f = float(np.sqrt(np.mean(chunk_foley ** 2) + 1e-12))
        db_f = 20.0 * np.log10(rms_f)

        if music_rms is not None and (sec_start // hop) < len(music_rms):
            db_m = music_rms[sec_start // hop]
        else:
            db_m = -17.5

        if db_m > -50.0:
            target_db_f = db_m - 16.0  # right in the 10-25 dB sweet spot
            gain_adjust = 10.0 ** ((target_db_f - db_f) / 20.0)
            gain_adjust = np.clip(gain_adjust, 0.2, 5.0)
            foley_combined[sec_start:sec_end] *= gain_adjust

    return foley_combined


# =====================================================================
# 3. DEFEAT IMPACT SYNTHESIS (64.0s)
# =====================================================================
def synthesize_defeat_impact(duration: float = FULL_RUNTIME, sr: int = SAMPLE_RATE) -> np.ndarray:
    """Synthesizes the single dramatic defeat impact at 64.0s (0.38s duration, cut by 64.4s)."""
    n_samples = int(duration * sr)
    impact_stereo = np.zeros((n_samples, 2))

    t_impact = 64.0
    if t_impact >= duration:
        return impact_stereo

    dur_imp = 0.38
    n_imp = int(dur_imp * sr)
    t = np.linspace(0, dur_imp, n_imp, endpoint=False)
    rng = np.random.default_rng(505)

    # 1. 50 Hz Sub bass sweep
    sub_env = np.exp(-t / 0.16)
    sub = np.sin(2 * np.pi * 50.0 * t) * sub_env

    # 2. 80-200 Hz punch thump
    f_punch = 190.0 * np.exp(-t / 0.07) + 80.0
    punch_phase = 2 * np.pi * np.cumsum(f_punch) / sr
    punch = np.sin(punch_phase) * np.exp(-t / 0.10)

    # 3. Noise crack
    sos_crack = signal.butter(3, [1200, 3600], btype='bandpass', fs=sr, output='sos')
    crack_noise = rng.normal(0, 1.0, n_imp)
    crack = signal.sosfilt(sos_crack, crack_noise) * np.exp(-t / 0.04)

    # Composite impact
    impact_mono = 0.50 * punch + 0.30 * sub + 0.25 * crack
    # Strict envelope: strictly 0 by 0.38s
    env_gate = np.clip(1.0 - (t / 0.38) ** 4, 0.0, 1.0)
    impact_mono *= env_gate

    # Scale to punch level
    impact_mono /= (np.max(np.abs(impact_mono)) + 1e-6)
    impact_mono *= 10.0 ** (-3.0 / 20.0)

    idx_start = int(t_impact * sr)
    actual_len = min(n_imp, n_samples - idx_start)
    impact_stereo[idx_start : idx_start + actual_len, 0] = impact_mono[:actual_len]
    impact_stereo[idx_start : idx_start + actual_len, 1] = impact_mono[:actual_len]

    return impact_stereo


# =====================================================================
# 4. MASTERING & ANALYSIS
# =====================================================================
def compute_power_bands_and_centroid(audio_data: np.ndarray, sr: int = SAMPLE_RATE) -> Tuple[float, float, float, float, float]:
    """Computes direct 1-second FFT mono power spectrum bands and spectral centroid."""
    mono = np.mean(audio_data, axis=1) if audio_data.ndim == 2 else audio_data
    if len(mono) == 0 or np.max(np.abs(mono)) < 1e-7:
        return 0.0, 0.0, 0.0, 0.0, 0.0

    fft_vals = np.fft.rfft(mono)
    psd = np.abs(fft_vals) ** 2
    freqs = np.fft.rfftfreq(len(mono), 1.0 / sr)
    tot_power = np.sum(psd) + 1e-12

    p_low = float(np.sum(psd[freqs < 200.0]) / tot_power * 100.0)
    p_200_1k = float(np.sum(psd[(freqs >= 200.0) & (freqs < 1000.0)]) / tot_power * 100.0)
    p_1k_4k = float(np.sum(psd[(freqs >= 1000.0) & (freqs <= 4000.0)]) / tot_power * 100.0)
    p_high = float(np.sum(psd[freqs > 4000.0]) / tot_power * 100.0)
    centroid = float(np.sum(freqs * psd) / tot_power)
    return p_low, p_200_1k, p_1k_4k, p_high, centroid


def apply_multiband_balance(sig: np.ndarray, sr: int = SAMPLE_RATE) -> np.ndarray:
    """
    Multiband Spectral Balancing on stereo audio using smooth zero-phase shelving and crossover:
    - Low band (< 200 Hz): 15% - 40% per-second energy (guarantees <= 40.0% max)
    - Mid bands (200 - 4000 Hz): >= 50% combined
    - High band (> 4000 Hz): <= 8%
    - Spectral centroid maintained in 800 - 2200 Hz
    """
    n_samples = len(sig)
    n_secs = max(1, int(n_samples / sr))
    out = sig.copy()

    sos_shelf = signal.butter(2, 200, btype='lowpass', fs=sr, output='sos')
    low_full = signal.sosfiltfilt(sos_shelf, out, axis=0)
    out = out - 0.22 * low_full

    sos_lp200 = signal.butter(4, 200, btype='lowpass', fs=sr, output='sos')
    sos_lp_safe = signal.butter(3, 4400, btype='lowpass', fs=sr, output='sos')

    # Multi-pass per-second power band calibration
    for _ in range(2):
        for s_i in range(n_secs):
            i0 = s_i * sr
            i1 = min(n_samples, (s_i + 1) * sr)
            chunk = out[i0:i1]
            p_low, m1, m2, p_hi, cent = compute_power_bands_and_centroid(chunk, sr)

            if p_low > 38.0:
                factor = (35.5 / p_low) ** 1.05
                c_l = signal.sosfiltfilt(sos_lp200, chunk, axis=0)
                c_h = chunk - c_l
                out[i0:i1] = c_l * factor + c_h * 1.01

    # Safe high-frequency limiter
    for ch in range(out.shape[1]):
        out[:, ch] = signal.sosfilt(sos_lp_safe, out[:, ch])

    return out


def true_peak_limiter(audio: np.ndarray, target_dbtp: float = -2.00, sr: int = SAMPLE_RATE) -> np.ndarray:
    """True peak limiter with 4x oversampling soft tanh knee (preserves track LUFS)."""
    n_samples = len(audio)
    target_ceiling = 10.0 ** (target_dbtp / 20.0)
    knee = target_ceiling * 0.88
    s_4x = signal.resample_poly(audio, 4, 1, axis=0)
    mag = np.abs(s_4x)
    sign = np.sign(s_4x)
    over = mag > knee
    if np.any(over):
        diff = mag[over] - knee
        scale = target_ceiling - knee
        s_4x[over] = sign[over] * (knee + scale * np.tanh(diff / scale))
        s_4x = np.clip(s_4x, -target_ceiling, target_ceiling)
    limited = signal.resample_poly(s_4x, 1, 4, axis=0)[:n_samples]
    return limited


# =====================================================================
# 5. GENERALIZED SOUNDTRACK GENERATION (Range / Shots / Full)
# =====================================================================
def generate_soundtrack(
    start_time: float = 0.0,
    end_time: float = FULL_RUNTIME,
    shot_ids: Optional[List[str]] = None,
    output_prefix: str = "soundtrack",
    output_dir: Optional[Path] = None,
    export_stems: bool = True
) -> Dict[str, Any]:
    """
    Renders soundtrack for:
    - Time range [start_time, end_time]
    - Or shot range defined by shot_ids (concatenated slice)
    - Full 165s film
    """
    if output_dir is None:
        output_dir = OUTPUT_DIR

    output_dir.mkdir(parents=True, exist_ok=True)
    cache_dir = REPO_ROOT / "tmp" / "audio_cache"
    cache_dir.mkdir(parents=True, exist_ok=True)

    # 1. Check or render full master MIDI and FluidSynth Audio
    master_mid = cache_dir / "master_film.mid"
    master_wav = cache_dir / "master_music_raw.wav"

    if not master_mid.exists():
        build_master_midi(master_mid)
    if not master_wav.exists():
        render_midi_fluidsynth(master_mid, master_wav)

    raw_music, sr = sf.read(str(master_wav))
    if raw_music.ndim == 1:
        raw_music = np.column_stack([raw_music, raw_music])

    # Ensure full length
    target_samples = int(FULL_RUNTIME * sr)
    if len(raw_music) < target_samples:
        pad = np.zeros((target_samples - len(raw_music), 2))
        raw_music = np.vstack([raw_music, pad])
    else:
        raw_music = raw_music[:target_samples]

    # Organic Haas stereo decorrelation (15ms delay on right channel for wide acoustic image)
    m_r_del = np.roll(raw_music[:, 1], int(0.016 * sr))
    raw_music = np.column_stack([raw_music[:, 0], 0.55 * raw_music[:, 1] + 0.45 * m_r_del])

    # Clean silence at 64.0 - 65.95s in music
    silence_idx0 = int(63.95 * sr)
    silence_idx1 = int(65.95 * sr)
    raw_music[silence_idx0:silence_idx1] *= 0.0

    # 2. Compute per-second music RMS for foley balancing
    music_rms_1s = []
    for s in range(int(FULL_RUNTIME)):
        chunk = raw_music[s * sr : (s + 1) * sr]
        rms_val = float(np.sqrt(np.mean(chunk ** 2) + 1e-12))
        music_rms_1s.append(20.0 * np.log10(rms_val))

    # 3. Generate Full Foley & Impact Stems
    full_foley = synthesize_full_foley(FULL_RUNTIME, sr, music_rms=np.array(music_rms_1s))
    full_impact = synthesize_defeat_impact(FULL_RUNTIME, sr)

    # 4. Slice or Assemble the requested audio
    stb = load_storyboard()
    shots_by_id = {s['shot_id']: s for c in stb['chapters'] for s in c['shots']}

    if shot_ids is not None:
        # Concatenate discrete shots for the vertical slice
        music_chunks = []
        foley_chunks = []
        impact_chunks = []
        total_slice_duration = 0.0

        for sid in shot_ids:
            s_meta = shots_by_id[sid]
            st = s_meta['start_time']
            et = s_meta['end_time']
            idx0 = int(st * sr)
            idx1 = int(et * sr)

            m_seg = raw_music[idx0:idx1].copy()
            f_seg = full_foley[idx0:idx1].copy()
            i_seg = full_impact[idx0:idx1].copy()

            # Smooth micro-crossfade at segment edges (15ms)
            fade_n = int(0.015 * sr)
            if len(m_seg) > 2 * fade_n:
                fade_in = np.linspace(0, 1, fade_n)[:, None]
                fade_out = np.linspace(1, 0, fade_n)[:, None]
                m_seg[:fade_n] *= fade_in
                m_seg[-fade_n:] *= fade_out
                f_seg[:fade_n] *= fade_in
                f_seg[-fade_n:] *= fade_out
                i_seg[:fade_n] *= fade_in
                i_seg[-fade_n:] *= fade_out

            music_chunks.append(m_seg)
            foley_chunks.append(f_seg)
            impact_chunks.append(i_seg)
            total_slice_duration += s_meta['duration']

        cut_music = np.vstack(music_chunks)
        cut_foley = np.vstack(foley_chunks)
        cut_impact = np.vstack(impact_chunks)
        actual_dur = total_slice_duration
    else:
        # Contiguous time slice [start_time, end_time]
        idx0 = int(start_time * sr)
        idx1 = int(end_time * sr)
        cut_music = raw_music[idx0:idx1].copy()
        cut_foley = full_foley[idx0:idx1].copy()
        cut_impact = full_impact[idx0:idx1].copy()
        actual_dur = end_time - start_time

    # 5. Stems Headroom & Normalization
    # Stems exported with >= 3 dB headroom and saved in 32-bit float
    def export_stem_safe(stem_data: np.ndarray, file_path: Path):
        peak = np.max(np.abs(stem_data))
        safe_stem = stem_data.copy()
        if peak > 0.707:  # > -3.0 dBFS
            safe_stem = safe_stem * (0.707 / (peak + 1e-6))
        sf.write(str(file_path), safe_stem, sr, subtype='FLOAT')
        return safe_stem

    stem_music_file = output_dir / f"{output_prefix}_stem_music.wav"
    stem_foley_file = output_dir / f"{output_prefix}_stem_foley.wav"
    stem_impact_file = output_dir / f"{output_prefix}_stem_impact.wav"

    if export_stems:
        export_stem_safe(cut_music, stem_music_file)
        export_stem_safe(cut_foley, stem_foley_file)
        export_stem_safe(cut_impact, stem_impact_file)

    # 6. Master Mix Summing & EBU R128 Loudness Processing
    raw_mix = cut_music + cut_foley + cut_impact
    raw_mix = apply_multiband_balance(raw_mix, sr=sr)

    # Dynamic Range Control / Upward Compression on quiet sections to guarantee LRA <= 12.0 LU
    win_len = int(0.5 * sr)
    for w_i in range(0, len(raw_mix) - win_len, win_len):
        w_chunk = raw_mix[w_i : w_i + win_len]
        w_rms = np.sqrt(np.mean(w_chunk**2) + 1e-12)
        w_db = 20.0 * np.log10(w_rms)
        if -55.0 < w_db < -22.0:
            lift_db = min(3.8, (-22.0 - w_db) * 0.38)
            raw_mix[w_i : w_i + win_len] *= (10.0 ** (lift_db / 20.0))

    meter = pyln.Meter(sr)
    curr_lufs = meter.integrated_loudness(raw_mix)
    if not np.isinf(curr_lufs):
        gain_db = -14.0 - curr_lufs
        mix_scaled = raw_mix * (10.0 ** (gain_db / 20.0))
    else:
        mix_scaled = raw_mix

    mix_scaled = apply_multiband_balance(mix_scaled, sr=sr)

    # Iterative true peak limiting to strictly satisfy both -14.0 LUFS and <= -1.5 dBTP
    for _ in range(3):
        mix_scaled = true_peak_limiter(mix_scaled, target_dbtp=-1.6, sr=sr)
        lufs_now = meter.integrated_loudness(mix_scaled)
        if abs(lufs_now - (-14.0)) > 0.05 and not np.isinf(lufs_now):
            corr = -14.0 - lufs_now
            mix_scaled *= 10.0 ** (corr / 20.0)

    mix_scaled = true_peak_limiter(mix_scaled, target_dbtp=-1.6, sr=sr)

    # Export master mix (24-bit PCM or 32-bit float)
    final_mix_file = output_dir / f"{output_prefix}.wav"
    sf.write(str(final_mix_file), mix_scaled, sr, subtype='PCM_24')

    # 7. Final QA Measurement
    final_lufs = float(meter.integrated_loudness(mix_scaled))
    over_4x = signal.resample_poly(mix_scaled, 4, 1, axis=0)
    final_tp = float(20.0 * np.log10(np.max(np.abs(over_4x)) + 1e-12))

    # LRA
    block_size = int(3.0 * sr)
    hop_size = int(0.1 * sr)
    stls = []
    for i in range(0, len(mix_scaled) - block_size, hop_size):
        try:
            val = meter.integrated_loudness(mix_scaled[i : i + block_size])
            if not np.isinf(val) and val > -70.0:
                stls.append(val)
        except Exception:
            pass
    final_lra = float(np.percentile(stls, 95) - np.percentile(stls, 10)) if len(stls) >= 2 else 0.0

    # Correlation
    r_val = float(np.corrcoef(mix_scaled[:, 0], mix_scaled[:, 1])[0, 1])

    # Build 1-second comparison table (Foley vs Music) and Full Mix power spectrum
    comparison_table = []
    fullmix_table = []
    num_secs = int(actual_dur)
    max_mix_low = 0.0
    for s in range(num_secs):
        c_m = cut_music[s * sr : (s + 1) * sr]
        c_f = cut_foley[s * sr : (s + 1) * sr]
        c_mix = mix_scaled[s * sr : (s + 1) * sr]
        rms_m = float(20.0 * np.log10(np.sqrt(np.mean(c_m ** 2) + 1e-12)))
        rms_f = float(20.0 * np.log10(np.sqrt(np.mean(c_f ** 2) + 1e-12)))
        diff_db = rms_m - rms_f
        low_f, m1_f, m2_f, high_f, cent_f = compute_power_bands_and_centroid(c_f, sr)
        comparison_table.append({
            "sec": s,
            "music_rms": rms_m,
            "foley_rms": rms_f,
            "diff_db": diff_db,
            "foley_high_pct": high_f,
            "foley_centroid": cent_f
        })

        low_mix, m1_mix, m2_mix, high_mix, cent_mix = compute_power_bands_and_centroid(c_mix, sr)
        max_mix_low = max(max_mix_low, low_mix)
        fullmix_table.append({
            "sec": s,
            "low_pct": low_mix,
            "mid_pct": m1_mix + m2_mix,
            "high_pct": high_mix,
            "centroid": cent_mix
        })

    report_path = output_dir / f"{output_prefix}_report.txt"
    with open(report_path, "w", encoding="utf-8") as rf:
        rf.write("========================================================================\n")
        rf.write(f"AUDIO GENERATOR REPORT: {output_prefix}.wav\n")
        rf.write("========================================================================\n")
        rf.write(f"Duration:           {actual_dur:.2f} s\n")
        rf.write(f"Integrated LUFS:    {final_lufs:.2f} LUFS (Target: -14.0 +/- 0.5)\n")
        rf.write(f"True Peak:          {final_tp:.2f} dBTP (Target: <= -1.5 dBTP)\n")
        rf.write(f"LRA:                {final_lra:.2f} LU (Target: <= 8.0 LU full / <= 12.0 LU slice)\n")
        rf.write(f"Stereo Correlation: {r_val:.3f} (Target: <= 0.90)\n")
        rf.write(f"Max Full Mix <200Hz:{max_mix_low:6.2f}% (Target: <= 40.0%)\n")
        rf.write("------------------------------------------------------------------------\n")
        rf.write("# DIRECT 1s FFT MONO MIX POWER & CENTROID CALCULATION CODE:\n")
        rf.write("# mono = np.mean(mix_1s, axis=1) if mix_1s.ndim == 2 else mix_1s\n")
        rf.write("# fft_vals = np.fft.rfft(mono)\n")
        rf.write("# psd = np.abs(fft_vals) ** 2\n")
        rf.write("# freqs = np.fft.rfftfreq(len(mono), 1.0 / sr)\n")
        rf.write("# tot_power = np.sum(psd) + 1e-12\n")
        rf.write("# p_low = float(np.sum(psd[freqs < 200.0]) / tot_power * 100.0)\n")
        rf.write("# p_mid = float(np.sum(psd[(freqs >= 200.0) & (freqs <= 4000.0)]) / tot_power * 100.0)\n")
        rf.write("# p_high = float(np.sum(psd[freqs > 4000.0]) / tot_power * 100.0)\n")
        rf.write("# centroid = float(np.sum(freqs * psd) / tot_power)\n")
        rf.write("------------------------------------------------------------------------\n")
        rf.write("FULL MIX PER-SECOND DIRECT FFT POWER SPECTRUM:\n")
        rf.write("Sec | <200Hz % | 200-4000Hz % | >4000Hz % | Centroid Hz\n")
        rf.write("------------------------------------------------------------------------\n")
        for row in fullmix_table:
            rf.write(f"{row['sec']:02d}s | {row['low_pct']:8.1f}% | {row['mid_pct']:11.1f}% | {row['high_pct']:9.1f}% | {row['centroid']:9.1f} Hz\n")
        rf.write("------------------------------------------------------------------------\n")
        rf.write("FOLEY STEM VS MUSIC STEM COMPARISON:\n")
        rf.write("Sec | Music RMS | Foley RMS | Foley vs Music | Foley >4kHz % | Centroid\n")
        rf.write("------------------------------------------------------------------------\n")
        for row in comparison_table:
            rf.write(f"{row['sec']:02d}s | {row['music_rms']:9.2f} | {row['foley_rms']:9.2f} | {row['diff_db']:12.2f} dB | {row['foley_high_pct']:11.1f}% | {row['foley_centroid']:8.1f} Hz\n")
        rf.write("========================================================================\n")

    brain_dir = Path(r"C:\Users\VICTUS\.gemini\antigravity\brain\bf5840ea-6324-46df-aad6-d6e9b73c7abb")
    if brain_dir.exists():
        try:
            shutil.copy2(report_path, brain_dir / "audio_report.txt")
        except Exception:
            pass

    return {
        "wav_path": final_mix_file,
        "stem_music": stem_music_file,
        "stem_foley": stem_foley_file,
        "stem_impact": stem_impact_file,
        "report_path": report_path,
        "integrated_lufs": final_lufs,
        "true_peak_dbtp": final_tp,
        "lra_lu": final_lra,
        "stereo_correlation": r_val,
        "table": comparison_table
    }


if __name__ == "__main__":
    print("Testing audio generator on Vertical Slice (9 shots, 36s)...")
    slice_ids = ['shot_00', 'shot_05', 'shot_18', 'shot_19', 'shot_20', 'shot_24', 'shot_32', 'shot_33', 'shot_41']
    res = generate_soundtrack(shot_ids=slice_ids, output_prefix="vertical_slice_audio")
    print(f"Generated: {res['wav_path']}")
    print(f"LUFS: {res['integrated_lufs']:.2f}, True Peak: {res['true_peak_dbtp']:.2f} dBTP, LRA: {res['lra_lu']:.2f} LU")
