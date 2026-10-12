# Asset & License Registry

This registry tracks the origin, copyright status, and commercial license for every external font, audio track, and asset used by the **Minimalist Animated Motivational Short Engine**.

---

## 1. Typography & Fonts

### Inter (Variable Font)
* **File Path**: `assets/fonts/Inter-Variable.ttf`
* **Author / Foundry**: Rasmus Andersson & Google Fonts Team
* **License**: SIL Open Font License, Version 1.1 (OFL-1.1)
* **Commercial Use Allowed**: Yes (100% Free & Open Source)
* **Source URL**: [https://github.com/google/fonts/tree/main/ofl/inter](https://github.com/google/fonts/tree/main/ofl/inter)
* **Usage**: On-screen motivational captions, "DAY N" counters, UI badges.

---

## 2. Procedural & Synthetic Assets (Zero External Dependencies)

### Digital Alarm Clock Display
* **Method**: 100% Procedural 7-Segment Vector Generator in Python (`text_utils.py`)
* **Author**: Original in-house procedural code.
* **License**: CC0 / In-House Original.

### 2D Vector Character & Silhouette Shadow
* **Method**: 100% Procedural geometric / parametric vector rendering via Pillow (`character.py`, `shadow.py`).
* **Author**: Original in-house character design.
* **License**: In-House Original.

### 5 Atmospheric Backgrounds
* **Method**: 100% Procedural gradient, lighting ray, and silhouette compositing (`backgrounds.py`).
* **Author**: Original in-house procedural scenery.
* **License**: In-House Original.

---

## 3. Audio & SoundFont Assets

### GeneralUser GS (v2.0.3)
* **File Path**: `assets/soundfonts/GeneralUser-GS.sf2`
* **Author**: S. Christian Collins
* **License**: GeneralUser GS License v2.0 (Permissive Free / Commercial Music Creation)
* **License Text**: "You may use GeneralUser GS without restriction for your own music creation, private or commercial. This SoundFont bank is provided to the community free of charge."
* **Commercial Use Allowed**: Yes (100% Free for music/video production)
* **Source URL**: [https://github.com/mrbumpy409/GeneralUser-GS](https://github.com/mrbumpy409/GeneralUser-GS)
* **Usage**: Programmatic MIDI instrumental synthesis (felt piano, cello, strings, acoustic bass, orchestral percussion).

### FluidSynth Software Synthesizer (v2.6.1)
* **File Path**: `tools/fluidsynth/fluidsynth-v2.6.1-win10-x64-cpp11/bin/fluidsynth.exe`
* **Author**: Peter Hanappe and the FluidSynth Development Team
* **License**: GNU Lesser General Public License, Version 2.1 (LGPL-2.1)
* **Commercial Use Allowed**: Yes
* **Source URL**: [https://github.com/FluidSynth/fluidsynth](https://github.com/FluidSynth/fluidsynth)
* **Usage**: Offline CLI rendering of programmatic MIDI tracks into 24-bit studio WAV audio.
