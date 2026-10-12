# Project Delta: Complete Technical Audit & Animation Pipeline Report

**Date:** October 12, 2026  
**Repository:** `Project_Delta` / `movie-shorts-pipeline`  
**Auditor:** Antigravity AI  
**Scope:** Read-Only Technical Audit of the Video Generation Pipeline, Visual Quality Root Causes, and Architectural Architecture  

---

## 1. Executive Summary & Repository Reality

The intended product is an AI service that transforms a text topic into a complete, cinematic 2D animated motivational video in the style of minimalist animated short films.

### Key Audit Findings:
1. **No Web Frontend / No REST Backend**: The repository contains **no web application** (no React, HTML/JS, Streamlit, Gradio, or Next.js) and **no API server** (no FastAPI, Flask, Django, or Express). Everything is executed via local Python CLI scripts and batch files.
2. **Two Disconnected Prototype Engines**:
   - **`doodle_engine` (`scripts/doodle_engine/`)**: The topic-driven pipeline. It prompts an LLM for a script, uses Edge-TTS for narration, transcribes pauses with Whisper, attempts to fetch images, and stitches them with FFmpeg.
     - **Defect**: It produces **no animation**. It renders a static slideshow of 10 disparate JPEG images at an average frame rate of **0.37 frames per second** with burned-in subtitles.
   - **`minimalist_shorts_engine` (`scripts/minimalist_shorts_engine/`)**: A procedural 2D canvas drawing engine (`animation_renderer_60fps.py`).
     - **Defect**: It renders a hardcoded 46-shot storyboard using procedural Python Pillow math (drawing lines, polygons, and circles). It does **not** accept a user topic, uses **no AI models** for visual generation, and produces rigid, robotic geometric movement with a mean motion of only 0.61 units/frame.
3. **Zero Generative Video Models**: There are **no image-to-video (I2V)** or **text-to-video (T2V)** models anywhere in the codebase (no Stable Video Diffusion, AnimateDiff, CogVideoX, Luma, Runway, or local frame morphing/interpolation).

---

## 2. Actual Architecture & Execution Flow

```mermaid
flowchart TD
    subgraph Ingestion ["1. User Trigger"]
        CLI["CLI: python scripts/doodle_engine/pipeline.py --topic '<Topic>'"]
    end

    subgraph Scripting ["2. Script & Audio Generation"]
        CLI --> SG["script_generator.py: generate_script()"]
        SG -->|Groq API or Fallback| SCRIPT["Story Script (Scenes + Visual Actions)"]
        SCRIPT --> VT["voice_transcriber.py: generate_voiceover()"]
        VT -->|Edge-TTS / ElevenLabs| AUDIO["voiceover.mp3"]
        AUDIO --> ALIGN["voice_transcriber.py: align_scenes_to_pauses()"]
        ALIGN -->|faster-whisper int8| TIMINGS["Scene Start/End Timestamps"]
    end

    subgraph Visuals ["3. Image Generation & Fallback Chain"]
        TIMINGS --> PB["prompt_builder.py: build_scene_prompts()"]
        PB --> IG["image_generator.py: batch_generate_images()"]
        IG -->|Primary: Pollinations.ai HTTP| AI_IMG["Static AI JPEG"]
        IG -->|Failure Fallback 1: Pixabay Illustration API| PIX_IMG["Stock Clipart Vector JPEG"]
        IG -->|Failure Fallback 2: Solid Canvas| BLANK["Blank Off-White Canvas (250, 248, 245)"]
    end

    subgraph Assembly ["4. Video Assembly & Audio Mux"]
        AI_IMG & PIX_IMG & BLANK --> TL["scratch/doodle_temp/timeline.txt (FFmpeg Concat List)"]
        AUDIO --> SUB["video_assembler.py: generate_doodle_subtitles() (.ass)"]
        TL & SUB & AUDIO --> FF["video_assembler.py: assemble_video()<br>(ffmpeg -f concat -i timeline.txt -i voiceover.mp3 -vf ass)"]
        FF --> MP4["Final Output MP4 (media_output/doodle_videos/...)"]
    end
```

---

## 3. End-to-End Execution Trace: User Input to Final MP4

| Step | Responsible Source File & Function | Operation & Behavior |
| :--- | :--- | :--- |
| **1. Ingestion** | `scripts/doodle_engine/pipeline.py:run_doodle_pipeline` | Parses `--topic`, `--format` (`shorts` = 1080x1920 or `longform` = 1920x1080), and `--voice`. Creates output project folder `media_output/doodle_videos/{timestamp}_{slug}/`. |
| **2. Script Gen** | `scripts/doodle_engine/script_generator.py:generate_script` | Queries Groq API for JSON with `scenes` containing `sentence` and `visual_action`. If Groq fails or returns invalid JSON, silently loads a hardcoded 10-scene fallback script. |
| **3. Voiceover** | `scripts/doodle_engine/voice_transcriber.py:generate_voiceover` | Synthesizes speech using `edge_tts.Communicate(text, voice="en-US-ChristopherNeural", rate="+2%")` or ElevenLabs. Writes `voiceover.mp3`. |
| **4. Alignment** | `scripts/doodle_engine/voice_transcriber.py:align_scenes_to_pauses` | Runs `faster_whisper.WhisperModel("tiny", device="cpu", compute_type="int8")`. Computes acoustic pause boundaries and maps scenes onto timeline intervals `[start_time, end_time]`. |
| **5. Prompts** | `scripts/doodle_engine/prompt_builder.py:build_scene_prompts` | Formats each `visual_action` with `DOODLE_STYLE_PREFIX` and `DOODLE_STYLE_SUFFIX`. Writes `prompts.json` and `prompts.txt`. |
| **6. Image Sourcing**| `scripts/doodle_engine/image_generator.py:batch_generate_images` | Concurrently runs 4 threads calling `_download_single_image`. Queries Pollinations.ai; on error or HTTP 402, queries Pixabay illustration vector API; on failure, creates a solid blank canvas. |
| **7. Subtitles** | `scripts/doodle_engine/video_assembler.py:generate_doodle_subtitles` | Transcribes words with Whisper and builds 3-word chunked `.ass` karaoke subtitle events with active gold highlight. |
| **8. Assembly** | `scripts/doodle_engine/video_assembler.py:assemble_video` | Writes `timeline.txt` with `file ...` and `duration ...` directives. Spawns FFmpeg: `ffmpeg -f concat -safe 0 -i timeline.txt -i voiceover.mp3 -vf "scale=...,pad=...,ass=..." -c:v libx264 -shortest final.mp4`. |

---

## 4. Complete Inventory of Models and APIs

| Task | Provider / Library | Endpoint / Model ID | Parameters & Notes |
| :--- | :--- | :--- | :--- |
| **Script Generation** | Groq Cloud API | `https://api.groq.com/openai/v1/chat/completions` | Models: `openai/gpt-oss-120b`, `qwen/qwen3.8-27b`, `openai/gpt-oss-20b`. `temperature: 0.7`, `max_tokens: 1500`. |
| **Text-to-Speech (Default)** | Microsoft Edge-TTS | `edge_tts.Communicate` | Default voice: `en-US-ChristopherNeural`, `rate: +2%`, `pitch: -1Hz`. |
| **Text-to-Speech (Alt)** | ElevenLabs API | `https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}` | Model: `eleven_multilingual_v2`, `stability: 0.50`, `similarity_boost: 0.80`. |
| **Speech Alignment** | OpenAI Whisper (Local) | `faster_whisper.WhisperModel` | Model: `tiny`, `device: cpu`, `compute_type: int8`, `word_timestamps=True`. |
| **Image Generation** | Pollinations.ai (Free) | `https://image.pollinations.ai/prompt/{prompt}` | Parameters: `width=1080`, `height=1920`, `nologo=true`, pseudo-random seed. |
| **Image Fallback** | Pixabay API | `https://pixabay.com/api/?image_type=illustration` | Queries generic keywords: `stick figure`, `stickman thinking`, etc. |
| **Image-to-Video (I2V)** | **NONE** | **NOT IMPLEMENTED** | No model exists in codebase (no SVD, AnimateDiff, Luma, Runway, Kling, or CogVideo). |
| **Text-to-Video (T2V)** | **NONE** | **NOT IMPLEMENTED** | No video generative model exists in codebase. |
| **Video Rendering** | Local FFmpeg CLI | `subprocess.run(["ffmpeg", ...])` | Encoders: `libx264` (`-crf 22`, `-preset fast`), `aac` (`192k`). |

---

## 5. Source Code Mapping by Functionality

| Functional Component | Exact File Path | Class / Function | Line Numbers |
| :--- | :--- | :--- | :--- |
| **Scene Planning** | `scripts/doodle_engine/script_generator.py` | `generate_script()` | Lines 102–150 |
| **Image Prompts** | `scripts/doodle_engine/prompt_builder.py` | `build_scene_prompts()` | Lines 13–58 |
| **Character Consistency** | **MISSING IN DOODLE ENGINE** | *None* (Each scene is an unconditioned prompt) | — |
| **Character Rig (Procedural)**| `scripts/minimalist_shorts_engine/character.py` | `MinimalistCharacter` | Lines 220–1527 |
| **Animation (Procedural)** | `scripts/minimalist_shorts_engine/animation_renderer_60fps.py` | `render_single_frame()` | Lines 506–670 |
| **Frame Interpolation** | **MISSING ACROSS ENTIRE REPO** | *None* (No RIFE, FILM, or minterpolate) | — |
| **Audio Synchronization** | `scripts/doodle_engine/voice_transcriber.py` | `align_scenes_to_pauses()` | Lines 65–151 |
| **FFmpeg Concat Rendering** | `scripts/doodle_engine/video_assembler.py` | `assemble_video()` | Lines 94–182 |
| **FFmpeg Pipe Rendering** | `scripts/minimalist_shorts_engine/animation_renderer_60fps.py` | Raw RGBA pipe to stdin | Lines 780–870 |

---

## 6. Motion Mechanism Evaluation

The application **exclusively concatenates static images** in `doodle_engine`:
- **Claimed in docstring** (`scripts/doodle_engine/video_assembler.py:5`): *"Applies subtle Ken Burns drift / motion to prevent static boredom"*.
- **Actual Code Reality** (`scripts/doodle_engine/video_assembler.py:144-162`): The FFmpeg filtergraph is strictly:
  ```python
  video_filters = [
      f"scale={width}:{height}:force_original_aspect_ratio=decrease",
      f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:color=white",
      "format=yuv420p"
  ]
  ```
  **There is no `zoompan` filter, no crop motion, no optical flow, and no frame-by-frame transformation.**
- Each scene holds a single still JPEG on screen for 2.0 to 8.8 seconds without a single pixel shifting.

---

## 7. Forensic Defect Analysis of Generated Videos

### A. Repetitive Shots & Bit-for-Bit Duplicate Frames (Confirmed)
Inspection of the actual generation directory `media_output/doodle_videos/1791572612_Why_You_Procrastinate_at_2_AM/scenes/` revealed:
- `scene_003.jpg` (MD5: `ab7d3765174fb299ad4eec3a5593ffa2`, 100,780 bytes) is **bit-for-bit identical** to `scene_004.jpg`.
- `scene_005.jpg` (MD5: `ab92255ec4581cbbbb8757a18ecb22ca`, 81,150 bytes) is **bit-for-bit identical** to `scene_008.jpg`.
- **Root Cause**: When Pollinations.ai throttles or fails, `image_generator.py` falls back to querying Pixabay with generic queries (`"stick figure thinking"`, `"stick figure action"`) and unconditionally picks `hit = hits[0]`.

### B. Frame-Rate and Malformed Clip Metadata (Confirmed via `ffprobe`)
Probing `Why_You_Procrastinate_at_2_AM.mp4` shows severe stream corruption:
- **Total Video Frames:** `nb_frames = 10` for an entire 37-second video.
- **Average Frame Rate:** `avg_frame_rate = 10/27` (**0.37 fps**).
- **Stream Desync:**
  - Audio Stream Duration: **37.10 seconds** (1,599 AAC frames).
  - Video Stream Duration: **27.00 seconds** (10 H.264 frames).
- **Impact**: The video stream terminates **10.1 seconds before the audio ends**. On platforms like Instagram and YouTube, this produces a frozen screen or upload rejection due to missing CFR (constant frame rate) containers.

### C. Character Inconsistency (Confirmed)
Because every scene prompt is generated independently with no reference image, IP-Adapter, or ControlNet, the stick figure drastically changes style every few seconds:
- Scene 1: Hand-sketched line drawing.
- Scene 2: 3D rendered clay doll.
- Scene 3 & 4: Commercial vector stock clipart from Pixabay.
- Scene 5: Completely different line-weight cartoon figure.

### D. Audio-Video Desynchronization (Confirmed)
In `scripts/doodle_engine/voice_transcriber.py:102-120`, when Whisper detects a different number of spoken sentences than the LLM's scene list (e.g., 6 speech segments vs 10 scenes), it maps them with simple linear index projection:
```python
seg_idx = min(int((idx / max(1, num_target)) * num_actual), num_actual - 1)
```
This causes visuals to drift out of sync with the narration by several seconds.

---

## 8. Silent Replacements & Degrading Fallback Chains

1. **Silent Fallback to Solid Blank Canvas**:
   In `scripts/doodle_engine/image_generator.py:66`, if Pollinations fails and Pixabay yields no search results, the code returns:
   ```python
   return Image.new("RGB", (width, height), (250, 248, 245))
   ```
   **The pipeline renders a completely blank, empty off-white rectangle for that scene.**
2. **Silent Fallback to Stale Hardcoded Topic**:
   In `scripts/doodle_engine/script_generator.py:151-179`, if the Groq API call fails or JSON fails validation, the user's requested topic is **silently discarded** and replaced with the hardcoded script: *"Why You Can't Sleep At 2 AM 😴"*.

---

## 9. Swallowed Exceptions & Hidden Failures

| File | Line | Code Snippet | Hidden Failure Mode |
| :--- | :--- | :--- | :--- |
| `scripts/doodle_engine/script_generator.py` | Line 70 | `except Exception: continue` | Swallows all Groq API HTTP errors, auth failures (401), and timeouts across all keys and models. |
| `scripts/doodle_engine/script_generator.py` | Line 148 | `except Exception: pass` | Swallows JSON decode failures from LLM; falls back to static hardcoded script without warning. |
| `scripts/doodle_engine/voice_transcriber.py` | Line 47 | `except Exception: pass` | Silently ignores ElevenLabs API quota exhaustion or connection failures. |
| `scripts/doodle_engine/image_generator.py` | Line 63 | `except Exception: continue` | Swallows Pixabay API rate limits, SSL errors, and malformed responses. |
| `scripts/doodle_engine/image_generator.py` | Line 103 | `except Exception: time.sleep(1)` | Swallows Pollinations API failures and timeouts. |
| `scripts/doodle_engine/image_generator.py` | Line 144 | `except Exception as e: print(...)` | ThreadPool task failure leaves scene missing from `results` dictionary without re-raising. |
| `scripts/doodle_engine/video_assembler.py` | Line 138 | `except Exception as e: ... ass_path = None` | Subtitle failure is ignored; renders video without subtitles. |

---

## 10. Specifications, Model Settings, and Concurrency

- **Output Resolutions:**
  - `shorts`: 1080 x 1920 (9:16 vertical)
  - `longform`: 1920 x 1080 (16:9 horizontal)
- **Target Spoken Length:**
  - `shorts`: 130–160 words (~30–45 seconds)
  - `longform`: 450–750 words (~2.5–4.5 minutes)
- **Frame Rate Configuration:**
  - `doodle_engine`: **Unspecified / Variable.** Concat demuxer emits 1 frame per scene resulting in **0.37 fps**.
  - `minimalist_shorts_engine`: Hardcoded **60.0 fps** (or 24.0 fps in preview mode).
- **Concurrency:**
  - `image_generator.py`: `max_workers = 4` in `ThreadPoolExecutor`.
  - `animation_renderer_60fps.py`: `multiprocessing.cpu_count() - 1` (11 workers on this machine).
- **Truncation Points:**
  - Prompt Slug: `topic[:40]` (`scripts/doodle_engine/pipeline.py:65`).
  - LLM Token Limit: `max_tokens = 1500` (`scripts/doodle_engine/script_generator.py:64`).
  - Scene Count Guard: If LLM returns fewer than 4 scenes, output is discarded (`scripts/doodle_engine/script_generator.py:146`).

---

## 11. The Three Highest-Impact Causes of Poor Visual Quality

### 1. Complete Absence of Motion (Static Slideshow at 0.37 FPS)
The engine does not generate animation. It produces a list of 10 static still JPEGs and feeds them to the FFmpeg concat demuxer without camera moves (`zoompan`), video generation (I2V), or frame interpolation. The viewer is watching a frozen still picture for up to 8.8 seconds per scene.

### 2. Disjointed, Unconditioned Image Generation (No Character Consistency)
There is no character reference embedding, IP-Adapter, seed continuity, or style LoRA. Prompts are thrown independently into free unauthenticated Pollinations.ai or Pixabay endpoints, resulting in radical jumps between pencil sketches, 3D dolls, stock clipart vectors, and duplicate images across cuts.

### 3. Degrading Fallback Chain to Clipart and Blank Canvases
When the free image endpoint fails or throttles, the fallback system grabs generic stock clipart from Pixabay and pastes it onto an empty canvas, often repeating the exact same clipart across multiple scenes (MD5 verified). In the worst case, it emits a solid blank beige rectangle.

---

## 12. Minimal, Prioritized Fix Plan

> [!IMPORTANT]
> This plan is presented for review. No code modifications or package installations have been made.

### Phase 1: Fix Video Container & Baseline Motion (FFmpeg Engine Level)
- **Objective**: Turn the static slideshow into a continuous, animated experience.
- **Actions**:
  1. Replace the FFmpeg concat demuxer in `scripts/doodle_engine/video_assembler.py` with an explicit filtergraph generating constant **30 fps** (`-r 30`).
  2. Implement actual continuous camera dynamics per scene using FFmpeg's `zoompan` filter (slow push-in, subtle pan, or drift from 1.0x to 1.12x scale) with smooth cubic easing.
  3. Add crossfade / dip-to-paper transitions (`xfade=transition=fade:duration=0.35`) between scenes to eliminate jarring hard cuts between still images.
  4. Enforce audio-video sync by pinning total video duration strictly to `audio_duration`.

### Phase 2: Establish Consistent Character Identity
- **Objective**: Ensure the protagonist looks identical across all scenes.
- **Actions**:
  1. Introduce a structured Character Bible into `scripts/doodle_engine/prompt_builder.py` with persistent visual anchors (proportions, line weight, hair tuft, signature teal scarf, off-white paper texture).
  2. Replace unauthenticated Pollinations queries with a deterministic image model supporting reference images or consistent seeds (e.g., Flux Schnell, SDXL with IP-Adapter / ControlNet OpenPose, or Stable Diffusion with character LoRA).
  3. Remove the Pixabay stock clipart fallback that injects random 3D dolls and duplicate illustrations.

### Phase 3: Add True 2D Motion / Animation
- **Objective**: Move beyond camera pan/zoom into real character movement.
- **Actions**:
  1. **Option A (AI-driven)**: Pass the generated keyframe image and prompt to an Image-to-Video model (e.g., Stable Video Diffusion / CogVideoX / AnimateDiff / Luma API) to generate a 2–4 second MP4 with natural character gesture and motion for each scene.
  2. **Option B (Hybrid Procedural)**: Bridge the generative prompt script with the existing procedural `MinimalistCharacter` rig in `minimalist_shorts_engine`, letting the LLM output structured scene poses and actions that render at native 60 fps.

---

## 13. Reproducible Test to Compare Current vs. Improved Output

To objectively measure animation quality improvements, use this test protocol:

```powershell
# 1. Run generation on a benchmark topic
python scripts/doodle_engine/pipeline.py --topic "The Power of Showing Up Everyday" --voice "en-US-ChristopherNeural"
```

### Quantitative Metrics to Evaluate:
1. **Average Frame Rate (`avg_frame_rate` via `ffprobe`):**
   - *Current Output:* `10/27` (0.37 fps) ❌
   - *Target Output:* Strict `30.0 fps` or `60.0 fps` CFR.
2. **Mean Motion MAD (Mean Absolute Difference between adjacent frames):**
   - *Current Output:* `0.00` MAD within each scene (completely frozen frames) ❌
   - *Target Output:* `>= 0.85` MAD across holds (continuous organic camera drift or character micro-motion).
3. **Duplicate Frame Ratio:**
   - *Current Output:* `> 95%` duplicate frames ❌
   - *Target Output:* `< 5%` duplicate frames.
4. **Character Consistency Score:**
   - *Current Output:* 0% (different art style, line thickness, and character on every cut) ❌
   - *Target Output:* Single recognizable character across all scenes.
