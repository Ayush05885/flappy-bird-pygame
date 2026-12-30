"""Entry point for running Flappy Bird on desktop or in the browser (pygbag)."""

from __future__ import annotations

import asyncio

from flappy_bird.game import FlappyBirdApp


async def main() -> None:
    """Launch the Flappy Bird game window."""
    await FlappyBirdApp().run()


if __name__ == "__main__":
    asyncio.run(main())
