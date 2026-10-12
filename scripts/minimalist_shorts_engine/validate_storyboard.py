#!/usr/bin/env python3
"""
validate_storyboard.py
Comprehensive validator for long_film_storyboard_cue_sheet.json (Step 1.1):
- Contiguous shots from 0.0 to 165.0s (no gaps, no overlaps)
- Beat boundary snapping based on chapter tempo_map
- Canonical props validation in props list & character_action text
- Whole-word first-person caption check ('I', 'my', 'me', 'myself')
- Caption word counts (< 8 words) and blocklist check
- Must / Nice tiers completeness
- Teaser cut duration in 30-45s range
- Polyline ground format: null & ground_irrelevant=True on insert_*, strictly increasing x on others
- Audio events density: >= 1.0 event/sec overall, max gap <= 2.5s, sorted by timestamp
- Impact at exactly 64.0s
"""

import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
JSON_PATH = REPO_ROOT / "data" / "long_film_storyboard_cue_sheet.json"
BLOCKLIST_PATH = REPO_ROOT / "assets" / "caption_blocklist.txt"


def validate_storyboard():
    errors = []

    if not JSON_PATH.exists():
        print(f"FAIL: {JSON_PATH} not found.")
        sys.exit(1)

    with open(JSON_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    target_runtime = data.get("target_runtime_seconds", 165.0)
    canonical_props = set(data.get("canonical_props", []))
    chapters = data.get("chapters", [])

    # Load blocklist
    blocklist = set()
    if BLOCKLIST_PATH.exists():
        with open(BLOCKLIST_PATH, "r", encoding="utf-8") as bf:
            for line in bf:
                clean = line.strip().lower()
                if clean and not clean.startswith("#"):
                    blocklist.add(clean)

    current_time = 0.0
    all_shots = []
    caption_count = 0
    teaser_duration = 0.0
    must_count = 0
    nice_count = 0
    all_audio_events = []
    chapter_stats = []

    forbidden_prop_synonyms = ["binder", "tome", "sheets", "paper", "parchment"]

    for ch_idx, ch in enumerate(chapters):
        ch_num = ch.get("chapter_num")
        ch_title = ch.get("title", "")
        ch_bpm = ch.get("bpm", 80)
        ch_dur = ch.get("duration", 0.0)
        beat_len = 60.0 / ch_bpm
        ch_events_count = 0

        for shot in ch.get("shots", []):
            s_id = shot.get("shot_id")
            s_start = shot.get("start_time")
            s_end = shot.get("end_time")
            s_dur = shot.get("duration")
            loc = shot.get("location", "")

            all_shots.append(shot)

            # Continuity
            if abs(s_start - current_time) > 0.001:
                errors.append(f"Shot {s_id} start_time ({s_start}) != current_time ({current_time})")

            if abs(s_dur - (s_end - s_start)) > 0.001:
                errors.append(f"Shot {s_id} duration ({s_dur}) != end - start ({s_end - s_start})")

            # Beat snap
            ch_start = ch.get("start_time", 0.0)
            rel_start = s_start - ch_start
            beat_start_mod = (rel_start / beat_len) - round(rel_start / beat_len)
            beat_dur_mod = (s_dur / beat_len) - round(s_dur / beat_len)

            if abs(beat_start_mod) > 0.005:
                errors.append(f"Shot {s_id} start ({s_start}s) is not on beat boundary of {ch_bpm} BPM (beat = {beat_len}s)")

            if abs(beat_dur_mod) > 0.005:
                errors.append(f"Shot {s_id} duration ({s_dur}s) is not on beat boundary of {ch_bpm} BPM")

            # Check props in props list
            shot_props = shot.get("props", [])
            for p in shot_props:
                if p not in canonical_props:
                    errors.append(f"Shot {s_id} uses unknown prop '{p}' not in canonical_props list")

            # Check action text for non-canonical prop words
            act_text = shot.get("character_action", "")
            for forbidden in forbidden_prop_synonyms:
                if re.search(r"\b" + forbidden + r"\b", act_text, re.IGNORECASE):
                    errors.append(f"Shot {s_id} character_action contains forbidden prop synonym '{forbidden}'")

            # Ground polyline
            is_insert = loc.startswith("insert_")
            ground = shot.get("ground")
            ground_irr = shot.get("ground_irrelevant", False)

            if is_insert:
                if ground is not None:
                    errors.append(f"Insert shot {s_id} must have ground=null, got: {ground}")
                if not ground_irr:
                    errors.append(f"Insert shot {s_id} must have ground_irrelevant=True")
            else:
                if ground_irr:
                    errors.append(f"Non-insert shot {s_id} cannot have ground_irrelevant=True")
                if not isinstance(ground, list) or len(ground) < 2:
                    errors.append(f"Non-insert shot {s_id} requires polyline with >= 2 points")
                else:
                    # Check strictly increasing x
                    for pt_idx in range(len(ground) - 1):
                        if ground[pt_idx+1][0] <= ground[pt_idx][0]:
                            errors.append(f"Shot {s_id} ground x coordinates not strictly increasing: {ground}")

            # Tier & Teaser
            tier = shot.get("tier")
            if tier == "MUST":
                must_count += 1
            elif tier == "NICE":
                nice_count += 1
            else:
                errors.append(f"Shot {s_id} invalid tier: '{tier}'")

            if shot.get("teaser", False):
                teaser_duration += s_dur

            # Captions
            cap = shot.get("caption")
            if cap:
                caption_count += 1
                words = cap.strip().split()
                if len(words) >= 8:
                    errors.append(f"Shot {s_id} caption too long ({len(words)} words >= 8): '{cap}'")

                # Whole-word first-person regex check
                if not re.search(r"\b(i|my|me|myself)\b", cap, re.IGNORECASE):
                    errors.append(f"Shot {s_id} caption does not contain whole-word first-person token (I/my/me/myself): '{cap}'")

                # Blocklist
                cap_lower = cap.lower()
                for blocked in blocklist:
                    if blocked in cap_lower:
                        errors.append(f"Shot {s_id} caption contains blocklisted phrase '{blocked}': '{cap}'")

            # Audio events
            prev_t = -1.0
            for ev in shot.get("audio_events", []):
                ev_t = ev.get("t")
                ev_type = ev.get("type")
                ev_asset = ev.get("asset")

                if ev_t is None or ev_t < s_start - 0.01 or ev_t > s_end + 0.01:
                    errors.append(f"Shot {s_id} audio event '{ev_asset}' timestamp {ev_t} outside shot [{s_start}, {s_end}]")

                if ev_t < prev_t - 0.001:
                    errors.append(f"Shot {s_id} audio events not sorted by timestamp ({prev_t} > {ev_t})")
                prev_t = ev_t

                valid_types = {"music_cue", "ambience", "foley", "whoosh", "riser", "impact", "silence"}
                if ev_type not in valid_types:
                    errors.append(f"Shot {s_id} audio event invalid type '{ev_type}'")

                all_audio_events.append(ev)
                ch_events_count += 1

            # Check 64.0s impact
            if s_id == "shot_19":
                impacts = [ev for ev in shot.get("audio_events", []) if ev.get("type") == "impact"]
                if not any(abs(ev.get("t", 0.0) - 64.0) < 0.001 for ev in impacts):
                    errors.append(f"Shot {s_id} impact must be at exactly 64.0s")

            current_time = s_end

        eps = ch_events_count / float(max(0.1, ch_dur))
        chapter_stats.append({
            "ch_num": ch_num,
            "title": ch_title,
            "dur": ch_dur,
            "events": ch_events_count,
            "eps": round(eps, 2)
        })

    # Total duration check
    if abs(current_time - target_runtime) > 0.001:
        errors.append(f"Film duration ({current_time}s) != target runtime ({target_runtime}s)")

    # Teaser duration check (30 - 45s)
    if teaser_duration < 30.0 or teaser_duration > 45.0:
        errors.append(f"Teaser cut duration ({teaser_duration:.2f}s) outside target [30.0s, 45.0s]")

    # Caption count check (20 - 25)
    if caption_count < 20 or caption_count > 25:
        errors.append(f"Caption count ({caption_count}) outside target [20, 25]")

    # Audio density checks
    all_audio_events.sort(key=lambda x: x["t"])
    total_events = len(all_audio_events)
    overall_eps = total_events / float(target_runtime)

    if overall_eps < 1.0:
        errors.append(f"Overall audio density ({overall_eps:.2f} events/s) < 1.0 target (total events: {total_events})")

    # Max gap between audio events
    max_gap = 0.0
    gap_loc = (0.0, 0.0)
    for i in range(len(all_audio_events) - 1):
        gap = all_audio_events[i+1]["t"] - all_audio_events[i]["t"]
        if gap > max_gap:
            max_gap = gap
            gap_loc = (all_audio_events[i]["t"], all_audio_events[i+1]["t"])

    if max_gap > 2.5:
        errors.append(f"Max gap between audio events ({max_gap:.2f}s between {gap_loc[0]}s and {gap_loc[1]}s) exceeds 2.5s limit")

    # Print results
    print("=" * 65)
    print("STORYBOARD V2.1 VALIDATION REPORT")
    print("=" * 65)
    if errors:
        print("RESULT: FAIL")
        for err in errors:
            print(f"  - [ERROR] {err}")
        return False

    print("RESULT: PASS")
    print(f"  - Runtime:          {current_time:.2f}s / {target_runtime:.1f}s")
    print(f"  - Total Shots:      {len(all_shots)} (MUST: {must_count}, NICE: {nice_count})")
    print(f"  - Teaser Cut:       {teaser_duration:.2f}s (Target: 30-45s)")
    print(f"  - Captions:         {caption_count} (Target: 20-25)")
    print(f"  - Total Audio Events:{total_events} ({overall_eps:.2f} events/s)")
    print(f"  - Max Event Gap:    {max_gap:.2f}s (Limit <= 2.5s)")
    print("-" * 65)
    print("CHAPTER AUDIO EVENT DENSITY TABLE:")
    print(f" {'Ch':3s} | {'Title':28s} | {'Dur (s)':7s} | {'Events':6s} | {'Events/s':8s}")
    print("-" * 65)
    for cs in chapter_stats:
        print(f" {cs['ch_num']:2d}  | {cs['title']:28s} | {cs['dur']:7.1f} | {cs['events']:6d} | {cs['eps']:8.2f}")
    print("=" * 65)
    return True


if __name__ == "__main__":
    success = validate_storyboard()
    sys.exit(0 if success else 1)
