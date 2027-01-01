"""
Studio-Grade Custom Thumbnail Generator (Sitcom Vault & The Asset Vault)
======================================================================
Selects the sharpest, most expressive frame from each video using OpenCV
face + sharpness scoring, applies cinematic contrast/color grading and smooth
top/bottom gradient scrims, and renders clean borderless editorial typography
at 1080x1920 (JPEG) — with zero boxy rectangles or missing emoji glyphs.
"""

import os
import re
import sys
from pathlib import Path
from typing import Optional

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

THUMB_W, THUMB_H = 1080, 1920

HEADLINE_FONTS = [
    r"C:\Windows\Fonts\impact.ttf",
    r"C:\Windows\Fonts\segoeuib.ttf",
    r"C:\Windows\Fonts\arialbd.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]
SUB_FONTS = [
    r"C:\Windows\Fonts\segoeuib.ttf",
    r"C:\Windows\Fonts\arialbd.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]

ACCENT_WORDS = {
    "RUINS", "SECRET", "BANNED", "NEVER", "EXPOSED", "MISTAKE", "TRAP", "TRAPS",
    "JEALOUS", "NOBEL", "MILLION", "MILLIONS", "BILLION", "BILLIONAIRE", "BILLIONAIRES",
    "100%", "LOSE", "LOSES", "PANICS", "BROKE", "WORST", "BEST", "SHOCKING",
    "WEDDING", "FAVORITE", "PREGNANT", "IGNORES", "AVOIDS", "HIDING", "ILLEGAL",
    "DESTROYS", "85%", "RICH", "WEALTH", "TAXES", "INFLATION", "GOLD", "STOCKS",
    "PROFIT", "STOP", "FORCED", "REAL", "FREE", "LOVE", "HEART", "CHOICE", "BETRAY",
}


def _find_font(candidates: list[str], size: int) -> ImageFont.FreeTypeFont:
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def clean_headline_text(raw: str) -> str:
    """Strips [Part X/Y], #Shorts, hashtags, and non-ASCII emojis for crisp TTF rendering."""
    if not raw:
        return ""
    text = raw.strip()
    text = re.sub(r'^\s*(\[|\()?\s*part\s*\d+(\s*/\s*\d+)?\s*(\]|\))?\s*[:\-\.]?\s*', '', text, flags=re.IGNORECASE)
    text = re.sub(r'#\S+', '', text)
    # Remove emojis & symbol blocks outside standard Latin/punctuation
    text = re.sub(r'[^\x20-\x7E’‘“”—–$%&+!?\',.:/\-]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip(" :-.")
    # Trim overly long titles only beyond 10 words so key payoffs/numbers stay intact
    words = text.split()
    if len(words) > 10:
        words = words[:10]
    return " ".join(words).upper()


def pick_best_frame(video_path: Path, samples: int = 16) -> np.ndarray:
    """Scans candidate timestamps and picks sharpest expressive frame with open eyes."""
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise RuntimeError(f"Could not open video: {video_path}")

    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    total_frames = cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0
    duration = total_frames / fps if fps > 0 else 20.0

    face_cascade_path = Path(cv2.data.haarcascades) / "haarcascade_frontalface_default.xml"
    eye_cascade_path = Path(cv2.data.haarcascades) / "haarcascade_eye.xml"
    face_cascade = cv2.CascadeClassifier(str(face_cascade_path)) if face_cascade_path.exists() else None
    eye_cascade = cv2.CascadeClassifier(str(eye_cascade_path)) if eye_cascade_path.exists() else None

    start_sec = min(1.5, duration * 0.08)
    end_sec = min(max(start_sec + 2.0, duration - 1.5), 32.0)
    timestamps = np.linspace(start_sec, end_sec, num=samples)

    best_frame = None
    best_score = -1.0

    for ts in timestamps:
        cap.set(cv2.CAP_PROP_POS_MSEC, float(ts) * 1000.0)
        ret, frame = cap.read()
        if not ret or frame is None:
            continue

        h, _ = frame.shape[:2]
        roi = frame[int(h * 0.16):int(h * 0.82), :]
        gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)

        brightness = float(np.mean(gray))
        if brightness < 30 or brightness > 235:
            continue

        sharpness = float(cv2.Laplacian(gray, cv2.CV_64F).var())
        sharp_norm = min(sharpness / 350.0, 2.5)

        face_bonus = 0.0
        if face_cascade is not None:
            faces = face_cascade.detectMultiScale(gray, scaleFactor=1.12, minNeighbors=4, minSize=(56, 56))
            if len(faces) > 0:
                fx, fy, fw, fh = max(faces, key=lambda r: r[2] * r[3])
                area_ratio = (fw * fh) / float(gray.shape[0] * gray.shape[1])
                face_bonus = 2.0 + min(area_ratio * 18.0, 3.0)
                if eye_cascade is not None:
                    face_roi = gray[fy:fy + int(fh * 0.65), fx:fx + fw]
                    eyes = eye_cascade.detectMultiScale(face_roi, scaleFactor=1.1, minNeighbors=3, minSize=(14, 14))
                    if len(eyes) >= 2:
                        face_bonus += 2.2
                    elif len(eyes) == 1:
                        face_bonus += 0.8

        bright_bonus = max(0.0, 1.0 - abs(brightness - 125.0) / 110.0)
        score = sharp_norm + face_bonus + bright_bonus
        if score > best_score:
            best_score = score
            best_frame = frame

    if best_frame is None:
        cap.set(cv2.CAP_PROP_POS_MSEC, 2000.0)
        ret, best_frame = cap.read()
        if not ret or best_frame is None:
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            ret, best_frame = cap.read()

    cap.release()
    if best_frame is None:
        raise RuntimeError(f"Failed to read any frame from {video_path}")
    return best_frame


def _apply_vertical_gradient(img: Image.Image, y0: int, y1: int, top_alpha: int, bot_alpha: int) -> Image.Image:
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    arr = np.zeros((img.height, img.width, 4), dtype=np.uint8)
    span = max(1, y1 - y0)
    alphas = np.linspace(top_alpha, bot_alpha, span).astype(np.uint8)
    arr[y0:y1, :, 0] = 10
    arr[y0:y1, :, 1] = 12
    arr[y0:y1, :, 2] = 18
    arr[y0:y1, :, 3] = alphas[:, None]
    grad = Image.fromarray(arr, mode="RGBA")
    return Image.alpha_composite(img.convert("RGBA"), grad)


def _wrap_words_to_lines(draw: ImageDraw.ImageDraw, words: list[str], font: ImageFont.FreeTypeFont, max_w: int) -> list[list[str]]:
    lines = []
    cur = []
    for w in words:
        trial = " ".join(cur + [w])
        bbox = draw.textbbox((0, 0), trial, font=font)
        if cur and (bbox[2] - bbox[0]) > max_w:
            lines.append(cur)
            cur = [w]
        else:
            cur.append(w)
    if cur:
        lines.append(cur)
    return lines


def create_thumbnail(
    video_path: Path,
    headline: str,
    channel_key: str = "sitcom_vault",
    out_path: Optional[Path] = None,
) -> Path:
    """Builds a crisp 1080x1920 JPEG thumbnail with smooth gradients and bold accent text."""
    video_path = Path(video_path)
    if out_path is None:
        out_path = video_path.with_suffix(".jpg")

    frame_bgr = pick_best_frame(video_path)
    frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
    img = Image.fromarray(frame_rgb)

    # Smart aspect cover resize to 1080x1920
    scale = max(THUMB_W / img.width, THUMB_H / img.height)
    new_w, new_h = int(round(img.width * scale)), int(round(img.height * scale))
    img = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
    left = (new_w - THUMB_W) // 2
    top = (new_h - THUMB_H) // 2
    img = img.crop((left, top, left + THUMB_W, top + THUMB_H))

    # Color grading + sharpening for crisp studio look
    img = ImageEnhance.Color(img).enhance(1.16)
    img = ImageEnhance.Contrast(img).enhance(1.12)
    img = ImageEnhance.Sharpness(img).enhance(1.35)

    # Smooth top & bottom scrims (no boxy hard borders)
    rgba = _apply_vertical_gradient(img, 0, 620, 240, 0)
    rgba = _apply_vertical_gradient(rgba, 1480, THUMB_H, 0, 230)
    draw = ImageDraw.Draw(rgba)

    clean_text = clean_headline_text(headline)
    words = clean_text.split()
    font_size = 90 if len(words) <= 5 else 78
    font = _find_font(HEADLINE_FONTS, font_size)
    max_text_w = THUMB_W - 120
    lines = _wrap_words_to_lines(draw, words, font, max_text_w)
    while len(lines) > 3 and font_size > 60:
        font_size -= 8
        font = _find_font(HEADLINE_FONTS, font_size)
        lines = _wrap_words_to_lines(draw, words, font, max_text_w)
    lines = lines[:3]

    # Decide accent color by channel
    accent_color = (255, 212, 64, 255) if "sitcom" in channel_key else (74, 242, 161, 255)
    # Pick at least 1 strong word to accent if none in ACCENT_WORDS
    has_accent = any(re.sub(r'[^A-Z0-9%]', '', w) in ACCENT_WORDS for line in lines for w in line)
    fallback_word = words[-1] if words else ""

    y = 130
    line_step = int(font_size * 1.15)
    for line_words in lines:
        # Measure full line width for centering
        space_w = int(draw.textbbox((0, 0), " ", font=font)[2] * 0.9)
        word_widths = []
        for w in line_words:
            bb = draw.textbbox((0, 0), w, font=font)
            word_widths.append(bb[2] - bb[0])
        total_w = sum(word_widths) + space_w * max(0, len(line_words) - 1)
        x = (THUMB_W - total_w) // 2

        for idx, w in enumerate(line_words):
            norm = re.sub(r'[^A-Z0-9%]', '', w)
            is_accent = (norm in ACCENT_WORDS) or (not has_accent and w == fallback_word)
            fill = accent_color if is_accent else (255, 255, 255, 255)

            # Soft drop shadow + clean dark stroke (no box behind text)
            draw.text((x + 4, y + 6), w, font=font, fill=(0, 0, 0, 175))
            draw.text((x, y), w, font=font, fill=fill, stroke_width=5, stroke_fill=(10, 12, 18, 255))
            x += word_widths[idx] + space_w
        y += line_step

    # Subtle minimal brand signature in bottom gradient (no box)
    brand = "THE ASSET VAULT" if "asset" in channel_key else "SITCOM VAULT"
    sub_font = _find_font(SUB_FONTS, 30)
    bb = draw.textbbox((0, 0), brand, font=sub_font)
    bw = bb[2] - bb[0]
    bx = (THUMB_W - bw) // 2
    by = 1795
    draw.line([(bx - 36, by + 18), (bx - 12, by + 18)], fill=accent_color, width=4)
    draw.line([(bx + bw + 12, by + 18), (bx + bw + 36, by + 18)], fill=accent_color, width=4)
    draw.text((bx + 2, by + 2), brand, font=sub_font, fill=(0, 0, 0, 180))
    draw.text((bx, by), brand, font=sub_font, fill=(235, 238, 245, 235))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    rgba.convert("RGB").save(out_path, "JPEG", quality=94, optimize=True)
    return out_path
