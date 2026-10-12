# The Long Climb: 2:45 Storyboard & Audio Cue Sheet (v2.0)

**Film Specifications**:
- **Duration**: Exactly **2:45 (165.00 seconds)**
- **Frame Rate**: **60 fps** (9,900 frames)
- **Resolution**: **1080 x 1920** (9:16 Vertical)
- **Chapters**: 12 Chapters (Ch 00 Hook + Ch 01–11) | **Total Shots**: 46 Shots (30 MUST, 16 NICE)
- **Teaser Cut**: 10 Marked Shots = **39.15s** (Target: 30–45s)
- **Visual Identity**: Warm ochre character with hair tuft (#DCA842), violet inner voice cloud (#6A2C91), high-contrast teal-slate scarf (#264E5A) with ivory center stripe (#F0E6D2), clean WEEK counter.
- **Rules Followed**: 100% original script, music, character art, and audio design. Zero copyright assets.

---

## Story Architecture & Throughline

```mermaid
flowchart TD
    C0["Ch 0: The Hook (0-3s)<br>Underpass Storm | W0 | MUST | Teaser<br>'I almost stopped right here.'"] --> C1["Ch 1: The Mountain Sketch (3-18s)<br>Attic Desk | W1-2<br>Sketches mountain contour"]
    C1 --> C2["Ch 2: The Cold Commute (18-33s)<br>City Rain Alley | W4-6<br>'I froze in the morning cold.'"]
    C2 --> C3["Ch 3: The Archive Montage (33-46.5s)<br>Library Drafting | W8-13<br>'My days turned into months.'"]
    C3 --> C4["Ch 4: The Creeping Fog (46.5-60s)<br>Riverside Fog | W16-21<br>'Doubt whispered in my ear.'"]
    C4 --> C5["Ch 5: Defeat & Ruined Plans (60-78s)<br>Underpass Puddle | W24-28 | MUST | Teaser<br>Plan pages soaked & scarf dropped"]
    C5 --> C6["Ch 6: Resurgence & Redraw (78-91.5s)<br>Attic Gray Dawn | W30-35 | MUST | Teaser<br>Recovers plan, re-ties scarf, stands"]
    C6 --> C7["Ch 7: Forge of the Ice Axe (91.5-106.5s)<br>Workshop Forge | W37-41<br>Forges ice axe, departs into snow"]
    C7 --> C8["Ch 8: Blizzard & Second Setback (106.5-121.5s)<br>Ice Slope | W43-46 | MUST | Teaser<br>Slip on ice, axe pick arrests fall!"]
    C8 --> C9["Ch 9: High Ridge Ascent (121.5-136.5s)<br>Knife-Edge Twilight | W48-50<br>'I walked above the clouds.'"]
    C9 --> C10["Ch 10: Summit Breakthrough (136.5-151.5s)<br>Summit Golden Dawn | W51-52 | MUST | Teaser<br>Plants axe, High-V victory, cloud dissolves"]
    C10 --> C11["Ch 11: The Golden Quiet (151.5-165s)<br>Peak Sunrise Horizon | W52<br>'Now I can finally breathe.'"]
```

---

## Canonical Rig Props & Body Parts
1. `stylus`: Thin ink drafting pen with tapered nib.
2. `plan_pages`: Parchment sheets with sketched mountain contours, notes, and route diagrams.
3. `calendar`: Wall-mounted monthly tear-sheet calendar with bold WEEK counter digits.
4. `mallet`: Wooden/iron artisan mallet with squared head and turned handle.
5. `anvil`: Horn-and-block blacksmith anvil on timber log stump.
6. `bellows`: Handheld wooden leather forge bellows with iron nozzle.
7. `ice_axe`: Forged steel mountaineering piolet with curved adze, serrated pick, wooden/steel shaft, and wrist leash.
8. `boots`: High-ankle mountaineering boots with tread sole and protective toe cap.
9. `gloves`: Durable cold-weather finger mitts/gloves.
10. `hands`: Minimalist rounded ochre hands with distinct thumb/fingers.
11. `scarf`: High-contrast teal-slate (#264E5A) double-tail ribbon scarf with ivory center stripe (#F0E6D2).

---

## Harmonic Progression & Chord Plan
- **Tempo Map**: Chapters 0–6 @ 80 BPM (beat = 0.75s) $\to$ Chapters 7–10 @ 100 BPM (beat = 0.60s) $\to$ Chapter 11 @ 80 BPM (beat = 0.75s). All shot transitions snap to exact beat boundaries.
- **Harmonic Journey**:
  - `Ch 00`: `Cm` – `Fm/C` – `Cm` (Dark, heavy flash-forward hook).
  - `Ch 01`: `Cm` – `Ab` – `Eb` – `Bb/D` (Melancholy aspiration; piano intro).
  - `Ch 02`: `Cm` – `Gm` – `Ab` – `Bb` (Cold solitary commute; cello drone ostinato).
  - `Ch 03`: `Bb` – `F` – `Gm` – `Eb` (Steadfast study pulse; plucked strings & clock).
  - `Ch 04`: `Gm` – `Eb` – `Cm` – `D7b9` (Creeping doubt tension; string tremolo).
  - `Ch 05`: `Cm(add9)` crash $\to$ 64.0s mid-body impact (80–200 Hz + transient + sub) $\to$ 1.8s near-silence heartbeat $\to$ low C pedal point.
  - `Ch 06`: `Am` – `F` – `C` – `G` (Dawn resurgence; fragile warm Rhodes chords in C major).
  - `Ch 07`: `A7` pivot modulation into **D minor** (`Dm` – `Bb` – `C` – `Dm` – `A7` @ 100 BPM). Driving forge rhythm with 5.0 dB mallet sidechain ducking.
  - `Ch 08`: `Dm` – `Gm` – `Bb` – `A7sus4` $\to$ dissonance on slip $\to$ `Dm` recovery.
  - `Ch 09`: Modal lift `Dm` – `Bb` – `F` – `G` (IV $\to$ V launchpad preparing C major climax).
  - `Ch 10`: Triumphant C major (`C` – `G/B` – `Am` – `F` $\to$ `C(add9)` / `Cmaj7` peak explosion with piano + strings pad + cello + soft bass + driving percussion).
  - `Ch 11`: Pure C major resolution (`C` – `Fmaj7` – `C`) with acoustic piano decay into peaceful silence at 165.0s.

---

## Complete Shot List Table (46 Shots, 165.0s)

| Shot ID | Start - End (s) | Dur (s) | Tier | Teaser | Location | Props | Polyline Ground $y(x)$ | On-Screen Caption |
| :--- | :---: | :---: | :---: | :---: | :--- | :--- | :--- | :--- |
| **shot_00** | 0.0 – 3.0 | 3.0 | **MUST** | **YES** | `metro_underpass_rain` | `boots`, `scarf` | `[[0, 1420], [1080, 1420]]` | *"I almost stopped right here."* |
| **shot_01** | 3.0 – 7.5 | 4.5 | **MUST** | **YES** | `attic_desk_night` | `stylus`, `plan_pages`, `scarf`, `hands` | `[[0, 1420], [1080, 1420]]` | *"I decided to start."* |
| **shot_02** | 7.5 – 11.25 | 3.75 | NICE | NO | `attic_desk_night` | `stylus`, `plan_pages`, `hands` | `[[0, 1420], [1080, 1420]]` | *(None)* |
| **shot_03** | 11.25 – 14.25 | 3.0 | **MUST** | **YES** | `insert_mountain_sketch` | `stylus`, `plan_pages`, `hands` | `[[0, 1600], [1080, 1600]]` | *"I drew where I was going."* |
| **shot_04** | 14.25 – 18.0 | 3.75 | NICE | NO | `attic_desk_night` | `scarf`, `plan_pages` | `[[0, 1420], [1080, 1420]]` | *(None)* |
| **shot_05** | 18.0 – 22.5 | 4.5 | **MUST** | NO | `city_alley_rain` | `boots`, `scarf`, `plan_pages` | `[[0, 1380], [1080, 1380]]` | *"I froze in the morning cold."* |
| **shot_06** | 22.5 – 26.25 | 3.75 | NICE | NO | `city_alley_rain` | `boots`, `scarf` | `[[0, 1380], [1080, 1380]]` | *(None)* |
| **shot_07** | 26.25 – 29.25 | 3.0 | **MUST** | NO | `insert_footstep_puddle` | `boots` | `[[0, 1500], [1080, 1500]]` | *"I walked alone."* |
| **shot_08** | 29.25 – 33.0 | 3.75 | NICE | NO | `city_alley_rain` | `boots`, `scarf` | `[[0, 1380], [1080, 1380]]` | *(None)* |
| **shot_09** | 33.0 – 36.75 | 3.75 | **MUST** | NO | `archive_library_sun` | `plan_pages`, `hands`, `stylus` | `[[0, 1420], [1080, 1420]]` | *"I studied while others slept."* |
| **shot_10** | 36.75 – 39.0 | 2.25 | NICE | NO | `archive_library_sun` | `stylus`, `plan_pages`, `hands` | `[[0, 1420], [1080, 1420]]` | *(None)* |
| **shot_11** | 39.0 – 40.5 | 1.5 | **MUST** | NO | `insert_calendar_flip` | `calendar` | `[[0, 1500], [1080, 1500]]` | *"My days turned into months."* |
| **shot_12** | 40.5 – 42.0 | 1.5 | NICE | NO | `insert_mountain_sketch` | `plan_pages`, `hands` | `[[0, 1600], [1080, 1600]]` | *(None)* |
| **shot_13** | 42.0 – 46.5 | 4.5 | **MUST** | NO | `archive_library_sun` | `plan_pages`, `scarf` | `[[0, 1420], [1080, 1420]]` | *(None)* |
| **shot_14** | 46.5 – 51.0 | 4.5 | **MUST** | NO | `riverside_autumn_fog` | `boots`, `scarf`, `plan_pages` | `[[0, 1360], [1080, 1360]]` | *"My progress felt completely invisible."* |
| **shot_15** | 51.0 – 54.75 | 3.75 | NICE | NO | `riverside_autumn_fog` | `boots`, `scarf` | `[[0, 1360], [1080, 1360]]` | *(None)* |
| **shot_16** | 54.75 – 57.0 | 2.25 | **MUST** | NO | `insert_scarf_wind` | `scarf` | `[[0, 1500], [1080, 1500]]` | *"Doubt whispered in my ear."* |
| **shot_17** | 57.0 – 60.0 | 3.0 | NICE | NO | `riverside_autumn_fog` | `scarf` | `[[0, 1360], [1080, 1360]]` | *(None)* |
| **shot_18** | 60.0 – 63.75 | 3.75 | **MUST** | **YES** | `metro_underpass_rain` | `plan_pages`, `boots`, `scarf` | `[[0, 1420], [1080, 1420]]` | *"The rain ruined my plans."* |
| **shot_19** | 63.75 – 66.75 | 3.0 | **MUST** | **YES** | `insert_drop_plan_pages` | `plan_pages`, `scarf`, `boots` | `[[0, 1500], [1080, 1500]]` | *(None)* |
| **shot_20** | 66.75 – 73.5 | 6.75 | **MUST** | **YES** | `metro_underpass_rain` | `boots` | `[[0, 1420], [1080, 1420]]` | *"I thought I was finished."* |
| **shot_21** | 73.5 – 78.0 | 4.5 | NICE | NO | `metro_underpass_rain` | `boots` | `[[0, 1420], [1080, 1420]]` | *(None)* |
| **shot_22** | 78.0 – 81.75 | 3.75 | **MUST** | NO | `attic_room_gray_dawn` | *(None)* | `[[0, 1420], [1080, 1420]]` | *"I stayed down for days."* |
| **shot_23** | 81.75 – 84.75 | 3.0 | **MUST** | NO | `attic_room_gray_dawn` | `plan_pages`, `hands` | `[[0, 1420], [1080, 1420]]` | *"Until I found my plan."* |
| **shot_24** | 84.75 – 87.75 | 3.0 | **MUST** | **YES** | `insert_tying_scarf` | `scarf`, `hands` | `[[0, 1500], [1080, 1500]]` | *"Then I tied my scarf."* |
| **shot_25** | 87.75 – 91.5 | 3.75 | **MUST** | **YES** | `attic_room_gray_dawn` | `scarf`, `boots` | `[[0, 1420], [1080, 1420]]` | *(None)* |
| **shot_26** | 91.5 – 95.1 | 3.6 | **MUST** | NO | `workshop_forge_ember` | `mallet`, `anvil`, `ice_axe`, `gloves`, `scarf` | `[[0, 1420], [1080, 1420]]` | *"I hammered through the doubt."* |
| **shot_27** | 95.1 – 96.9 | 1.8 | NICE | NO | `workshop_forge_ember` | `bellows`, `gloves` | `[[0, 1420], [1080, 1420]]` | *(None)* |
| **shot_28** | 96.9 – 98.7 | 1.8 | NICE | NO | `insert_mallet_spark` | `mallet`, `anvil`, `ice_axe` | `[[0, 1500], [1080, 1500]]` | *(None)* |
| **shot_29** | 98.7 – 102.3 | 3.6 | **MUST** | NO | `insert_ice_axe_quench` | `ice_axe`, `gloves` | `[[0, 1500], [1080, 1500]]` | *(None)* |
| **shot_30** | 102.3 – 106.5 | 4.2 | **MUST** | NO | `workshop_forge_ember` | `ice_axe`, `scarf`, `boots`, `gloves` | `[[0, 1420], [1080, 1420]]` | *"I packed what I built."* |
| **shot_31** | 106.5 – 110.1 | 3.6 | **MUST** | NO | `mountain_ice_blizzard` | `ice_axe`, `boots`, `scarf`, `gloves` | `[[0, 1540], [400, 1440], [800, 1320], [1080, 1220]]` | *"The mountain tested me again."* |
| **shot_32** | 110.1 – 113.1 | 3.0 | **MUST** | **YES** | `mountain_ice_blizzard` | `ice_axe`, `boots`, `scarf`, `gloves` | `[[0, 1540], [400, 1440], [800, 1320], [1080, 1220]]` | *"My ice axe held firm."* |
| **shot_33** | 113.1 – 116.7 | 3.6 | **MUST** | NO | `insert_ice_axe_arrest` | `ice_axe`, `gloves` | `[[0, 1400], [1080, 1400]]` | *(None)* |
| **shot_34** | 116.7 – 121.5 | 4.8 | NICE | NO | `mountain_ice_blizzard` | `ice_axe`, `boots`, `scarf`, `gloves` | `[[0, 1540], [400, 1440], [800, 1320], [1080, 1220]]` | *(None)* |
| **shot_35** | 121.5 – 125.7 | 4.2 | **MUST** | NO | `mountain_cliffs_twilight` | `ice_axe`, `boots`, `scarf`, `gloves` | `[[0, 1400], [540, 1340], [1080, 1370]]` | *"I walked above the clouds."* |
| **shot_36** | 125.7 – 129.3 | 3.6 | NICE | NO | `mountain_cliffs_twilight` | `ice_axe`, `scarf` | `[[0, 1400], [540, 1340], [1080, 1370]]` | *(None)* |
| **shot_37** | 129.3 – 132.3 | 3.0 | **MUST** | NO | `insert_scarf_whip_gale` | `scarf` | `[[0, 1500], [1080, 1500]]` | *(None)* |
| **shot_38** | 132.3 – 136.5 | 4.2 | NICE | NO | `mountain_cliffs_twilight` | `ice_axe`, `boots`, `scarf` | `[[0, 1400], [540, 1340], [1080, 1370]]` | *(None)* |
| **shot_39** | 136.5 – 140.1 | 3.6 | **MUST** | NO | `mountain_summit_golden_dawn` | `ice_axe`, `boots`, `scarf` | `[[0, 1360], [380, 1340], [540, 1320], [700, 1340], [1080, 1380]]` | *"I reached the highest peak."* |
| **shot_40** | 140.1 – 143.1 | 3.0 | NICE | NO | `mountain_summit_golden_dawn` | `scarf`, `boots` | `[[0, 1360], [380, 1340], [540, 1320], [700, 1340], [1080, 1380]]` | *(None)* |
| **shot_41** | 143.1 – 148.5 | 5.4 | **MUST** | **YES** | `mountain_summit_golden_dawn` | `scarf`, `boots` | `[[0, 1360], [380, 1340], [540, 1320], [700, 1340], [1080, 1380]]` | *"I watched the darkness fade."* |
| **shot_42** | 148.5 – 151.5 | 3.0 | NICE | NO | `mountain_summit_golden_dawn` | `scarf`, `boots` | `[[0, 1360], [380, 1340], [540, 1320], [700, 1340], [1080, 1380]]` | *(None)* |
| **shot_43** | 151.5 – 156.0 | 4.5 | **MUST** | NO | `mountain_summit_golden_dawn` | `scarf`, `boots` | `[[0, 1360], [380, 1340], [540, 1320], [700, 1340], [1080, 1380]]` | *"I survived my own doubt."* |
| **shot_44** | 156.0 – 160.5 | 4.5 | **MUST** | NO | `mountain_summit_golden_dawn` | `scarf`, `boots` | `[[0, 1360], [380, 1340], [540, 1320], [700, 1340], [1080, 1380]]` | *"Now I can finally breathe."* |
| **shot_45** | 160.5 – 165.0 | 4.5 | **MUST** | NO | `mountain_summit_golden_dawn` | `scarf`, `boots` | `[[0, 1360], [380, 1340], [540, 1320], [700, 1340], [1080, 1380]]` | *(None)* |
