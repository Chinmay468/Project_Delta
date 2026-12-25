"""Offline, fail-closed preflight for an ORIGINAL content release.

This is a bookkeeping and technical gate, not a copyright detector or
guarantee of monetization. It does not publish, contact a service, or approve
a release. A person must inspect the actual final media and rights evidence.
"""
from __future__ import annotations

import argparse
from datetime import date, datetime
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
from urllib.parse import urlsplit

CHANNELS = {"asset_vault": "@theassetvault000", "sitcom_vault": "@sitcomvaultdaily"}
ORIGINS = {"self_created", "original_generated", "licensed_stock", "public_domain"}
EXTERNAL_ORIGINS = {"licensed_stock", "public_domain"}
ROLES = {"script", "storyboard", "visual_source", "narration", "music", "sound_effect",
         "thumbnail", "video", "rights_evidence"}
REQUIRED_DRAFT = {"script", "storyboard"}
REQUIRED_RELEASE = REQUIRED_DRAFT | {"visual_source", "narration", "thumbnail", "video"}
SINGULAR = {"script", "storyboard", "narration", "thumbnail", "video"}
CHECKS = (
    "source_facts_verified", "commercial_rights_verified", "original_value_not_template",
    "no_repurposed_tv_social_clips", "no_impersonation_or_misleading_media",
    "thumbnail_and_metadata_accurate", "final_video_and_audio_reviewed",
    "ai_disclosure_reviewed", "channel_rights_audit_reviewed",
)


class PreflightError(ValueError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise PreflightError(message)


def nonblank(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def iso_date(value: object) -> bool:
    try:
        return isinstance(value, str) and date.fromisoformat(value).isoformat() == value
    except ValueError:
        return False


def asset_path(root: Path, rel: str) -> Path:
    require(nonblank(rel) and not Path(rel).is_absolute() and ".." not in Path(rel).parts,
            f"Asset path must be package-relative: {rel!r}")
    p = (root / rel).resolve()
    require(p.is_relative_to(root.resolve()) and p.is_file() and p.stat().st_size > 0,
            f"Asset missing, empty or outside package: {rel!r}")
    return p


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def read_manifest(path: Path) -> dict:
    def pairs(items):
        result = {}
        for key, value in items:
            require(key not in result, f"Duplicate JSON key: {key}")
            result[key] = value
        return result
    data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=pairs)
    require(isinstance(data, dict), "Manifest must be an object")
    return data


def validate_common(data: dict, root: Path) -> dict[str, list[Path]]:
    require(type(data.get("schema_version")) is int and data["schema_version"] == 1,
            "Unsupported manifest version")
    require(nonblank(data.get("episode_id")) and bool(re.fullmatch(r"[a-z0-9][a-z0-9_-]{2,79}", data["episode_id"])),
            "Invalid episode_id")
    channel = data.get("channel")
    require(isinstance(channel, str) and channel in CHANNELS and data.get("handle") == CHANNELS[channel],
            "Channel key and exact handle must match the allowlist")
    require(data.get("format") in ("long_form", "short"), "Invalid format")
    metadata = data.get("metadata")
    require(isinstance(metadata, dict), "Metadata must be an object")
    require(nonblank(metadata.get("title")) and len(metadata["title"]) <= 100, "Title required (max 100 characters)")
    require(nonblank(metadata.get("description")) and len(metadata["description"]) <= 5000,
            "Description required (max 5000 characters)")
    tags = metadata.get("tags")
    require(isinstance(tags, list) and all(nonblank(t) for t in tags)
            and len(set(t.casefold() for t in tags)) == len(tags)
            and len(",".join(tags)) <= 450, "Tags must be unique, relevant text; 450-character internal maximum")
    require(metadata.get("made_for_kids") is False, "This production lane is for general-audience, not made-for-kids content")
    editorial = data.get("editorial")
    require(isinstance(editorial, dict), "Editorial record required")
    for key in ("question", "audience_value", "original_approach"):
        require(nonblank(editorial.get(key)), f"Missing editorial {key}")
    claims = editorial.get("claims")
    require(isinstance(claims, list) and len(claims) > 0, "Claim/analysis ledger cannot be empty")
    for claim in claims:
        require(isinstance(claim, dict) and nonblank(claim.get("statement")), "Claim statement required")
        require(claim.get("kind") in ("fact", "analysis", "hypothetical"), "Claim kind must be factual, analysis or hypothetical")
        if claim["kind"] == "fact":
            require(nonblank(claim.get("source_url")), "Factual claims need a primary/reliable source URL")
            url = urlsplit(claim["source_url"])
            require(url.scheme == "https" and bool(url.hostname) and not url.username and not url.password,
                    "Factual source must be a valid HTTPS URL")
            require(iso_date(claim.get("checked_on")), "Factual source needs ISO check date")
    assets = data.get("assets")
    require(isinstance(assets, list), "Asset registry must be a list")
    role_map: dict[str, list[Path]] = {}
    by_path = {}
    resolved_paths = set()
    for entry in assets:
        require(isinstance(entry, dict), "Asset record must be an object")
        require(entry.get("role") in ROLES, "Unknown asset role")
        role, origin = entry["role"], entry.get("origin")
        require(origin in ORIGINS, "Unknown/repurposed asset origin is not allowed")
        require(nonblank(entry.get("evidence")), f"Rights/provenance evidence required for {role}")
        require(entry.get("contains_third_party_clips") is False,
                "Third-party TV, film, social or podcast clips are prohibited in this lane")
        require(origin not in EXTERNAL_ORIGINS or role in {"visual_source", "music", "sound_effect"},
                "Only clearly cleared stock or public-domain visual/audio source assets are permitted")
        rel = entry.get("path")
        require(nonblank(rel), "Asset path required")
        p = asset_path(root, rel)
        require(rel not in by_path and p not in resolved_paths, f"Duplicate asset: {rel}")
        by_path[rel] = entry
        resolved_paths.add(p)
        role_map.setdefault(role, []).append(p)
    for rel, entry in by_path.items():
        if entry["origin"] in EXTERNAL_ORIGINS:
            require(nonblank(entry.get("rights_evidence_path"))
                    and entry["rights_evidence_path"] in by_path
                    and by_path[entry["rights_evidence_path"]]["role"] == "rights_evidence",
                    f"External asset needs saved license/public-domain documentation: {rel}")
    require(REQUIRED_DRAFT.issubset(role_map), "Draft needs original script and storyboard")
    for role in SINGULAR:
        require(len(role_map.get(role, [])) <= 1, f"Only one {role} file may be registered")
    return role_map


def probe_video(path: Path, fmt: str) -> None:
    require(path.suffix.casefold() == ".mp4", "Final render must be MP4")
    try:
        result = subprocess.run(
            ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)],
            capture_output=True, check=True, text=True, timeout=30
        )
        obj = json.loads(result.stdout)
        videos = [s for s in obj["streams"] if s.get("codec_type") == "video"]
        audios = [s for s in obj["streams"] if s.get("codec_type") == "audio"]
        duration = float(obj["format"]["duration"])
        width, height = videos[0]["width"], videos[0]["height"]
        fps = float(Fraction(videos[0]["avg_frame_rate"]))
    except (OSError, subprocess.SubprocessError, ValueError, ZeroDivisionError, KeyError, IndexError) as exc:
        raise PreflightError(f"ffprobe could not verify final render: {exc}") from exc
    require(len(videos) == 1 and bool(audios), "Final render needs a video stream and narration/audio stream")
    target = (1920, 1080) if fmt == "long_form" else (1080, 1920)
    require((width, height) == target, f"Wrong dimensions: expected {target}")
    require(math.isfinite(fps) and abs(fps - 60.0) <= 0.1, "Project 60 fps target not met")
    require(math.isfinite(duration) and duration > 0, "Invalid video duration")
    if fmt == "short":
        require(duration <= 180.0, "Short exceeds this lane's 180-second limit")


def fingerprint(data: dict, root: Path) -> str:
    """Bind the review to metadata AND bytes of every registered asset."""
    payload = {k: v for k, v in data.items() if k != "approval"}
    hashes = sorted((a["path"], sha256(asset_path(root, a["path"]))) for a in data["assets"])
    encoded = json.dumps({"manifest": payload, "asset_sha256": hashes},
                         sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def require_release_ready(data: dict, root: Path, *, require_approval: bool = True) -> str:
    roles = validate_common(data, root)
    require(REQUIRED_RELEASE.issubset(roles),
            "Release needs script, storyboard, visual source, narration, thumbnail and final video")
    review = data.get("review")
    require(isinstance(review, dict) and all(review.get(key) is True for key in CHECKS),
            "Every manual editorial/rights/channel and render check must be explicitly true")
    md = data["metadata"]
    require(type(md.get("ai_disclosure_required")) is bool
            and type(md.get("upload_ai_setting")) is bool
            and (not md["ai_disclosure_required"] or md["upload_ai_setting"]),
            "Record reviewed AI disclosure and an upload setting that satisfies it")
    require(roles["thumbnail"][0].suffix.casefold() in {".png", ".jpg", ".jpeg"},
            "Thumbnail must be PNG or JPEG")
    for audio in roles.get("narration", []):
        require(audio.suffix.casefold() in {".wav", ".mp3", ".m4a", ".aac", ".flac"}, "Narration file must be audio")
    probe_video(roles["video"][0], data["format"])
    digest = fingerprint(data, root)
    if require_approval:
        approval = data.get("approval")
        require(isinstance(approval, dict) and nonblank(approval.get("reviewer"))
                and nonblank(approval.get("approved_at"))
                and nonblank(approval.get("approval_reference"))
                and approval.get("fingerprint") == digest,
                "Record an actual owner's exact-content approval with matching fingerprint; re-review after any change")
        try:
            parsed = datetime.fromisoformat(approval["approved_at"].replace("Z", "+00:00"))
        except ValueError as exc:
            raise PreflightError("Approval requires an ISO-8601 timestamp") from exc
        require(parsed.tzinfo is not None, "Approval timestamp requires timezone")
    return digest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--stage", choices=("draft", "fingerprint", "release"), default="draft")
    args = parser.parse_args()
    try:
        path = args.manifest.resolve()
        data = read_manifest(path)
        root = path.parent
        if args.stage == "draft":
            validate_common(data, root)
            print("DRAFT VALID — not reviewed or eligible for publication.")
        else:
            digest = require_release_ready(data, root, require_approval=args.stage == "release")
            if args.stage == "fingerprint":
                print(f"READY FOR OWNER REVIEW ONLY — record the exact approval separately.\n{digest}")
            else:
                print(f"LOCAL PREFLIGHT PASSED — fingerprint {digest}\nNo upload has occurred. YouTube independently reviews eligibility.")
        return 0
    except (PreflightError, OSError, ValueError, TypeError, KeyError) as exc:
        print(f"HOLD: {exc}")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
