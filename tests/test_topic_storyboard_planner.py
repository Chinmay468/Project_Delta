"""
Unit Tests for Topic-to-Storyboard Animation Planner (Phase 1)
==============================================================
Validates:
1. Topic-to-storyboard generation produces a schema-valid StoryDefinition.
2. Missing or malformed LLM outputs are handled clearly with explicit reporting.
3. Narrative progression follows a coherent 4-act arc (Start -> Conflict -> Persistence -> Payoff).
4. Scene timings are strictly positive and properly structured.
5. Unknown poses, backgrounds, and invalid fields are safely normalized to canonical catalogs.
6. Caption lengths adhere strictly to the <= 8 words constraint.
7. Storyboards can be serialized to JSON and loaded back with full data fidelity.
8. Production queues remain completely untouched and verified.
"""

import os
import sys
import json
import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.minimalist_shorts_engine.scene_schema import StoryDefinition, SceneDefinition
from scripts.topic_to_animation_pipeline import (
    plan_storyboard,
    build_topic_tailored_storyboard,
    normalize_and_validate_storyboard,
    query_llm_for_storyboard,
    sanitize_caption_text,
    VALID_BACKGROUNDS,
    VALID_POSES,
    FORMAT_SPECS
)


# =====================================================================
# 1. SCHEMA VALIDITY & COMPATIBILITY
# =====================================================================
def test_valid_topic_generates_schema_valid_storyboard():
    """Verifies that a valid topic generates a schema-compliant StoryDefinition object."""
    topic = "The Power of Showing Up Every Day"
    story, meta = plan_storyboard(topic, target_duration=30.0, video_format="landscape", fps=60)

    assert isinstance(story, StoryDefinition)
    assert story.width == 1920
    assert story.height == 1080
    assert story.fps == 60
    assert len(story.scenes) >= 4
    assert abs(story.total_duration - 30.0) < 0.5
    assert story.total_frames == int(round(story.total_duration * 60))

    for scene in story.scenes:
        assert isinstance(scene, SceneDefinition)
        assert scene.background in VALID_BACKGROUNDS
        assert scene.character.pose in VALID_POSES
        assert scene.duration > 0.0
        # Check caption limit
        assert len(scene.caption.text.split()) <= 8


def test_shorts_format_generates_correct_dimensions():
    """Verifies vertical shorts 9:16 layout (1080x1920)."""
    topic = "Overcoming Self-Doubt"
    story, meta = plan_storyboard(topic, target_duration=20.0, video_format="shorts", fps=60)

    assert story.width == 1080
    assert story.height == 1920
    assert story.fps == 60
    assert story.total_duration > 0.0


# =====================================================================
# 2. LLM HANDLING & EXPLICIT ERROR REPORTING
# =====================================================================
def test_missing_api_key_reports_warning_without_crash():
    """Ensures absence of LLM API key reports warning clearly and generates topic-tailored fallback."""
    with patch.dict(os.environ, {"GROQ_API_KEY": "", "GROQ_API_KEY_2": ""}, clear=True):
        raw_data, status_msg = query_llm_for_storyboard("Consistency Wins", target_duration=30.0)
        assert raw_data is None
        assert "NO_API_KEY" in status_msg

        # Full pipeline should report fallback clearly and not crash
        story, meta = plan_storyboard("Consistency Wins", target_duration=30.0)
        assert meta["planner_source"] == "topic_tailored_fallback"
        assert "NO_API_KEY" in meta["status_detail"]
        assert "Consistency Wins" in story.title


def test_malformed_llm_response_falls_back_with_explicit_report():
    """Ensures malformed or cut-off LLM JSON is handled cleanly and reported."""
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {
        "choices": [{"message": {"content": "This is invalid non-json text that cannot be parsed."}}]
    }

    with patch("requests.post", return_value=mock_resp):
        with patch.dict(os.environ, {"GROQ_API_KEY": "dummy_test_key"}):
            raw_data, status_msg = query_llm_for_storyboard("Embracing Failure")
            assert raw_data is None
            assert "API_FAILURE" in status_msg


def test_valid_llm_response_is_accepted_and_validated():
    """Ensures mock valid LLM JSON is parsed, validated, and normalized."""
    valid_llm_json = {
        "title": "Discipline Beats Motivation - Film",
        "fps": 60,
        "width": 1920,
        "height": 1080,
        "theme_key": "warm_ochre_violet",
        "scenes": [
            {
                "scene_id": "act1",
                "background": "desk_window",
                "duration": 6.0,
                "narration": "Motivation is an emotion that fades by noon.",
                "character": {"pose": "writing", "facing": "right"},
                "caption": {"text": "I chose discipline over emotion."}
            },
            {
                "scene_id": "act2",
                "background": "riverside_path",
                "duration": 8.0,
                "narration": "When the excitement dies, the cold sets in.",
                "character": {"pose": "curled_up", "facing": "right"},
                "inner_voice": {"enabled": True, "pose": "looming"},
                "caption": {"text": "Cold doubt filled the silence."}
            },
            {
                "scene_id": "act3",
                "background": "workshop_studio",
                "duration": 8.0,
                "narration": "You show up anyway.",
                "character": {"pose": "hammering", "facing": "right"},
                "caption": {"text": "Action cures fear every time."}
            },
            {
                "scene_id": "act4",
                "background": "hill_sunrise",
                "duration": 8.0,
                "narration": "And the summit belongs to those who remained.",
                "character": {"pose": "arms_raised", "facing": "right"},
                "caption": {"text": "The quiet summit was reached."}
            }
        ]
    }

    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {
        "choices": [{"message": {"content": json.dumps(valid_llm_json)}}]
    }

    with patch("requests.post", return_value=mock_resp):
        with patch.dict(os.environ, {"GROQ_API_KEY": "dummy_test_key"}):
            story, meta = plan_storyboard("Discipline Beats Motivation", target_duration=30.0)
            assert meta["planner_source"] == "llm"
            assert len(story.scenes) == 4
            assert story.scenes[0].background == "desk_window"
            assert story.scenes[3].character.pose == "arms_raised"


# =====================================================================
# 3. NARRATIVE PROGRESSION & COHERENCE
# =====================================================================
def test_narrative_progression_arc():
    """Verifies that generated storyboards contain a coherent 4-act emotional arc."""
    topic = "The Power of Showing Up Every Day"
    story, _ = plan_storyboard(topic, target_duration=30.0)

    poses = [s.character.pose for s in story.scenes]
    backgrounds = [s.background for s in story.scenes]

    # Act 1 must be study/beginning (writing/standing at desk)
    assert poses[0] in ("writing", "standing")
    assert backgrounds[0] == "desk_window"

    # Act 2 must represent low point / resistance (curled_up / doubt shadow)
    assert any(p in ("curled_up", "sitting") for p in poses[1:3])

    # Final act must represent breakthrough / victory at sunrise
    assert poses[-1] in ("arms_raised", "standing")
    assert backgrounds[-1] == "hill_sunrise"


def test_scene_timings_positive_and_ordered():
    """Verifies all scene durations are strictly positive and cumulatively match total duration."""
    story, _ = plan_storyboard("Small Steps Compound", target_duration=35.0)

    cumulative_time = 0.0
    for s in story.scenes:
        assert s.duration > 0.0
        cumulative_time += s.duration

    assert abs(cumulative_time - story.total_duration) < 1e-4
    assert abs(story.total_duration - 35.0) < 0.5


# =====================================================================
# 4. NORMALIZATION & ERROR CORRECTION
# =====================================================================
def test_unknown_poses_and_backgrounds_safely_normalized():
    """Verifies that unrecognized poses and backgrounds are normalized to canonical defaults."""
    raw = {
        "title": "Bad Input Test",
        "scenes": [
            {
                "scene_id": "test_s1",
                "background": "outer_space_galaxy",  # Unknown
                "duration": 5.0,
                "character": {
                    "pose": "flying_superhero",       # Unknown
                    "expression": "angry_furious"      # Unknown
                },
                "caption": {"text": "A valid caption."}
            }
        ]
    }

    normalized = normalize_and_validate_storyboard(raw)
    assert normalized.scenes[0].background == "desk_window"
    assert normalized.scenes[0].character.pose == "standing"
    assert normalized.scenes[0].character.expression == "neutral"


def test_caption_word_limit_enforcement():
    """Verifies captions exceeding 8 words are truncated cleanly without throwing an unhandled exception."""
    over_limit = "This caption is deliberately way too long and has far too many spoken words in it."
    sanitized = sanitize_caption_text(over_limit)

    assert len(sanitized.split()) <= 8
    # Should not crash during normalization
    raw = {
        "title": "Caption Test",
        "scenes": [
            {
                "scene_id": "s1",
                "duration": 4.0,
                "caption": {"text": over_limit}
            }
        ]
    }
    story = normalize_and_validate_storyboard(raw)
    assert len(story.scenes[0].caption.text.split()) <= 8


# =====================================================================
# 5. SERIALIZATION & ROUNDTRIP FIDELITY
# =====================================================================
def test_storyboard_serialization_roundtrip(tmp_path):
    """Verifies that the generated storyboard can be serialized to disk and reloaded without loss."""
    story, _ = plan_storyboard("The Daily Grind", target_duration=25.0, video_format="landscape")
    json_file = tmp_path / "test_storyboard.json"

    # Save to disk
    story.save_json(json_file)
    assert json_file.exists()

    # Read back using standard StoryDefinition.load_json
    reloaded = StoryDefinition.load_json(json_file)

    assert reloaded.title == story.title
    assert reloaded.width == story.width
    assert reloaded.height == story.height
    assert reloaded.fps == story.fps
    assert len(reloaded.scenes) == len(story.scenes)
    assert reloaded.total_duration == story.total_duration

    for s_orig, s_reloaded in zip(story.scenes, reloaded.scenes):
        assert s_orig.scene_id == s_reloaded.scene_id
        assert s_orig.background == s_reloaded.background
        assert s_orig.character.pose == s_reloaded.character.pose
        assert s_orig.caption.text == s_reloaded.caption.text
        assert s_orig.duration == s_reloaded.duration


# =====================================================================
# 6. PRODUCTION QUEUE INTEGRITY SAFEGUARD
# =====================================================================
def test_production_queues_remain_untouched():
    """Verifies that running storyboard planning does not mutate production queue files."""
    q_path = REPO_ROOT / "data" / "instagram_queue.json"
    fb_q_path = REPO_ROOT / "data" / "facebook_queue.json"

    mtime_before_ig = q_path.stat().st_mtime if q_path.exists() else None
    mtime_before_fb = fb_q_path.stat().st_mtime if fb_q_path.exists() else None

    # Run planner
    plan_storyboard("Deep Work", target_duration=30.0)

    # Check mtimes unchanged
    if q_path.exists():
        assert q_path.stat().st_mtime == mtime_before_ig
    if fb_q_path.exists():
        assert fb_q_path.stat().st_mtime == mtime_before_fb
