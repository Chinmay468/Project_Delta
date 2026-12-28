"""Policy guard for the two YouTube queues.

Currently disabled (`LEGACY_YOUTUBE_HOLD = False`) so daily 1-video/day
automated publishing runs normally across Asset Vault and Sitcom Vault.
Original-content pilots and preflight remain isolated under original_content/.
"""

BLOCKED = frozenset({"asset_vault", "sitcom_vault", "@theassetvault000", "@sitcomvaultdaily"})
LEGACY_YOUTUBE_HOLD = False


def is_legacy_youtube_blocked(channel: str | None) -> bool:
    if not LEGACY_YOUTUBE_HOLD:
        return False
    return isinstance(channel, str) and channel.strip().casefold() in BLOCKED


def require_legacy_youtube_allowed(channel: str | None) -> None:
    if is_legacy_youtube_blocked(channel):
        raise RuntimeError("Legacy YouTube uploads are paused; use reviewed original-content packages.")
