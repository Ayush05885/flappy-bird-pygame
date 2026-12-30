"""Configuration constants for Flappy Bird."""

from __future__ import annotations

from dataclasses import dataclass

ColorRGB = tuple[int, int, int]


@dataclass(frozen=True)
class GameConfig:
    """Immutable dimensions, physics, and gameplay tuning parameters."""

    width: int = 432
    height: int = 640
    ground_height: int = 96
    fps: int = 60
    max_dt: float = 0.05

    # Bird physics (pixels per second / pixels per second squared)
    bird_x: float = 112.0
    bird_radius: float = 15.0
    gravity: float = 1280.0
    flap_velocity: float = -395.0
    max_fall_speed: float = 620.0

    # Pipes
    pipe_width: int = 68
    pipe_cap_height: int = 26
    pipe_cap_overhang: int = 6
    pipe_gap: float = 156.0
    pipe_speed: float = 175.0
    pipe_spawn_interval: float = 1.55
    pipe_min_center_y: float = 150.0
    pipe_max_margin_bottom: float = 140.0

    # Visual scrolling speeds
    cloud_speed: float = 22.0
    hill_speed: float = 44.0

    @property
    def play_height(self) -> float:
        """Vertical coordinate where the ground surface begins."""
        return float(self.height - self.ground_height)


@dataclass(frozen=True)
class Palette:
    """Color palette harmonizing classic Flappy Bird readability with navy/teal tones."""

    sky_top: ColorRGB = (11, 56, 92)
    sky_mid: ColorRGB = (29, 128, 158)
    sky_bottom: ColorRGB = (164, 228, 232)
    sun: ColorRGB = (255, 240, 186)
    sun_glow: ColorRGB = (210, 244, 236)
    cloud: ColorRGB = (238, 249, 252)
    cloud_shadow: ColorRGB = (196, 229, 236)
    hill_far: ColorRGB = (21, 102, 120)
    hill_near: ColorRGB = (16, 122, 118)
    ground_top: ColorRGB = (34, 178, 124)
    ground_edge: ColorRGB = (18, 118, 86)
    ground_body: ColorRGB = (217, 193, 134)
    ground_stripe: ColorRGB = (198, 170, 109)
    pipe_dark: ColorRGB = (8, 92, 98)
    pipe_mid: ColorRGB = (14, 148, 150)
    pipe_light: ColorRGB = (88, 214, 206)
    pipe_outline: ColorRGB = (6, 48, 56)
    bird_body: ColorRGB = (255, 205, 56)
    bird_belly: ColorRGB = (255, 236, 160)
    bird_wing: ColorRGB = (242, 159, 28)
    bird_beak: ColorRGB = (238, 102, 34)
    bird_outline: ColorRGB = (46, 36, 24)
    eye_white: ColorRGB = (255, 255, 255)
    eye_pupil: ColorRGB = (20, 24, 34)
    white: ColorRGB = (255, 255, 255)
    panel_bg: ColorRGB = (7, 27, 52)
    panel_border: ColorRGB = (34, 211, 238)
    text_muted: ColorRGB = (184, 220, 234)
    accent: ColorRGB = (34, 211, 238)
    gold: ColorRGB = (255, 210, 76)


DEFAULT_CONFIG = GameConfig()
DEFAULT_PALETTE = Palette()
