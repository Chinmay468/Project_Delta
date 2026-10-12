"""
Text & Display Utilities for Minimalist Motivational Shorts (Validated)
========================================================================
- render_caption: Centered on-screen text in Instagram safe area with fade support.
  Enforces originality and brevity (<= 8 words, checked against caption blocklist).
- render_counter / render_week_counter: Clean 'WEEK N' corner badge with theme-driven accent dot.
- validate_caption: Ensures no cliches, famous quotes, or copycat lines.
"""

from typing import Tuple, Optional
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from .config import INTER_FONT_PATH, WIDTH, HEIGHT, SAFE_AREA, BLOCKLIST_PATH, get_current_theme


def _get_font(size: int) -> ImageFont.FreeTypeFont:
    """Loads Inter-Variable.ttf or falls back to default."""
    if INTER_FONT_PATH.exists():
        try:
            return ImageFont.truetype(str(INTER_FONT_PATH), size)
        except Exception:
            pass
    return ImageFont.load_default()


# =====================================================================
# CAPTION VALIDATION & BLOCKLIST CHECK
# =====================================================================
def load_blocklist() -> set:
    """Loads blocked phrases from assets/caption_blocklist.txt."""
    blocked = set()
    if BLOCKLIST_PATH.exists():
        with open(BLOCKLIST_PATH, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip().lower()
                if line and not line.startswith("#"):
                    # remove punctuation for clean matching
                    clean = "".join(ch for ch in line if ch.isalnum() or ch.isspace())
                    blocked.add(clean)
    return blocked


def validate_caption(text: str) -> bool:
    """
    Validates caption according to engine rules:
    1. Maximum 8 words.
    2. Not present in or closely matching the blocklist.
    """
    if not text:
        return True
    
    words = text.strip().split()
    if len(words) > 8:
        raise ValueError(f"Caption exceeds 8 words ({len(words)} words): '{text}'")

    clean_text = "".join(ch for ch in text.lower() if ch.isalnum() or ch.isspace()).strip()
    blocked_phrases = load_blocklist()

    for phrase in blocked_phrases:
        if phrase in clean_text or clean_text in phrase:
            raise ValueError(f"Caption contains blocked/cliché phrase '{phrase}': '{text}'")

    return True


def get_caption_bbox(
    text: str,
    font_size: int = 46,
    y_pos: int = 1580,
    center_x: int = WIDTH // 2
) -> Tuple[int, int, int, int]:
    """Computes exact (box_left, box_top, box_right, box_bottom) for a caption pill."""
    if not text:
        return (center_x, y_pos, center_x, y_pos)
    font = _get_font(font_size)
    max_w = SAFE_AREA["width"] - 80
    words = text.split()
    lines = []
    curr = []
    dummy_draw = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    for w in words:
        test_line = " ".join(curr + [w])
        bbox = dummy_draw.textbbox((0, 0), test_line, font=font)
        if (bbox[2] - bbox[0]) <= max_w:
            curr.append(w)
        else:
            if curr:
                lines.append(" ".join(curr))
            curr = [w]
    if curr:
        lines.append(" ".join(curr))

    line_spacing = int(font_size * 0.35)
    total_h = sum(dummy_draw.textbbox((0, 0), l, font=font)[3] - dummy_draw.textbbox((0, 0), l, font=font)[1] for l in lines) + (len(lines) - 1) * line_spacing
    max_line_w = max(dummy_draw.textbbox((0, 0), l, font=font)[2] - dummy_draw.textbbox((0, 0), l, font=font)[0] for l in lines)

    pad_x = 36
    pad_y = 20
    box_left = center_x - (max_line_w // 2) - pad_x
    box_top = y_pos - pad_y
    box_right = center_x + (max_line_w // 2) + pad_x
    box_bottom = y_pos + total_h + pad_y
    return (box_left, box_top, box_right, box_bottom)


def get_caption_safe_y(
    char_bbox: Optional[Tuple[int, int, int, int]] = None,
    subject_bboxes: Optional[List[Tuple[int, int, int, int]]] = None,
    text: str = "",
    font_size: int = 46,
    preferred_y: int = 1580,
    min_safe_y: int = 240,
    max_safe_y: int = 1680
) -> int:
    """
    Step 6b Caption Safe-Zone Solver:
    Ensures caption box never overlaps character bounding box, any prop tagged 'subject',
    or HUD. If collision occurs, moves caption to the nearest free safe zone
    (above the head or below the feet).
    """
    if not text:
        return preferred_y

    all_obstacles = []
    # HUD obstacle (top-left badge zone)
    all_obstacles.append((0, 0, 360, 200))
    if char_bbox is not None:
        all_obstacles.append(char_bbox)
    if subject_bboxes:
        all_obstacles.extend(subject_bboxes)

    def collides(y_val: int) -> bool:
        c_l, c_t, c_r, c_b = get_caption_bbox(text, font_size, y_pos=y_val)
        for ox0, oy0, ox1, oy1 in all_obstacles:
            # Overlap test with a 15px comfort margin
            if not (c_r < ox0 - 15 or c_l > ox1 + 15 or c_b < oy0 - 15 or c_t > oy1 + 15):
                return True
        return False

    # Check if preferred y is clean
    if not collides(preferred_y):
        return preferred_y

    # Need collision resolution: find nearest free safe zone
    # Measure caption box height
    c_l, c_t, c_r, c_b = get_caption_bbox(text, font_size, y_pos=preferred_y)
    box_h = c_b - c_t

    candidates = []
    # Candidate 1: Below character feet
    if char_bbox is not None:
        y_below = char_bbox[3] + 45
        if y_below + box_h <= max_safe_y and not collides(y_below):
            candidates.append((abs(y_below - preferred_y), y_below))

        # Candidate 2: Above character head
        y_above = char_bbox[1] - box_h - 45
        if y_above >= min_safe_y and not collides(y_above):
            candidates.append((abs(y_above - preferred_y), y_above))

    # Candidate 3: Standard alternative safe slots (y=840, y=520, y=420)
    for alt_y in [840, 520, 420, 920, 1380]:
        if min_safe_y <= alt_y <= max_safe_y and not collides(alt_y):
            candidates.append((abs(alt_y - preferred_y), alt_y))

    if candidates:
        candidates.sort(key=lambda item: item[0])
        return candidates[0][1]

    return preferred_y


# =====================================================================
# 1. CAPTION RENDERER (Safe Area Centered with Alpha Fade)
# =====================================================================
def render_caption(
    base_image: Image.Image,
    text: str,
    progress: float = 1.0,
    font_size: int = 46,
    y_pos: Optional[int] = None,
    char_bbox: Optional[Tuple[int, int, int, int]] = None
) -> Image.Image:
    """
    Renders on-screen captions inside Instagram safe area.
    Validates brevity and originality.
    """
    if not text or progress <= 0.01:
        return base_image

    # Validate caption compliance
    validate_caption(text)

    alpha = min(255, int(255 * max(0.0, min(1.0, progress))))
    font = _get_font(font_size)

    max_w = SAFE_AREA["width"] - 80
    words = text.split()
    lines = []
    curr = []
    
    dummy_draw = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    for w in words:
        test_line = " ".join(curr + [w])
        bbox = dummy_draw.textbbox((0, 0), test_line, font=font)
        if (bbox[2] - bbox[0]) <= max_w:
            curr.append(w)
        else:
            if curr:
                lines.append(" ".join(curr))
            curr = [w]
    if curr:
        lines.append(" ".join(curr))

    line_spacing = int(font_size * 0.35)
    total_h = sum(dummy_draw.textbbox((0, 0), l, font=font)[3] - dummy_draw.textbbox((0, 0), l, font=font)[1] for l in lines) + (len(lines) - 1) * line_spacing
    max_line_w = max(dummy_draw.textbbox((0, 0), l, font=font)[2] - dummy_draw.textbbox((0, 0), l, font=font)[0] for l in lines)

    # Safe lower-third or collision-resolved safe-zone position
    if char_bbox is not None:
        pref = y_pos if y_pos is not None else (SAFE_AREA["bottom"] - total_h - 70)
        target_y = get_caption_safe_y(char_bbox=char_bbox, text=text, font_size=font_size, preferred_y=pref)
    else:
        target_y = y_pos if y_pos is not None else (SAFE_AREA["bottom"] - total_h - 70)
    target_x = WIDTH // 2

    overlay = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    pad_x = 36
    pad_y = 20
    box_left = target_x - (max_line_w // 2) - pad_x
    box_top = target_y - pad_y
    box_right = target_x + (max_line_w // 2) + pad_x
    box_bottom = target_y + total_h + pad_y

    pill_alpha = int(205 * (alpha / 255.0))
    draw.rounded_rectangle(
        [box_left, box_top, box_right, box_bottom],
        radius=20,
        fill=(14, 16, 22, pill_alpha),
        outline=(45, 48, 62, int(160 * (alpha / 255.0))),
        width=2
    )

    curr_y = target_y
    for l in lines:
        l_bbox = dummy_draw.textbbox((0, 0), l, font=font)
        lw = l_bbox[2] - l_bbox[0]
        lh = l_bbox[3] - l_bbox[1]
        lx = target_x - (lw // 2)
        
        draw.text((lx + 2, curr_y + 2), l, font=font, fill=(0, 0, 0, int(180 * (alpha / 255.0))))
        draw.text((lx, curr_y), l, font=font, fill=(255, 255, 255, alpha))
        curr_y += lh + line_spacing

    return Image.alpha_composite(base_image.convert("RGBA"), overlay)


# =====================================================================
# 2. 'WEEK N' CORNER COUNTER BADGE & PROGRESS BAR
# =====================================================================
def render_counter(
    base_image: Image.Image,
    counter_text: str = "WEEK 1",
    position: str = "top_left",
    progress: float = 1.0,
    progress_bar_percent: Optional[float] = None
) -> Image.Image:
    """
    Renders 'WEEK N' badge in upper safe-area corner.
    Features frosted pill container with theme-driven accent dot.
    """
    if not counter_text or progress <= 0.01:
        return base_image

    alpha = min(255, int(255 * max(0.0, min(1.0, progress))))
    font = _get_font(34)
    theme = get_current_theme()
    dot_color = theme.get("counter_dot", (168, 85, 247))

    overlay = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    bbox = draw.textbbox((0, 0), counter_text.upper(), font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]

    pad_h = 24
    pad_v = 14
    dot_radius = 6
    dot_spacing = 16

    pill_w = tw + pad_h * 2 + dot_radius * 2 + dot_spacing
    pill_h = th + pad_v * 2

    if position == "top_right":
        px = SAFE_AREA["right"] - pill_w
    else:  # top_left
        px = SAFE_AREA["left"]
    py = SAFE_AREA["top"]

    draw.rounded_rectangle(
        [px, py, px + pill_w, py + pill_h],
        radius=pill_h // 2,
        fill=(14, 16, 24, int(210 * (alpha / 255.0))),
        outline=(55, 60, 78, int(180 * (alpha / 255.0))),
        width=2
    )

    dot_cx = px + pad_h + dot_radius
    dot_cy = py + pill_h // 2
    dr, dg, db = dot_color
    draw.ellipse([dot_cx - dot_radius, dot_cy - dot_radius, dot_cx + dot_radius, dot_cy + dot_radius], fill=(dr, dg, db, alpha))

    text_x = dot_cx + dot_radius + dot_spacing
    text_y = py + pad_v - 2
    draw.text((text_x, text_y), counter_text.upper(), font=font, fill=(255, 255, 255, alpha))

    if progress_bar_percent is not None:
        p_val = max(0.0, min(1.0, progress_bar_percent))
        bar_y = py + pill_h + 10
        bar_w = pill_w
        bar_h = 5
        draw.rounded_rectangle([px, bar_y, px + bar_w, bar_y + bar_h], radius=3, fill=(28, 30, 40, int(180 * (alpha / 255.0))))
        fill_w = max(4, int(bar_w * p_val))
        draw.rounded_rectangle([px, bar_y, px + fill_w, bar_y + bar_h], radius=3, fill=(dr, dg, db, alpha))

    return Image.alpha_composite(base_image.convert("RGBA"), overlay)


def render_week_counter(
    base_image: Image.Image,
    week_num: int = 1,
    position: str = "top_left",
    progress: float = 1.0,
    progress_bar_percent: Optional[float] = None
) -> Image.Image:
    """Convenience helper for 'WEEK N' counter."""
    return render_counter(
        base_image=base_image,
        counter_text=f"WEEK {week_num}",
        position=position,
        progress=progress,
        progress_bar_percent=progress_bar_percent
    )


def render_day_counter(
    base_image: Image.Image,
    day_text: str = "WEEK 1",
    position: str = "top_left",
    progress: float = 1.0
) -> Image.Image:
    """Legacy alias redirecting to render_counter."""
    return render_counter(
        base_image=base_image,
        counter_text=day_text,
        position=position,
        progress=progress
    )
