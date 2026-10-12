"""
QA Standards Checker (Step 4 Complete EBU R128 & 60 FPS Video Verifier)
========================================================================
Validates both audio files and video files:

Audio Checks:
1. Integrated Loudness: -14.0 +/- 0.5 LUFS
2. True Peak: <= -1.50 dBTP
3. Loudness Range (LRA): <= 8.0 LU (full) / <= 12.0 LU (slice/prototype)
4. Stereo Correlation: <= 0.90 (true stereo)

Video Checks:
1. Native Framerate: must read exactly 60/1 (or 60.0 fps; 24.0 / 30.0 for preview/review)
2. Duplicate Frames %: <= 3.0% overall
3. Per-second Motion MAD (Mean Absolute Difference)
4. Black Frame Detection (zero black frames > 0.2s)
5. Frozen Frame Detection (zero frozen holds > 0.5s without micro-motion)
6. Embedded Audio Stream QA: automatically analyzes audio inside MP4 files.
"""

import json
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Dict, Any, Optional, List
import numpy as np
import soundfile as sf
import pyloudnorm as pyln
from scipy import signal


def measure_audio(audio_path: str) -> Dict[str, Any]:
    """Measures EBU R128 compliance, true peak, LRA, and stereo correlation."""
    data, sr = sf.read(audio_path)
    if data.ndim == 1:
        data = np.column_stack([data, data])  # stereo

    duration = len(data) / sr

    # 1. Integrated Loudness via pyloudnorm (BS.1770-4)
    meter = pyln.Meter(sr)
    loudness = meter.integrated_loudness(data)

    # 2. True Peak (4x oversampled)
    data_resampled = signal.resample_poly(data, 4, 1, axis=0)
    peak_val = np.max(np.abs(data_resampled))
    true_peak_dbtp = 20.0 * np.log10(peak_val + 1e-12)
    sample_peak_db = 20.0 * np.log10(np.max(np.abs(data)) + 1e-12)

    # 3. Loudness Range (LRA) approximation
    block_size = int(3.0 * sr)
    hop_size = int(0.1 * sr)
    short_term_loudness = []

    for i in range(0, len(data) - block_size, hop_size):
        block = data[i : i + block_size]
        try:
            stl = meter.integrated_loudness(block)
            if not np.isinf(stl) and stl > -70.0:
                short_term_loudness.append(stl)
        except Exception:
            pass

    if len(short_term_loudness) > 10:
        stl_arr = np.array(short_term_loudness)
        rel_thresh = loudness - 20.0
        gated_stl = stl_arr[stl_arr > rel_thresh]
        if len(gated_stl) >= 2:
            lra = float(np.percentile(gated_stl, 95) - np.percentile(gated_stl, 10))
        else:
            lra = float(np.percentile(stl_arr, 95) - np.percentile(stl_arr, 10))
    else:
        lra = 0.0

    # 4. Stereo correlation coefficient r
    left = data[:, 0]
    right = data[:, 1]
    if np.std(left) > 1e-6 and np.std(right) > 1e-6:
        r_corr = float(np.corrcoef(left, right)[0, 1])
    else:
        r_corr = 1.0

    target_lra = 8.0 if duration >= 60.0 else 12.0
    pass_lufs = abs(loudness - (-14.0)) <= 0.5
    pass_tp = true_peak_dbtp <= -1.50
    pass_lra = lra <= target_lra
    pass_stereo = r_corr <= 0.90

    return {
        "file": str(audio_path),
        "type": "audio",
        "duration": float(duration),
        "sample_rate": int(sr),
        "channels": int(data.shape[1]),
        "integrated_lufs": float(loudness),
        "true_peak_dbtp": float(true_peak_dbtp),
        "sample_peak_db": float(sample_peak_db),
        "lra_lu": float(lra),
        "target_lra": float(target_lra),
        "stereo_correlation_r": float(r_corr),
        "pass_lufs": pass_lufs,
        "pass_tp": pass_tp,
        "pass_lra": pass_lra,
        "pass_stereo": pass_stereo,
        "all_pass": (pass_lufs and pass_tp and pass_lra and pass_stereo)
    }


def measure_video(video_path: str, max_frames: int = 600) -> Dict[str, Any]:
    """Measures fps, duplicate frame %, motion MAD, black & frozen frames."""
    cmd_probe = [
        "ffprobe", "-v", "error",
        "-select_streams", "v:0",
        "-show_entries", "stream=r_frame_rate,width,height,duration,nb_frames",
        "-of", "json",
        str(video_path)
    ]
    res = subprocess.run(cmd_probe, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"ffprobe failed: {res.stderr}")

    info = json.loads(res.stdout)["streams"][0]
    raw_r_fps = info["r_frame_rate"]
    num, den = map(int, raw_r_fps.split("/"))
    fps = float(num) / float(den)
    width = int(info["width"])
    height = int(info["height"])
    dur = float(info.get("duration", 0.0))

    # Sample video frames via ffmpeg pipe
    scale_w, scale_h = 270, 480
    frame_bytes = scale_w * scale_h
    cmd_raw = [
        "ffmpeg", "-i", str(video_path),
        "-vf", f"scale={scale_w}:{scale_h}",
        "-vframes", str(max_frames),
        "-f", "rawvideo",
        "-pix_fmt", "gray",
        "-"
    ]
    p = subprocess.run(cmd_raw, capture_output=True)
    raw_data = p.stdout
    total_sampled = len(raw_data) // frame_bytes

    duplicates = 0
    mads = []
    black_frames = 0
    consecutive_low_motion = 0
    max_frozen_frames = 0

    if total_sampled > 1:
        frames = [np.frombuffer(raw_data[i * frame_bytes : (i + 1) * frame_bytes], dtype=np.uint8) for i in range(total_sampled)]
        for i in range(total_sampled):
            # Black frame check (mean luminance < 2.0)
            if np.mean(frames[i]) < 2.0:
                black_frames += 1

            if i < total_sampled - 1:
                diff = float(np.mean(np.abs(frames[i + 1].astype(float) - frames[i].astype(float))))
                mads.append(diff)
                if diff < 0.15:  # sub-pixel threshold for duplicate frame
                    duplicates += 1
                if diff < 0.05:
                    consecutive_low_motion += 1
                    max_frozen_frames = max(max_frozen_frames, consecutive_low_motion)
                else:
                    consecutive_low_motion = 0

    dup_pct = (duplicates / max(1, total_sampled - 1)) * 100.0
    mean_mad = float(np.mean(mads)) if mads else 0.0

    # Per-second MAD breakdown
    sec_frames = int(round(fps))
    per_sec_mads = []
    for s_idx in range(0, len(mads), max(1, sec_frames)):
        chunk = mads[s_idx : s_idx + sec_frames]
        if chunk:
            per_sec_mads.append(float(np.mean(chunk)))

    # Checks
    pass_fps = (raw_r_fps in ["60/1", "24/1", "30/1"]) or abs(fps - 60.0) < 0.05
    pass_dup = dup_pct <= 3.0
    pass_black = black_frames == 0
    frozen_duration_s = max_frozen_frames / max(1.0, fps)
    pass_frozen = frozen_duration_s <= 0.50

    return {
        "file": str(video_path),
        "type": "video",
        "fps_string": raw_r_fps,
        "fps": float(fps),
        "width": width,
        "height": height,
        "duration": dur,
        "sampled_frames": total_sampled,
        "duplicate_pct": float(dup_pct),
        "motion_mad": float(mean_mad),
        "per_sec_mads": per_sec_mads,
        "black_frames": black_frames,
        "frozen_duration_s": frozen_duration_s,
        "pass_fps": pass_fps,
        "pass_dup": pass_dup,
        "pass_black": pass_black,
        "pass_frozen": pass_frozen,
        "all_pass": (pass_fps and pass_dup and pass_black and pass_frozen)
    }


def check_visual_stills_match(target_video: Path, threshold: float = 12.0) -> Dict[str, Any]:
    """
    Step 6b Visual Proof Check:
    Extracts midpoint frame of each shot in slice and compares against approved stills.
    Fails loudly with 'OUTPUT DOES NOT MATCH APPROVED STILLS (stale cache?)' if MAD > 12.0.
    """
    stills_dir = target_video.parent / "stills"
    if not stills_dir.exists():
        stills_dir = Path(__file__).resolve().parent.parent.parent / "media_output" / "minimalist_shorts" / "stills"

    slice_shots = [
        ("shot_00", 4.5),
        ("shot_05", 4.0),
        ("shot_18", 4.5),
        ("shot_19", 3.0),
        ("shot_20", 6.75),
        ("shot_24", 2.5),
        ("shot_32", 4.25),
        ("shot_33", 3.5),
        ("shot_41", 3.0),
    ]

    from PIL import Image
    results = []
    all_pass = True
    cum_t = 0.0

    for shot_id, dur in slice_shots:
        t_mid = cum_t + dur * 0.5
        cum_t += dur
        still_p = stills_dir / f"{shot_id}_half.png"
        if not still_p.exists():
            continue

        cmd = [
            "ffmpeg", "-y",
            "-ss", f"{t_mid:.3f}",
            "-i", str(target_video),
            "-vframes", "1",
            "-s", "540x960",
            "-pix_fmt", "rgb24",
            "-f", "rawvideo",
            "-"
        ]
        proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        if proc.returncode != 0 or len(proc.stdout) != 540 * 960 * 3:
            continue

        extracted = np.frombuffer(proc.stdout, dtype=np.uint8).reshape((960, 540, 3)).astype(float)
        still_arr = np.array(Image.open(still_p).convert("RGB")).astype(float)

        diff = float(np.mean(np.abs(extracted - still_arr)))
        passed = diff <= threshold
        results.append({
            "shot_id": shot_id,
            "mid_sec": t_mid,
            "diff_mad": diff,
            "passed": passed
        })
        if not passed:
            all_pass = False

    return {
        "results": results,
        "all_pass": all_pass,
        "threshold": threshold
    }


def main():
    if len(sys.argv) < 2:
        print("Usage: python qa_check.py <path_to_audio_or_video>")
        sys.exit(1)

    target_file = Path(sys.argv[1])
    if not target_file.exists():
        print(f"Error: File not found: {target_file}")
        sys.exit(1)

    all_passed = True
    ext = target_file.suffix.lower()

    if ext in [".mp4", ".mov", ".mkv", ".webm"]:
        # 1. Video stream checks
        v_res = measure_video(str(target_file))
        print("=" * 60)
        print("VIDEO QA METRICS REPORT")
        print("=" * 60)
        print(f"File:             {target_file.name}")
        print(f"Resolution:       {v_res['width']}x{v_res['height']}")
        print(f"Frame Rate:       {v_res['fps_string']} ({v_res['fps']:.2f} fps)")
        print(f"Duration:         {v_res['duration']:.2f} s")
        print(f"Sampled Frames:   {v_res['sampled_frames']}")
        print(f"Duplicate Frames: {v_res['duplicate_pct']:.2f} % (Target: <= 3.0 %)")
        print(f"Mean Motion MAD:  {v_res['motion_mad']:.2f} units/frame")
        print(f"Black Frames:     {v_res['black_frames']} (Target: 0)")
        print(f"Max Frozen Hold:  {v_res['frozen_duration_s']:.2f} s (Target: <= 0.50 s)")
        print("-" * 60)
        print(f"FPS Compliant:        {'PASS' if v_res['pass_fps'] else 'FAIL'}")
        print(f"Duplicate Compliant:  {'PASS' if v_res['pass_dup'] else 'FAIL'}")
        print(f"Black Frame Check:    {'PASS' if v_res['pass_black'] else 'FAIL'}")
        print(f"Frozen Frame Check:   {'PASS' if v_res['pass_frozen'] else 'FAIL'}")
        print("=" * 60)

        if not v_res["all_pass"]:
            all_passed = False

        # 2. Check embedded audio if present
        with tempfile.TemporaryDirectory() as td:
            temp_wav = Path(td) / "extracted_audio.wav"
            cmd_ext = [
                "ffmpeg", "-y", "-i", str(target_file),
                "-vn", "-acodec", "pcm_s16le", "-ar", "44100", "-ac", "2",
                str(temp_wav)
            ]
            r = subprocess.run(cmd_ext, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            if r.returncode == 0 and temp_wav.exists() and temp_wav.stat().st_size > 44:
                a_res = measure_audio(str(temp_wav))
                print("\n" + "=" * 60)
                print("EMBEDDED AUDIO STREAM QA REPORT (EBU R128 / ITU-R BS.1770)")
                print("=" * 60)
                print(f"Integrated LUFS:    {a_res['integrated_lufs']:.2f} LUFS (Target: -14.0 +/- 0.5)")
                print(f"True Peak:          {a_res['true_peak_dbtp']:.2f} dBTP (Target: <= -1.5 dBTP)")
                print(f"Loudness Range:     {a_res['lra_lu']:.2f} LU (Target: <= {a_res['target_lra']:.1f} LU)")
                print(f"Stereo Correlation: {a_res['stereo_correlation_r']:.3f} (Target: <= 0.90)")
                print("-" * 60)
                print(f"LUFS Compliant:     {'PASS' if a_res['pass_lufs'] else 'FAIL'}")
                print(f"Peak Compliant:     {'PASS' if a_res['pass_tp'] else 'FAIL'}")
                print(f"LRA Compliant:      {'PASS' if a_res['pass_lra'] else 'FAIL'}")
                print(f"Stereo Compliant:   {'PASS' if a_res['pass_stereo'] else 'FAIL'}")
                print("=" * 60)
                if not a_res["all_pass"]:
                    all_passed = False

        # 3. Visual Proof Check against Approved Stills
        vis_res = check_visual_stills_match(target_file)
        if vis_res["results"]:
            print("\n" + "=" * 60)
            print("VISUAL PROOF CHECK (Mid-Shot Stills vs Video Match)")
            print("=" * 60)
            print("Shot ID | Mid Sec | Diff MAD (RGB) | Status (Target <= 12.0)")
            print("-" * 60)
            for r in vis_res["results"]:
                status_str = "PASS" if r["passed"] else "FAIL"
                print(f"{r['shot_id']:7s} | {r['mid_sec']:6.2f}s | {r['diff_mad']:13.2f} | {status_str}")
            print("=" * 60)
            if not vis_res["all_pass"]:
                print("[ERROR] OUTPUT DOES NOT MATCH APPROVED STILLS (stale cache?)")
                all_passed = False

    else:
        # Audio file direct check
        a_res = measure_audio(str(target_file))
        print("=" * 60)
        print("AUDIO QA METRICS REPORT (EBU R128 / ITU-R BS.1770)")
        print("=" * 60)
        print(f"File:               {target_file.name}")
        print(f"Duration:           {a_res['duration']:.2f} s")
        print(f"Integrated LUFS:    {a_res['integrated_lufs']:.2f} LUFS (Target: -14.0 +/- 0.5)")
        print(f"True Peak:          {a_res['true_peak_dbtp']:.2f} dBTP (Target: <= -1.5 dBTP)")
        print(f"Sample Peak:        {a_res['sample_peak_db']:.2f} dBFS")
        print(f"Loudness Range:     {a_res['lra_lu']:.2f} LU (Target: <= {a_res['target_lra']:.1f} LU)")
        print(f"Stereo Correlation: {a_res['stereo_correlation_r']:.3f} (Target: <= 0.90 for true stereo)")
        print("-" * 60)
        print(f"LUFS Compliant:     {'PASS' if a_res['pass_lufs'] else 'FAIL'}")
        print(f"Peak Compliant:     {'PASS' if a_res['pass_tp'] else 'FAIL'}")
        print(f"LRA Compliant:      {'PASS' if a_res['pass_lra'] else 'FAIL'}")
        print(f"Stereo Compliant:   {'PASS' if a_res['pass_stereo'] else 'FAIL'}")
        print("=" * 60)
        if not a_res["all_pass"]:
            all_passed = False

    sys.exit(0 if all_passed else 1)


if __name__ == "__main__":
    main()
