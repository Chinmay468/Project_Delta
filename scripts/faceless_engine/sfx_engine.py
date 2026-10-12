"""
Sound Effects (SFX) Engine & Audio Enhancer
===========================================
Uses Freesound.org API to source and dynamically mix:
1. Cinematic Impact / Riser at second 0.0 (Hook Impact)
2. Fast Whooshes on every scene cut
3. Cash / Chime audio accents
"""

import json
import subprocess
from pathlib import Path
from typing import List, Optional
import requests
from .config import FREESOUND_API_KEY, SFX_DIR, TEMP_DIR, IS_KIDS


def _download_freesound_sample(query: str, target_filename: str, max_duration: float = 3.0) -> Optional[Path]:
    """Searches Freesound and downloads the highest rated HQ preview MP3."""
    target_path = SFX_DIR / target_filename
    if target_path.exists() and target_path.stat().st_size > 500:
        return target_path

    if not FREESOUND_API_KEY:
        return None

    try:
        url = (
            f"https://freesound.org/apiv2/search/text/?"
            f"query={requests.utils.quote(query)}"
            f"&token={FREESOUND_API_KEY}"
            f"&fields=id,name,previews,duration,num_downloads"
            f"&filter=duration:[0.2 TO {max_duration}]"
            f"&sort=rating_desc"
            f"&page_size=5"
        )
        resp = requests.get(url, timeout=12)
        if resp.status_code == 200:
            hits = resp.json().get("results", [])
            for h in hits:
                mp3_url = h.get("previews", {}).get("preview-hq-mp3")
                if mp3_url:
                    r = requests.get(mp3_url, timeout=20)
                    if r.status_code == 200:
                        with open(target_path, "wb") as f:
                            f.write(r.content)
                        print(f"[SFX] Downloaded '{target_filename}' from Freesound ({h.get('name')})")
                        return target_path
    except Exception as e:
        print(f"[SFX] Error downloading sound '{query}': {e}")
    return None


def ensure_core_sfx():
    """Pre-loads the essential sound design library."""
    if IS_KIDS:
        _download_freesound_sample("magic sparkle chime", "kids_chime.mp3", max_duration=2.5)
        _download_freesound_sample("cartoon pop bubble", "kids_pop.mp3", max_duration=1.0)
    else:
        _download_freesound_sample("cinematic boom impact", "hook_impact.mp3", max_duration=2.5)
        _download_freesound_sample("fast transition whoosh", "whoosh.mp3", max_duration=1.2)
        _download_freesound_sample("cash register cha ching", "cash_chime.mp3", max_duration=1.8)


def build_sfx_track(scene_durations: List[float], total_duration: float) -> Optional[Path]:
    """
    Builds a composite audio track with:
    - Sparkle / Impact at t = 0.0 (Hook)
    - Gentle whoosh / pop at each scene transition
    """
    ensure_core_sfx()

    if IS_KIDS:
        hook_sfx = SFX_DIR / "kids_chime.mp3"
        if not hook_sfx.exists():
            hook_sfx = SFX_DIR / "hook_impact.mp3"
        cut_sfx = SFX_DIR / "kids_pop.mp3"
        if not cut_sfx.exists():
            cut_sfx = SFX_DIR / "whoosh.mp3"
    else:
        hook_sfx = SFX_DIR / "hook_impact.mp3"
        cut_sfx = SFX_DIR / "whoosh.mp3"

    if not hook_sfx.exists() and not cut_sfx.exists():
        return None

    # Calculate transition timestamps
    transition_times = []
    accum = 0.0
    for d in scene_durations[:-1]:  # cuts between scenes
        accum += d
        transition_times.append(accum)

    output_sfx_path = TEMP_DIR / "composite_sfx.aac"

    # Assemble inputs and amix with adelay
    inputs = []
    filter_chains = []
    input_idx = 0

    # 1. Hook impact at 0.0s
    if hook_sfx.exists():
        inputs.extend(["-i", str(hook_sfx)])
        filter_chains.append(f"[{input_idx}:a]volume=0.35,adelay=0|0[a{input_idx}]")
        input_idx += 1

    # 2. Whooshes/pops at each scene cut
    if cut_sfx.exists():
        for t in transition_times:
            delay_ms = int(t * 1000)
            inputs.extend(["-i", str(cut_sfx)])
            filter_chains.append(f"[{input_idx}:a]volume=0.20,adelay={delay_ms}|{delay_ms}[a{input_idx}]")
            input_idx += 1

    if not filter_chains:
        return None

    mix_inputs = "".join(f"[a{i}]" for i in range(input_idx))
    filter_complex = f"{';'.join(filter_chains)};{mix_inputs}amix=inputs={input_idx}:duration=longest,volume=1.0[out_sfx]"

    cmd = [
        "ffmpeg", "-y", "-v", "error",
        *inputs,
        "-filter_complex", filter_complex,
        "-map", "[out_sfx]",
        "-t", f"{total_duration:.2f}",
        "-c:a", "aac",
        "-b:a", "192k",
        str(output_sfx_path)
    ]

    try:
        subprocess.run(cmd, check=True)
        print(f"[SFX] Created synchronized sound effects track: {output_sfx_path.name}")
        return output_sfx_path
    except Exception as e:
        print(f"[SFX] Error building composite SFX: {e}")
        return None
