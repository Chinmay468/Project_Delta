"""
Minimalist Animated Motivational Short Engine
"""

from .config import (
    WIDTH,
    HEIGHT,
    FPS,
    COLORS,
    SAFE_AREA,
    THEMES,
    ACTIVE_THEME,
    get_current_theme
)
from .character import MinimalistCharacter
from .shadow import InnerVoiceShadow
from .backgrounds import (
    render_desk_window,
    render_rooftop_dusk,
    render_riverside_path,
    render_workshop_studio,
    render_hill_sunrise,
    render_bedroom,
    render_city_street_night,
    render_rainy_street,
    render_stairs
)
from .text_utils import (
    render_caption,
    render_counter,
    render_week_counter,
    render_day_counter,
    validate_caption
)

__all__ = [
    "WIDTH",
    "HEIGHT",
    "FPS",
    "COLORS",
    "SAFE_AREA",
    "THEMES",
    "ACTIVE_THEME",
    "get_current_theme",
    "MinimalistCharacter",
    "InnerVoiceShadow",
    "render_desk_window",
    "render_rooftop_dusk",
    "render_riverside_path",
    "render_workshop_studio",
    "render_hill_sunrise",
    "render_bedroom",
    "render_city_street_night",
    "render_rainy_street",
    "render_stairs",
    "render_caption",
    "render_counter",
    "render_week_counter",
    "render_day_counter",
    "validate_caption"
]
