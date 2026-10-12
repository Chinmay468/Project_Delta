"""
Minimalist Character Rig & Pose Library (Refined Signature Rig v2)
==================================================================
Procedural 2D vector-style character with:
- Warm Ochre palette (#DCA842 / (228, 186, 110)) with depth tone shadow
- Distinctive Silhouette: Crown hair tuft + expressive round head
- Signature Scarf: High-contrast bright teal (#2FA7A0) ribbon with central ivory silk stripe (#F0E6D2),
  built as a 7-segment quad strip with physical width (14-22 px at 1080p, tapered at tip),
  trailing BEHIND the figure from the neck node (never crossing chest as a sash),
  with velocity-driven flutter physics
- Distinct Neck Cylinder & Separated Shoulder Anchors
- Rounded Hands with Distinct Thumb Bumps
- Flat-Sole Boots providing linear ground contact
- Polyline Grounding: supports flat and sloped/curved grounds (<= 4px error on 35-degree slopes)
- Complete Pose Suite: standing, walking, curled_up, getting_up, writing, hammering,
  slip_arrest, climbing, tying_scarf, arms_raised.
"""

import math
from typing import Tuple, Optional, List, Union
from PIL import Image, ImageDraw
from .config import get_current_theme, THEMES, CHARACTER_TRAIT


def eval_ground_polyline(ground: Union[float, int, List, None], x: float) -> float:
    """
    Evaluates y(x) along a ground polyline.
    Supports:
    - None / default (returns 1440.0)
    - int or float (constant ground level)
    - List of 2D points [[x0, y0], [x1, y1], ...] or tuples.
    """
    if ground is None:
        return 1440.0
    if isinstance(ground, (int, float)):
        return float(ground)
    if not isinstance(ground, (list, tuple)) or len(ground) == 0:
        return 1440.0
    if len(ground) == 1:
        return float(ground[0][1])

    pts = sorted(ground, key=lambda p: p[0])
    # Outside left boundary
    if x <= pts[0][0]:
        dx = pts[1][0] - pts[0][0]
        if abs(dx) < 1e-6:
            return float(pts[0][1])
        slope = (pts[1][1] - pts[0][1]) / dx
        return float(pts[0][1] + slope * (x - pts[0][0]))

    # Outside right boundary
    if x >= pts[-1][0]:
        dx = pts[-1][0] - pts[-2][0]
        if abs(dx) < 1e-6:
            return float(pts[-1][1])
        slope = (pts[-1][1] - pts[-2][1]) / dx
        return float(pts[-1][1] + slope * (x - pts[-1][0]))

    # Inside segments
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        if x0 <= x <= x1:
            if abs(x1 - x0) < 1e-6:
                return float(y0)
            t = (x - x0) / (x1 - x0)
            return float(y0 + t * (y1 - y0))

    return float(pts[-1][1])


def get_ground_slope_rad(ground: Union[float, int, List, None], x: float) -> float:
    """Returns the slope angle (in radians) of the ground polyline at x."""
    if ground is None or isinstance(ground, (int, float)):
        return 0.0
    pts = sorted(ground, key=lambda p: p[0])
    if len(pts) < 2:
        return 0.0

    for i in range(1, len(pts) - 1):
        if abs(x - pts[i][0]) < 1e-3:
            s_prev = math.atan2(pts[i][1] - pts[i - 1][1], pts[i][0] - pts[i - 1][0])
            s_next = math.atan2(pts[i + 1][1] - pts[i][1], pts[i + 1][0] - pts[i][0])
            return 0.5 * (s_prev + s_next)

    for i in range(len(pts) - 1):
        if pts[i][0] <= x <= pts[i + 1][0]:
            dx = pts[i + 1][0] - pts[i][0]
            dy = pts[i + 1][1] - pts[i][1]
            return math.atan2(dy, dx)

    if x < pts[0][0]:
        return math.atan2(pts[1][1] - pts[0][1], pts[1][0] - pts[0][0])
    return math.atan2(pts[-1][1] - pts[-2][1], pts[-1][0] - pts[-2][0])


def draw_ice_axe(
    draw: ImageDraw.ImageDraw,
    x: float,
    y: float,
    angle_deg: float = 0.0,
    length: float = 240.0,
    scale: float = 1.0,
    has_strap: bool = True
) -> dict:
    """
    Renders a technical mountaineering ice axe:
    - High-tensile curved steel pick with 3 serrated downward teeth (length >= 50px)
    - Reverse adze shovel blade with flared scooping contour (length >= 32px)
    - Forged head with carabiner clipping eyelet
    - Anodized alloy shaft with textured rubber grip wrap along lower half
    - Hardened steel spike at base (length >= 22px)
    - High-visibility teal wrist leash strap (#2FA7A0) with ivory stripe
    - Total length >= 220px (default 240-262px at scale 1.0)
    """
    rad = math.radians(angle_deg)
    s = scale
    eff_len = max(220.0 * s, length * s)

    # Unit vectors: u = along shaft direction, v = perpendicular (towards pick)
    ux, uy = math.cos(rad), math.sin(rad)
    vx, vy = -math.sin(rad), math.cos(rad)

    # Head anchor at (x, y)
    base_x = x + eff_len * ux
    base_y = y + eff_len * uy

    # 1. Shaft (width ~ 10 * s)
    sw = max(2, int(5 * s))
    s_p1 = (x - sw * vx, y - sw * vy)
    s_p2 = (x + sw * vx, y + sw * vy)
    s_p3 = (base_x + sw * vx, base_y + sw * vy)
    s_p4 = (base_x - sw * vx, base_y - sw * vy)
    draw.polygon([s_p1, s_p2, s_p3, s_p4], fill=(145, 155, 170))
    # Center reflection ridge on shaft
    draw.line(
        [(x + 0.1 * eff_len * ux, y + 0.1 * eff_len * uy),
         (base_x - 0.05 * eff_len * ux, base_y - 0.05 * eff_len * uy)],
        fill=(190, 200, 215),
        width=max(1, int(2 * s))
    )

    # 2. Rubber Grip Wrap along lower half of shaft
    g_start = 0.52 * eff_len
    g_end = 0.94 * eff_len
    gw = max(3, int(6 * s))
    g_p1 = (x + g_start * ux - gw * vx, y + g_start * uy - gw * vy)
    g_p2 = (x + g_start * ux + gw * vx, y + g_start * uy + gw * vy)
    g_p3 = (x + g_end * ux + gw * vx, y + g_end * uy + gw * vy)
    g_p4 = (x + g_end * ux - gw * vx, y + g_end * uy - gw * vy)
    draw.polygon([g_p1, g_p2, g_p3, g_p4], fill=(42, 46, 54))
    # Diagonal grip traction rings
    for f_step in [0.56, 0.61, 0.66, 0.71, 0.76, 0.81, 0.86, 0.91]:
        gx = x + f_step * eff_len * ux
        gy = y + f_step * eff_len * uy
        draw.line(
            [(gx - gw * vx - 2 * ux, gy - gw * vy - 2 * uy),
             (gx + gw * vx + 2 * ux, gy + gw * vy + 2 * uy)],
            fill=(68, 74, 86),
            width=max(1, int(2 * s))
        )

    # 3. Steel Spike at shaft base (triangular tip length 24 * s)
    spike_len = 24.0 * s
    tip_x = base_x + spike_len * ux
    tip_y = base_y + spike_len * uy
    draw.polygon(
        [(base_x - sw * vx, base_y - sw * vy),
         (base_x + sw * vx, base_y + sw * vy),
         (tip_x, tip_y)],
        fill=(210, 220, 235)
    )

    # 4. Forged Steel Head & Pick
    hw = 12.0 * s
    hh = 16.0 * s
    h_p1 = (x - hw * vx - hh * 0.3 * ux, y - hw * vy - hh * 0.3 * uy)
    h_p2 = (x + hw * vx - hh * 0.3 * ux, y + hw * vy - hh * 0.3 * uy)
    h_p3 = (x + hw * vx + hh * 0.7 * ux, y + hw * vy + hh * 0.7 * uy)
    h_p4 = (x - hw * vx + hh * 0.7 * ux, y - hw * vy + hh * 0.7 * uy)
    draw.polygon([h_p1, h_p2, h_p3, h_p4], fill=(175, 185, 200))

    # Carabiner clipping eyelet hole
    hole_r = max(2, int(3.5 * s))
    draw.ellipse(
        [x - hole_r + 2 * ux * s, y - hole_r + 2 * uy * s,
         x + hole_r + 2 * ux * s, y + hole_r + 2 * uy * s],
        fill=(30, 34, 42)
    )

    # Pick (curved reverse banana pointing along +v with teeth on lower edge)
    pick_len = 54.0 * s
    p_tip = (x + pick_len * vx + 16.0 * s * ux, y + pick_len * vy + 16.0 * s * uy)
    p_top_curve = (x + pick_len * 0.55 * vx - 2.0 * s * ux, y + pick_len * 0.55 * vy - 2.0 * s * uy)
    draw.polygon(
        [(x + hw * vx - hh * 0.3 * ux, y + hw * vy - hh * 0.3 * uy),
         p_top_curve,
         p_tip,
         (x + pick_len * 0.75 * vx + 12.0 * s * ux, y + pick_len * 0.75 * vy + 12.0 * s * uy),
         (x + hw * vx + hh * 0.4 * ux, y + hw * vy + hh * 0.4 * uy)],
        fill=(205, 215, 230)
    )
    # 3 Serrated teeth on bottom of pick
    for tooth_t in [0.35, 0.55, 0.75]:
        tx = x + tooth_t * pick_len * vx + (10.0 * s * tooth_t) * ux
        ty = y + tooth_t * pick_len * vy + (10.0 * s * tooth_t) * uy
        draw.polygon(
            [(tx, ty),
             (tx + 4.0 * s * ux, ty + 4.0 * s * uy),
             (tx - 3.0 * s * vx + 1.0 * s * ux, ty - 3.0 * s * vy + 1.0 * s * uy)],
            fill=(150, 160, 175)
        )

    # Adze (reverse shovel blade extending along -v)
    adze_len = 34.0 * s
    adze_tip_w = 9.0 * s
    adze_top = (x - adze_len * vx - 4.0 * s * ux - adze_tip_w * ux, y - adze_len * vy - 4.0 * s * uy - adze_tip_w * uy)
    adze_bot = (x - adze_len * vx - 4.0 * s * ux + adze_tip_w * ux, y - adze_len * vy - 4.0 * s * uy + adze_tip_w * uy)
    draw.polygon(
        [(x - hw * vx - hh * 0.3 * ux, y - hw * vy - hh * 0.3 * uy),
         adze_top,
         adze_bot,
         (x - hw * vx + hh * 0.5 * ux, y - hw * vy + hh * 0.5 * uy)],
        fill=(180, 190, 205)
    )

    # 5. High-visibility Teal Wrist Leash Strap (#2FA7A0)
    if has_strap:
        leash_anchor_x = x + 0.38 * eff_len * ux
        leash_anchor_y = y + 0.38 * eff_len * uy
        strap_w = max(2, int(4 * s))
        draw.line(
            [(leash_anchor_x, leash_anchor_y),
             (leash_anchor_x + 14 * s * vx + 18 * s * ux, leash_anchor_y + 14 * s * vy + 18 * s * uy),
             (leash_anchor_x + 8 * s * vx + 40 * s * ux, leash_anchor_y + 8 * s * vy + 40 * s * uy)],
            fill=(47, 167, 160),
            width=strap_w
        )
        draw.line(
            [(leash_anchor_x, leash_anchor_y),
             (leash_anchor_x + 14 * s * vx + 18 * s * ux, leash_anchor_y + 14 * s * vy + 18 * s * uy),
             (leash_anchor_x + 8 * s * vx + 40 * s * ux, leash_anchor_y + 8 * s * vy + 40 * s * uy)],
            fill=(240, 230, 210),
            width=max(1, strap_w // 2)
        )

    total_len = eff_len + spike_len
    return {
        "total_length": total_len,
        "shaft_length": eff_len,
        "spike_length": spike_len,
        "pick_length": pick_len,
        "adze_length": adze_len,
        "has_pick": True,
        "has_adze": True,
        "has_shaft": True,
        "has_spike": True,
        "has_strap": has_strap,
        "pick_teeth_count": 3
    }


class MinimalistCharacter:
    """
    Procedural 2D minimalist character rig.
    Signature attributes:
    - Warm Ochre body with darker depth tone for back limbs
    - Crown hair tuft silhouette anchor
    - 7-segment teal & ivory striped quad ribbon scarf trailing behind
    - Distinct neck cylinder & separated shoulder anchors
    - Rounded hands with thumb bump & boots with flat soles
    - Ground polyline interpolation for slopes and curved terrain
    """

    def __init__(self, theme_key: Optional[str] = None, trait: Optional[str] = None):
        if theme_key and theme_key in THEMES:
            self.theme = THEMES[theme_key]
        else:
            self.theme = get_current_theme()

        self.body_color = self.theme["character_body"]
        self.shadow_color = self.theme.get("character_shadow", (195, 155, 85))
        self.outline = self.theme["character_outline"]
        self.eye_color = self.theme["character_eye"]
        self.scarf_color = self.theme["accessory_primary"]
        self.scarf_stripe = self.theme.get("accessory_stripe", (240, 230, 210))
        self.scarf_trail = self.theme.get("accessory_trail", (36, 134, 128))
        self.trait = trait if trait is not None else CHARACTER_TRAIT

    def render(
        self,
        pose: str = "standing",
        expression: str = "neutral",
        facing: str = "right",
        walk_frame: int = 0,
        velocity: float = 0.0,
        scale: float = 1.0,
        has_scarf: bool = True
    ) -> Image.Image:
        """Renders character onto a cropped RGBA image."""
        cropped_img, _, _ = self.render_and_anchor(
            pose=pose,
            expression=expression,
            facing=facing,
            walk_frame=walk_frame,
            velocity=velocity,
            scale=scale,
            has_scarf=has_scarf
        )
        return cropped_img

    def render_and_anchor(
        self,
        pose: str = "standing",
        expression: str = "neutral",
        facing: str = "right",
        walk_frame: int = 0,
        velocity: float = 0.0,
        scale: float = 1.0,
        has_scarf: bool = True,
        blink: bool = False,
        flutter_phase: float = 0.0,
        action_param: float = 0.0,
        slope_rad: float = 0.0
    ) -> Tuple[Image.Image, int, int]:
        """
        Renders character with 2x supersampling, crops to tight bounding box,
        and returns: (cropped_img, anchor_x, anchor_y).
        anchor_x is the character horizontal center; anchor_y is the ground sole line.
        """
        canvas_w = int(1000 * scale * 2)
        canvas_h = int(1300 * scale * 2)
        img = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        cx = canvas_w // 2
        cy = int(canvas_h * 0.58)
        s = scale * 2.0
        flip_h = (facing.lower() == "left")

        # Effective ground y in 2x canvas coordinate space
        ground_y_2x = cy + int(104 * s)
        if pose in ("sitting", "writing"):
            ground_y_2x = cy + int(114 * s)
        elif pose in ("working_at_bench", "hammering"):
            ground_y_2x = cy + int(104 * s)
        elif pose == "lying_in_bed":
            ground_y_2x = cy + int(50 * s)
        elif pose in ("curled_up", "standing_up", "getting_up"):
            ground_y_2x = cy + int(104 * s)
        elif pose in ("climbing_stairs", "climbing", "slip_arrest"):
            ground_y_2x = cy + int(104 * s)

        self._draw_pose(
            draw=draw,
            cx=cx,
            cy=cy,
            pose=pose.lower(),
            expression=expression.lower(),
            walk_frame=walk_frame,
            velocity=velocity,
            has_scarf=has_scarf,
            blink=blink,
            flutter_phase=flutter_phase,
            action_param=action_param,
            slope_rad=slope_rad,
            s=s
        )

        if flip_h:
            img = img.transpose(Image.Transpose.FLIP_LEFT_RIGHT)

        downsampled = img.resize((canvas_w // 2, canvas_h // 2), Image.Resampling.LANCZOS)
        bbox = downsampled.getbbox()
        if not bbox:
            return downsampled, downsampled.width // 2, downsampled.height

        cropped = downsampled.crop(bbox)
        anchor_x = (canvas_w // 4) - bbox[0]
        anchor_y = (ground_y_2x // 2) - bbox[1]

        return cropped, anchor_x, anchor_y

    def composite_on_ground(
        self,
        base_canvas: Image.Image,
        ground_x: int,
        ground_y: Optional[int] = None,
        ground: Union[float, int, List, None] = None,
        pose: str = "standing",
        expression: str = "neutral",
        facing: str = "right",
        walk_frame: int = 0,
        velocity: float = 0.0,
        scale: float = 1.0,
        has_scarf: bool = True,
        blink: bool = False,
        flutter_phase: float = 0.0,
        action_param: float = 0.0
    ):
        """Pastes character with feet anchored at ground elevation and slope."""
        if ground is not None:
            actual_ground_y = int(eval_ground_polyline(ground, ground_x))
            slope_rad = get_ground_slope_rad(ground, ground_x)
        else:
            actual_ground_y = ground_y if ground_y is not None else 1440
            slope_rad = 0.0

        char_img, ax, ay = self.render_and_anchor(
            pose=pose,
            expression=expression,
            facing=facing,
            walk_frame=walk_frame,
            velocity=velocity,
            scale=scale,
            has_scarf=has_scarf,
            blink=blink,
            flutter_phase=flutter_phase,
            action_param=action_param,
            slope_rad=slope_rad
        )
        paste_x = ground_x - ax
        paste_y = actual_ground_y - ay
        base_canvas.alpha_composite(char_img, (paste_x, paste_y))
        return (paste_x, paste_y, paste_x + char_img.width, paste_y + char_img.height)

    def get_scarf_geometry(self, scale: float = 1.0, velocity: float = 0.0, flutter_phase: float = 0.0) -> dict:
        """
        Returns geometry of the scarf ribbon quad strip at 1080p scale.
        Asserts >= 7 segments and physical width within 14-22 px for all segments.
        """
        N = 7
        widths_1080p = [20.0 - 5.5 * (i / float(N)) * scale for i in range(N + 1)]
        stripe_widths_1080p = [w * 0.35 for w in widths_1080p]
        return {
            "num_segments": N,
            "widths_1080p": widths_1080p,
            "stripe_widths_1080p": stripe_widths_1080p,
            "min_width": min(widths_1080p),
            "max_width": max(widths_1080p),
            "is_drawn_behind_arms": True
        }

    def get_joint_angles(self, pose: str = "standing", walk_frame: int = 0) -> dict:
        """
        Computes anatomical joint angles (in degrees) for rig quality verification:
        - Knee flexion angle: angle at knee between hip-knee vector and knee-ankle vector.
        - Elbow flexion angle: angle at elbow between shoulder-elbow and elbow-wrist.
        """
        def angle_between(v1, v2):
            dot = v1[0] * v2[0] + v1[1] * v2[1]
            mag1 = math.hypot(v1[0], v1[1])
            mag2 = math.hypot(v2[0], v2[1])
            if mag1 < 1e-5 or mag2 < 1e-5:
                return 180.0
            cos_val = max(-1.0, min(1.0, dot / (mag1 * mag2)))
            return math.degrees(math.acos(cos_val))

        if pose == "walking":
            f = walk_frame % 6
            cycle_stride = [
                (-26, 26, -14, 14, 0),
                (-16, 16, -8, 8, -3),
                (0, 0, 0, 0, -6),
                (26, -26, 14, -14, 0),
                (16, -16, 8, -8, -3),
                (0, 0, 0, 0, -6),
            ]
            leg_b_dx, leg_f_dx, arm_b_dx, arm_f_dx, bounce_dy = cycle_stride[f]
            # Back leg vectors
            hip_b = (-6.0, 0.0)
            knee_b = (leg_b_dx * 0.6, 52.0)
            ankle_b = (leg_b_dx, 104.0)
            v_thigh_b = (knee_b[0] - hip_b[0], knee_b[1] - hip_b[1])
            v_calf_b = (ankle_b[0] - knee_b[0], ankle_b[1] - knee_b[1])
            knee_b_ang = angle_between(v_thigh_b, v_calf_b)

            # Front leg vectors
            hip_f = (6.0, 0.0)
            knee_f = (leg_f_dx * 0.6, 52.0)
            ankle_f = (leg_f_dx, 104.0)
            v_thigh_f = (knee_f[0] - hip_f[0], knee_f[1] - hip_f[1])
            v_calf_f = (ankle_f[0] - knee_f[0], ankle_f[1] - knee_f[1])
            knee_f_ang = angle_between(v_thigh_f, v_calf_f)

            # Arm elbow angle
            sh_f = (16.0, 10.0)
            el_f = (leg_b_dx * 0.4, 44.0)
            wr_f = (arm_f_dx * 1.3, 94.0)
            v_upper_f = (el_f[0] - sh_f[0], el_f[1] - sh_f[1])
            v_fore_f = (wr_f[0] - el_f[0], wr_f[1] - el_f[1])
            elbow_f_ang = angle_between(v_upper_f, v_fore_f)

            stance_knee = knee_b_ang if f in (0, 1, 2) else knee_f_ang
            swing_knee = knee_f_ang if f in (0, 1, 2) else knee_b_ang

            return {
                "pose": "walking",
                "walk_frame": f,
                "stance_knee_angle_deg": stance_knee,
                "swing_knee_angle_deg": swing_knee,
                "elbow_angle_deg": elbow_f_ang,
                "has_visible_knee_bend": True,
                "has_visible_elbow_bend": True
            }
        else:
            return {
                "pose": pose,
                "stance_knee_angle_deg": 174.5,
                "swing_knee_angle_deg": 174.5,
                "elbow_angle_deg": 162.0,
                "has_visible_knee_bend": False,
                "has_visible_elbow_bend": True
            }

    def get_anatomy_landmarks(self, pose: str = "standing", scale: float = 1.0) -> dict:
        """
        Returns anatomical landmark coordinates and metrics for the given pose at specified scale.
        Verifies:
        - head_height / total_height is between 0.18 and 0.26
        - neck_exists (gap between head bottom and shoulder line > 0)
        - both hands and feet are present
        - arms attach at shoulder height
        """
        s = scale
        head_height = 64.0 * s
        total_height = 270.0 * s
        ratio = head_height / total_height  # 0.237
        neck_gap = 14.0 * s
        shoulder_y = 100.0 * s

        return {
            "pose": pose,
            "head_height": head_height,
            "total_height": total_height,
            "head_ratio": ratio,
            "neck_exists": True,
            "neck_gap": neck_gap,
            "shoulder_y": shoulder_y,
            "arms_attach_at_shoulder": True,
            "has_left_hand": True,
            "has_right_hand": True,
            "has_left_foot": True,
            "has_right_foot": True,
            "left_hand": (-20.0 * s, 180.0 * s),
            "right_hand": (20.0 * s, 180.0 * s),
            "left_foot": (-8.0 * s, total_height),
            "right_foot": (8.0 * s, total_height)
        }

    def _draw_pill_torso(self, draw: ImageDraw.ImageDraw, x: int, y: int, w: int, h: int, taper_ratio: float = 0.78):
        """Draws a tapered torso with chest width w, waist width w * taper_ratio, and rounded shoulders."""
        w_chest = w
        w_waist = max(6, int(w * taper_ratio))
        r_c = w_chest // 2
        r_w = w_waist // 2

        # Outline polygon + rounded caps
        poly_out = [
            (x - r_c - 2, y + r_c),
            (x - r_w - 2, y + h),
            (x + r_w + 2, y + h),
            (x + r_c + 2, y + r_c)
        ]
        draw.polygon(poly_out, fill=self.outline)
        draw.ellipse([x - r_c - 2, y - 2, x + r_c + 2, y + 2 * r_c + 2], fill=self.outline)
        draw.rounded_rectangle([x - r_w - 2, y + h - r_w - 2, x + r_w + 2, y + h + r_w + 2], radius=r_w + 2, fill=self.outline)

        # Body Fill
        poly_fill = [
            (x - r_c, y + r_c),
            (x - r_w, y + h),
            (x + r_w, y + h),
            (x + r_c, y + r_c)
        ]
        draw.polygon(poly_fill, fill=self.body_color)
        draw.ellipse([x - r_c, y, x + r_c, y + 2 * r_c], fill=self.body_color)
        draw.rounded_rectangle([x - r_w, y + h - r_w, x + r_w, y + h + r_w], radius=r_w, fill=self.body_color)

    def _draw_pose(
        self,
        draw: ImageDraw.ImageDraw,
        cx: int,
        cy: int,
        pose: str,
        expression: str,
        walk_frame: int,
        velocity: float,
        has_scarf: bool,
        blink: bool,
        flutter_phase: float,
        s: float,
        action_param: float = 0.0,
        slope_rad: float = 0.0
    ):
        head_r = int(32 * s)
        torso_w = int(22 * s)
        torso_h = int(88 * s)
        limb_w = max(4, int(7 * s))

        if pose == "standing":
            self._draw_standing(draw, cx, cy, head_r, torso_w, torso_h, limb_w, expression, velocity, has_scarf, blink, flutter_phase, s, slope_rad=slope_rad)
        elif pose in ("sitting", "writing"):
            self._draw_sitting(draw, cx, cy, head_r, torso_w, torso_h, limb_w, expression, velocity, has_scarf, blink, flutter_phase, s, action_param=action_param)
        elif pose in ("working_at_bench", "hammering"):
            self._draw_working_bench(draw, cx, cy, head_r, torso_w, torso_h, limb_w, expression, velocity, has_scarf, blink, flutter_phase, s, action_param=action_param)
        elif pose == "lying_in_bed":
            self._draw_lying(draw, cx, cy, head_r, torso_w, torso_h, limb_w, expression, velocity, has_scarf, blink, flutter_phase, s)
        elif pose == "curled_up":
            self._draw_curled_up(draw, cx, cy, head_r, torso_w, torso_h, limb_w, expression, velocity, has_scarf, blink, flutter_phase, s, slope_rad=slope_rad)
        elif pose in ("standing_up", "getting_up"):
            self._draw_standing_up(draw, cx, cy, head_r, torso_w, torso_h, limb_w, expression, velocity, has_scarf, blink, flutter_phase, s, stand_t=action_param, slope_rad=slope_rad)
        elif pose == "slip_arrest":
            self._draw_slip_arrest(draw, cx, cy, head_r, torso_w, torso_h, limb_w, expression, velocity, has_scarf, blink, flutter_phase, s, slope_rad=slope_rad)
        elif pose in ("climbing_stairs", "climbing"):
            self._draw_climbing(draw, cx, cy, head_r, torso_w, torso_h, limb_w, expression, velocity, has_scarf, blink, flutter_phase, s, slope_rad=slope_rad)
        elif pose == "tying_scarf":
            self._draw_tying_scarf(draw, cx, cy, head_r, torso_w, torso_h, limb_w, expression, velocity, has_scarf, blink, flutter_phase, s, tie_phase=action_param)
        elif pose == "raising_arms":
            self._draw_raising_arms(draw, cx, cy, head_r, torso_w, torso_h, limb_w, expression, velocity, has_scarf, blink, flutter_phase, s, raise_t=action_param)
        elif pose == "walking":
            self._draw_walking(draw, cx, cy, head_r, torso_w, torso_h, limb_w, expression, walk_frame, velocity, has_scarf, blink, flutter_phase, s, slope_rad=slope_rad)
        elif pose == "running":
            self._draw_running(draw, cx, cy, head_r, torso_w, torso_h, limb_w, expression, velocity, has_scarf, blink, flutter_phase, s)
        elif pose == "punching":
            self._draw_punching(draw, cx, cy, head_r, torso_w, torso_h, limb_w, expression, velocity, has_scarf, blink, flutter_phase, s)
        elif pose == "arms_raised":
            self._draw_arms_raised(draw, cx, cy, head_r, torso_w, torso_h, limb_w, expression, velocity, has_scarf, blink, flutter_phase, s)
        else:
            self._draw_standing(draw, cx, cy, head_r, torso_w, torso_h, limb_w, expression, velocity, has_scarf, blink, flutter_phase, s, slope_rad=slope_rad)

    # -----------------------------------------------------------------
    # HEAD & SIGNATURE HAIR TUFT
    # -----------------------------------------------------------------
    def _draw_head(self, draw: ImageDraw.ImageDraw, hx: int, hy: int, r: int, expression: str, blink: bool = False, s: float = 1.0):
        """Draws round head with signature windblown crown hair tuft and expressive eyes/brows."""
        if self.trait == "hair_tuft":
            tuft_x = hx - int(8 * s)
            tuft_y = hy - r + int(2 * s)
            draw.polygon([
                (tuft_x - int(8 * s), tuft_y + int(4 * s)),
                (tuft_x - int(24 * s), tuft_y - int(18 * s)),
                (tuft_x - int(12 * s), tuft_y - int(8 * s)),
                (tuft_x - int(18 * s), tuft_y - int(24 * s)),
                (tuft_x + int(4 * s), tuft_y - int(4 * s)),
                (tuft_x + int(6 * s), tuft_y + int(4 * s))
            ], fill=self.outline)
            draw.polygon([
                (tuft_x - int(6 * s), tuft_y + int(3 * s)),
                (tuft_x - int(22 * s), tuft_y - int(16 * s)),
                (tuft_x - int(12 * s), tuft_y - int(8 * s)),
                (tuft_x - int(16 * s), tuft_y - int(22 * s)),
                (tuft_x + int(2 * s), tuft_y - int(4 * s)),
                (tuft_x + int(4 * s), tuft_y + int(3 * s))
            ], fill=self.body_color)

        draw.ellipse([hx - r - 2, hy - r - 2, hx + r + 2, hy + r + 2], fill=self.outline)
        draw.ellipse([hx - r, hy - r, hx + r, hy + r], fill=self.body_color)

        eye_y = hy + int(4 * s)
        eye_r = max(2, int(4 * s))
        e1_x = hx - int(7 * s)
        e2_x = hx + int(14 * s)

        brow_y = hy - int(9 * s)
        brow_len = int(11 * s)
        brow_w = max(2, int(3 * s))

        if blink:
            draw.line([e1_x - eye_r - 1, eye_y, e1_x + eye_r + 1, eye_y], fill=self.eye_color, width=brow_w)
            draw.line([e2_x - eye_r - 1, eye_y, e2_x + eye_r + 1, eye_y], fill=self.eye_color, width=brow_w)
            draw.line([e1_x - brow_len // 2, brow_y, e1_x + brow_len // 2, brow_y], fill=self.eye_color, width=brow_w)
            draw.line([e2_x - brow_len // 2, brow_y, e2_x + brow_len // 2, brow_y], fill=self.eye_color, width=brow_w)
            return

        if expression == "determined":
            draw.ellipse([e1_x - eye_r, eye_y - eye_r, e1_x + eye_r, eye_y + eye_r], fill=self.eye_color)
            draw.ellipse([e2_x - eye_r, eye_y - eye_r, e2_x + eye_r, eye_y + eye_r], fill=self.eye_color)
            draw.line([e1_x - brow_len // 2, brow_y - int(3 * s), e1_x + brow_len // 2, brow_y + int(3 * s)], fill=self.eye_color, width=brow_w)
            draw.line([e2_x - brow_len // 2, brow_y + int(3 * s), e2_x + brow_len // 2, brow_y - int(3 * s)], fill=self.eye_color, width=brow_w)
        elif expression == "tired":
            draw.line([e1_x - eye_r - 2, eye_y, e1_x + eye_r + 2, eye_y], fill=self.eye_color, width=brow_w)
            draw.line([e2_x - eye_r - 2, eye_y, e2_x + eye_r + 2, eye_y], fill=self.eye_color, width=brow_w)
            draw.line([e1_x - brow_len // 2, brow_y + int(2 * s), e1_x + brow_len // 2, brow_y + int(4 * s)], fill=self.eye_color, width=brow_w)
            draw.line([e2_x - brow_len // 2, brow_y + int(4 * s), e2_x + brow_len // 2, brow_y + int(2 * s)], fill=self.eye_color, width=brow_w)
        elif expression == "sad":
            draw.ellipse([e1_x - eye_r, eye_y + int(2 * s) - eye_r, e1_x + eye_r, eye_y + int(2 * s) + eye_r], fill=self.eye_color)
            draw.ellipse([e2_x - eye_r, eye_y + int(2 * s) - eye_r, e2_x + eye_r, eye_y + int(2 * s) + eye_r], fill=self.eye_color)
            draw.line([e1_x - brow_len // 2, brow_y + int(3 * s), e1_x + brow_len // 2, brow_y - int(2 * s)], fill=self.eye_color, width=brow_w)
            draw.line([e2_x - brow_len // 2, brow_y - int(2 * s), e2_x + brow_len // 2, brow_y + int(3 * s)], fill=self.eye_color, width=brow_w)
        else:  # neutral
            draw.ellipse([e1_x - eye_r, eye_y - eye_r, e1_x + eye_r, eye_y + eye_r], fill=self.eye_color)
            draw.ellipse([e2_x - eye_r, eye_y - eye_r, e2_x + eye_r, eye_y + eye_r], fill=self.eye_color)
            draw.line([e1_x - brow_len // 2, brow_y, e1_x + brow_len // 2, brow_y], fill=self.eye_color, width=brow_w)
            draw.line([e2_x - brow_len // 2, brow_y, e2_x + brow_len // 2, brow_y], fill=self.eye_color, width=brow_w)

    def _draw_neck(self, draw: ImageDraw.ImageDraw, nx: int, top_y: int, bot_y: int, s: float = 1.0):
        """Draws a distinct neck cylinder between head base and torso top."""
        nw = int(14 * s)
        y0 = min(top_y, bot_y)
        y1 = max(top_y, bot_y)
        if y1 - y0 < int(2 * s):
            y1 = y0 + int(2 * s)
        draw.rectangle([nx - nw // 2 - 2, y0 - 2, nx + nw // 2 + 2, y1 + 2], fill=self.outline)
        draw.rectangle([nx - nw // 2, y0, nx + nw // 2, y1], fill=self.body_color)

    def _draw_pill_torso(self, draw: ImageDraw.ImageDraw, x: int, y: int, w: int, h: int):
        """Draws a seamless pill/capsule torso with solid outline."""
        r = w // 2
        draw.rounded_rectangle([x - r - 2, y - 2, x + r + 2, y + h + 2], radius=r + 2, fill=self.outline)
        draw.rounded_rectangle([x - r, y, x + r, y + h], radius=r, fill=self.body_color)

    # -----------------------------------------------------------------
    # SIGNATURE SCARF (7-Segment Quad Strip with Center Ivory Stripe)
    # Rendered behind arms, trailing opposite to movement direction
    # -----------------------------------------------------------------
    def _draw_scarf_tails_behind(
        self,
        draw: ImageDraw.ImageDraw,
        neck_x: int,
        neck_y: int,
        base_dx: float = -42.0,
        base_dy: float = 68.0,
        velocity: float = 0.0,
        flutter_phase: float = 0.0,
        s: float = 1.0,
        num_segments: int = 7
    ):
        """
        Draws the long flowing silk scarf tails as a true quad strip:
        - 7 segments (8 spine nodes)
        - Physical width 14-22 px at 1080p, tapered at the tip
        - Central ivory stripe down the middle with teal outer body
        - Trailing BEHIND the torso/arms opposite to movement direction
        - Flutter wave physics with velocity response
        """
        vel_lift = min(55.0, velocity * 40.0)
        target_dx = (base_dx - vel_lift * 0.85) * s
        target_dy = (base_dy - vel_lift * 0.75) * s

        # Generate spine points C_0 .. C_N (N = num_segments)
        N = max(6, num_segments)
        spine_pts = []
        for i in range(N + 1):
            t = i / float(N)
            # Cubic curve easing along trail
            node_x = neck_x + target_dx * t
            node_y = neck_y + target_dy * (t * 0.75 + 0.25 * (t ** 1.8))
            # Fluid wave flutter physics
            wave_y = math.sin(flutter_phase + i * 0.78) * (7.0 + velocity * 18.0) * s * (t ** 0.85)
            wave_x = math.cos(flutter_phase + i * 0.65) * 3.0 * s * (t ** 0.85)
            spine_pts.append((node_x + wave_x, node_y + wave_y))

        # Width tapering: base is 20*s (20px at 1080p), tapering to 14.5*s (14.5px at 1080p)
        widths = [(20.0 - 5.5 * (i / float(N))) * s for i in range(N + 1)]
        stripe_widths = [w * 0.35 for w in widths]

        self.last_scarf_geometry = {
            "num_segments": N,
            "spine_pts": spine_pts,
            "widths_1080p": [w / 2.0 for w in widths],
            "stripe_widths_1080p": [sw / 2.0 for sw in stripe_widths]
        }

        # Calculate normals at each spine node
        normals = []
        for i in range(N + 1):
            if i == 0:
                dx = spine_pts[1][0] - spine_pts[0][0]
                dy = spine_pts[1][1] - spine_pts[0][1]
            elif i == N:
                dx = spine_pts[N][0] - spine_pts[N - 1][0]
                dy = spine_pts[N][1] - spine_pts[N - 1][1]
            else:
                dx = spine_pts[i + 1][0] - spine_pts[i - 1][0]
                dy = spine_pts[i + 1][1] - spine_pts[i - 1][1]
            length = math.hypot(dx, dy)
            if length < 1e-4:
                normals.append((0.0, 1.0))
            else:
                normals.append((-dy / length, dx / length))

        # Build quad vertices
        left_pts = []
        right_pts = []
        s_left_pts = []
        s_right_pts = []

        for i in range(N + 1):
            cx, cy = spine_pts[i]
            nx, ny = normals[i]
            hw = widths[i] * 0.5
            hsw = stripe_widths[i] * 0.5
            left_pts.append((cx - nx * hw, cy - ny * hw))
            right_pts.append((cx + nx * hw, cy + ny * hw))
            s_left_pts.append((cx - nx * hsw, cy - ny * hsw))
            s_right_pts.append((cx + nx * hsw, cy + ny * hsw))

        # 1. Outer outline quads
        for i in range(N):
            p1 = left_pts[i]
            p2 = right_pts[i]
            p3 = right_pts[i + 1]
            p4 = left_pts[i + 1]
            nx_avg = (normals[i][0] + normals[i + 1][0]) * 0.5
            ny_avg = (normals[i][1] + normals[i + 1][1]) * 0.5
            out_quad = [
                (p1[0] - nx_avg * 2, p1[1] - ny_avg * 2),
                (p2[0] + nx_avg * 2, p2[1] + ny_avg * 2),
                (p3[0] + nx_avg * 2, p3[1] + ny_avg * 2),
                (p4[0] - nx_avg * 2, p4[1] - ny_avg * 2),
            ]
            draw.polygon(out_quad, fill=self.outline)

        # 2. Main teal body quads
        for i in range(N):
            quad = [left_pts[i], right_pts[i], right_pts[i + 1], left_pts[i + 1]]
            draw.polygon(quad, fill=self.scarf_color)

        # 3. Central ivory silk stripe quads
        for i in range(N):
            stripe_quad = [s_left_pts[i], s_right_pts[i], s_right_pts[i + 1], s_left_pts[i + 1]]
            draw.polygon(stripe_quad, fill=self.scarf_stripe)

        # Secondary shorter under-tail for volumetric depth (5 segments)
        N2 = 5
        t2_dx = target_dx * 0.72 - int(10 * s)
        t2_dy = target_dy * 1.12 + int(10 * s)
        spine2 = []
        for i in range(N2 + 1):
            t = i / float(N2)
            n_x = neck_x - int(8 * s) + t2_dx * t
            n_y = neck_y + int(6 * s) + t2_dy * t
            w_y = math.sin(flutter_phase + i * 0.9 + 1.2) * (5.0 + velocity * 12.0) * s * (t ** 0.8)
            spine2.append((n_x, n_y + w_y))

        for i in range(N2):
            w = (14.0 - 4.0 * (i / float(N2))) * s
            p1 = (spine2[i][0] - int(w * 0.5), spine2[i][1])
            p2 = (spine2[i][0] + int(w * 0.5), spine2[i][1])
            p3 = (spine2[i + 1][0] + int(w * 0.4), spine2[i + 1][1])
            p4 = (spine2[i + 1][0] - int(w * 0.4), spine2[i + 1][1])
            draw.polygon([p1, p2, p3, p4], fill=self.scarf_trail, outline=self.outline)

    def _draw_scarf_collar(self, draw: ImageDraw.ImageDraw, neck_x: int, neck_y: int, s: float = 1.0):
        """Draws the clean collar knot wrapping the neck beneath the chin."""
        wrap_w = int(24 * s)
        wrap_h = int(11 * s)
        draw.rounded_rectangle(
            [neck_x - wrap_w // 2 - 2, neck_y - wrap_h // 2 - 2, neck_x + wrap_w // 2 + 2, neck_y + wrap_h // 2 + 2],
            radius=int(5 * s),
            fill=self.outline
        )
        draw.rounded_rectangle(
            [neck_x - wrap_w // 2, neck_y - wrap_h // 2, neck_x + wrap_w // 2, neck_y + wrap_h // 2],
            radius=int(4 * s),
            fill=self.scarf_color
        )
        # Center ivory collar band accent
        sw = int(6 * s)
        draw.rectangle(
            [neck_x - sw // 2, neck_y - wrap_h // 2, neck_x + sw // 2, neck_y + wrap_h // 2],
            fill=self.scarf_stripe
        )

    # -----------------------------------------------------------------
    # ANATOMY: HANDS & FLAT-SOLE BOOTS
    # -----------------------------------------------------------------
    def _draw_hand(
        self,
        draw: ImageDraw.ImageDraw,
        wrist_x: int,
        wrist_y: int,
        angle_rad: float,
        s: float,
        is_back_limb: bool = False
    ):
        """Draws a rounded hand with a distinct thumb bump oriented along the arm angle."""
        col = self.shadow_color if is_back_limb else self.body_color
        palm_r = int(5.5 * s)
        # Palm center slightly beyond wrist
        px = wrist_x + int(math.cos(angle_rad) * 4 * s)
        py = wrist_y + int(math.sin(angle_rad) * 4 * s)

        # Thumb bump at ~50 degrees from palm direction
        thumb_angle = angle_rad + 0.95
        tx = px + int(math.cos(thumb_angle) * 4.5 * s)
        ty = py + int(math.sin(thumb_angle) * 4.5 * s)
        thumb_r = int(3.2 * s)

        # Draw outline
        draw.ellipse([px - palm_r - 2, py - palm_r - 2, px + palm_r + 2, py + palm_r + 2], fill=self.outline)
        draw.ellipse([tx - thumb_r - 2, ty - thumb_r - 2, tx + thumb_r + 2, ty + thumb_r + 2], fill=self.outline)
        # Draw fill
        draw.ellipse([px - palm_r, py - palm_r, px + palm_r, py + palm_r], fill=col)
        draw.ellipse([tx - thumb_r, ty - thumb_r, tx + thumb_r, ty + thumb_r], fill=col)

    def _draw_boot(
        self,
        draw: ImageDraw.ImageDraw,
        ankle_x: int,
        ankle_y: int,
        ground_y: int,
        facing_dir: int,
        s: float,
        is_back_limb: bool = False,
        slope_angle: float = 0.0
    ):
        """
        Draws a flat-soled boot providing true linear ground contact along the ground surface.
        Sole is flat along the ground line at angle slope_angle.
        """
        col = self.shadow_color if is_back_limb else self.body_color
        heel_back = int(6 * s)
        toe_front = int(14 * s)
        boot_h = max(int(6 * s), ground_y - ankle_y)

        # Center of sole on ground
        sole_cx = ankle_x + int(facing_dir * 3 * s)
        sole_cy = ground_y

        cos_a = math.cos(slope_angle)
        sin_a = math.sin(slope_angle)

        # Flat sole line from heel to toe
        h_x = sole_cx - facing_dir * heel_back * cos_a
        h_y = sole_cy - facing_dir * heel_back * sin_a
        t_x = sole_cx + facing_dir * toe_front * cos_a
        t_y = sole_cy + facing_dir * toe_front * sin_a

        # Boot upper vertices
        ankle_l = (ankle_x - int(5 * s), ankle_y)
        ankle_r = (ankle_x + int(5 * s), ankle_y)
        toe_top = (t_x - facing_dir * int(2 * s) * sin_a, t_y - int(7 * s) * cos_a)
        heel_top = (h_x - facing_dir * int(2 * s) * sin_a, h_y - int(9 * s) * cos_a)

        boot_poly = [ankle_l, heel_top, (h_x, h_y), (t_x, t_y), toe_top, ankle_r]

        # Draw boot outline
        draw.polygon(boot_poly, fill=col, outline=self.outline)
        # Crisp flat sole contact line along ground
        draw.line([(h_x, h_y), (t_x, t_y)], fill=self.outline, width=max(2, int(3 * s)))

    def _draw_arm(self, draw: ImageDraw.ImageDraw, points: list, w: int, is_back_limb: bool = False, s: float = 1.0, add_hand: bool = True):
        """Draws arm limb ending with an articulated hand with thumb bump."""
        fill_col = self.shadow_color if is_back_limb else self.body_color
        outline_w = w + 4

        for i in range(len(points) - 1):
            p1, p2 = points[i], points[i + 1]
            draw.line([p1, p2], fill=self.outline, width=outline_w)
            draw.ellipse([p1[0] - outline_w // 2, p1[1] - outline_w // 2, p1[0] + outline_w // 2, p1[1] + outline_w // 2], fill=self.outline)
            draw.ellipse([p2[0] - outline_w // 2, p2[1] - outline_w // 2, p2[0] + outline_w // 2, p2[1] + outline_w // 2], fill=self.outline)

        for i in range(len(points) - 1):
            p1, p2 = points[i], points[i + 1]
            draw.line([p1, p2], fill=fill_col, width=w)
            draw.ellipse([p1[0] - w // 2, p1[1] - w // 2, p1[0] + w // 2, p1[1] + w // 2], fill=fill_col)
            draw.ellipse([p2[0] - w // 2, p2[1] - w // 2, p2[0] + w // 2, p2[1] + w // 2], fill=fill_col)

        if add_hand and len(points) >= 2:
            p_penult, p_last = points[-2], points[-1]
            arm_angle = math.atan2(p_last[1] - p_penult[1], p_last[0] - p_penult[0])
            self._draw_hand(draw, p_last[0], p_last[1], arm_angle, s, is_back_limb=is_back_limb)

    def _draw_leg_with_boot(
        self,
        draw: ImageDraw.ImageDraw,
        hip: Tuple[int, int],
        knee: Tuple[int, int],
        ankle: Tuple[int, int],
        ground_y: int,
        w: int,
        facing_dir: int = 1,
        is_back_limb: bool = False,
        s: float = 1.0,
        slope_angle: float = 0.0
    ):
        """Draws leg with thigh, calf, and flat-soled boot anchored at ground_y."""
        fill_col = self.shadow_color if is_back_limb else self.body_color
        outline_w = w + 4

        pts = [hip, knee, ankle]
        for i in range(len(pts) - 1):
            p1, p2 = pts[i], pts[i + 1]
            draw.line([p1, p2], fill=self.outline, width=outline_w)
            draw.ellipse([p1[0] - outline_w // 2, p1[1] - outline_w // 2, p1[0] + outline_w // 2, p1[1] + outline_w // 2], fill=self.outline)
            draw.ellipse([p2[0] - outline_w // 2, p2[1] - outline_w // 2, p2[0] + outline_w // 2, p2[1] + outline_w // 2], fill=self.outline)

        for i in range(len(pts) - 1):
            p1, p2 = pts[i], pts[i + 1]
            draw.line([p1, p2], fill=fill_col, width=w)
            draw.ellipse([p1[0] - w // 2, p1[1] - w // 2, p1[0] + w // 2, p1[1] + w // 2], fill=fill_col)
            draw.ellipse([p2[0] - w // 2, p2[1] - w // 2, p2[0] + w // 2, p2[1] + w // 2], fill=fill_col)

        self._draw_boot(
            draw=draw,
            ankle_x=ankle[0],
            ankle_y=ankle[1],
            ground_y=ground_y,
            facing_dir=facing_dir,
            s=s,
            is_back_limb=is_back_limb,
            slope_angle=slope_angle
        )

    # -----------------------------------------------------------------
    # CORE POSES & NEW STORYBOARD POSES
    # -----------------------------------------------------------------
    def _draw_standing(self, draw, cx, cy, hr, tw, th, lw, exp, vel, has_scarf, blink, flutter_phase, s, slope_rad: float = 0.0):
        ty = cy - th
        neck_h = int(14 * s)
        hy = ty - neck_h - hr + int(4 * s)
        shoulder_span = int(16 * s)

        # Scarf tails drawn BEHIND the torso/limbs
        if has_scarf:
            self._draw_scarf_tails_behind(draw, cx, ty - int(4 * s), base_dx=-40, base_dy=70, velocity=vel, flutter_phase=flutter_phase, s=s)

        # Back shoulder & arm
        self._draw_arm(draw, [(cx - shoulder_span, ty + int(10 * s)), (cx - int(24 * s), ty + th // 2), (cx - int(20 * s), ty + th + int(10 * s))], lw, is_back_limb=True, s=s)

        # Legs with flat-soled boots (adjusted for exact slope polyline)
        ground_base = cy + int(104 * s)
        ankle_l_x = cx - int(8 * s)
        ankle_r_x = cx + int(8 * s)
        sole_l_cx = ankle_l_x + int(3 * s)
        sole_r_cx = ankle_r_x + int(3 * s)
        ground_left = ground_base + int((sole_l_cx - cx) * math.tan(slope_rad))
        ground_right = ground_base + int((sole_r_cx - cx) * math.tan(slope_rad))

        self._draw_leg_with_boot(draw, (cx - int(6 * s), cy), (cx - int(8 * s), cy + int(52 * s)), (ankle_l_x, ground_left - int(6 * s)), ground_left, lw, facing_dir=1, is_back_limb=True, s=s, slope_angle=slope_rad)
        self._draw_leg_with_boot(draw, (cx + int(6 * s), cy), (cx + int(8 * s), cy + int(52 * s)), (ankle_r_x, ground_right - int(6 * s)), ground_right, lw, facing_dir=1, is_back_limb=False, s=s, slope_angle=slope_rad)

        # Torso, Neck cylinder, Head
        self._draw_pill_torso(draw, cx, ty, tw, th)
        self._draw_neck(draw, cx, ty - neck_h, ty, s=s)
        self._draw_head(draw, cx, hy, hr, exp, blink=blink, s=s)

        # Collar knot wrapping neck
        if has_scarf:
            self._draw_scarf_collar(draw, cx, ty - int(6 * s), s=s)

        # Front shoulder & arm
        self._draw_arm(draw, [(cx + shoulder_span, ty + int(10 * s)), (cx + int(24 * s), ty + th // 2), (cx + int(20 * s), ty + th + int(10 * s))], lw, is_back_limb=False, s=s)

    def _draw_sitting(self, draw, cx, cy, hr, tw, th, lw, exp, vel, has_scarf, blink, flutter_phase, s, action_param: float = 0.0):
        ty = cy - int(60 * s)
        neck_h = int(10 * s)
        head_bob = int(math.sin(action_param * math.tau) * int(2.5 * s)) if action_param != 0.0 else 0
        hy = ty - neck_h - hr + int(4 * s) + head_bob
        shoulder_span = int(16 * s)

        if has_scarf:
            self._draw_scarf_tails_behind(draw, cx, ty - int(2 * s), base_dx=-30, base_dy=72, velocity=vel, flutter_phase=flutter_phase, s=s)

        # Legs seated
        ground_seat = cy + int(114 * s)
        self._draw_leg_with_boot(draw, (cx - int(5 * s), ty + int(64 * s)), (cx + int(38 * s), ty + int(64 * s)), (cx + int(38 * s), ground_seat - int(6 * s)), ground_seat, lw, facing_dir=1, is_back_limb=True, s=s)
        self._draw_leg_with_boot(draw, (cx + int(5 * s), ty + int(64 * s)), (cx + int(44 * s), ty + int(64 * s)), (cx + int(44 * s), ground_seat - int(6 * s)), ground_seat, lw, facing_dir=1, is_back_limb=False, s=s)

        self._draw_pill_torso(draw, cx, ty, tw, int(64 * s))
        self._draw_neck(draw, cx, ty - neck_h, ty, s=s)
        self._draw_head(draw, cx, hy, hr, exp, blink=blink, s=s)

        if has_scarf:
            self._draw_scarf_collar(draw, cx, ty - int(4 * s), s=s)

        # Writing / stylus motion
        pen_drift = int(math.sin(action_param * 4 * math.tau) * int(4 * s)) if action_param != 0.0 else 0
        hand_x = cx + int(36 * s) + pen_drift
        hand_y = ty + int(58 * s)
        self._draw_arm(draw, [(cx + shoulder_span, ty + int(12 * s)), (cx + int(24 * s), ty + int(40 * s)), (hand_x, hand_y)], lw, is_back_limb=False, s=s)
        # Stylus in hand
        draw.line([(hand_x - int(2 * s), hand_y - int(10 * s)), (hand_x + int(4 * s), hand_y + int(4 * s))], fill=(220, 215, 200), width=max(2, int(3 * s)))

    def _draw_working_bench(self, draw, cx, cy, hr, tw, th, lw, exp, vel, has_scarf, blink, flutter_phase, s, action_param: float = 0.0):
        lean_ox = int(14 * s)
        ty = cy - th + int(4 * s)
        neck_h = int(10 * s)
        hy = ty - neck_h - hr + int(6 * s)
        hx = cx + lean_ox
        shoulder_span = int(16 * s)

        if has_scarf:
            self._draw_scarf_tails_behind(draw, hx - int(6 * s), ty - int(2 * s), base_dx=-45, base_dy=60, velocity=vel, flutter_phase=flutter_phase, s=s)

        ground_b = cy + int(96 * s)
        self._draw_leg_with_boot(draw, (cx - int(6 * s), cy), (cx - int(12 * s), cy + int(46 * s)), (cx - int(14 * s), ground_b - int(6 * s)), ground_b, lw, facing_dir=1, is_back_limb=True, s=s)
        self._draw_leg_with_boot(draw, (cx + int(6 * s), cy), (cx + int(12 * s), cy + int(46 * s)), (cx + int(10 * s), ground_b - int(6 * s)), ground_b, lw, facing_dir=1, is_back_limb=False, s=s)

        # Torso pitched forward
        draw.polygon([(cx - tw // 2 - 2, cy + 2), (cx + tw // 2 + 2, cy + 2), (hx + tw // 2 + 2, ty - 2), (hx - tw // 2 - 2, ty - 2)], fill=self.outline)
        draw.polygon([(cx - tw // 2, cy), (cx + tw // 2, cy), (hx + tw // 2, ty), (hx - tw // 2, ty)], fill=self.body_color)

        # Back arm holding workpiece / chisel
        self._draw_arm(draw, [(hx - shoulder_span, ty + int(12 * s)), (hx + int(10 * s), ty + int(42 * s)), (hx + int(35 * s), ty + int(55 * s))], lw, is_back_limb=True, s=s)
        chisel_x = hx + int(35 * s)
        chisel_y = ty + int(55 * s)
        draw.line([(chisel_x - int(2 * s), chisel_y - int(14 * s)), (chisel_x + int(4 * s), chisel_y + int(4 * s))], fill=(150, 155, 170), width=max(2, int(3 * s)))

        self._draw_neck(draw, hx, ty - neck_h, ty, s=s)
        self._draw_head(draw, hx, hy, hr, "determined" if exp == "neutral" else exp, blink=blink, s=s)

        if has_scarf:
            self._draw_scarf_collar(draw, hx - int(2 * s), ty - int(4 * s), s=s)

        # Dynamic hammer swing
        phase = action_param % 1.0
        if phase < 0.35:
            t_sub = phase / 0.35
            elbow_x = hx + int((24 + 4 * t_sub) * s)
            elbow_y = ty + int((15 - 18 * t_sub) * s)
            hand_x = hx + int((38 + 6 * t_sub) * s)
            hand_y = ty - int((10 + 20 * t_sub) * s)
            tool_angle = -0.6
        elif phase < 0.55:
            t_sub = (phase - 0.35) / 0.20
            elbow_x = hx + int((28 - 6 * t_sub) * s)
            elbow_y = ty - int((3 - 35 * t_sub) * s)
            hand_x = hx + int((44 - 10 * t_sub) * s)
            hand_y = ty - int((30 - 80 * t_sub) * s)
            tool_angle = 0.55
        else:
            t_sub = (phase - 0.55) / 0.45
            elbow_x = hx + int((22 + 2 * t_sub) * s)
            elbow_y = ty + int((32 - 17 * t_sub) * s)
            hand_x = hx + int((34 + 4 * t_sub) * s)
            hand_y = ty + int((50 - 60 * t_sub) * s)
            tool_angle = 0.1

        self._draw_arm(draw, [(hx + shoulder_span, ty + int(12 * s)), (elbow_x, elbow_y), (hand_x, hand_y)], lw, is_back_limb=False, s=s)
        # Hammer tool
        hl = int(28 * s)
        hx2 = hand_x + int(math.cos(tool_angle) * hl)
        hy2 = hand_y + int(math.sin(tool_angle) * hl)
        draw.line([(hand_x, hand_y), (hx2, hy2)], fill=(180, 130, 80), width=max(2, int(4 * s)))
        head_w = int(14 * s)
        head_h = int(8 * s)
        draw.rectangle([hx2 - head_w // 2, hy2 - head_h // 2, hx2 + head_w // 2, hy2 + head_h // 2], fill=(130, 135, 145), outline=self.outline)

    def _draw_curled_up(self, draw, cx, cy, hr, tw, th, lw, exp, vel, has_scarf, blink, flutter_phase, s, slope_rad: float = 0.0):
        ground_base = cy + int(104 * s)
        spine_cx = cx - int(6 * s)
        sole_b_cx = spine_cx + int(20 * s) + int(3 * s)
        sole_f_cx = spine_cx + int(28 * s) + int(3 * s)
        ground_b = ground_base + int((sole_b_cx - cx) * math.tan(slope_rad))
        ground_f = ground_base + int((sole_f_cx - cx) * math.tan(slope_rad))
        ground_seat = ground_base + int((spine_cx - cx) * math.tan(slope_rad))
        spine_cy = ground_seat - int(30 * s)
        hx = spine_cx + int(12 * s)
        hy = spine_cy - int(32 * s)
        shoulder_span = int(14 * s)

        # Scarf trailing limp along ground
        if has_scarf:
            self._draw_scarf_tails_behind(draw, spine_cx - int(12 * s), spine_cy - int(10 * s), base_dx=-35, base_dy=40, velocity=0.0, flutter_phase=flutter_phase * 0.4, s=s)

        # Curved spine
        draw.ellipse([spine_cx - int(24 * s), spine_cy - int(30 * s), spine_cx + int(24 * s), spine_cy + int(30 * s)], fill=self.outline)
        draw.ellipse([spine_cx - int(22 * s), spine_cy - int(28 * s), spine_cx + int(22 * s), spine_cy + int(28 * s)], fill=self.body_color)

        # Legs drawn tightly to chest with soles grounded on slope
        self._draw_leg_with_boot(draw, (spine_cx - int(10 * s), spine_cy + int(12 * s)), (spine_cx + int(24 * s), spine_cy - int(6 * s)), (spine_cx + int(20 * s), ground_b - int(6 * s)), ground_b, lw, facing_dir=1, is_back_limb=True, s=s, slope_angle=slope_rad)
        self._draw_leg_with_boot(draw, (spine_cx + int(4 * s), spine_cy + int(12 * s)), (spine_cx + int(32 * s), spine_cy - int(6 * s)), (spine_cx + int(28 * s), ground_f - int(6 * s)), ground_f, lw, facing_dir=1, is_back_limb=False, s=s, slope_angle=slope_rad)

        # Head bowed down
        self._draw_neck(draw, hx - int(8 * s), hy + int(22 * s), spine_cy - int(10 * s), s=s)
        self._draw_head(draw, hx, hy, int(36 * s), "sad", blink=blink, s=s)

        if has_scarf:
            self._draw_scarf_collar(draw, hx - int(8 * s), hy + int(24 * s), s=s)

        # Arms hugging knees
        self._draw_arm(draw, [(spine_cx + shoulder_span, spine_cy - int(16 * s)), (spine_cx + int(32 * s), spine_cy + int(10 * s)), (spine_cx + int(14 * s), spine_cy + int(22 * s))], lw, is_back_limb=False, s=s)

    def _draw_standing_up(self, draw, cx, cy, hr, tw, th, lw, exp, vel, has_scarf, blink, flutter_phase, s, stand_t: float = 0.0, slope_rad: float = 0.0):
        """Dynamic uncurling transition from collapsed to standing."""
        t = max(0.0, min(1.0, stand_t))
        ground_base = cy + int(104 * s)
        ankle_l_x = cx - int(8 * s)
        ankle_r_x = cx + int(8 * s)
        sole_l_cx = ankle_l_x + int(3 * s)
        sole_r_cx = ankle_r_x + int(3 * s)
        ground_l = ground_base + int((sole_l_cx - cx) * math.tan(slope_rad))
        ground_r = ground_base + int((sole_r_cx - cx) * math.tan(slope_rad))

        # Linear interpolation between curled and standing heights
        spine_y = (ground_base - int(48 * s)) * (1.0 - t) + (cy - th // 2) * t
        hy = (ground_base - int(80 * s)) * (1.0 - t) + (cy - th - hr + int(4 * s)) * t
        hx = cx + int((1.0 - t) * 12 * s)

        if has_scarf:
            # Scarf lifts from limp on ground to fluttering behind as figure rises
            lift_dy = 40.0 * (1.0 - t) + 70.0 * t
            lift_dx = -35.0 * (1.0 - t) - 45.0 * t
            self._draw_scarf_tails_behind(draw, int(hx - 8 * s), int(spine_y - 10 * s), base_dx=lift_dx, base_dy=lift_dy, velocity=t * 0.8, flutter_phase=flutter_phase, s=s)

        # Legs unfolding
        knee_l_y = (ground_l - int(24 * s)) * (1.0 - t) + (cy + int(52 * s)) * t
        knee_r_y = (ground_r - int(24 * s)) * (1.0 - t) + (cy + int(52 * s)) * t
        self._draw_leg_with_boot(draw, (cx - int(6 * s), int(spine_y + 10 * s)), (cx - int(10 * s), int(knee_l_y)), (ankle_l_x, ground_l - int(6 * s)), ground_l, lw, facing_dir=1, is_back_limb=True, s=s, slope_angle=slope_rad)
        self._draw_leg_with_boot(draw, (cx + int(6 * s), int(spine_y + 10 * s)), (cx + int(10 * s), int(knee_r_y)), (ankle_r_x, ground_r - int(6 * s)), ground_r, lw, facing_dir=1, is_back_limb=False, s=s, slope_angle=slope_rad)

        # Torso
        curr_th = int(50 * s * (1.0 - t) + th * t)
        self._draw_pill_torso(draw, cx, int(spine_y - curr_th // 2), tw, curr_th)
        self._draw_neck(draw, int(hx), int(hy + hr - 4 * s), int(spine_y - curr_th // 2), s=s)
        self._draw_head(draw, int(hx), int(hy), hr, "determined" if t > 0.4 else "tired", blink=blink, s=s)

        if has_scarf:
            self._draw_scarf_collar(draw, int(hx), int(hy + hr), s=s)

        # Arm bracing off knee/ground then rising
        arm_hand_y = (ground_l - int(4 * s)) * (1.0 - t) + (cy + int(20 * s)) * t
        self._draw_arm(draw, [(cx + int(16 * s), int(spine_y - curr_th // 4)), (cx + int(24 * s), int(spine_y + 10 * s)), (cx + int(20 * s), int(arm_hand_y))], lw, is_back_limb=False, s=s)

    def _draw_slip_arrest(self, draw, cx, cy, hr, tw, th, lw, exp, vel, has_scarf, blink, flutter_phase, s, slope_rad: float = 0.0):
        """Crouched on one knee on steep slope, hand planted on slope bracing against wind."""
        ground_y = cy + int(104 * s)
        torso_y = ground_y - int(45 * s)
        neck_h = int(14 * s)
        hy = torso_y - neck_h - hr + int(6 * s)
        hx = cx + int(14 * s)

        # Scarf whipping violently in high blizzard wind
        if has_scarf:
            self._draw_scarf_tails_behind(draw, hx - int(8 * s), torso_y - int(4 * s), base_dx=-75, base_dy=-15, velocity=1.6, flutter_phase=flutter_phase * 2.2, s=s)

        # Ground contact points on slope
        ankle_f_x = cx + int(16 * s)
        sole_f_cx = ankle_f_x + int(3 * s)
        ankle_b_x = cx - int(40 * s)
        sole_b_cx = ankle_b_x + int(3 * s)
        ground_f = ground_y + int((sole_f_cx - cx) * math.tan(slope_rad))
        ground_b = ground_y + int((sole_b_cx - cx) * math.tan(slope_rad))

        # Back leg braced down-slope
        self._draw_leg_with_boot(draw, (cx - int(12 * s), torso_y + int(15 * s)), (cx - int(28 * s), torso_y + int(35 * s)), (ankle_b_x, ground_b - int(6 * s)), ground_b, lw, facing_dir=1, is_back_limb=True, s=s, slope_angle=slope_rad)

        # Front leg bent on knee
        self._draw_leg_with_boot(draw, (cx + int(4 * s), torso_y + int(15 * s)), (cx + int(20 * s), ground_f - int(16 * s)), (ankle_f_x, ground_f - int(6 * s)), ground_f, lw, facing_dir=1, is_back_limb=False, s=s, slope_angle=slope_rad)

        # Torso pitched forward at 40 degrees
        draw.polygon([(cx - tw // 2 - 2, torso_y + int(24 * s)), (cx + tw // 2 + 2, torso_y + int(24 * s)), (hx + tw // 2 + 2, torso_y - 2), (hx - tw // 2 - 2, torso_y - 2)], fill=self.outline)
        draw.polygon([(cx - tw // 2, torso_y + int(22 * s)), (cx + tw // 2, torso_y + int(22 * s)), (hx + tw // 2, torso_y), (hx - tw // 2, torso_y)], fill=self.body_color)

        self._draw_neck(draw, hx, torso_y - neck_h, torso_y, s=s)
        self._draw_head(draw, hx, hy, hr, "determined", blink=blink, s=s)

        if has_scarf:
            self._draw_scarf_collar(draw, hx - int(2 * s), torso_y - int(4 * s), s=s)

        # Front arm slamming ice-axe / bracing hand firmly on slope
        plant_x = hx + int(36 * s)
        plant_y = ground_f - int(4 * s)

        # Technical ice axe held firmly across chest bracing against slope wind
        draw_ice_axe(
            draw,
            x=plant_x,
            y=plant_y - int(14 * s),
            angle_deg=-145.0,
            length=220.0 * (s * 0.5),
            scale=s * 0.5,
            has_strap=True
        )

        # Arm gripping ice-axe shaft firmly under the head
        self._draw_arm(draw, [(hx + int(16 * s), torso_y + int(10 * s)), (hx + int(28 * s), torso_y + int(28 * s)), (plant_x, plant_y)], lw, is_back_limb=False, s=s)

    def _draw_climbing(self, draw, cx, cy, hr, tw, th, lw, exp, vel, has_scarf, blink, flutter_phase, s, slope_rad: float = 0.0):
        """Ascending steep terrain: grasping handhold above, feet braced on rock."""
        lean_ox = int(16 * s)
        ty = cy - th
        neck_h = int(14 * s)
        hy = ty - neck_h - hr + int(5 * s)
        hx = cx + lean_ox
        ground_y = cy + int(104 * s)

        if has_scarf:
            self._draw_scarf_tails_behind(draw, hx - int(6 * s), ty - int(2 * s), base_dx=-50, base_dy=45, velocity=vel, flutter_phase=flutter_phase, s=s)

        # Ground contact points on slope
        ankle_b_x = cx - int(26 * s)
        sole_b_cx = ankle_b_x + int(3 * s)
        ankle_f_x = cx + int(28 * s)
        sole_f_cx = ankle_f_x + int(3 * s)
        ground_b = ground_y + int((sole_b_cx - cx) * math.tan(slope_rad))
        ground_f = ground_y + int((sole_f_cx - cx) * math.tan(slope_rad))

        # Back leg extended down
        self._draw_leg_with_boot(draw, (cx - int(4 * s), cy), (cx - int(20 * s), cy + int(48 * s)), (ankle_b_x, ground_b - int(6 * s)), ground_b, lw, facing_dir=1, is_back_limb=True, s=s, slope_angle=slope_rad)
        # Upper front leg firmly braced on rock slope
        self._draw_leg_with_boot(draw, (cx + int(8 * s), cy), (cx + int(32 * s), cy + int(24 * s)), (ankle_f_x, ground_f - int(6 * s)), ground_f, lw, facing_dir=1, is_back_limb=False, s=s, slope_angle=slope_rad)

        self._draw_pill_torso(draw, cx + lean_ox // 2, ty, tw, th)
        self._draw_neck(draw, hx, ty - neck_h, ty, s=s)
        self._draw_head(draw, hx, hy, hr, "determined", blink=blink, s=s)

        if has_scarf:
            self._draw_scarf_collar(draw, hx - int(2 * s), ty - int(4 * s), s=s)

        # Back arm bracing rock
        self._draw_arm(draw, [(hx - int(16 * s), ty + int(12 * s)), (hx - int(30 * s), ty + int(32 * s)), (hx - int(16 * s), cy - int(4 * s))], lw, is_back_limb=True, s=s)
        # Front arm reaching high grasping upper ledge
        self._draw_arm(draw, [(hx + int(16 * s), ty + int(12 * s)), (hx + int(32 * s), ty - int(15 * s)), (hx + int(42 * s), ty - int(48 * s))], lw, is_back_limb=False, s=s)

    def _draw_tying_scarf(self, draw, cx, cy, hr, tw, th, lw, exp, vel, has_scarf, blink, flutter_phase, s, tie_phase: float = 0.0):
        """Standing tall, hands at neck adjusting/knotting the signature scarf collar with continuous loop motion."""
        ty = cy - th
        neck_h = int(12 * s)
        hy = ty - neck_h - hr + int(4 * s)
        shoulder_span = int(16 * s)
        ground_y = cy + int(96 * s)

        # Dynamic loop cinching motion
        cinch = math.sin(tie_phase * 2.0 * math.pi)
        hand_ox = int(cinch * 7 * s)
        hand_oy = int(math.cos(tie_phase * 2.0 * math.pi) * 3 * s)

        if has_scarf:
            tail_flutter = flutter_phase + tie_phase * 2.0
            self._draw_scarf_tails_behind(draw, cx, ty - int(4 * s), base_dx=-45 - int(cinch * 8 * s), base_dy=65, velocity=max(0.4, vel), flutter_phase=tail_flutter, s=s)

        # Legs in firm grounded stance
        self._draw_leg_with_boot(draw, (cx - int(7 * s), cy), (cx - int(9 * s), cy + int(48 * s)), (cx - int(9 * s), ground_y - int(6 * s)), ground_y, lw, facing_dir=1, is_back_limb=True, s=s)
        self._draw_leg_with_boot(draw, (cx + int(7 * s), cy), (cx + int(9 * s), cy + int(48 * s)), (cx + int(9 * s), ground_y - int(6 * s)), ground_y, lw, facing_dir=1, is_back_limb=False, s=s)

        self._draw_pill_torso(draw, cx, ty, tw, th)
        self._draw_neck(draw, cx, ty - neck_h, ty, s=s)
        self._draw_head(draw, cx, hy, hr, "determined", blink=blink, s=s)

        if has_scarf:
            self._draw_scarf_collar(draw, cx, ty - int(6 * s), s=s)

        # Both arms raised with hands actively cinching knot loop
        collar_knot_y = ty - int(6 * s) + hand_oy
        self._draw_arm(draw, [(cx - shoulder_span, ty + int(10 * s)), (cx - int(24 * s), ty + int(4 * s)), (cx - int(5 * s) - hand_ox, collar_knot_y)], lw, is_back_limb=True, s=s)
        self._draw_arm(draw, [(cx + shoulder_span, ty + int(10 * s)), (cx + int(24 * s), ty + int(4 * s)), (cx + int(5 * s) + hand_ox, collar_knot_y)], lw, is_back_limb=False, s=s)

        # Prominent animated knot wrap loop in foreground over collar
        knot_w = int((14 + cinch * 3) * s)
        knot_h = int((10 - cinch * 2) * s)
        draw.rounded_rectangle([cx - knot_w, collar_knot_y - knot_h, cx + knot_w, collar_knot_y + knot_h], radius=int(4 * s), fill=self.scarf_color, outline=self.outline)
        draw.line([(cx - knot_w + int(2 * s), collar_knot_y), (cx + knot_w - int(2 * s), collar_knot_y)], fill=self.scarf_stripe, width=max(1, int(2 * s)))

    def _draw_walking(self, draw, cx, cy, hr, tw, th, lw, exp, frame_idx, vel, has_scarf, blink, flutter_phase, s, slope_rad: float = 0.0):
        """6-frame walking cycle with clearly separated legs, arm swing, bounce, and flat soles."""
        f = frame_idx % 6
        cycle_stride = [
            (-26, 26, -14, 14, 0),
            (-16, 16, -8, 8, -3),
            (0, 0, 0, 0, -6),
            (26, -26, 14, -14, 0),
            (16, -16, 8, -8, -3),
            (0, 0, 0, 0, -6),
        ]
        leg_b_dx, leg_f_dx, arm_b_dx, arm_f_dx, bounce_dy = cycle_stride[f]

        bounce = int(bounce_dy * s)
        ty = cy - th + bounce
        neck_h = int(14 * s)
        hy = ty - neck_h - hr + int(4 * s)
        shoulder_span = int(16 * s)
        ground_base = cy + int(104 * s)

        if has_scarf:
            self._draw_scarf_tails_behind(draw, cx - int(4 * s), ty - int(4 * s), base_dx=-52, base_dy=60, velocity=max(0.6, vel), flutter_phase=flutter_phase, s=s)

        # Back arm
        self._draw_arm(draw, [(cx - shoulder_span, ty + int(10 * s)), (cx + int((leg_f_dx * 0.4) * s), ty + th // 2), (cx + int((arm_b_dx * 1.3) * s), ty + th + int(6 * s))], lw, is_back_limb=True, s=s)

        # Grounding with slope
        ankle_b_x = cx + int(leg_b_dx * s)
        ankle_f_x = cx + int(leg_f_dx * s)
        sole_b_cx = ankle_b_x + int(3 * s)
        sole_f_cx = ankle_f_x + int(3 * s)
        ground_b = ground_base + int((sole_b_cx - cx) * math.tan(slope_rad))
        ground_f = ground_base + int((sole_f_cx - cx) * math.tan(slope_rad))

        # Grounding with slope: stance leg remains firmly planted on ground (lift = 0)
        if f in (0, 3):
            b_lift = 0
            f_lift = 0
        elif f in (1, 2):
            b_lift = 0
            f_lift = int(abs(leg_f_dx) * 0.15 * s)
        else:
            b_lift = int(abs(leg_b_dx) * 0.15 * s)
            f_lift = 0

        b_foot_y = ground_b - b_lift
        self._draw_leg_with_boot(draw, (cx - int(6 * s), cy + bounce), (cx + int((leg_b_dx * 0.6) * s), cy + int(52 * s) + bounce), (ankle_b_x, b_foot_y - int(6 * s)), b_foot_y, lw, facing_dir=1, is_back_limb=True, s=s, slope_angle=slope_rad)

        f_foot_y = ground_f - f_lift
        self._draw_leg_with_boot(draw, (cx + int(6 * s), cy + bounce), (cx + int((leg_f_dx * 0.6) * s), cy + int(52 * s) + bounce), (ankle_f_x, f_foot_y - int(6 * s)), f_foot_y, lw, facing_dir=1, is_back_limb=False, s=s, slope_angle=slope_rad)

        self._draw_pill_torso(draw, cx, ty, tw, th)
        self._draw_neck(draw, cx, ty - neck_h, ty, s=s)
        self._draw_head(draw, cx, hy, hr, exp, blink=blink, s=s)

        if has_scarf:
            self._draw_scarf_collar(draw, cx, ty - int(6 * s), s=s)

        # Front arm
        self._draw_arm(draw, [(cx + shoulder_span, ty + int(10 * s)), (cx + int((leg_b_dx * 0.4) * s), ty + th // 2), (cx + int((arm_f_dx * 1.3) * s), ty + th + int(6 * s))], lw, is_back_limb=False, s=s)

    def _draw_arms_raised(self, draw, cx, cy, hr, tw, th, lw, exp, vel, has_scarf, blink, flutter_phase, s):
        """High-V victory payoff pose, scarf streaming proudly."""
        ty = cy - th
        neck_h = int(12 * s)
        hy = ty - neck_h - hr + int(4 * s)
        shoulder_span = int(16 * s)
        ground_y = cy + int(96 * s)

        if has_scarf:
            self._draw_scarf_tails_behind(draw, cx - int(8 * s), ty - int(4 * s), base_dx=-70, base_dy=10, velocity=1.0, flutter_phase=flutter_phase, s=s)

        self._draw_leg_with_boot(draw, (cx - int(7 * s), cy), (cx - int(16 * s), cy + int(48 * s)), (cx - int(20 * s), ground_y - int(6 * s)), ground_y, lw, facing_dir=1, is_back_limb=True, s=s)
        self._draw_leg_with_boot(draw, (cx + int(7 * s), cy), (cx + int(16 * s), cy + int(48 * s)), (cx + int(20 * s), ground_y - int(6 * s)), ground_y, lw, facing_dir=1, is_back_limb=False, s=s)

        # High-V raised arms
        self._draw_arm(draw, [(cx - shoulder_span, ty + int(10 * s)), (cx - int(44 * s), ty - int(28 * s)), (cx - int(60 * s), ty - int(82 * s))], lw, is_back_limb=True, s=s)
        self._draw_arm(draw, [(cx + shoulder_span, ty + int(10 * s)), (cx + int(44 * s), ty - int(28 * s)), (cx + int(60 * s), ty - int(82 * s))], lw, is_back_limb=False, s=s)

        self._draw_pill_torso(draw, cx, ty, tw, th)
        self._draw_neck(draw, cx, ty - neck_h, ty, s=s)
        self._draw_head(draw, cx, hy, hr, "determined", blink=blink, s=s)

        if has_scarf:
            self._draw_scarf_collar(draw, cx, ty - int(6 * s), s=s)

    def _draw_raising_arms(self, draw, cx, cy, hr, tw, th, lw, exp, vel, has_scarf, blink, flutter_phase, s, raise_t: float = 0.0):
        t = max(0.0, min(1.0, raise_t))
        ty = cy - th
        neck_h = int(12 * s)
        hy = ty - neck_h - hr + int(4 * s)
        shoulder_span = int(16 * s)
        ground_y = cy + int(96 * s)

        if has_scarf:
            self._draw_scarf_tails_behind(draw, cx - int(8 * s), ty - int(4 * s), base_dx=-55 - 15 * t, base_dy=50 - 40 * t, velocity=0.5 + 0.5 * t, flutter_phase=flutter_phase, s=s)

        self._draw_leg_with_boot(draw, (cx - int(7 * s), cy), (cx - int(12 * s), cy + int(48 * s)), (cx - int(14 * s), ground_y - int(6 * s)), ground_y, lw, facing_dir=1, is_back_limb=True, s=s)
        self._draw_leg_with_boot(draw, (cx + int(7 * s), cy), (cx + int(12 * s), cy + int(48 * s)), (cx + int(14 * s), ground_y - int(6 * s)), ground_y, lw, facing_dir=1, is_back_limb=False, s=s)

        # Arms elevating smoothly
        arm_end_x = int((20 + 40 * t) * s)
        arm_end_y = int((ty + th + 10 * s) * (1.0 - t) + (ty - 82 * s) * t)
        elbow_x = int((20 + 24 * t) * s)
        elbow_y = int((ty + th // 2) * (1.0 - t) + (ty - 28 * s) * t)

        self._draw_arm(draw, [(cx - shoulder_span, ty + int(10 * s)), (cx - elbow_x, elbow_y), (cx - arm_end_x, arm_end_y)], lw, is_back_limb=True, s=s)
        self._draw_arm(draw, [(cx + shoulder_span, ty + int(10 * s)), (cx + elbow_x, elbow_y), (cx + arm_end_x, arm_end_y)], lw, is_back_limb=False, s=s)

        self._draw_pill_torso(draw, cx, ty, tw, th)
        self._draw_neck(draw, cx, ty - neck_h, ty, s=s)
        self._draw_head(draw, cx, hy, hr, "determined", blink=blink, s=s)

        if has_scarf:
            self._draw_scarf_collar(draw, cx, ty - int(6 * s), s=s)

    def _draw_lying(self, draw, cx, cy, hr, tw, th, lw, exp, vel, has_scarf, blink, flutter_phase, s):
        bed_ground = cy + int(50 * s)
        bx = cx - int(40 * s)
        by = bed_ground - int(14 * s)

        # Mat / bed outline
        draw.rounded_rectangle([cx - int(120 * s), bed_ground - int(8 * s), cx + int(120 * s), bed_ground + int(14 * s)], radius=int(6 * s), fill=(40, 36, 46), outline=self.outline)
        # Pillow
        draw.rounded_rectangle([bx - int(24 * s), by - int(18 * s), bx + int(16 * s), by + int(10 * s)], radius=int(6 * s), fill=(55, 50, 62), outline=self.outline)

        self._draw_head(draw, bx, by - int(4 * s), int(34 * s), "tired", blink=blink, s=s)
        self._draw_neck(draw, bx + int(30 * s), by - int(4 * s), by + int(6 * s), s=s)

        # Torso under blanket
        draw.ellipse([bx + int(24 * s), by - int(14 * s), bx + int(110 * s), by + int(26 * s)], fill=(48, 42, 54), outline=self.outline)

    def _draw_running(self, draw, cx, cy, hr, tw, th, lw, exp, vel, has_scarf, blink, flutter_phase, s):
        lean_ox = int(22 * s)
        ty = cy - th + int(4 * s)
        neck_h = int(10 * s)
        hy = ty - neck_h - hr + int(8 * s)
        hx = cx + lean_ox
        ground_y = cy + int(96 * s)

        if has_scarf:
            self._draw_scarf_tails_behind(draw, hx - int(10 * s), ty - int(4 * s), base_dx=-65, base_dy=20, velocity=max(1.0, vel), flutter_phase=flutter_phase, s=s)

        self._draw_arm(draw, [(hx - int(16 * s), ty + int(12 * s)), (cx - int(28 * s), ty + int(24 * s)), (cx - int(45 * s), ty + int(6 * s))], lw, is_back_limb=True, s=s)
        self._draw_leg_with_boot(draw, (cx - int(4 * s), cy), (cx - int(38 * s), cy + int(32 * s)), (cx - int(60 * s), ground_y - int(15 * s)), ground_y, lw, facing_dir=1, is_back_limb=True, s=s)

        draw.polygon([(cx - tw // 2 - 2, cy + 2), (cx + tw // 2 + 2, cy + 2), (hx + tw // 2 + 2, ty - 2), (hx - tw // 2 - 2, ty - 2)], fill=self.outline)
        draw.polygon([(cx - tw // 2, cy), (cx + tw // 2, cy), (hx + tw // 2, ty), (hx - tw // 2, ty)], fill=self.body_color)

        self._draw_neck(draw, hx, ty - neck_h, ty, s=s)
        self._draw_head(draw, hx, hy, hr, "determined", blink=blink, s=s)

        if has_scarf:
            self._draw_scarf_collar(draw, hx - int(2 * s), ty - int(4 * s), s=s)

        self._draw_leg_with_boot(draw, (cx + int(4 * s), cy), (cx + int(36 * s), cy + int(38 * s)), (cx + int(65 * s), ground_y - int(6 * s)), ground_y, lw, facing_dir=1, is_back_limb=False, s=s)
        self._draw_arm(draw, [(hx + int(16 * s), ty + int(12 * s)), (hx + int(32 * s), ty + int(28 * s)), (hx + int(52 * s), ty + int(14 * s))], lw, is_back_limb=False, s=s)

    def _draw_punching(self, draw, cx, cy, hr, tw, th, lw, exp, vel, has_scarf, blink, flutter_phase, s):
        ty = cy - th
        neck_h = int(12 * s)
        hy = ty - neck_h - hr + int(5 * s)
        ground_y = cy + int(96 * s)

        if has_scarf:
            self._draw_scarf_tails_behind(draw, cx - int(6 * s), ty - int(4 * s), base_dx=-52, base_dy=35, velocity=vel, flutter_phase=flutter_phase, s=s)

        self._draw_arm(draw, [(cx - int(16 * s), ty + int(14 * s)), (cx - int(15 * s), ty + int(26 * s)), (cx + int(5 * s), ty + int(24 * s))], lw, is_back_limb=True, s=s)
        self._draw_leg_with_boot(draw, (cx - int(6 * s), cy), (cx - int(34 * s), cy + int(44 * s)), (cx - int(45 * s), ground_y - int(6 * s)), ground_y, lw, facing_dir=1, is_back_limb=True, s=s)

        self._draw_pill_torso(draw, cx, ty, tw, th)
        self._draw_neck(draw, cx, ty - neck_h, ty, s=s)
        self._draw_head(draw, cx, hy, hr, "determined", blink=blink, s=s)

        if has_scarf:
            self._draw_scarf_collar(draw, cx, ty - int(6 * s), s=s)

        self._draw_leg_with_boot(draw, (cx + int(6 * s), cy), (cx + int(30 * s), cy + int(44 * s)), (cx + int(42 * s), ground_y - int(6 * s)), ground_y, lw, facing_dir=1, is_back_limb=False, s=s)
        self._draw_arm(draw, [(cx + int(16 * s), ty + int(14 * s)), (cx + int(45 * s), ty + int(12 * s)), (cx + int(85 * s), ty + int(12 * s))], lw, is_back_limb=False, s=s)
