"""
Inner Voice Entity Rig
======================
The psychological 'Inner Voice' entity: an ominous, undulating dark storm cloud
with ethereal violet neon glow / Gaussian bloom and piercing glowing eye slits.
Controlled completely by config (Theme & Accent).
Zero humanoid shadow-person elements.
"""

import math
from typing import Tuple, Optional
from PIL import Image, ImageDraw, ImageFilter
from .config import get_current_theme, THEMES


class InnerVoiceShadow:
    """
    Renders the psychological 'Inner Voice' entity:
    - Pure Heavy Storm Cloud: An ominous, billowing dark cloud mass with soft violet bloom.
    - Piercing violet glowing slit eyes.
    - Multi-stage Gaussian bloom in the theme accent color (Violet default).
    """

    def __init__(self, theme_key: Optional[str] = None):
        if theme_key and theme_key in THEMES:
            self.theme = THEMES[theme_key]
        else:
            self.theme = get_current_theme()

        self.body_color = self.theme["inner_voice_body"]
        self.glow_color = self.theme["inner_voice_glow"]
        self.eye_color = self.theme["inner_voice_eye"]

    def render(
        self,
        pose: str = "looming",
        scale: float = 1.0,
        glow_intensity: float = 1.0,
        facing: str = "right",
        alpha: float = 1.0
    ) -> Image.Image:
        """
        Renders the cloud entity with multi-stage Gaussian bloom and alpha dissolve.
        Returns RGBA Image. When alpha <= 0.0, returns a completely blank image with zero residue.
        """
        canvas_w = int(1000 * scale * 2)
        canvas_h = int(1200 * scale * 2)

        if alpha <= 0.0:
            return Image.new("RGBA", (canvas_w // 2, canvas_h // 2), (0, 0, 0, 0))

        # 1. Base cloud silhouette layer
        base_img = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
        base_draw = ImageDraw.Draw(base_img)

        cx = canvas_w // 2
        cy = int(canvas_h * 0.55)
        s = scale * 2.0

        self._draw_heavy_cloud_silhouette(base_draw, cx, cy, pose, s)

        # 2. Extract silhouette mask to build the accent bloom/glow
        alpha_mask = base_img.split()[3]

        # Create glow layer with theme accent color
        gr, gg, gb = self.glow_color
        glow_layer = Image.new("RGBA", (canvas_w, canvas_h), (gr, gg, gb, 0))
        glow_layer.putalpha(alpha_mask)

        # Multi-stage blur for high-end neon bloom
        blur1 = glow_layer.filter(ImageFilter.GaussianBlur(radius=int(14 * s * glow_intensity)))
        blur2 = glow_layer.filter(ImageFilter.GaussianBlur(radius=int(32 * s * glow_intensity)))
        blur3 = glow_layer.filter(ImageFilter.GaussianBlur(radius=int(55 * s * glow_intensity)))

        # Composite glow passes
        glow_combined = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
        glow_combined = Image.alpha_composite(glow_combined, blur3)
        glow_combined = Image.alpha_composite(glow_combined, blur2)
        glow_combined = Image.alpha_composite(glow_combined, blur1)

        # 3. Composite dark entity body over the glow
        final_img = Image.alpha_composite(glow_combined, base_img)

        # 4. Add glowing eyes on top of the entity
        draw_eyes = ImageDraw.Draw(final_img)
        self._draw_cloud_eyes(draw_eyes, cx, cy, pose, s)

        if facing.lower() == "left":
            final_img = final_img.transpose(Image.Transpose.FLIP_LEFT_RIGHT)

        downsampled = final_img.resize((canvas_w // 2, canvas_h // 2), Image.Resampling.LANCZOS)
        if alpha < 0.999:
            a_chan = downsampled.split()[3].point(lambda a: int(a * max(0.0, alpha)))
            downsampled.putalpha(a_chan)

        return downsampled

    def render_and_anchor(
        self,
        pose: str = "looming",
        scale: float = 1.0,
        glow_intensity: float = 1.0,
        facing: str = "right",
        alpha: float = 1.0
    ) -> Tuple[Image.Image, int, int]:
        """Renders cropped entity and returns (cropped_img, anchor_x, anchor_y)."""
        full_img = self.render(pose=pose, scale=scale, glow_intensity=glow_intensity, facing=facing, alpha=alpha)
        bbox = full_img.getbbox()
        if not bbox:
            return full_img, full_img.width // 2, full_img.height
        cropped = full_img.crop(bbox)
        anchor_x = (full_img.width // 2) - bbox[0]
        anchor_y = (full_img.height * 3 // 4) - bbox[1]
        return cropped, anchor_x, anchor_y

    def composite_on_ground(
        self,
        base_canvas: Image.Image,
        ground_x: int,
        ground_y: int,
        pose: str = "looming",
        scale: float = 1.0,
        glow_intensity: float = 1.0,
        facing: str = "right",
        alpha: float = 1.0
    ):
        """Pastes entity anchored at (ground_x, ground_y). When alpha <= 0.0, paints exactly zero pixels."""
        if alpha <= 0.0:
            return

        shadow_img, ax, ay = self.render_and_anchor(
            pose=pose,
            scale=scale,
            glow_intensity=glow_intensity,
            facing=facing,
            alpha=alpha
        )
        paste_x = ground_x - ax
        paste_y = ground_y - ay
        base_canvas.alpha_composite(shadow_img, (paste_x, paste_y))

    def _draw_heavy_cloud_silhouette(self, draw: ImageDraw.ImageDraw, cx: int, cy: int, pose: str, s: float):
        """Draws an undulating, organic dark storm cloud mass with swirling lobes."""
        if pose == "looming":
            center_x = cx + int(20 * s)
            center_y = cy - int(40 * s)
            billows = [
                (center_x, center_y, int(115 * s), int(90 * s)),
                (center_x - int(75 * s), center_y + int(20 * s), int(80 * s), int(70 * s)),
                (center_x + int(85 * s), center_y + int(10 * s), int(95 * s), int(80 * s)),
                (center_x - int(120 * s), center_y + int(50 * s), int(60 * s), int(55 * s)),
                (center_x + int(135 * s), center_y + int(45 * s), int(70 * s), int(60 * s)),
                (center_x + int(40 * s), center_y - int(70 * s), int(75 * s), int(65 * s)),
                (center_x - int(45 * s), center_y - int(60 * s), int(70 * s), int(60 * s)),
                (center_x - int(80 * s), center_y + int(110 * s), int(45 * s), int(60 * s)),
                (center_x + int(60 * s), center_y + int(125 * s), int(50 * s), int(65 * s)),
            ]
            for bx, by, rx, ry in billows:
                draw.ellipse([bx - rx, by - ry, bx + rx, by + ry], fill=self.body_color)

        elif pose == "whispering":
            center_x = cx
            center_y = cy - int(30 * s)
            billows = [
                (center_x, center_y, int(80 * s), int(65 * s)),
                (center_x - int(55 * s), center_y + int(15 * s), int(55 * s), int(50 * s)),
                (center_x + int(55 * s), center_y + int(10 * s), int(60 * s), int(55 * s)),
                (center_x + int(20 * s), center_y - int(45 * s), int(50 * s), int(45 * s)),
                (center_x - int(35 * s), center_y + int(60 * s), int(35 * s), int(45 * s)),
            ]
            for bx, by, rx, ry in billows:
                draw.ellipse([bx - rx, by - ry, bx + rx, by + ry], fill=self.body_color)

        else:  # "trailing" or river mist
            center_x = cx
            center_y = cy + int(20 * s)
            billows = [
                (center_x, center_y, int(135 * s), int(60 * s)),
                (center_x - int(100 * s), center_y + int(10 * s), int(80 * s), int(45 * s)),
                (center_x + int(110 * s), center_y + int(15 * s), int(90 * s), int(50 * s)),
                (center_x - int(40 * s), center_y - int(30 * s), int(65 * s), int(40 * s)),
            ]
            for bx, by, rx, ry in billows:
                draw.ellipse([bx - rx, by - ry, bx + rx, by + ry], fill=self.body_color)

    def _draw_cloud_eyes(self, draw: ImageDraw.ImageDraw, cx: int, cy: int, pose: str, s: float):
        """Draws piercing violet glowing slit eyes floating inside the dark cloud."""
        if pose == "looming":
            ex = cx + int(25 * s)
            ey = cy - int(45 * s)
        elif pose == "whispering":
            ex = cx
            ey = cy - int(35 * s)
        else:
            ex = cx
            ey = cy + int(10 * s)

        e1_x = ex - int(18 * s)
        e2_x = ex + int(18 * s)
        eye_y = ey

        gr, gg, gb = self.eye_color
        glow_rgba = (gr, gg, gb, 220)
        core_rgba = (255, 255, 255, 255)

        for dy in range(-2, 3):
            draw.line([(e1_x - int(12 * s), eye_y - dy - int(3 * s)), (e1_x + int(10 * s), eye_y + dy + int(4 * s))], fill=glow_rgba, width=max(2, int(4 * s)))
            draw.line([(e2_x - int(10 * s), eye_y + dy + int(4 * s)), (e2_x + int(12 * s), eye_y - dy - int(3 * s))], fill=glow_rgba, width=max(2, int(4 * s)))

        draw.line([(e1_x - int(8 * s), eye_y - int(1 * s)), (e1_x + int(6 * s), eye_y + int(2 * s))], fill=core_rgba, width=max(1, int(2 * s)))
        draw.line([(e2_x - int(6 * s), eye_y + int(2 * s)), (e2_x + int(8 * s), eye_y - int(1 * s))], fill=core_rgba, width=max(1, int(2 * s)))
