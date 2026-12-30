"""Unit tests for Flappy Bird physics, scoring, collisions, and persistence."""

from __future__ import annotations

from pathlib import Path

import pytest

from flappy_bird.config import GameConfig
from flappy_bird.physics import (
    GamePhase,
    GameState,
    PipePair,
    Rect,
    circle_intersects_rect,
    load_high_score,
    save_high_score,
)


@pytest.fixture
def config() -> GameConfig:
    return GameConfig()


@pytest.fixture
def playing_state(config: GameConfig) -> GameState:
    state = GameState(config=config)
    state.start_run(initial_flap=False)
    return state


def _phase(state: GameState) -> GamePhase:
    return state.phase


class TestBirdPhysics:
    def test_flap_sets_upward_velocity_and_starts_run(self, config: GameConfig) -> None:
        state = GameState(config=config)
        assert _phase(state) == GamePhase.TITLE

        did_flap = state.flap()

        assert did_flap is True
        assert _phase(state) == GamePhase.PLAYING
        assert state.bird.velocity_y == pytest.approx(config.flap_velocity)

    def test_gravity_accelerates_bird_downward_and_clamps(self, playing_state: GameState) -> None:
        start_y = playing_state.bird.y
        playing_state.bird.step(0.05, playing_state.config.gravity, playing_state.config.max_fall_speed)
        assert playing_state.bird.y > start_y
        assert playing_state.bird.velocity_y > 0.0

        for _ in range(100):
            playing_state.bird.step(0.05, playing_state.config.gravity, playing_state.config.max_fall_speed)
        assert playing_state.bird.velocity_y == pytest.approx(playing_state.config.max_fall_speed)


class TestPipesAndScoring:
    def test_scoring_triggers_once_per_passed_pipe(self, playing_state: GameState) -> None:
        pipe = PipePair(
            x=playing_state.bird.x - playing_state.config.pipe_width + 4.0,
            gap_center_y=playing_state.bird.y,
            gap_height=playing_state.config.pipe_gap,
            width=float(playing_state.config.pipe_width),
        )
        playing_state.pipes.append(pipe)

        first = playing_state.update(0.05)
        second = playing_state.update(0.05)

        assert first.scored is True
        assert second.scored is False
        assert playing_state.score == 1
        assert playing_state.high_score == 1

    def test_pipes_spawn_and_scroll_offscreen_cleanup(self, playing_state: GameState) -> None:
        playing_state.spawn_timer = playing_state.config.pipe_spawn_interval
        playing_state.update(0.01)
        assert len(playing_state.pipes) == 1

        playing_state.pipes[0].x = -200.0
        playing_state.update(0.01)
        assert len(playing_state.pipes) == 0


class TestCollisionsAndLifecycle:
    @pytest.mark.parametrize(
        ("cx", "cy", "radius", "expected"),
        [
            (50.0, 50.0, 10.0, True),
            (35.0, 50.0, 10.0, True),
            (20.0, 50.0, 10.0, False),
            (130.0, 50.0, 10.0, False),
        ],
    )
    def test_circle_intersects_rect(self, cx: float, cy: float, radius: float, expected: bool) -> None:
        rect = Rect(x=40.0, y=40.0, width=60.0, height=60.0)
        assert circle_intersects_rect(cx, cy, radius, rect) is expected

    def test_ground_collision_ends_game(self, playing_state: GameState) -> None:
        playing_state.bird.y = playing_state.config.play_height - 5.0
        events = playing_state.update(0.02)

        assert events.crashed is True
        assert playing_state.phase == GamePhase.GAME_OVER

    def test_ceiling_collision_ends_game(self, playing_state: GameState) -> None:
        playing_state.bird.y = 2.0
        playing_state.bird.velocity_y = -200.0
        events = playing_state.update(0.02)

        assert events.crashed is True
        assert playing_state.phase == GamePhase.GAME_OVER

    def test_pipe_collision_ends_game(self, playing_state: GameState) -> None:
        pipe = PipePair(
            x=playing_state.bird.x - 10.0,
            gap_center_y=playing_state.bird.y + 180.0,
            gap_height=playing_state.config.pipe_gap,
            width=float(playing_state.config.pipe_width),
        )
        playing_state.pipes.append(pipe)
        events = playing_state.update(0.01)

        assert events.crashed is True
        assert playing_state.phase == GamePhase.GAME_OVER

    def test_pause_freezes_simulation(self, playing_state: GameState) -> None:
        playing_state.toggle_pause()
        assert _phase(playing_state) == GamePhase.PAUSED
        before_y = playing_state.bird.y

        playing_state.update(0.05)
        assert playing_state.bird.y == pytest.approx(before_y)

        playing_state.toggle_pause()
        assert _phase(playing_state) == GamePhase.PLAYING

    def test_restart_resets_score_but_preserves_high_score(self, playing_state: GameState) -> None:
        playing_state.score = 7
        playing_state.high_score = 7
        playing_state.phase = GamePhase.GAME_OVER

        playing_state.start_run(initial_flap=True)
        assert playing_state.score == 0
        assert playing_state.high_score == 7
        assert playing_state.phase == GamePhase.PLAYING


class TestHighScorePersistence:
    def test_save_and_load_round_trip(self, tmp_path: Path) -> None:
        path = tmp_path / "highscore.json"
        assert load_high_score(path) == 0

        save_high_score(path, 12)
        assert load_high_score(path) == 12

    def test_corrupt_or_boolean_file_returns_zero(self, tmp_path: Path) -> None:
        path = tmp_path / "bad.json"
        path.write_text("{not valid json", encoding="utf-8")
        assert load_high_score(path) == 0

        path.write_text('{"high_score": true}', encoding="utf-8")
        assert load_high_score(path) == 0
