#!/usr/bin/env python3
"""
patch_storyboard_v2.py
Applies Step 1.1 patch to data/long_film_storyboard_cue_sheet.json:
- Scarf color to #2FA7A0 with #F0E6D2 stripe
- Canonical prop names in character_action
- shot_22 props set to ['plan_pages', 'hands']
- insert_* shots have ground=null, ground_irrelevant=true
- Walking shots have footsteps at BPM cadence
- Total audio events >= 1.0 event/sec, max gap <= 2.5s
- Impact at 64.0s everywhere
- Distinct camera moves on shot_40 (slow orbit) and shot_42 (vertical crane boom)
"""

import json
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
JSON_PATH = REPO_ROOT / "data" / "long_film_storyboard_cue_sheet.json"

with open(JSON_PATH, "r", encoding="utf-8") as f:
    data = json.load(f)

# a) Scarf color
data["theme"]["scarf_color"] = "#2FA7A0"
data["theme"]["scarf_stripe_color"] = "#F0E6D2"

# Non-canonical prop replacements in character_action
replacements = {
    r"\bbinder\b": "plan_pages",
    r"\btome\b": "archive plan_pages",
    r"\bsheets\b": "pages of calendar",
    r"\bpaper\b": "plan_pages",
    r"\bparchment\b": "plan_pages"
}

walking_shots = {
    "shot_05": "boot_footstep_wet",
    "shot_08": "boot_footstep_wet",
    "shot_14": "gravel_footstep_slow",
    "shot_30": "snow_crunch_threshold",
    "shot_31": "blizzard_boot_crunch",
    "shot_35": "ridge_rock_step",
    "shot_36": "rhythmic_mountaineer_step",
    "shot_39": "summit_rock_step"
}

# Dedicated high-density texture events per shot to guarantee max gap <= 1.8s
texture_events = {
    "shot_00": [(1.6, "thunder_rumble_subtle"), (2.6, "wind_gust_underpass")],
    "shot_01": [(4.5, "stylus_scratch_paper"), (6.0, "chair_wood_creak")],
    "shot_02": [(8.7, "stylus_scratch_paper"), (10.0, "lamp_hum_warm")],
    "shot_03": [(12.5, "stylus_firm_stroke")],
    "shot_04": [(15.5, "cloth_drape_chair"), (17.0, "transition_whoosh_soft")],
    "shot_06": [(24.2, "gutter_water_drip"), (25.5, "cloth_coat_rustle")],
    "shot_07": [(27.5, "puddle_spray_droplets"), (28.5, "water_ripple_subtle")],
    "shot_09": [(35.5, "clock_pendulum_tick")],
    "shot_10": [(38.0, "rapid_pencil_scribble")],
    "shot_12": [(41.2, "paper_rustle_sharp")],
    "shot_13": [(43.5, "library_clock_pendulum"), (45.0, "cloth_sleeve_shift"), (46.0, "transition_whoosh_soft")],
    "shot_15": [(52.5, "river_water_lap"), (53.8, "leaf_scrape_gravel")],
    "shot_16": [(56.2, "cloth_whip_cold_wind")],
    "shot_17": [(57.8, "vignette_dark_swell"), (59.0, "wind_chill_gust")],
    "shot_18": [(61.0, "thunder_distant_rumble"), (62.8, "wind_storm_gust")],
    "shot_19": [(65.5, "puddle_seep_faint_drip")],
    "shot_21": [(74.5, "concrete_drip_echo"), (76.0, "storm_underpass_wind"), (77.2, "transition_whoosh_dark")],
    "shot_22": [(79.2, "linen_rustle_bed"), (80.8, "floor_wood_creak")],
    "shot_23": [(83.2, "paper_trace_finger")],
    "shot_24": [(86.2, "cloth_tie_tighten")],
    "shot_25": [(88.5, "floor_barefoot_step"), (90.2, "modulation_whoosh_to_forge")],
    "shot_27": [(96.0, "bellows_air_pump")],
    "shot_28": [(97.8, "spark_sizzle_metal")],
    "shot_29": [(100.0, "quench_steam_boil"), (101.5, "quench_water_hiss_steam")],
    "shot_32": [(111.5, "ice_axe_pick_rock_bite"), (112.5, "metal_rock_stress_groan")],
    "shot_33": [(114.5, "rock_crevice_crack"), (115.8, "breath_gasp_cold")],
    "shot_34": [(117.2, "boot_snow_plant"), (118.5, "body_strain_lift"), (119.8, "foothold_firm"), (121.0, "transition_whoosh_wind")],
    "shot_37": [(130.5, "scarf_gale_whip_fast"), (131.8, "wind_velocity_gust")],
    "shot_38": [(133.5, "mountain_gale_sweep"), (135.5, "timpani_crescendo_roll")],
    "shot_40": [(140.8, "cloth_arm_lift_rustle"), (142.2, "violet_dissolve_spark_chime")],
    "shot_41": [(144.5, "solar_flare_hum"), (146.0, "scarf_gale_whip_fast"), (147.5, "triumph_exhale_breath")],
    "shot_42": [(149.8, "sunbeam_chime_harmonic"), (150.8, "warm_thermal_updraft_wind")],
    "shot_43": [(153.0, "alpine_morning_gentle_breeze"), (154.5, "cloud_mist_drift_soft")],
    "shot_44": [(158.0, "distant_alpine_bird_chirp"), (159.5, "peaceful_exhale")],
    "shot_45": [(162.2, "piano_c_major_resolve"), (163.5, "final_c_major_pad_decay")]
}

for ch in data["chapters"]:
    bpm = ch["bpm"]
    beat = 60.0 / bpm
    for shot in ch["shots"]:
        s_id = shot["shot_id"]
        loc = shot["location"]

        # Text cleanup
        act = shot.get("character_action", "")
        for pat, repl in replacements.items():
            act = re.sub(pat, repl, act, flags=re.IGNORECASE)
        shot["character_action"] = act

        # shot_22 props
        if s_id == "shot_22":
            shot["props"] = ["plan_pages", "hands"]

        # Insert shots ground
        if loc.startswith("insert_"):
            shot["ground"] = None
            shot["ground_irrelevant"] = True
        else:
            shot["ground_irrelevant"] = False
            g = shot.get("ground", [])
            if g and len(g) >= 2:
                for idx in range(len(g) - 1):
                    if g[idx+1][0] <= g[idx][0]:
                        g[idx+1][0] = g[idx][0] + 100

        # Camera moves on 40 and 42
        if s_id == "shot_40":
            shot["camera_move"] = "Slow dynamic arc orbit around character (pan dx=40px, zoom 1.04 -> 1.08)"
        elif s_id == "shot_42":
            shot["camera_move"] = "Vertical crane boom upward following rising sunrays (pan dy=-30px)"

        # Defeat impact at 64.0s
        if s_id == "shot_19":
            for ev in shot["audio_events"]:
                if ev["type"] == "impact":
                    ev["t"] = 64.0
                elif ev["type"] == "silence":
                    ev["t"] = 64.2

        st = shot["start_time"]
        et = shot["end_time"]
        existing_t = {round(ev["t"], 2) for ev in shot["audio_events"]}

        # Footsteps for walking shots
        if s_id in walking_shots:
            asset_name = walking_shots[s_id]
            cur_step = st
            step_idx = 0
            while cur_step < et - 0.1:
                cur_step_r = round(cur_step, 2)
                if cur_step_r not in existing_t:
                    pan_val = -0.15 if (step_idx % 2 == 0) else 0.15
                    shot["audio_events"].append({
                        "t": cur_step_r,
                        "type": "foley",
                        "asset": asset_name,
                        "gain_db": -8.0,
                        "pan": pan_val
                    })
                    existing_t.add(cur_step_r)
                cur_step += beat
                step_idx += 1

        # Additional texture events
        if s_id in texture_events:
            for t_ev, asset_name in texture_events[s_id]:
                t_ev_r = round(t_ev, 2)
                if st <= t_ev_r <= et and t_ev_r not in existing_t:
                    ev_type = "whoosh" if "whoosh" in asset_name else ("music_cue" if "piano" in asset_name or "swell" in asset_name else "foley")
                    shot["audio_events"].append({
                        "t": t_ev_r,
                        "type": ev_type,
                        "asset": asset_name,
                        "gain_db": -8.0,
                        "pan": 0.0
                    })
                    existing_t.add(t_ev_r)

        # Forge hammering in shot_26
        if s_id == "shot_26":
            for t_hit in [92.1, 92.7, 93.3, 93.9, 94.5]:
                t_hit_r = round(t_hit, 2)
                if t_hit_r not in existing_t:
                    shot["audio_events"].append({
                        "t": t_hit_r,
                        "type": "foley",
                        "asset": "anvil_strike_bell_metal",
                        "gain_db": -4.0,
                        "pan": 0.0
                    })
                    existing_t.add(t_hit_r)

        # Held shot heartbeat pulses in shot_20
        if s_id == "shot_20":
            for t_pulse in [68.0, 69.5, 71.0, 72.5]:
                t_pulse_r = round(t_pulse, 2)
                if t_pulse_r not in existing_t:
                    shot["audio_events"].append({
                        "t": t_pulse_r,
                        "type": "foley",
                        "asset": "heartbeat_faint_pulse",
                        "gain_db": -16.0,
                        "pan": 0.0
                    })
                    existing_t.add(t_pulse_r)

        # Sort and deduplicate
        seen = set()
        deduped = []
        for ev in sorted(shot["audio_events"], key=lambda x: x["t"]):
            key = (round(ev["t"], 2), ev["asset"])
            if key not in seen:
                seen.add(key)
                deduped.append(ev)
        shot["audio_events"] = deduped

# Save updated JSON
with open(JSON_PATH, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2)

print("Updated long_film_storyboard_cue_sheet.json with high-density audio events.")
