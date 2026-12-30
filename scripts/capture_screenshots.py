"""Headless screenshot generator for README visuals using the real Pygame renderer."""

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame  # noqa: E402

from flappy_bird.config import DEFAULT_CONFIG  # noqa: E402
from flappy_bird.physics import GamePhase, GameState, PipePair  # noqa: E402
from flappy_bird.renderer import GameRenderer  # noqa: E402


def main() -> None:
    assets_dir = ROOT / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)

    pygame.init()
    screen = pygame.display.set_mode((DEFAULT_CONFIG.width, DEFAULT_CONFIG.height))
    renderer = GameRenderer(DEFAULT_CONFIG)

    # 1. Title screen
    title_state = GameState(config=DEFAULT_CONFIG, high_score=5)
    title_state.update(0.03)
    renderer.draw(screen, title_state, muted=False)
    pygame.image.save(screen, str(assets_dir / "gameplay-start.png"))

    # 2. Active gameplay mid-flight between pipes
    active_state = GameState(config=DEFAULT_CONFIG, high_score=5)
    active_state.start_run(initial_flap=True)
    active_state.score = 4
    active_state.bird.y = 262.0
    active_state.bird.velocity_y = -110.0
    active_state.bird.tilt_deg = 12.0
    active_state.pipes = [
        PipePair(x=24.0, gap_center_y=295.0, gap_height=DEFAULT_CONFIG.pipe_gap, width=68.0, scored=True),
        PipePair(x=248.0, gap_center_y=235.0, gap_height=DEFAULT_CONFIG.pipe_gap, width=68.0, scored=False),
    ]
    renderer.draw(screen, active_state, muted=False)
    pygame.image.save(screen, str(assets_dir / "gameplay-active.png"))

    # 3. Game Over screen
    over_state = GameState(config=DEFAULT_CONFIG, high_score=7)
    over_state.phase = GamePhase.GAME_OVER
    over_state.score = 7
    over_state.bird.y = 432.0
    over_state.bird.tilt_deg = -68.0
    over_state.pipes = [
        PipePair(x=242.0, gap_center_y=276.0, gap_height=DEFAULT_CONFIG.pipe_gap, width=68.0, scored=False),
    ]
    renderer.draw(screen, over_state, muted=False)
    pygame.image.save(screen, str(assets_dir / "gameplay-gameover.png"))

    pygame.quit()
    print("Generated 3 screenshots in", assets_dir)


if __name__ == "__main__":
    main()
