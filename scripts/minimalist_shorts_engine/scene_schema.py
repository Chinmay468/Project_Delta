"""
Scene JSON Schema and Data Models for Minimalist Shorts Engine
==============================================================
Defines the structure and validation for animated scene sequences:
- Background selection
- Duration and timing
- Character pose, path, scale, facing, idle parameters
- Inner voice state and glow pulse
- On-screen caption (enforcing brevity & originality)
- Camera moves (pan, zoom, subtle drift with easing)
- Visual effects (particles, mist, dawn rays, lighting transitions)
- Audio event cues
"""

import json
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import List, Optional, Tuple, Dict, Any

from scripts.minimalist_shorts_engine.text_utils import validate_caption


@dataclass
class CharacterConfig:
    enabled: bool = True
    pose: str = "standing"          # standing, sitting, curled_up, working_at_bench, arms_raised, walking
    expression: str = "neutral"      # neutral, tired, determined, sad
    facing: str = "right"           # right, left
    scale: float = 1.15
    start_pos: Tuple[int, int] = (540, 1440)
    end_pos: Optional[Tuple[int, int]] = None
    velocity: float = 0.0
    idle_enabled: bool = True
    has_scarf: bool = True


@dataclass
class InnerVoiceConfig:
    enabled: bool = False
    pose: str = "looming"           # looming, whispering, hovering
    facing: str = "right"
    scale: float = 0.90
    pos: Tuple[int, int] = (300, 1100)
    glow_intensity: float = 1.10
    glow_pulse: bool = True


@dataclass
class CaptionConfig:
    text: str = ""
    fade_in_start: float = 0.6      # seconds into scene
    fade_in_end: float = 1.2
    fade_out_start: float = 4.8
    fade_out_end: float = 5.6
    y_pos: Optional[int] = None

    def __post_init__(self):
        if self.text:
            validate_caption(self.text)


@dataclass
class BadgeConfig:
    week_num: int = 1
    progress_bar_percent: float = 0.05
    position: str = "top_left"


@dataclass
class CameraConfig:
    zoom_start: float = 1.00
    zoom_end: float = 1.05
    pan_start: Tuple[float, float] = (0.0, 0.0)
    pan_end: Tuple[float, float] = (0.0, 0.0)
    easing: str = "cubic_in_out"     # cubic_in_out, ease_in, ease_out, linear


@dataclass
class EffectsConfig:
    particles: Optional[str] = None # dust, night_mist, river_mist, sparks, dawn_sparkle
    particle_count: int = 35
    lighting_shift: Optional[str] = None  # dawn_brightening, dusk_deepening
    vignette_intensity: float = 0.40
    transition_in: str = "cut"      # cut, fade_black
    transition_out: str = "cut"     # cut, fade_black


@dataclass
class SceneDefinition:
    scene_id: str
    background: str                 # desk_window, rooftop_dusk, riverside_path, workshop_studio, hill_sunrise
    duration: float                 # seconds (e.g. 6.0)
    character: CharacterConfig = field(default_factory=CharacterConfig)
    inner_voice: InnerVoiceConfig = field(default_factory=InnerVoiceConfig)
    caption: CaptionConfig = field(default_factory=CaptionConfig)
    badge: BadgeConfig = field(default_factory=BadgeConfig)
    camera: CameraConfig = field(default_factory=CameraConfig)
    effects: EffectsConfig = field(default_factory=EffectsConfig)


@dataclass
class StoryDefinition:
    title: str
    fps: int = 30
    width: int = 1080
    height: int = 1920
    theme_key: str = "warm_ochre_violet"
    scenes: List[SceneDefinition] = field(default_factory=list)

    @property
    def total_duration(self) -> float:
        return sum(s.duration for s in self.scenes)

    @property
    def total_frames(self) -> int:
        return int(round(self.total_duration * self.fps))

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "StoryDefinition":
        scenes_data = data.get("scenes", [])
        scenes = []
        for s in scenes_data:
            char_cfg = CharacterConfig(**s.get("character", {}))
            shadow_cfg = InnerVoiceConfig(**s.get("inner_voice", {}))
            cap_cfg = CaptionConfig(**s.get("caption", {}))
            badge_cfg = BadgeConfig(**s.get("badge", {}))
            cam_cfg = CameraConfig(**s.get("camera", {}))
            fx_cfg = EffectsConfig(**s.get("effects", {}))
            scene = SceneDefinition(
                scene_id=s.get("scene_id", "scene"),
                background=s.get("background", "desk_window"),
                duration=float(s.get("duration", 6.0)),
                character=char_cfg,
                inner_voice=shadow_cfg,
                caption=cap_cfg,
                badge=badge_cfg,
                camera=cam_cfg,
                effects=fx_cfg
            )
            scenes.append(scene)

        return cls(
            title=data.get("title", "Motivational Short"),
            fps=data.get("fps", 30),
            width=data.get("width", 1080),
            height=data.get("height", 1920),
            theme_key=data.get("theme_key", "warm_ochre_violet"),
            scenes=scenes
        )

    @classmethod
    def load_json(cls, json_path: Path) -> "StoryDefinition":
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return cls.from_dict(data)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    def save_json(self, json_path: Path):
        json_path.parent.mkdir(parents=True, exist_ok=True)
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, indent=2)
