from __future__ import annotations

import importlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import types
import unittest
from unittest.mock import patch

from original_content.inventory import summarize
from original_content import preflight as p
from scripts.youtube_legacy_guard import is_legacy_youtube_blocked


class ManifestTests(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.data = {
            "schema_version": 1, "episode_id": "test-episode", "channel": "asset_vault",
            "handle": "@theassetvault000", "format": "long_form",
            "metadata": {"title": "An original business case", "description": "Explanation",
                         "tags": ["Business"], "made_for_kids": False,
                         "ai_disclosure_required": False, "upload_ai_setting": False},
            "editorial": {"question": "Why?", "audience_value": "Explains a concept",
                          "original_approach": "Original graph", "claims": [
                             {"kind": "fact", "statement": "A dated fact",
                              "source_url": "https://example.org/report", "checked_on": "2026-12-25"}]},
            "review": {key: True for key in p.CHECKS},
            "assets": [],
        }
        for role, name in [("script", "script.md"), ("storyboard", "board.md"),
                           ("visual_source", "diagram.svg"), ("narration", "voice.wav"),
                           ("thumbnail", "thumb.png"), ("video", "film.mp4")]:
            self.add_asset(role, name)

    def add_asset(self, role, name, origin="self_created"):
        (self.root / name).write_bytes(f"fixture {role}".encode())
        entry = {"role": role, "path": name, "origin": origin,
                 "evidence": "Original test fixture", "contains_third_party_clips": False}
        self.data["assets"].append(entry)
        return entry

    def approve(self):
        self.data["approval"] = {"reviewer": "Owner fixture", "approved_at": "2026-12-25T10:00:00+05:30",
                                 "approval_reference": "test only",
                                 "fingerprint": p.fingerprint(self.data, self.root)}

    def test_draft_is_not_release(self):
        self.data["assets"] = self.data["assets"][:2]
        self.data["review"] = {}
        p.validate_common(self.data, self.root)
        with self.assertRaisesRegex(p.PreflightError, "Release needs"):
            p.require_release_ready(self.data, self.root)

    @patch("original_content.preflight.probe_video")
    def test_review_fingerprint_and_release(self, _):
        digest = p.require_release_ready(self.data, self.root, require_approval=False)
        with self.assertRaisesRegex(p.PreflightError, "actual owner's"):
            p.require_release_ready(self.data, self.root)
        self.approve()
        self.assertEqual(p.require_release_ready(self.data, self.root), digest)

    @patch("original_content.preflight.probe_video")
    def test_metadata_change_invalidates_approval(self, _):
        self.approve()
        self.data["metadata"]["title"] += " EDIT"
        with self.assertRaisesRegex(p.PreflightError, "matching fingerprint"):
            p.require_release_ready(self.data, self.root)

    @patch("original_content.preflight.probe_video")
    def test_media_byte_change_invalidates_approval(self, _):
        self.approve()
        (self.root / "film.mp4").write_bytes(b"changed")
        with self.assertRaisesRegex(p.PreflightError, "matching fingerprint"):
            p.require_release_ready(self.data, self.root)

    @patch("original_content.preflight.probe_video")
    def test_unchecked_rights_review_fails(self, _):
        self.approve()
        self.data["review"]["commercial_rights_verified"] = False
        with self.assertRaisesRegex(p.PreflightError, "manual editorial"):
            p.require_release_ready(self.data, self.root)

    @patch("original_content.preflight.probe_video")
    def test_required_ai_disclosure_cannot_be_disabled(self, _):
        self.data["metadata"]["ai_disclosure_required"] = True
        self.approve()
        with self.assertRaisesRegex(p.PreflightError, "AI disclosure"):
            p.require_release_ready(self.data, self.root)

    def test_legacy_clip_flag_rejected(self):
        self.data["assets"][2]["contains_third_party_clips"] = True
        with self.assertRaisesRegex(p.PreflightError, "Third-party"):
            p.validate_common(self.data, self.root)

    def test_unknown_origin_rejected(self):
        self.data["assets"][2]["origin"] = "downloaded_social_clip"
        with self.assertRaisesRegex(p.PreflightError, "Unknown/repurposed"):
            p.validate_common(self.data, self.root)

    def test_external_asset_requires_saved_rights_evidence(self):
        entry = self.data["assets"][2]
        entry["origin"] = "licensed_stock"
        with self.assertRaisesRegex(p.PreflightError, "license/public-domain"):
            p.validate_common(self.data, self.root)
        self.add_asset("rights_evidence", "license.txt")
        entry["rights_evidence_path"] = "license.txt"
        p.validate_common(self.data, self.root)

    def test_mismatched_channel_fails(self):
        self.data["handle"] = "@sitcomvaultdaily"
        with self.assertRaisesRegex(p.PreflightError, "exact handle"):
            p.validate_common(self.data, self.root)

    def test_factual_claim_requires_source(self):
        del self.data["editorial"]["claims"][0]["source_url"]
        with self.assertRaisesRegex(p.PreflightError, "source URL"):
            p.validate_common(self.data, self.root)

    def test_package_path_traversal_rejected(self):
        self.data["assets"][0]["path"] = "../script.md"
        with self.assertRaisesRegex(p.PreflightError, "package-relative"):
            p.validate_common(self.data, self.root)

    def test_missing_asset_rejected(self):
        (self.root / "film.mp4").unlink()
        with self.assertRaisesRegex(p.PreflightError, "Asset missing"):
            p.validate_common(self.data, self.root)

    def test_bad_render_properties(self):
        fake = {"streams": [{"codec_type": "video", "width": 640, "height": 360, "avg_frame_rate": "30/1"},
                            {"codec_type": "audio"}], "format": {"duration": "2.0"}}
        with patch("original_content.preflight.subprocess.run", return_value=types.SimpleNamespace(stdout=json.dumps(fake))):
            with self.assertRaisesRegex(p.PreflightError, "Wrong dimensions"):
                p.probe_video(self.root / "film.mp4", "long_form")


class LegacyTests(unittest.TestCase):
    def test_publishing_enabled_by_default_and_hold_blocks_only_two_channels(self):
        for value in ("asset_vault", "sitcom_vault", "@TheAssetVault000", "@SitcomVaultDaily"):
            self.assertFalse(is_legacy_youtube_blocked(value))
        with patch("scripts.youtube_legacy_guard.LEGACY_YOUTUBE_HOLD", True):
            for value in ("asset_vault", "sitcom_vault", "@TheAssetVault000", "@SitcomVaultDaily"):
                self.assertTrue(is_legacy_youtube_blocked(value))
            for value in ("just_nature", "@just.nature46", None):
                self.assertFalse(is_legacy_youtube_blocked(value))

    def test_inventory_does_not_change_shared_queue(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            queue_file = root / "data/instagram_queue.json"
            queue_file.parent.mkdir()
            queue_file.write_text(json.dumps({"queue": [
                {"queue_index": 1, "status": "posted", "youtube_id": "id"},
                {"queue_index": 2, "status": "approved_for_publishing"},
            ]}))
            before = queue_file.read_bytes()
            summary = summarize("sitcom_vault", root)
            self.assertEqual(summary["legacy_pending_youtube"], 1)
            self.assertEqual(summary["pending_indices"], [2])
            self.assertEqual(queue_file.read_bytes(), before)

    def google_stubs(self):
        # Fake google imports locally so no real tokens/dependencies are needed.
        modules = {}
        for name in ("google", "google.oauth2", "google.oauth2.credentials", "google.auth",
                     "google.auth.transport", "google.auth.transport.requests",
                     "googleapiclient", "googleapiclient.discovery", "googleapiclient.http",
                     "googleapiclient.errors", "google_auth_oauthlib", "google_auth_oauthlib.flow"):
            modules[name] = types.ModuleType(name)
        modules["google.oauth2.credentials"].Credentials = object
        modules["google.auth.transport.requests"].Request = object
        modules["googleapiclient.discovery"].build = lambda *a, **k: self.fail("YouTube API invoked")
        modules["googleapiclient.http"].MediaFileUpload = object
        modules["googleapiclient.errors"].HttpError = RuntimeError
        modules["google_auth_oauthlib.flow"].InstalledAppFlow = object
        return patch.dict(sys.modules, modules)

    def test_local_legacy_entry_points_stop_before_queue_or_scheduler_when_held(self):
        entry_points = (
            ("daily_shorts_uploader", ("upload_next_short", "setup_windows_task")),
            ("complete_batch_scheduler", ("schedule_all_asset_vault_shorts",)),
        )
        with self.google_stubs(), patch("scripts.youtube_legacy_guard.LEGACY_YOUTUBE_HOLD", True):
            for module_name, function_names in entry_points:
                module = importlib.import_module(f"scripts.{module_name}")
                try:
                    with patch.object(module, "QUEUE_FILE") as queue, patch.object(module.os, "system") as system:
                        for name in function_names:
                            with self.subTest(entry_point=name):
                                with self.assertRaisesRegex(RuntimeError, "Legacy YouTube uploads"):
                                    getattr(module, name)()
                        queue.exists.assert_not_called()
                        system.assert_not_called()
                finally:
                    sys.modules.pop(f"scripts.{module_name}", None)

    def test_cli_legacy_mutations_block_before_auth_when_held(self):
        with self.google_stubs(), patch("scripts.youtube_legacy_guard.LEGACY_YOUTUBE_HOLD", True):
            sys.modules.pop("scripts.youtube_cloud_publisher", None)
            publisher = importlib.import_module("scripts.youtube_cloud_publisher")
            try:
                with patch.object(publisher, "get_credentials", side_effect=AssertionError("OAuth reached")):
                    for channel in ("asset_vault", "sitcom_vault"):
                        for flags in (["--post-next", "--force"], ["--dry-run"], ["--delete-scheduled"]):
                            with self.subTest(channel=channel, flags=flags):
                                with patch.object(sys, "argv", ["publisher", "--channel", channel, *flags]):
                                    with self.assertRaises(SystemExit) as e:
                                        publisher.main()
                                    self.assertEqual(e.exception.code, 2)
                    with self.assertRaisesRegex(RuntimeError, "Legacy YouTube uploads"):
                        publisher.upload_short(None, None, {}, {"handle": "@theassetvault000"})
            finally:
                sys.modules.pop("scripts.youtube_cloud_publisher", None)


if __name__ == "__main__":
    unittest.main()
