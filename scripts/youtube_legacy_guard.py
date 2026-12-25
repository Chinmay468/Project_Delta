"""Fail-closed policy for the two legacy repurposed-content YouTube queues.

This does not disable Instagram, Facebook, or Just Nature. Original releases
must use the separately reviewed original_content workflow, not upload_short.
"""

BLOCKED = frozenset({"asset_vault", "sitcom_vault", "@theassetvault000", "@sitcomvaultdaily"})

def is_legacy_youtube_blocked(channel: str | None) -> bool:
    return isinstance(channel, str) and channel.strip().casefold() in BLOCKED


def require_legacy_youtube_allowed(channel: str | None) -> None:
    if is_legacy_youtube_blocked(channel):
        raise RuntimeError("Legacy YouTube uploads are paused; use reviewed original-content packages.")
