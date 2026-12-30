"""Headless game state, physics, pipe spawning, and collision logic."""

from __future__ import annotations

import json
import math
import random
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path

from flappy_bird.config import DEFAULT_CONFIG, GameConfig


class GamePhase(Enum):
    """High-level state machine phases."""

    TITLE = "title"
    PLAYING = "playing"
    PAUSED = "paused"
    GAME_OVER = "game_over"


@dataclass(frozen=True)
class Rect:
    """Axis-aligned rectangle for collision checks without requiring Pygame."""

    x: float
    y: float
    width: float
    height: float


@dataclass
class Bird:
    """Player bird kinematic state."""

    x: float
    y: float
    radius: float
    velocity_y: float = 0.0
    tilt_deg: float = 0.0
    wing_phase: float = 0.0

    def flap(self, flap_velocity: float) -> None:
        """Apply an instantaneous upward impulse."""
        self.velocity_y = flap_velocity
        self.tilt_deg = 28.0

    def step(self, dt: float, gravity: float, max_fall_speed: float) -> None:
        """Integrate vertical motion and smooth visual pitch angle."""
        self.velocity_y = min(self.velocity_y + gravity * dt, max_fall_speed)
        self.y += self.velocity_y * dt
        target_tilt = max(-85.0, min(28.0, -self.velocity_y * 0.095))
        self.tilt_deg += (target_tilt - self.tilt_deg) * min(1.0, dt * 11.0)
        self.wing_phase += dt * (12.0 if self.velocity_y < 0.0 else 6.0)

    def hover(self, dt: float, center_y: float) -> None:
        """Gentle bobbing motion used on the title screen."""
        self.wing_phase += dt * 7.5
        self.y = center_y + math.sin(self.wing_phase * 0.55) * 9.0
        self.tilt_deg = math.sin(self.wing_phase * 0.55) * 6.0


@dataclass
class PipePair:
    """A vertical pair of upper and lower obstacle pipes."""

    x: float
    gap_center_y: float
    gap_height: float
    width: float
    scored: bool = False

    @property
    def gap_top(self) -> float:
        """Bottom edge of the upper pipe."""
        return self.gap_center_y - self.gap_height / 2.0

    @property
    def gap_bottom(self) -> float:
        """Top edge of the lower pipe."""
        return self.gap_center_y + self.gap_height / 2.0

    def top_rect(self) -> Rect:
        """Upper pipe hitbox."""
        return Rect(x=self.x, y=0.0, width=self.width, height=max(0.0, self.gap_top))

    def bottom_rect(self, play_height: float) -> Rect:
        """Lower pipe hitbox."""
        y = self.gap_bottom
        return Rect(x=self.x, y=y, width=self.width, height=max(0.0, play_height - y))


def circle_intersects_rect(cx: float, cy: float, radius: float, rect: Rect) -> bool:
    """Return True when a circle overlaps an axis-aligned rectangle."""
    closest_x = max(rect.x, min(cx, rect.x + rect.width))
    closest_y = max(rect.y, min(cy, rect.y + rect.height))
    dx = cx - closest_x
    dy = cy - closest_y
    return dx * dx + dy * dy < radius * radius


@dataclass
class StepEvents:
    """Discrete feedback flags emitted during a simulation tick."""

    scored: bool = False
    crashed: bool = False


@dataclass
class GameState:
    """Complete mutable game state decoupled from rendering and I/O."""

    config: GameConfig = field(default_factory=lambda: DEFAULT_CONFIG)
    phase: GamePhase = GamePhase.TITLE
    bird: Bird = field(init=False)
    pipes: list[PipePair] = field(default_factory=list)
    score: int = 0
    high_score: int = 0
    spawn_timer: float = 0.0
    ground_scroll: float = 0.0
    cloud_scroll: float = 0.0
    hill_scroll: float = 0.0
    elapsed: float = 0.0
    _rng: random.Random = field(default_factory=random.Random, repr=False)

    def __post_init__(self) -> None:
        self.bird = self._create_initial_bird()

    def _create_initial_bird(self) -> Bird:
        return Bird(
            x=self.config.bird_x,
            y=self.config.play_height * 0.46,
            radius=self.config.bird_radius,
        )

    def reset_to_title(self) -> None:
        """Return to the idle title screen while keeping the high score."""
        self.phase = GamePhase.TITLE
        self.bird = self._create_initial_bird()
        self.pipes.clear()
        self.score = 0
        self.spawn_timer = 0.0

    def start_run(self, initial_flap: bool = True) -> None:
        """Begin a new playing run."""
        self.phase = GamePhase.PLAYING
        self.bird = self._create_initial_bird()
        self.pipes.clear()
        self.score = 0
        self.spawn_timer = 0.45
        if initial_flap:
            self.bird.flap(self.config.flap_velocity)

    def flap(self) -> bool:
        """Handle player flap input; returns True if an active flap occurred."""
        if self.phase == GamePhase.TITLE:
            self.start_run(initial_flap=True)
            return True
        if self.phase == GamePhase.PLAYING:
            self.bird.flap(self.config.flap_velocity)
            return True
        return False

    def toggle_pause(self) -> None:
        """Toggle between playing and paused phases."""
        if self.phase == GamePhase.PLAYING:
            self.phase = GamePhase.PAUSED
        elif self.phase == GamePhase.PAUSED:
            self.phase = GamePhase.PLAYING

    def spawn_pipe(self, gap_center_y: float | None = None) -> PipePair:
        """Spawn a new pipe pair just outside the right screen edge."""
        min_y = self.config.pipe_min_center_y
        max_y = self.config.play_height - self.config.pipe_max_margin_bottom
        center_y = gap_center_y if gap_center_y is not None else self._rng.uniform(min_y, max_y)
        pipe = PipePair(
            x=float(self.config.width + 20),
            gap_center_y=center_y,
            gap_height=self.config.pipe_gap,
            width=float(self.config.pipe_width),
        )
        self.pipes.append(pipe)
        return pipe

    def _register_game_over(self) -> None:
        self.phase = GamePhase.GAME_OVER
        if self.score > self.high_score:
            self.high_score = self.score

    def update(self, raw_dt: float) -> StepEvents:
        """Advance simulation by raw_dt seconds (clamped for stability)."""
        events = StepEvents()
        dt = max(0.0, min(raw_dt, self.config.max_dt))
        self.elapsed += dt

        if self.phase == GamePhase.TITLE:
            self.bird.hover(dt, self.config.play_height * 0.46)
            self.cloud_scroll = (self.cloud_scroll + self.config.cloud_speed * dt) % self.config.width
            self.hill_scroll = (self.hill_scroll + self.config.hill_speed * dt) % self.config.width
            self.ground_scroll = (self.ground_scroll + self.config.pipe_speed * 0.55 * dt) % 48.0
            return events

        if self.phase != GamePhase.PLAYING:
            return events

        self.cloud_scroll = (self.cloud_scroll + self.config.cloud_speed * dt) % self.config.width
        self.hill_scroll = (self.hill_scroll + self.config.hill_speed * dt) % self.config.width
        self.ground_scroll = (self.ground_scroll + self.config.pipe_speed * dt) % 48.0

        self.bird.step(dt, self.config.gravity, self.config.max_fall_speed)

        self.spawn_timer += dt
        if self.spawn_timer >= self.config.pipe_spawn_interval:
            self.spawn_timer -= self.config.pipe_spawn_interval
            self.spawn_pipe()

        for pipe in self.pipes:
            pipe.x -= self.config.pipe_speed * dt
            if not pipe.scored and pipe.x + pipe.width < self.bird.x:
                pipe.scored = True
                self.score += 1
                if self.score > self.high_score:
                    self.high_score = self.score
                events.scored = True

        self.pipes = [pipe for pipe in self.pipes if pipe.x + pipe.width > -24.0]

        if self._has_collision():
            self._register_game_over()
            events.crashed = True

        return events

    def _has_collision(self) -> bool:
        """Check ceiling, ground, and pipe collisions with slightly forgiving hitbox."""
        hitbox_radius = self.bird.radius - 2.0
        if self.bird.y - hitbox_radius <= 0.0:
            self.bird.y = hitbox_radius
            return True
        if self.bird.y + hitbox_radius >= self.config.play_height:
            self.bird.y = self.config.play_height - hitbox_radius
            return True

        for pipe in self.pipes:
            if circle_intersects_rect(self.bird.x, self.bird.y, hitbox_radius, pipe.top_rect()):
                return True
            if circle_intersects_rect(
                self.bird.x,
                self.bird.y,
                hitbox_radius,
                pipe.bottom_rect(self.config.play_height),
            ):
                return True
        return False


def load_high_score(path: Path) -> int:
    """Read persisted high score from JSON, returning 0 if missing or malformed."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return 0
    value = data.get("high_score") if isinstance(data, dict) else 0
    if isinstance(value, int) and not isinstance(value, bool) and value >= 0:
        return value
    return 0


def save_high_score(path: Path, score: int) -> None:
    """Persist high score to JSON safely."""
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"high_score": max(0, score)}, indent=2), encoding="utf-8")
    except OSError:
        return
