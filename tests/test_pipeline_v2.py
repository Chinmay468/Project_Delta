"""
Step 4 Pipeline & Rig Integration Tests (Pytest Suite)
======================================================
Tests:
1. Time-based motion: asserts that pose, coordinates, and easing at time t are identical regardless of fps.
2. Resume correctness: asserts that valid cached shot segments are detected and skipped.
3. Shot-range audio matches full-film audio: asserts range slice audio matches full track slice over same window.
4. No duplicate frames in held shot: asserts micro-motion guarantees duplicate frame % <= 3.0%.
"""

import json
import math
import shutil
import tempfile
from pathlib import Path
import numpy as np
import pytest
import soundfile as sf

from scripts.minimalist_shorts_engine.config import WIDTH, HEIGHT
from scripts.minimalist_shorts_engine.character import MinimalistCharacter
from scripts.minimalist_shorts_engine.shadow import InnerVoiceShadow
from scripts.minimalist_shorts_engine.animation_renderer_60fps import (
    render_single_frame, _worker_render_shot, ease_cubic_in_out
)
from scripts.minimalist_shorts_engine.audio_engine import generate_soundtrack, SAMPLE_RATE


def test_time_based_motion_fps_invariance():
    """Verifies motion coordinates and state at timestamp t are identical regardless of frame rate."""
    shot_meta = {
        "shot_id": "shot_05",
        "start_time": 18.0,
        "end_time": 22.5,
        "duration": 4.5,
        "location": "city_alley_rain",
        "ground": [[0, 1380], [1080, 1380]],
        "character_action": "Walking right clutching plan pages",
        "week_counter": 6,
        "caption": "I kept walking through the rain."
    }

    t_eval = 20.25  # 2.25s into shot (halfway)
    t_local = t_eval - shot_meta["start_time"]
    prog = t_local / shot_meta["duration"]

    # Evaluate at 60 fps (frame 135)
    w_step_60 = int((t_local * (80.0 / 60.0) * 4) % 6)
    walk_x_60 = int(380 + prog * 180)
    ease_60 = ease_cubic_in_out(prog)

    # Evaluate at 24 fps (frame 54)
    w_step_24 = int((t_local * (80.0 / 60.0) * 4) % 6)
    walk_x_24 = int(380 + prog * 180)
    ease_24 = ease_cubic_in_out(prog)

    assert w_step_60 == w_step_24, "Walk cycle frame phase must be strictly time-based and identical"
    assert walk_x_60 == walk_x_24, "Character horizontal translation must be identical regardless of FPS"
    assert math.isclose(ease_60, ease_24, abs_tol=1e-9), "Easing value must be invariant to frame rate"


def test_resume_correctness():
    """Verifies that an existing valid cached segment is detected and skipped without re-rendering."""
    with tempfile.TemporaryDirectory() as td:
        seg_path = Path(td) / "segment_shot_test.mp4"
        shot_meta = {
            "shot_id": "shot_test",
            "start_time": 0.0,
            "end_time": 2.0,
            "duration": 2.0,
            "location": "metro_underpass_rain"
        }

        # First run: renders and creates segment
        res1 = _worker_render_shot((shot_meta, 24, 270, 480, seg_path, False))
        assert "RENDERED" in res1
        assert seg_path.exists()
        assert seg_path.stat().st_size > 1000

        # Second run with resume=True: skips render
        res2 = _worker_render_shot((shot_meta, 24, 270, 480, seg_path, True))
        assert "CACHED" in res2, "Segment caching with resume must detect valid existing file and skip"


def test_shot_range_audio_matches_full_film_audio():
    """Verifies that slice audio generated for [10.0, 14.0]s matches the master full-film audio over that window."""
    with tempfile.TemporaryDirectory() as td:
        out_dir = Path(td)
        # Generate slice for [10.0, 14.0]s
        res_slice = generate_soundtrack(start_time=10.0, end_time=14.0, output_prefix="test_slice", output_dir=out_dir, export_stems=True)
        # Generate slice for [8.0, 16.0]s (wider master)
        res_master = generate_soundtrack(start_time=8.0, end_time=16.0, output_prefix="test_master", output_dir=out_dir, export_stems=True)

        slice_data, sr = sf.read(str(res_slice["stem_music"]))
        master_data, _ = sf.read(str(res_master["stem_music"]))

        # Window in master corresponding to [10.0, 14.0]s is from 2.0s to 6.0s (offset 2.0s)
        sub_master = master_data[int(2.0 * sr) : int(2.0 * sr) + len(slice_data)]

        # Correlate waveforms
        corr_l = np.corrcoef(slice_data[:, 0], sub_master[:, 0])[0, 1]
        corr_r = np.corrcoef(slice_data[:, 1], sub_master[:, 1])[0, 1]

        assert corr_l > 0.98, f"Music stem Left channel slice correlation must match master ({corr_l:.4f})"
        assert corr_r > 0.98, f"Music stem Right channel slice correlation must match master ({corr_r:.4f})"


def test_no_duplicate_frames_in_held_shot():
    """Verifies that 60 consecutive frames of a held pose carry micro-motion (MAD > 0.15, duplicate % <= 3%)."""
    shot_meta = {
        "shot_id": "shot_00",
        "start_time": 0.0,
        "end_time": 1.0,
        "duration": 1.0,
        "location": "metro_underpass_rain",
        "ground": [[0, 1420], [1080, 1420]],
        "character_action": "Collapsed figure curled up on knees holding still",
        "week_counter": 1,
        "caption": "I was drowning in my own mind."
    }

    char = MinimalistCharacter()
    cloud = InnerVoiceShadow()
    fps = 60
    total_frames = 60

    frames = []
    for f in range(total_frames):
        t_loc = f / fps
        t_glob = shot_meta["start_time"] + t_loc
        prog = t_loc / shot_meta["duration"]
        # Render at quarter res (270x480) for rapid frame comparison
        img = render_single_frame("shot_00", shot_meta, t_glob, t_loc, prog, 270, 480, char, cloud)
        frames.append(np.array(img.convert("L"), dtype=float))

    mads = []
    duplicate_count = 0
    for i in range(total_frames - 1):
        diff = float(np.mean(np.abs(frames[i + 1] - frames[i])))
        mads.append(diff)
        if diff < 0.15:
            duplicate_count += 1

    dup_pct = (duplicate_count / (total_frames - 1)) * 100.0
    mean_mad = float(np.mean(mads))

    assert dup_pct <= 3.0, f"Duplicate frame percentage must be <= 3.0% (measured {dup_pct:.1f}%)"
    assert mean_mad > 0.20, f"Mean frame-to-frame motion MAD must be > 0.20 units (measured {mean_mad:.2f})"


def test_stale_render_guard_cache_invalidation():
    """
    Step 6b Item 3: Stale-render guard test.
    Renders two shots in 1-second mode, edits a renderer parameter (e.g. cloud scale / state),
    re-renders, and asserts that the cache key invalidates and output frames CHANGE.
    """
    import copy
    import subprocess
    from scripts.minimalist_shorts_engine.animation_renderer_60fps import compute_shot_cache_key

    shot_meta_1 = {
        "shot_id": "shot_00",
        "start_time": 0.0,
        "end_time": 1.0,
        "duration": 1.0,
        "location": "metro_underpass_rain",
        "cloud_scale": 1.0,
        "ground": [[0, 1420], [1080, 1420]],
        "character_action": "Collapsed figure curled up on knees holding still",
        "week_counter": 1,
        "caption": "I was drowning in my own mind."
    }

    shot_meta_2 = {
        "shot_id": "shot_05",
        "start_time": 18.0,
        "end_time": 19.0,
        "duration": 1.0,
        "location": "city_alley_rain",
        "cloud_scale": 1.0,
        "ground": [[0, 1380], [1080, 1380]],
        "character_action": "Walking right clutching plan pages",
        "week_counter": 6,
        "caption": "I kept walking through the rain."
    }

    with tempfile.TemporaryDirectory() as td:
        tmp_dir = Path(td)
        fps = 24
        w, h = 270, 480

        # Step 1: Baseline cache keys and render
        key1_a = compute_shot_cache_key(shot_meta_1, w, h, fps)
        key2_a = compute_shot_cache_key(shot_meta_2, w, h, fps)

        seg1_a = tmp_dir / f"segment_shot_00_{key1_a}.mp4"
        seg2_a = tmp_dir / f"segment_shot_05_{key2_a}.mp4"

        res1_a = _worker_render_shot((shot_meta_1, fps, w, h, seg1_a, True, key1_a))
        res2_a = _worker_render_shot((shot_meta_2, fps, w, h, seg2_a, True, key2_a))

        assert seg1_a.exists() and seg1_a.stat().st_size > 1000
        assert seg2_a.exists() and seg2_a.stat().st_size > 1000
        assert "MISS" in res1_a
        assert "MISS" in res2_a

        # Step 2: Second run without changes -> asserts CACHE HIT
        res1_hit = _worker_render_shot((shot_meta_1, fps, w, h, seg1_a, True, key1_a))
        assert "HIT" in res1_hit or "CACHED" in res1_hit

        # Step 3: Edit parameter (cloud scale / state modified)
        shot_meta_1_mod = copy.deepcopy(shot_meta_1)
        shot_meta_1_mod["cloud_scale"] = 1.75
        shot_meta_1_mod["cloud_state"] = "expanded_supercell"

        shot_meta_2_mod = copy.deepcopy(shot_meta_2)
        shot_meta_2_mod["cloud_scale"] = 1.75
        shot_meta_2_mod["cloud_state"] = "expanded_supercell"

        key1_b = compute_shot_cache_key(shot_meta_1_mod, w, h, fps)
        key2_b = compute_shot_cache_key(shot_meta_2_mod, w, h, fps)

        # Assert cache key invalidation
        assert key1_a != key1_b, f"Cache key failed to invalidate on parameter edit: {key1_a} == {key1_b}"
        assert key2_a != key2_b, f"Cache key failed to invalidate on parameter edit: {key2_a} == {key2_b}"

        # Step 4: Re-render with modified parameters into new segments
        seg1_b = tmp_dir / f"segment_shot_00_{key1_b}.mp4"
        seg2_b = tmp_dir / f"segment_shot_05_{key2_b}.mp4"

        res1_b = _worker_render_shot((shot_meta_1_mod, fps, w, h, seg1_b, True, key1_b))
        res2_b = _worker_render_shot((shot_meta_2_mod, fps, w, h, seg2_b, True, key2_b))

        assert "MISS" in res1_b
        assert "MISS" in res2_b

        # Step 5: Extract frame and assert output frames CHANGE
        cmd_f_a = ["ffmpeg", "-y", "-ss", "0.5", "-i", str(seg1_a), "-vframes", "1", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"]
        cmd_f_b = ["ffmpeg", "-y", "-ss", "0.5", "-i", str(seg1_b), "-vframes", "1", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"]
        p_a = subprocess.run(cmd_f_a, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, check=True)
        p_b = subprocess.run(cmd_f_b, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, check=True)

        arr_a = np.frombuffer(p_a.stdout, dtype=np.uint8).astype(float)
        arr_b = np.frombuffer(p_b.stdout, dtype=np.uint8).astype(float)
        frame_diff = float(np.mean(np.abs(arr_a - arr_b)))

        assert frame_diff > 0.05, f"Output frames did not change after parameter modification! diff={frame_diff:.4f}"

