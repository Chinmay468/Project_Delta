# Sitcom Automation Architecture & Animation Engine Isolation Plan (v2.0)

**Document:** `SITCOM_WORKFLOW_MAPPING_AND_ANIMATION_ISOLATION_PLAN.md`  
**Date:** October 12, 2026  
**Status:** Revised Architecture & Safeguard Specification (Pending User Approval)  
**Primary Directive:** Zero disruption to the existing, active sitcom publishing system across Instagram, Facebook, and YouTube.

---

## 1. Verified Current Repository Structure

All existing files remain strictly in their current locations. No existing file will be moved, renamed, deleted, or rewritten.

```
movie-shorts-pipeline/
├── .github/workflows/
│   ├── daily_reel.yml                         # [ACTIVE] Instagram & Facebook daily publishing (14:05 UTC)
│   ├── daily_youtube_sitcom_vault.yml         # [ACTIVE] Sitcom Vault Daily YouTube Short publisher (14:05 UTC)
│   ├── daily_youtube_asset_vault.yml          # [ACTIVE] The Asset Vault YouTube publisher
│   └── daily_youtube_nature.yml               # [ACTIVE] Just Nature YouTube publisher
│
├── config/
│   ├── .env                                   # [PRODUCTION] API tokens & credentials (Meta, YouTube, Telegram)
│   ├── client_secret.json                     # [PRODUCTION] Google OAuth Desktop Client credentials
│   ├── instagram_session.json                 # [PRODUCTION] Mobile API session cookie backup
│   ├── meta_suite_profile/                    # [PRODUCTION] Persistent browser storage for Meta Suite
│   ├── run_daily_instagram_upload.bat         # [PRODUCTION] Windows Task Scheduler entry point (19:30 IST)
│   ├── task_definition.xml                    # [PRODUCTION] Windows Task Scheduler definition
│   ├── token.json                             # [PRODUCTION] OAuth token (The Asset Vault)
│   ├── token_just_nature.json                 # [PRODUCTION] OAuth token (Just Nature)
│   └── token_sitcom.json                      # [PRODUCTION] OAuth token (Sitcom Vault Daily)
│
├── data/
│   ├── instagram_queue.json                   # [PRODUCTION STATE] Master Sitcom Instagram & YouTube schedule
│   ├── facebook_queue.json                    # [PRODUCTION STATE] Master Sitcom Facebook schedule
│   ├── just_nature_queue.json                 # [PRODUCTION STATE] Nature channel schedule
│   ├── wealth_shorts/wealth_shorts_queue.json # [PRODUCTION STATE] Asset Vault schedule
│   ├── benchmark_story_v2_30s.json            # Reusable 30s benchmark storyboard
│   └── long_film_storyboard_cue_sheet.json    # Reusable 165s 46-shot film storyboard
│
├── scripts/
│   ├── instagram_graph_publisher.py           # [PRODUCTION] Meta Graph API publisher for Instagram Reels
│   ├── instagram_reels_uploader.py            # [PRODUCTION] Local instagrapi uploader & catch-up runner
│   ├── facebook_reels_uploader.py             # [PRODUCTION] Facebook Page video & reel uploader
│   ├── youtube_cloud_publisher.py             # [PRODUCTION] Unified multi-channel YouTube publisher
│   ├── telegram_notifier.py                   # [PRODUCTION] Success/failure telemetry alerts
│   ├── robust_auth_sitcom.py                  # [PRODUCTION] OAuth re-authentication utility for Sitcom Vault
│   │
│   ├── doodle_engine/                         # Topic-to-slideshow prototype (contains reusable audio/speech logic)
│   │   ├── config.py
│   │   ├── script_generator.py
│   │   ├── voice_transcriber.py
│   │   ├── prompt_builder.py
│   │   ├── image_generator.py
│   │   ├── video_assembler.py
│   │   └── metadata_generator.py
│   │
│   └── minimalist_shorts_engine/              # Procedural 60 FPS animation engine & QA suite
│       ├── animation_renderer_60fps.py        # Reusable 60 FPS multiprocessing streaming renderer
│       ├── character.py                       # Reusable MinimalistCharacter procedural rig & walk cycle
│       ├── backgrounds.py                     # Reusable procedural atmospheric backgrounds
│       ├── shadow.py                          # Reusable InnerVoiceShadow rig with neon glow
│       ├── scene_schema.py                    # Reusable StoryDefinition & SceneDefinition schemas
│       ├── audio_engine.py                    # Reusable synthetic audio & sound design generator
│       ├── text_utils.py                      # Reusable kinetic text & typography renderer
│       └── qa_check.py                        # Reusable 60 FPS CFR, duplicate frame & LUFS audio validator
│
├── requirements.txt                           # [PRODUCTION] Untouched dependencies for GitHub Actions runners
└── README.md
```

---

## 2. Reusable Existing Components

Instead of building a redundant third engine or duplicating code, the animation generator will assemble the best, proven capabilities already present in the workspace:

| Existing Component | Source Location | Reusable Capability | How It Will Be Reused Without Modification |
| :--- | :--- | :--- | :--- |
| **60 FPS Multiprocessing Renderer** | `scripts/minimalist_shorts_engine/animation_renderer_60fps.py` | Native 60 FPS / 24 FPS renderer; streams raw RGBA frames directly into FFmpeg stdin (`libx264`, `yuv420p`, `-crf 18`); eliminates PNG disk clutter; uses multiprocessing. | Invoked as an external module or sub-process passing a generated storyboard JSON. |
| **Consistent Character Rig** | `scripts/minimalist_shorts_engine/character.py` | `MinimalistCharacter`: 100% consistent visual identity (warm ochre body `#DCA842`, crown hair tuft, 7-segment teal/ivory scarf with physics, boots, hands, walk cycle, breathing bob, sloped ground adherence). | Imported directly by the rendering pipeline; guarantees character identity across every scene without generative drift. |
| **Atmospheric Background Plates** | `scripts/minimalist_shorts_engine/backgrounds.py` | Procedural vector plates: desk window, rooftop dusk, riverside path, workshop forge, sunrise peak, falling rain, and snow blizzard. | Imported directly by the rendering pipeline for environment rendering. |
| **Inner Voice Shadow Rig** | `scripts/minimalist_shorts_engine/shadow.py` | `InnerVoiceShadow`: Ethereal midnight-void shadow with pulsating violet glow bloom (`#A855F7`) and floating physics. | Imported directly for scenes featuring internal conflict or doubt. |
| **Storyboard Data Schema** | `scripts/minimalist_shorts_engine/scene_schema.py` | `StoryDefinition`, `SceneDefinition`, `CharacterConfig`, `CameraConfig`, `EffectsConfig`. | Used as the target data model for the topic-driven LLM planner. |
| **Voice Synthesis & Alignment** | `scripts/doodle_engine/voice_transcriber.py` | Edge-TTS neural voice synthesis (`en-US-ChristopherNeural`) and local Whisper acoustic pause detection. | Reused to generate voiceover and measure scene durations from spoken pauses. |
| **Comprehensive QA Suite** | `scripts/minimalist_shorts_engine/qa_check.py` | Validates 60 FPS CFR, duplicate frames (<= 3%), mean motion MAD, black frames, max frozen hold (<= 0.50s), and EBU R128 audio (-14 LUFS). | Reused to objectively verify the finished animation output against quality criteria. |

---

## 3. Exact Files to Add and Modify

### New Files to Add (Additive Only)

1. **`scripts/topic_to_animation_pipeline.py`** (The Orchestrator / Director)
   - **Role**: Bridges the user topic input to the 60 FPS procedural animation engine.
   - **Flow**:
     1. Accepts `--topic`, `--format` (`shorts` 1080x1920 or `landscape` 1920x1080), `--voice`, and `--out`.
     2. Calls the LLM to generate an original motivational script and map each narrative beat into a structured `StoryDefinition` matching `scene_schema.py` (selecting location, character pose, camera move, lighting transition, and captions).
     3. Synthesizes voiceover via Edge-TTS and calculates exact scene timing from speech pauses.
     4. Feeds the resolved `StoryDefinition` to `animation_renderer_60fps.py` to produce a true 60 FPS video.
     5. Muxes speech narration with ambient audio and burns synchronized subtitles.
     6. Runs `qa_check.py` to verify motion and audio compliance.
     7. Outputs strictly to `media_output/animated_shorts/`.
2. **`requirements-animation.txt`**
   - **Role**: Declares packages specific to local animation generation (`faster-whisper`, `edge-tts`, `soundfile`, `scipy`) without inflating the production GitHub Actions runner's `requirements.txt`.
3. **`tests/test_sitcom_regression.py`**
   - **Role**: Automated, read-only regression test that verifies the integrity of the production sitcom queues, credentials, and publisher interfaces.

### Existing Files Requiring Modification: **NONE**
- **Zero existing files will be modified, renamed, moved, or deleted.**
- All production scripts (`instagram_graph_publisher.py`, `facebook_reels_uploader.py`, `youtube_cloud_publisher.py`, `telegram_notifier.py`), configurations, and workflows remain 100% untouched.

---

## 4. Dependency Isolation Strategy

```
Production Environment (GitHub Actions & Task Scheduler):
  Uses: requirements.txt (requests, python-dotenv, google-auth-oauthlib,
                         google-api-python-client, opencv-python-headless,
                         instagrapi, moviepy==2.2.1, Pillow, playwright, yt-dlp)
  Target: Lightweight, fast install on Ubuntu runner (under 30s), zero Torch/heavy wheels.

Animation Environment (Local Generation Only):
  Uses: requirements-animation.txt (faster-whisper, edge-tts, soundfile, scipy)
  Target: Local execution only; completely decoupled from GitHub Actions runners.
```

- `requirements.txt` is **frozen** and will not be touched.
- Production CI workflows will not download or install animation packages.

---

## 5. Inspected & Safe Sitcom Regression Tests

Every proposed validation command has been inspected in source code to guarantee that it is strictly **read-only** and performs **zero network uploads, zero token writes, and zero queue modifications**:

### Verified Safe Commands:

1. **YouTube Sitcom Publisher Status Check (Read-Only):**
   ```powershell
   python scripts/youtube_cloud_publisher.py --channel sitcom_vault --status
   ```
   - *Source Inspection (`scripts/youtube_cloud_publisher.py:367-386`)*: Loads `instagram_queue.json`, prints channel name, posted count, pending count, and next pending short title; exits immediately without modifying queue or making insert API calls.
2. **Facebook Publisher Status Check (Read-Only):**
   ```powershell
   python scripts/facebook_reels_uploader.py --status
   ```
   - *Source Inspection (`scripts/facebook_reels_uploader.py:344-365`)*: Reads Page ID and token from environment/config, calls Facebook Graph API `GET /{page_id}?fields=id,name,link` to verify read permissions; prints validity status and exits. Performs zero video uploads.
3. **Instagram Graph API Publisher Status Check (Read-Only):**
   ```powershell
   python scripts/instagram_graph_publisher.py --status
   ```
   - *Source Inspection (`scripts/instagram_graph_publisher.py:367-390`)*: Reads token from config, calls `GET /{ig_user_id}?fields=username,name`, counts posted and pending queue entries, prints summary, and exits. Performs zero publishing calls.
4. **Queue Schema & Index Continuity Check (Local Read-Only):**
   - An automated test script (`tests/test_sitcom_regression.py`) that reads `data/instagram_queue.json` and `data/facebook_queue.json` in read-only mode (`"r"`), verifying:
     - All required keys (`queue_index`, `title`, `status`, `file_name`) exist.
     - Indexes are strictly monotonically increasing.
     - No corrupted `None` values or invalid JSON syntax.

---

## 6. Staged Implementation Plan

```mermaid
flowchart LR
    S1["Stage 1: Sitcom Baseline Regression Verification"] --> S2["Stage 2: Topic-to-Storyboard Director"]
    S2 --> S3["Stage 3: Audio Synthesis & Pause Timing"]
    S3 --> S4["Stage 4: 60 FPS Render Integration"]
    S4 --> S5["Stage 5: Subtitle & Audio Muxing"]
    S5 --> S6["Stage 6: Automated QA Verification & Review"]
```

### Stage 1: Sitcom Baseline Regression Verification
- Run the inspected read-only status checks on `youtube_cloud_publisher.py`, `facebook_reels_uploader.py`, and `instagram_graph_publisher.py`.
- Run queue validation to establish a known-good baseline before touching any new code.

### Stage 2: Topic-to-Storyboard Director (`scripts/topic_to_animation_pipeline.py`)
- Implement the prompt logic that takes `--topic "<Topic>"` and queries the LLM (with robust fallback) to generate a structured `StoryDefinition` matching `scene_schema.py`.
- The planner selects appropriate procedural backgrounds (`desk_window`, `riverside_path`, `rooftop_dusk`, `workshop_studio`, `hill_sunrise`), character poses (`curled_up`, `getting_up`, `walking`, `standing`, `climbing`, `arms_raised`), camera directions, and on-screen captions.

### Stage 3: Audio Synthesis & Pause Timing
- Synthesize narration using Edge-TTS (`en-US-ChristopherNeural` or selected voice).
- Run Whisper pause alignment to calculate the duration of each scene matching spoken pauses, updating scene timestamps in the `StoryDefinition`.

### Stage 4: 60 FPS Animation Render Integration
- Feed the generated `StoryDefinition` into the existing `animation_renderer_60fps.py` engine.
- Verify genuine motion:
  - Walk cycles with alternating limb angles.
  - Idle breathing bobs and sinusoidal scarf flutter physics.
  - Camera drift / push-in with cubic easing.
  - Procedural rain/snow precipitation moving every frame.
  - Support both 1080x1920 (9:16 Shorts) and 1920x1080 (16:9 Landscape).

### Stage 5: Subtitle & Audio Muxing
- Generate synchronized ASS subtitles anchored inside platform safe areas.
- Mux voiceover narration with procedural ambient background soundtrack.
- Render final MP4 using FFmpeg (`-c:v libx264 -crf 18 -preset fast -pix_fmt yuv420p -c:a aac -b:a 192k`).

### Stage 6: Automated QA Verification & Review Output
- Execute `qa_check.py` against the generated MP4.
- Generate a 12-frame contact sheet and review copy (540x960 30fps) under `media_output/animated_shorts/`.
- Re-run sitcom regression checks to confirm the production system remains 100% operational.

---

## 7. Risks, Assumptions, and Unresolved Questions

### Risks & Mitigations
1. **Risk:** Local LLM API key unavailability (e.g. Groq rate limit).  
   *Mitigation:* Built-in procedural story fallback templates that map directly to valid `StoryDefinition` schemas if the LLM call fails, preventing pipeline crashes.
2. **Risk:** High CPU utilization during 60 FPS multiprocessing rendering.  
   *Mitigation:* Default worker count set to `max(1, cpu_count - 2)` and support for `--preview` mode (540x960 @ 24 fps) for fast local iteration.
3. **Risk:** Accidental modification of production git branches.  
   *Mitigation:* Output files are written strictly to `media_output/animated_shorts/` (excluded in `.gitignore`).

### Assumptions
- FFmpeg is available on the local Windows system PATH (verified: FFmpeg 9.0.1 installed).
- Edge-TTS has outbound HTTPS access to Microsoft neural TTS endpoints.
- Production social media publishing is executed solely on scheduled triggers and will never be invoked by the animation pipeline.

### Unresolved Questions for User Alignment
1. **Narration Style Preference:** Do you prefer voiceover-driven motivational storytelling (narrator speaking while character acts), on-screen text/caption-only with musical score, or a combination?
2. **Aspect Ratio Priority:** Should development focus first on 1080x1920 vertical Shorts, 1920x1080 horizontal videos, or support both from Day 1?

---

## 8. Verification Checklist Before Implementation

- [x] Verified current repository paths; zero files moved or renamed.
- [x] Reusable components identified (`MinimalistCharacter`, `animation_renderer_60fps.py`, `backgrounds.py`, `qa_check.py`).
- [x] Minimum additive file list defined (`topic_to_animation_pipeline.py`, `requirements-animation.txt`, `test_sitcom_regression.py`).
- [x] Dependency isolation strategy established.
- [x] Regression status commands inspected and verified read-only.
- [x] Staged implementation plan structured.
- [ ] **Awaiting explicit user approval before writing any implementation code.**
