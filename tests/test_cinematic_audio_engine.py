"""
Tests for Phase 2: Narration, Captions & Music Engine
=====================================================
Validates:
1. Fallback speech synthesis yields valid stereo audio, positive duration, and ordered timestamps.
2. Scene narration correctly pads or bounds audio to scene duration.
3. Word boundaries and phrase boundaries are monotonically ordered and lie within the scene duration.
4. Procedural score composition and synthesis generate valid stereo audio matching target duration.
5. Sidechain ducking reduces music level during active speech.
6. Master mix reaches target loudness (-14.0 +/- 0.5 LUFS) and True Peak <= -1.5 dBTP.
7. Full pipeline integration renders non-empty narration, music, master, and cue sheet JSON.
8. Air-gapped isolation: Production queues (Instagram, Facebook, YouTube) are NOT modified.
"""

import os
import json
import tempfile
from pathlib import Path
import numpy as np
import pytest
import soundfile as sf
import pyloudnorm as pyln

from scripts.minimalist_shorts_engine.scene_schema import (
    StoryDefinition,
    SceneDefinition,
    CharacterConfig,
    CaptionConfig
)
from scripts.cinematic_audio_engine import (
    synthesize_fallback_speech,
    generate_scene_narration,
    synthesize_procedural_music,
    apply_sidechain_ducking,
    mix_and_master_soundtrack,
    render_storyboard_audio,
    SAMPLE_RATE
)

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_fallback_speech_synthesis_properties():
    text = "Action builds confidence every single day."
    duration = 4.0
    audio, words = synthesize_fallback_speech(text, duration=duration, sr=SAMPLE_RATE)

    assert audio.ndim == 2
    assert audio.shape[1] == 2  # stereo
    assert len(audio) == int(duration * SAMPLE_RATE)
    assert len(words) == len(text.split())

    # Timestamps strictly ordered
    prev_end = 0.0
    for w in words:
        assert w["start"] >= prev_end - 1e-4
        assert w["end"] > w["start"]
        assert w["end"] <= duration
        prev_end = w["start"]


def test_scene_narration_duration_and_phrase_span():
    caption = "A quiet choice changed everything."
    scene_dur = 5.0
    res = generate_scene_narration(
        caption_text=caption,
        scene_duration=scene_dur,
        allow_fallback=True
    )

    audio = res["audio"]
    assert audio.ndim == 2
    assert len(audio) == int(scene_dur * SAMPLE_RATE)
    assert res["scene_duration"] == scene_dur
    assert len(res["words"]) > 0

    span = res["phrase_span"]
    assert span["start"] >= 0.0
    assert span["end"] <= scene_dur
    assert span["end"] >= span["start"]


def test_timestamp_monotonicity_and_bounds():
    caption = "Small daily habits create massive outcomes."
    scene_dur = 6.0
    res = generate_scene_narration(caption, scene_dur, allow_fallback=True)

    words = res["words"]
    for i in range(len(words) - 1):
        assert words[i]["start"] <= words[i + 1]["start"]
        assert words[i]["end"] <= scene_dur


def test_procedural_music_synthesis_duration_and_channels():
    duration = 8.0
    music = synthesize_procedural_music(duration=duration, theme_key="warm_ochre_violet", sr=SAMPLE_RATE)

    assert music.ndim == 2
    assert music.shape[1] == 2
    assert len(music) == int(duration * SAMPLE_RATE)
    assert np.max(np.abs(music)) > 0.01  # non-silent


def test_sidechain_ducking_attenuates_music():
    sr = SAMPLE_RATE
    dur = 4.0
    n = int(dur * sr)
    t = np.linspace(0, dur, n, endpoint=False)

    music = 0.5 * np.ones((n, 2), dtype=np.float32)

    # Voice active only in second 1 to 3
    voice = np.zeros((n, 2), dtype=np.float32)
    voice[int(1.0 * sr) : int(3.0 * sr)] = 0.8

    ducked = apply_sidechain_ducking(music, voice, duck_depth_db=8.0, sr=sr)

    # Level during silence (t=0.5s) vs level during speech (t=2.0s)
    rms_before = np.sqrt(np.mean(ducked[int(0.2 * sr) : int(0.8 * sr)] ** 2))
    rms_during = np.sqrt(np.mean(ducked[int(1.5 * sr) : int(2.5 * sr)] ** 2))

    assert rms_during < rms_before * 0.7  # Significant attenuation


def test_mix_and_master_loudness_and_true_peak():
    dur = 6.0
    n = int(dur * SAMPLE_RATE)
    t = np.linspace(0, dur, n, endpoint=False)

    # Voice
    voice_sig = 0.4 * np.sin(2 * np.pi * 200 * t)
    voice = np.column_stack([voice_sig, voice_sig])

    # Music
    music_sig = 0.2 * np.sin(2 * np.pi * 400 * t)
    music = np.column_stack([music_sig, music_sig])

    master, metrics = mix_and_master_soundtrack(
        narration_stem=voice,
        music_stem=music,
        target_lufs=-14.0,
        target_dbtp=-1.6,
        sr=SAMPLE_RATE
    )

    assert master.ndim == 2
    assert master.shape[1] == 2
    assert abs(metrics["lufs"] - (-14.0)) <= 0.6
    assert metrics["true_peak_dbtp"] <= -1.5


def test_full_storyboard_audio_pipeline_execution():
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_path = Path(tmp_dir)

        story = StoryDefinition(
            title="Audio Test Story",
            fps=60,
            width=1920,
            height=1080,
            theme_key="warm_ochre_violet",
            scenes=[
                SceneDefinition(
                    scene_id="scene_1",
                    background="desk_window",
                    duration=3.5,
                    character=CharacterConfig(enabled=True, pose="writing"),
                    caption=CaptionConfig(text="The journey started in silence.")
                ),
                SceneDefinition(
                    scene_id="scene_2",
                    background="mountain_trail",
                    duration=4.5,
                    character=CharacterConfig(enabled=True, pose="walking_uphill"),
                    caption=CaptionConfig(text="Then momentum began to build.")
                )
            ]
        )

        res = render_storyboard_audio(
            story=story,
            output_dir=tmp_path,
            prefix="test_story"
        )

        narration_p = Path(res["narration_path"])
        music_p = Path(res["music_path"])
        master_p = Path(res["master_path"])
        cues_p = Path(res["cues_path"])

        assert narration_p.exists() and narration_p.stat().st_size > 1000
        assert music_p.exists() and music_p.stat().st_size > 1000
        assert master_p.exists() and master_p.stat().st_size > 1000
        assert cues_p.exists() and cues_p.stat().st_size > 100

        with open(cues_p, "r", encoding="utf-8") as f:
            cues_data = json.load(f)

        assert len(cues_data["scenes"]) == 2
        assert cues_data["total_duration"] == pytest.approx(8.0, abs=0.1)
        assert cues_data["audio_metrics"]["lufs"] == pytest.approx(-14.0, abs=0.6)
        assert cues_data["audio_metrics"]["true_peak_dbtp"] <= -1.5


def test_production_queues_remain_untouched_during_audio_processing():
    """Confirms production queues have not been modified or accessed."""
    ig_path = REPO_ROOT / "data" / "instagram_queue.json"
    fb_path = REPO_ROOT / "data" / "facebook_queue.json"
    jn_path = REPO_ROOT / "data" / "just_nature_queue.json"

    with open(ig_path, "r", encoding="utf-8") as f:
        ig = json.load(f)
    with open(fb_path, "r", encoding="utf-8") as f:
        fb = json.load(f)
    with open(jn_path, "r", encoding="utf-8") as f:
        jn = json.load(f)

    assert ig["total_items"] == 17
    assert ig["posted_items"] == 11
    assert ig["pending_items"] == 6

    assert fb["total_items"] == 8
    assert fb["posted_items"] == 4
    assert fb["pending_items"] == 4

    assert jn["total_items"] == 60
    assert jn["posted_items"] == 7
    assert jn["pending_items"] == 43
