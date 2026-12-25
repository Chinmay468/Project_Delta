# Original-content lane (offline, preflight only)

This lane is deliberately separate from the old clip queues and publishers. It neither uploads nor changes channel settings. Use it for original videos for Asset Vault and Sitcom Vault Daily. It does not certify compliance; a reviewer must verify actual content and rights.

## Quick start from the repo root
```sh
python -m original_content.inventory --channel all
python -m original_content.preflight original_content/pilots/nokia/manifest.json --stage draft
python -m original_content.preflight original_content/pilots/comedy/manifest.json --stage draft
python -m unittest discover -s tests -p 'test_original_content.py' -v
```

No paid package or network connection is needed. Final video verification uses FFmpeg's `ffprobe` already required by Delta. The two starter packages are explicitly **draft**: narration text and visual directions, not rendered files. Their source facts and proposed production must be rechecked before release.

## One package per episode
Copy a pilot into a **new local working directory**. Store script, storyboard, source illustrations/graphics, narration recording, optional authorized music/SFX, thumbnail and final MP4 there. Register every source and deliverable in `assets`, with:
- role, package-relative path, origin (self-created, original-generated, licensed stock or public domain), specific evidence explaining creation or commercial rights, and `contains_third_party_clips: false`.
- For allowed stock/public-domain materials, add a separate `rights_evidence` file containing license terms, source, permission and attribution requirements, and point to it with `rights_evidence_path`. TV/film/social/podcast clips are prohibited by this lane's deliberately conservative policy even when permission might otherwise be available. No downloaded third-party clips, celebrity imitation or borrowed music. Do not mislabel asset origins.
- Keep original files, edit decisions, licenses, source URLs and project history. Source citations in a claim ledger grant no media rights.

The metadata includes final exact title, description, tags, intended audience and reviewed AI disclosure. Each factual claim needs a HTTPS source and check date; distinguish opinion and hypothetical illustration.

## Review mechanism

1. `--stage draft` checks basic manifest, source records and draft files. It never means ready to publish.
2. Render original media with a separate local editor/renderer. Use 1920×1080 (long-form) or 1080×1920 (Shorts), 60 fps target, MP4, narration/audio, legible thumbnail. Review actual picture and audio; a quality frame rate alone does not guarantee good motion.
3. Complete all manual review checks listed in `preflight.CHECKS`, including rights, source facts, genuine originality, audience settings, final media and a channel-wide legacy audit. For realistic synthetic material, honor YouTube's disclosure rules. Never set flags to true before checking.
4. Register final media bytes and run `python -m original_content.preflight path/to/manifest.json --stage fingerprint`. This will only succeed after release prerequisites and ffprobe checks pass; it prints a digest binding the final package.
5. Obtain exact approval from the owner for the rendered video, channel, title, description, thumbnail, AI setting and fingerprint. Record it in the manifest's `approval` object: `reviewer`, `approved_at` (ISO timestamp with zone), `approval_reference` (e.g. a message identifier), and `fingerprint`.
6. Run `--stage release`. If a registered byte, field, or review flag changes the fingerprint invalidates. This is a manual approval record, **not cryptographic identity verification**. Nothing is uploaded even after success. The first pilots should be uploaded manually in Studio after separate approval; initially use private preview and check restrictions. Later build a separate API publisher only if needed, with verified destination channel, private-first and explicit owner-approved promotion. Do not send original content through the legacy `upload_short` adapter.

## Retiring legacy posting
The proposed branch converts the two legacy YouTube scheduled jobs to manual read-only inventory jobs. The legacy publisher also refuses mutation, dry-run downloads and delete-scheduled attempts for those two channels. No queue JSON or Instagram/Facebook/Just Nature workflows are changed. The Windows sitcom Shorts task installer and upload entry point, plus the Asset Vault bulk scheduler, also stop before queue or authorization access. Audit other local jobs, older checkouts and scheduled Studio videos before deployment.

See [the complete plan](../docs/YOUTUBE_MONETIZATION_PLAN.md).
