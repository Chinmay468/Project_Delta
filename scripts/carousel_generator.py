"""
Sitcom Vault Daily — Text-Only Instagram Carousel Generator
============================================================
Generates 1080x1350 (4:5 portrait) carousel slides with modern, high-contrast,
text-only graphic typography for @sitcomvaultdaily.

100% copyright-safe: zero episode screengrabs, video frames, or external media.
Clean typography, high-conversion visual hierarchy, safe area padding,
and built-in CTAs designed for maximum Instagram saves, shares, and comments.

Usage:
  python scripts/carousel_generator.py --sample
  python scripts/carousel_generator.py --list
  python scripts/carousel_generator.py --render <CAROUSEL_ID>
  python scripts/carousel_generator.py --render-all
"""

import os
import sys
import json
import argparse
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

# Force UTF-8 on Windows
if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data"
OUTPUT_DIR = REPO_ROOT / "media_output" / "carousels"
BACKLOG_FILE = DATA_DIR / "carousel_backlog.json"

# Canvas Dimensions (Instagram Portrait 4:5)
CANVAS_WIDTH = 1080
CANVAS_HEIGHT = 1350

# Margins & Safe Areas
MARGIN_LEFT = 80
MARGIN_RIGHT = 1000  # width 920
CONTENT_WIDTH = MARGIN_RIGHT - MARGIN_LEFT
SAFE_TOP = 110
SAFE_BOTTOM = 1240

# Font Configuration (Windows Fonts)
FONT_DIR = Path("C:/Windows/Fonts")


def get_font(font_type="bold", size=32):
    """Loads appropriate system font with graceful fallbacks."""
    font_map = {
        "bold": ["segoeuib.ttf", "arialbd.ttf", "trebucbd.ttf"],
        "regular": ["segoeui.ttf", "arial.ttf", "trebuc.ttf"],
        "italic": ["segoeuii.ttf", "ariali.ttf"],
        "light": ["segoeuil.ttf", "segoeui.ttf", "arial.ttf"]
    }
    candidates = font_map.get(font_type, ["segoeuib.ttf"])
    for f in candidates:
        fp = FONT_DIR / f
        if fp.exists():
            try:
                return ImageFont.truetype(str(fp), int(size))
            except Exception:
                continue
    return ImageFont.load_default()


# Curated Theme Color Palettes
THEMES = {
    "tbbt_sheldon": {
        "bg": (13, 17, 23),             # Deep Carbon Navy
        "card_bg": (22, 27, 34),        # Elevated Slate Card
        "card_border": (48, 54, 61),    # Border outline
        "accent": (255, 184, 0),        # Sheldon Flash Gold
        "accent_secondary": (245, 158, 11),
        "text_primary": (255, 255, 255),
        "text_secondary": (226, 232, 240),
        "text_muted": (148, 163, 184),
        "badge_bg": (35, 30, 20)
    },
    "himym_yellow": {
        "bg": (11, 15, 25),             # Midnight Navy
        "card_bg": (21, 30, 46),        # Blue Charcoal Card
        "card_border": (40, 53, 77),
        "accent": (255, 210, 0),        # Yellow Umbrella
        "accent_secondary": (56, 189, 248), # Suit Blue
        "text_primary": (255, 255, 255),
        "text_secondary": (241, 245, 249),
        "text_muted": (148, 163, 184),
        "badge_bg": (38, 35, 20)
    },
    "crimson_debate": {
        "bg": (20, 13, 18),             # Dark Obsidian Crimson
        "card_bg": (33, 20, 29),
        "card_border": (74, 37, 60),
        "accent": (255, 51, 102),       # Electric Coral Crimson
        "accent_secondary": (255, 107, 107),
        "text_primary": (255, 255, 255),
        "text_secondary": (254, 226, 226),
        "text_muted": (168, 130, 148),
        "badge_bg": (42, 18, 28)
    },
    "emerald_trivia": {
        "bg": (11, 20, 17),             # Dark Emerald Forest
        "card_bg": (20, 36, 30),
        "card_border": (37, 72, 59),
        "accent": (0, 230, 153),        # Electric Mint Emerald
        "accent_secondary": (52, 211, 153),
        "text_primary": (255, 255, 255),
        "text_secondary": (230, 247, 240),
        "text_muted": (123, 168, 150),
        "badge_bg": (16, 38, 30)
    },
    "midnight_purple": {
        "bg": (17, 13, 29),             # Cosmic Violet
        "card_bg": (29, 22, 51),
        "card_border": (65, 50, 110),
        "accent": (179, 102, 255),      # Neon Violet
        "accent_secondary": (192, 132, 252),
        "text_primary": (255, 255, 255),
        "text_secondary": (243, 232, 255),
        "text_muted": (157, 139, 194),
        "badge_bg": (32, 22, 56)
    }
}


def wrap_text(text: str, font: ImageFont.FreeTypeFont, max_width: int, draw: ImageDraw.ImageDraw) -> list:
    """Wraps text into lines that do not exceed max_width in pixels."""
    if not text:
        return []
    words = text.split()
    lines = []
    current_line = []

    for word in words:
        test_line = " ".join(current_line + [word])
        bbox = draw.textbbox((0, 0), test_line, font=font)
        w = bbox[2] - bbox[0]
        if w <= max_width:
            current_line.append(word)
        else:
            if current_line:
                lines.append(" ".join(current_line))
                current_line = [word]
            else:
                # Word itself is wider than max_width
                lines.append(word)
                current_line = []
    if current_line:
        lines.append(" ".join(current_line))
    return lines


def draw_header_and_footer(draw: ImageDraw.ImageDraw, tag: str, current_slide: int, total_slides: int, theme: dict, is_last_slide: bool = False):
    """Draws top tag pill, slide index, and bottom footer branding with clean vector arrows."""
    # TOP PILL
    tag_text = tag.upper().strip()
    tag_font = get_font("bold", 20)
    tag_bbox = draw.textbbox((0, 0), tag_text, font=tag_font)
    tag_w = tag_bbox[2] - tag_bbox[0]
    pill_w = tag_w + 36
    pill_h = 38
    pill_x1 = MARGIN_LEFT
    pill_y1 = SAFE_TOP
    draw.rounded_rectangle(
        [(pill_x1, pill_y1), (pill_x1 + pill_w, pill_y1 + pill_h)],
        radius=10,
        fill=theme["badge_bg"],
        outline=theme["accent"],
        width=2
    )
    draw.text((pill_x1 + 18, pill_y1 + 8), tag_text, fill=theme["accent"], font=tag_font)

    # TOP SLIDE COUNTER (e.g. "02 / 07")
    counter_font = get_font("bold", 22)
    counter_text = f"{current_slide:02d} / {total_slides:02d}"
    c_bbox = draw.textbbox((0, 0), counter_text, font=counter_font)
    c_w = c_bbox[2] - c_bbox[0]
    draw.text((MARGIN_RIGHT - c_w, SAFE_TOP + 8), counter_text, fill=theme["text_muted"], font=counter_font)

    # BOTTOM FOOTER: BRANDING
    footer_y = SAFE_BOTTOM + 20
    brand_font = get_font("bold", 22)
    brand_text = "@sitcomvaultdaily"
    draw.text((MARGIN_LEFT, footer_y), brand_text, fill=theme["text_muted"], font=brand_font)

    # BOTTOM FOOTER: SWIPE OR CALL TO ACTION (WITH VECTOR ARROWS)
    swipe_font = get_font("bold", 22)
    if is_last_slide:
        action_text = "SAVE & COMMENT  "
        action_color = theme["accent"]
    else:
        action_text = "SWIPE  "
        action_color = theme["text_secondary"]
    
    a_bbox = draw.textbbox((0, 0), action_text, font=swipe_font)
    a_w = a_bbox[2] - a_bbox[0]
    text_x = MARGIN_RIGHT - a_w - 18
    draw.text((text_x, footer_y), action_text, fill=action_color, font=swipe_font)
    
    # Draw crisp double arrow >> vectors
    arr_x = MARGIN_RIGHT - 14
    arr_y = footer_y + 14
    # Chevron 1
    draw.polygon([(arr_x - 10, arr_y - 7), (arr_x - 3, arr_y), (arr_x - 10, arr_y + 7)], fill=action_color)
    # Chevron 2
    draw.polygon([(arr_x - 2, arr_y - 7), (arr_x + 5, arr_y), (arr_x - 2, arr_y + 7)], fill=action_color)


def render_cover_slide(slide_data: dict, current_slide: int, total_slides: int, theme: dict) -> Image.Image:
    """Renders the Cover / Hook slide (Slide 1)."""
    img = Image.new("RGB", (CANVAS_WIDTH, CANVAS_HEIGHT), color=theme["bg"])
    draw = ImageDraw.Draw(img)

    tag = slide_data.get("tag", "SITCOM VAULT DAILY")
    draw_header_and_footer(draw, tag, current_slide, total_slides, theme, is_last_slide=False)

    y = SAFE_TOP + 120

    # Eyebrow / Sub-tag
    eyebrow = slide_data.get("eyebrow", "DEFINITIVE RANKING").upper()
    if eyebrow:
        eyebrow_font = get_font("bold", 26)
        draw.text((MARGIN_LEFT, y), eyebrow, fill=theme["accent"], font=eyebrow_font)
        y += 50

    # Title with auto-scaling to prevent overflow
    title = slide_data.get("title", "")
    title_size = 64
    if len(title) > 45:
        title_size = 54
    elif len(title) > 35:
        title_size = 58
    title_font = get_font("bold", title_size)
    title_lines = wrap_text(title, title_font, CONTENT_WIDTH, draw)

    for line in title_lines:
        draw.text((MARGIN_LEFT, y), line, fill=theme["text_primary"], font=title_font)
        y += int(title_size * 1.25)

    # Accent decorative bar
    y += 15
    draw.rounded_rectangle([(MARGIN_LEFT, y), (MARGIN_LEFT + 120, y + 8)], radius=4, fill=theme["accent"])
    y += 45

    # Subtitle
    subtitle = slide_data.get("subtitle", "")
    if subtitle:
        sub_font = get_font("regular", 34)
        sub_lines = wrap_text(subtitle, sub_font, CONTENT_WIDTH, draw)
        for line in sub_lines:
            draw.text((MARGIN_LEFT, y), line, fill=theme["text_secondary"], font=sub_font)
            y += 48
        y += 20

    # Preview Teaser Card at bottom of content
    preview = slide_data.get("preview_quote", "")
    if preview:
        card_y1 = max(y + 30, 880)
        card_y2 = min(card_y1 + 190, SAFE_BOTTOM - 20)
        draw.rounded_rectangle(
            [(MARGIN_LEFT, card_y1), (MARGIN_RIGHT, card_y2)],
            radius=20,
            fill=theme["card_bg"],
            outline=theme["card_border"],
            width=2
        )
        # Left accent stripe
        draw.rounded_rectangle(
            [(MARGIN_LEFT, card_y1), (MARGIN_LEFT + 10, card_y2)],
            radius=4,
            fill=theme["accent"]
        )

        p_label_font = get_font("bold", 20)
        draw.text((MARGIN_LEFT + 36, card_y1 + 30), "INSIDE THIS BREAKDOWN:", fill=theme["accent"], font=p_label_font)

        p_font = get_font("italic", 30)
        p_lines = wrap_text(preview, p_font, CONTENT_WIDTH - 80, draw)
        py = card_y1 + 72
        for pline in p_lines[:2]:
            draw.text((MARGIN_LEFT + 36, py), pline, fill=theme["text_primary"], font=p_font)
            py += 44

    return img


def render_ranking_slide(slide_data: dict, current_slide: int, total_slides: int, theme: dict) -> Image.Image:
    """Renders a Ranking or Content analysis slide."""
    img = Image.new("RGB", (CANVAS_WIDTH, CANVAS_HEIGHT), color=theme["bg"])
    draw = ImageDraw.Draw(img)

    tag = slide_data.get("tag", "SITCOM VAULT DAILY")
    draw_header_and_footer(draw, tag, current_slide, total_slides, theme, is_last_slide=False)

    y = SAFE_TOP + 90

    # Badge (e.g. "#05 — THE RUNNER UP")
    badge = slide_data.get("badge", "").upper()
    if badge:
        b_font = get_font("bold", 24)
        b_bbox = draw.textbbox((0, 0), badge, font=b_font)
        b_w = b_bbox[2] - b_bbox[0]
        b_pill_w = b_w + 32
        draw.rounded_rectangle(
            [(MARGIN_LEFT, y), (MARGIN_LEFT + b_pill_w, y + 42)],
            radius=12,
            fill=theme["badge_bg"],
            outline=theme["accent"],
            width=2
        )
        draw.text((MARGIN_LEFT + 16, y + 8), badge, fill=theme["accent"], font=b_font)
        y += 65

    # Headline
    headline = slide_data.get("headline", "")
    h_size = 46 if len(headline) > 40 else 52
    h_font = get_font("bold", h_size)
    h_lines = wrap_text(headline, h_font, CONTENT_WIDTH, draw)
    for line in h_lines:
        draw.text((MARGIN_LEFT, y), line, fill=theme["text_primary"], font=h_font)
        y += int(h_size * 1.25)
    y += 20

    # Quote Box (if present)
    quote = slide_data.get("quote", "")
    if quote:
        q_font = get_font("italic", 30)
        q_lines = wrap_text(quote, q_font, CONTENT_WIDTH - 80, draw)
        q_box_h = max(110, len(q_lines) * 44 + 48)

        draw.rounded_rectangle(
            [(MARGIN_LEFT, y), (MARGIN_RIGHT, y + q_box_h)],
            radius=16,
            fill=theme["card_bg"],
            outline=theme["card_border"],
            width=2
        )
        # Accent left line
        draw.rounded_rectangle(
            [(MARGIN_LEFT, y), (MARGIN_LEFT + 8, y + q_box_h)],
            radius=4,
            fill=theme["accent"]
        )

        qy = y + 24
        for qline in q_lines:
            draw.text((MARGIN_LEFT + 36, qy), qline, fill=theme["text_secondary"], font=q_font)
            qy += 44
        y += q_box_h + 30

    # Body Analysis
    body = slide_data.get("body", "")
    if body:
        b_font = get_font("regular", 32)
        b_lines = wrap_text(body, b_font, CONTENT_WIDTH, draw)
        for bline in b_lines:
            draw.text((MARGIN_LEFT, y), bline, fill=theme["text_secondary"], font=b_font)
            y += 46
        y += 25

    # Takeaway / Rating Pill
    takeaway = slide_data.get("takeaway", "")
    if takeaway:
        t_font = get_font("bold", 22)
        t_bbox = draw.textbbox((0, 0), takeaway, font=t_font)
        t_w = t_bbox[2] - t_bbox[0]
        draw.rounded_rectangle(
            [(MARGIN_LEFT, y), (MARGIN_LEFT + t_w + 32, y + 42)],
            radius=10,
            fill=theme["card_bg"],
            outline=theme["accent_secondary"],
            width=2
        )
        draw.text((MARGIN_LEFT + 16, y + 8), takeaway, fill=theme["accent_secondary"], font=t_font)
        y += 65

    # Debate Prompt Card (Bottom of content)
    prompt = slide_data.get("debate_prompt", "")
    if prompt:
        card_y = min(SAFE_BOTTOM - 130, max(y + 10, 1070))
        draw.rounded_rectangle(
            [(MARGIN_LEFT, card_y), (MARGIN_RIGHT, card_y + 100)],
            radius=16,
            fill=theme["card_bg"],
            outline=theme["card_border"],
            width=2
        )
        p_tag_font = get_font("bold", 18)
        draw.text((MARGIN_LEFT + 30, card_y + 18), "DEBATE PROMPT:", fill=theme["accent"], font=p_tag_font)

        p_font = get_font("bold", 26)
        draw.text((MARGIN_LEFT + 30, card_y + 48), prompt, fill=theme["text_primary"], font=p_font)

    return img


def render_quiz_slide(slide_data: dict, current_slide: int, total_slides: int, theme: dict) -> Image.Image:
    """Renders a situational quiz question slide with option cards."""
    img = Image.new("RGB", (CANVAS_WIDTH, CANVAS_HEIGHT), color=theme["bg"])
    draw = ImageDraw.Draw(img)

    tag = slide_data.get("tag", "SITCOM QUIZ")
    draw_header_and_footer(draw, tag, current_slide, total_slides, theme, is_last_slide=False)

    y = SAFE_TOP + 80

    # Badge
    badge = slide_data.get("badge", "").upper()
    if badge:
        b_font = get_font("bold", 24)
        b_bbox = draw.textbbox((0, 0), badge, font=b_font)
        b_w = b_bbox[2] - b_bbox[0]
        draw.rounded_rectangle(
            [(MARGIN_LEFT, y), (MARGIN_LEFT + b_w + 32, y + 42)],
            radius=12,
            fill=theme["badge_bg"],
            outline=theme["accent"],
            width=2
        )
        draw.text((MARGIN_LEFT + 16, y + 8), badge, fill=theme["accent"], font=b_font)
        y += 60

    # Question Headline
    headline = slide_data.get("headline", "")
    h_font = get_font("bold", 42)
    h_lines = wrap_text(headline, h_font, CONTENT_WIDTH, draw)
    for line in h_lines:
        draw.text((MARGIN_LEFT, y), line, fill=theme["text_primary"], font=h_font)
        y += 52
    y += 20

    # Options (split by lines or double newlines)
    raw_body = slide_data.get("body", "")
    options = [opt.strip() for opt in raw_body.split("\n\n") if opt.strip()]

    opt_font = get_font("regular", 26)
    badge_letter_font = get_font("bold", 24)

    for opt in options:
        prefix = opt[:2] if len(opt) >= 2 and opt[1] == ")" else ""
        opt_text = opt[2:].strip() if prefix else opt

        card_h = 100
        # Calculate text lines
        wrapped = wrap_text(opt_text, opt_font, CONTENT_WIDTH - 120, draw)
        if len(wrapped) > 2:
            card_h = 125

        draw.rounded_rectangle(
            [(MARGIN_LEFT, y), (MARGIN_RIGHT, y + card_h)],
            radius=16,
            fill=theme["card_bg"],
            outline=theme["card_border"],
            width=2
        )

        # Letter badge
        if prefix:
            draw.rounded_rectangle(
                [(MARGIN_LEFT + 18, y + 18), (MARGIN_LEFT + 68, y + 68)],
                radius=10,
                fill=theme["badge_bg"],
                outline=theme["accent"],
                width=2
            )
            draw.text((MARGIN_LEFT + 32, y + 26), prefix[0], fill=theme["accent"], font=badge_letter_font)

        # Option text
        text_x = MARGIN_LEFT + 86 if prefix else MARGIN_LEFT + 24
        text_y = y + 20
        for wline in wrapped[:3]:
            draw.text((text_x, text_y), wline, fill=theme["text_secondary"], font=opt_font)
            text_y += 36

        y += card_h + 16

    # Bottom instruction
    takeaway = slide_data.get("takeaway", "Pick your letter: A, B, C, or D")
    if takeaway:
        inst_font = get_font("bold", 24)
        draw.text((MARGIN_LEFT, min(SAFE_BOTTOM - 40, y + 10)), takeaway, fill=theme["accent"], font=inst_font)

    return img


def render_cta_slide(slide_data: dict, current_slide: int, total_slides: int, theme: dict) -> Image.Image:
    """Renders high-converting Call-To-Action final slide."""
    img = Image.new("RGB", (CANVAS_WIDTH, CANVAS_HEIGHT), color=theme["bg"])
    draw = ImageDraw.Draw(img)

    tag = slide_data.get("tag", "YOUR TURN")
    draw_header_and_footer(draw, tag, current_slide, total_slides, theme, is_last_slide=True)

    y = SAFE_TOP + 100

    # Main CTA Headline
    headline = slide_data.get("headline", "Which one is your all-time favorite?")
    h_font = get_font("bold", 50)
    h_lines = wrap_text(headline, h_font, CONTENT_WIDTH, draw)
    for line in h_lines:
        draw.text((MARGIN_LEFT, y), line, fill=theme["text_primary"], font=h_font)
        y += 62
    y += 15

    # Debate Question
    debate_q = slide_data.get("debate_question", "")
    if debate_q:
        dq_font = get_font("regular", 32)
        dq_lines = wrap_text(debate_q, dq_font, CONTENT_WIDTH, draw)
        for line in dq_lines:
            draw.text((MARGIN_LEFT, y), line, fill=theme["text_secondary"], font=dq_font)
            y += 44
        y += 25

    # 3 High-Conversion Action Cards with Clean Numbered Badges
    actions = [
        ("01. COMMENT", slide_data.get("comment_cta", "Drop your answer in the comments below")),
        ("02. SAVE POST", slide_data.get("save_cta", "Save this post for your next sitcom marathon")),
        ("03. SHARE", slide_data.get("share_cta", "Share this post with a friend who loves the show"))
    ]

    card_y = y + 10
    a_label_font = get_font("bold", 22)
    a_body_font = get_font("regular", 26)

    for action_label, action_text in actions:
        draw.rounded_rectangle(
            [(MARGIN_LEFT, card_y), (MARGIN_RIGHT, card_y + 90)],
            radius=16,
            fill=theme["card_bg"],
            outline=theme["card_border"],
            width=2
        )
        # Left Accent Border
        draw.rounded_rectangle(
            [(MARGIN_LEFT, card_y), (MARGIN_LEFT + 8, card_y + 90)],
            radius=4,
            fill=theme["accent"]
        )
        # Action Label
        draw.text((MARGIN_LEFT + 28, card_y + 16), action_label, fill=theme["accent"], font=a_label_font)
        # Action Text
        draw.text((MARGIN_LEFT + 28, card_y + 48), action_text, fill=theme["text_primary"], font=a_body_font)
        card_y += 106

    # Bottom Official Account Card
    acc_y = max(card_y + 20, 1030)
    draw.rounded_rectangle(
        [(MARGIN_LEFT, acc_y), (MARGIN_RIGHT, acc_y + 170)],
        radius=20,
        fill=theme["badge_bg"],
        outline=theme["accent"],
        width=2
    )

    handle_font = get_font("bold", 38)
    draw.text((MARGIN_LEFT + 40, acc_y + 26), "@sitcomvaultdaily", fill=theme["accent"], font=handle_font)

    tagline_font = get_font("regular", 28)
    draw.text((MARGIN_LEFT + 40, acc_y + 78), "Daily Big Bang Theory & HIMYM Moments", fill=theme["text_primary"], font=tagline_font)

    follow_font = get_font("bold", 24)
    draw.text((MARGIN_LEFT + 40, acc_y + 120), "Follow for daily debates, trivia & clips", fill=theme["text_secondary"], font=follow_font)

    return img


def render_carousel(carousel_data: dict, output_dir: Path = None) -> list:
    """Renders all slides for a single carousel item and saves PNG files."""
    cid = carousel_data["id"]
    slides = carousel_data.get("slides", [])
    total_slides = len(slides)
    show_name = carousel_data.get("show", "SITCOM VAULT DAILY").upper()

    theme_key = carousel_data.get("theme", "tbbt_sheldon")
    theme = THEMES.get(theme_key, THEMES["tbbt_sheldon"])

    if output_dir is None:
        target_dir = OUTPUT_DIR / cid
    else:
        target_dir = Path(output_dir) / cid
    target_dir.mkdir(parents=True, exist_ok=True)

    rendered_files = []
    print(f"\n[CAROUSEL] Rendering '{carousel_data['title']}' ({total_slides} slides, theme={theme_key})...")

    for idx, slide in enumerate(slides, start=1):
        stype = slide.get("type", "ranking")
        # Ensure slide has topic tag
        if not slide.get("tag") or slide.get("tag") == "SITCOM VAULT DAILY":
            slide["tag"] = show_name

        if stype == "cover":
            img = render_cover_slide(slide, idx, total_slides, theme)
        elif stype == "quiz":
            img = render_quiz_slide(slide, idx, total_slides, theme)
        elif stype == "cta":
            img = render_cta_slide(slide, idx, total_slides, theme)
        else:
            img = render_ranking_slide(slide, idx, total_slides, theme)

        out_path = target_dir / f"slide_{idx:02d}.png"
        img.save(str(out_path), format="PNG", optimize=True)
        rendered_files.append(out_path)
        print(f"  Slide {idx:02d}/{total_slides:02d} -> {out_path.name}")

    print(f"✅ Rendered {len(rendered_files)} slides in: {target_dir}")
    return rendered_files


def dispatch_carousel_to_telegram(carousel_data: dict):
    """Renders carousel slides and dispatches complete photo album to Telegram."""
    slides = render_carousel(carousel_data)
    cid = carousel_data["id"]
    title = carousel_data.get("title", "")
    caption = carousel_data.get("caption", "")
    comment = carousel_data.get("first_comment", "")

    dispatch_caption = (
        f"📸 <b>Sitcom Vault Daily — Carousel Ready!</b>\n\n"
        f"📌 <b>Title:</b> {title}\n"
        f"📊 <b>Slides:</b> {len(slides)} slides (1080x1350)\n\n"
        f"📝 <b>Caption (Copy & Paste):</b>\n<pre>{caption}</pre>\n\n"
        f"💬 <b>First Comment:</b>\n<pre>{comment}</pre>\n\n"
        f"💡 <i>Tap each slide above to save to camera roll and select them in order when posting to Instagram!</i>"
    )

    try:
        sys.path.append(str(REPO_ROOT / "scripts"))
        from telegram_notifier import send_telegram_media_group
        ok = send_telegram_media_group(slides, caption=dispatch_caption, parse_mode="HTML")
        if ok:
            print(f"✅ Carousel '{title}' successfully dispatched to Telegram!")
            # Update backlog status
            carousel_data["status"] = "dispatched"
            carousel_data["last_dispatched_at"] = datetime.now().isoformat()
            if BACKLOG_FILE.exists():
                with open(BACKLOG_FILE, "r", encoding="utf-8") as f:
                    all_c = json.load(f)
                for item in all_c:
                    if item["id"] == cid:
                        item["status"] = "dispatched"
                with open(BACKLOG_FILE, "w", encoding="utf-8") as f:
                    json.dump(all_c, f, indent=2, ensure_ascii=False)
        else:
            print(f"[WARN] Failed to dispatch carousel via Telegram.")
    except Exception as e:
        print(f"[ERROR] Carousel dispatch error: {e}")


def list_backlog():
    """Lists all carousels in the backlog with status and slide counts."""
    if not BACKLOG_FILE.exists():
        print(f"Backlog file not found: {BACKLOG_FILE}")
        return

    with open(BACKLOG_FILE, "r", encoding="utf-8") as f:
        backlog = json.load(f)

    print("\n" + "=" * 75)
    print(f"   SITCOM VAULT DAILY — CAROUSEL CONTENT BACKLOG ({len(backlog)} IDEAS)")
    print("=" * 75)
    print(f"{'#':<3} {'ID':<30} {'SHOW':<22} {'SLIDES':<7} {'STATUS'}")
    print("-" * 75)
    for i, c in enumerate(backlog, start=1):
        status_sym = "⭐ [APPROVED]" if c.get("status") == "approved_for_publishing" else "  [BACKLOG]"
        print(f"{i:<3} {c['id']:<30} {c.get('show', ''):<22} {len(c.get('slides', [])):<7} {status_sym}")
    print("=" * 75 + "\n")


def main():
    parser = argparse.ArgumentParser(description="Sitcom Vault Daily Carousel Generator")
    parser.add_argument("--list", action="store_true", help="List all 20 carousel ideas in the backlog")
    parser.add_argument("--render", type=str, help="Render a specific carousel by ID")
    parser.add_argument("--render-all", action="store_true", help="Render all 20 carousels in backlog")
    parser.add_argument("--sample", action="store_true", help="Render 2 sample carousels for Phase 3 review")
    parser.add_argument("--dispatch", type=str, help="Render and dispatch a carousel to Telegram by ID")
    args = parser.parse_args()

    if not BACKLOG_FILE.exists():
        print(f"Backlog does not exist: {BACKLOG_FILE}. Please run build_carousel_backlog.py first.")
        sys.exit(1)

    with open(BACKLOG_FILE, "r", encoding="utf-8") as f:
        backlog = json.load(f)

    if args.list:
        list_backlog()
        return

    if args.sample:
        print("[SAMPLE MODE] Generating 2 sample carousels for Phase 3 verification...")
        sample_ids = ["cr_01_sheldon_catchphrases", "cr_02_bro_code_rules"]
        samples = [c for c in backlog if c["id"] in sample_ids]
        for c in samples:
            render_carousel(c)
        print("\n🎉 Sample generation complete! Review outputs in media_output/carousels/")
        return

    if args.dispatch:
        target = [c for c in backlog if c["id"] == args.dispatch]
        if not target:
            print(f"Carousel '{args.dispatch}' not found in backlog.")
            sys.exit(1)
        dispatch_carousel_to_telegram(target[0])
        return

    if args.render:
        target = [c for c in backlog if c["id"] == args.render]
        if not target:
            print(f"Carousel '{args.render}' not found in backlog.")
            sys.exit(1)
        render_carousel(target[0])
        return

    if args.render_all:
        for c in backlog:
            render_carousel(c)
        return

    parser.print_help()


if __name__ == "__main__":
    main()
