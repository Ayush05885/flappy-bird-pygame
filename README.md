# Flappy Bird (Python & Pygame)

[![Play Live Demo](https://img.shields.io/badge/Play%20Live-GitHub%20Pages-00A8B5?style=for-the-badge)](https://ayush05885.github.io/flappy-bird-pygame/)
[![CI](https://github.com/Ayush05885/flappy-bird-pygame/actions/workflows/ci.yml/badge.svg)](https://github.com/Ayush05885/flappy-bird-pygame/actions/workflows/ci.yml)

A 2D Flappy Bird clone built with Python and Pygame. The game logic is separated from rendering and audio so physics, collisions, scoring, and high-score persistence can be tested directly with `pytest`. The same Python source also builds to WebAssembly via `pygbag` and runs directly in the browser on GitHub Pages.

**[Play it in your browser →](https://ayush05885.github.io/flappy-bird-pygame/)** *(takes a few seconds to load the Python runtime on first visit)*

## Screenshots

| Title Screen | Gameplay | Game Over |
| :---: | :---: | :---: |
| <img src="assets/gameplay-start.png" width="240" alt="Title screen" /> | <img src="assets/gameplay-active.png" width="240" alt="Active gameplay" /> | <img src="assets/gameplay-gameover.png" width="240" alt="Game over screen" /> |

## Features

- Gravity, flap impulse, clamped fall speed, and smooth pitch rotation
- Circle-vs-rectangle collision checks with pipes, ceiling, and ground
- Pipe spawning and off-screen cleanup with once-per-pipe scoring
- Parallax scrolling clouds, hills, and ground with shaded pipes and an animated wing
- Local high-score saving via `highscore.json`
- Pause (`P`), restart (`R`), and mute (`M`) controls
- In-memory procedural WAV sound effects (disables cleanly if no audio device is present)
- Unit tests for physics, collisions, scoring, pause/restart state, and JSON persistence

## Controls

| Input | Action |
| --- | --- |
| `Space` / `W` / `Up` / Left Click | Flap (also starts from title or restarts after game over) |
| `P` | Pause / Resume |
| `R` | Restart from pause or game over |
| `M` | Mute / Unmute sound |
| `Esc` / `Q` | Quit |

## Project Structure

```text
flappy-bird-pygame/
├── main.py                     # Entry point
├── flappy_bird/
│   ├── config.py               # Dimensions, physics constants, colors
│   ├── physics.py              # Bird, PipePair, GameState, collisions, high-score I/O
│   ├── audio.py                # Procedural WAV sound effects
│   ├── renderer.py             # Pygame drawing and UI overlays
│   └── game.py                 # Main loop and input handling
├── tests/
│   └── test_physics.py         # pytest unit tests
├── assets/                     # Gameplay screenshots
├── pyproject.toml              # pytest, ruff, and mypy config
├── requirements.txt
└── requirements-dev.txt
```

## Setup and Run

Requires Python 3.10+.

```bash
python -m venv .venv
```

Activate the virtual environment:

- **Windows (PowerShell):** `.venv\Scripts\Activate.ps1`
- **macOS / Linux:** `source .venv/bin/activate`

Install dependencies and start the game:

```bash
pip install -r requirements.txt
python main.py
```

## Running Tests and Checks

```bash
pip install -r requirements-dev.txt
pytest
ruff check .
mypy . --strict
```

## License

MIT — see [LICENSE](LICENSE).
