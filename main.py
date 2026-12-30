"""Entry point for running Flappy Bird."""

from __future__ import annotations

from flappy_bird.game import FlappyBirdApp


def main() -> None:
    """Launch the Flappy Bird game window."""
    FlappyBirdApp().run()


if __name__ == "__main__":
    main()
