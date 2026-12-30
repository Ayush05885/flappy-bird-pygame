"""Interactive Pygame game loop for Flappy Bird."""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

import pygame

from flappy_bird.audio import SoundBank
from flappy_bird.config import DEFAULT_CONFIG, GameConfig
from flappy_bird.physics import GamePhase, GameState, load_high_score, save_high_score
from flappy_bird.renderer import GameRenderer


class FlappyBirdApp:
    """Owns the Pygame window, event loop, audio bank, and high-score persistence."""

    def __init__(
        self,
        config: GameConfig = DEFAULT_CONFIG,
        highscore_path: Path | None = None,
    ) -> None:
        self.config = config
        self.highscore_path = highscore_path or Path(__file__).resolve().parent.parent / "highscore.json"
        pygame.init()
        pygame.display.set_caption("Flappy Bird — Python & Pygame")
        self.screen = pygame.display.set_mode((config.width, config.height))
        self.clock = pygame.time.Clock()
        self.state = GameState(config=config, high_score=load_high_score(self.highscore_path))
        self.renderer = GameRenderer(config=config)
        self.sound = SoundBank()
        self.running = True

    def _handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.QUIT:
            self.running = False
            return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.state.phase == GamePhase.GAME_OVER:
                self.state.start_run(initial_flap=True)
                self.sound.play_flap()
            elif self.state.flap():
                self.sound.play_flap()
            return

        if event.type != pygame.KEYDOWN:
            return

        if event.key in (pygame.K_ESCAPE, pygame.K_q):
            self.running = False
        elif event.key == pygame.K_m:
            self.sound.toggle_mute()
        elif event.key == pygame.K_p:
            self.state.toggle_pause()
        elif event.key == pygame.K_r:
            if self.state.phase in (GamePhase.GAME_OVER, GamePhase.PAUSED):
                self.state.start_run(initial_flap=True)
                self.sound.play_flap()
        elif event.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w):
            if self.state.phase == GamePhase.GAME_OVER:
                self.state.start_run(initial_flap=True)
                self.sound.play_flap()
            elif self.state.flap():
                self.sound.play_flap()

    async def run(self) -> None:
        """Run the fixed-cap main loop until the player quits."""
        try:
            while self.running:
                dt = self.clock.tick(self.config.fps) / 1000.0
                for event in pygame.event.get():
                    self._handle_event(event)

                events = self.state.update(dt)
                if events.scored:
                    self.sound.play_score()
                if events.crashed:
                    self.sound.play_hit()
                    save_high_score(self.highscore_path, self.state.high_score)

                self.renderer.draw(self.screen, self.state, muted=not self.sound.enabled)
                pygame.display.flip()
                await asyncio.sleep(0)
        finally:
            save_high_score(self.highscore_path, self.state.high_score)
            if sys.platform != "emscripten":
                pygame.quit()
