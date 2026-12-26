# Deep Field

A vector Asteroids game — warm ivory line-art on graded deep space, with waves,
lives, particle debris and a persistent best score. Runs on the desktop with
pygame and in the browser with pygbag (WebAssembly), from the same code.

**▶ [Play in your browser](https://gelogabz.github.io/asteroids-py/)** — no install, no terminal.

![Gameplay](docs/screenshots/gameplay.png)

## What it does

- **Fly and fight** — thrust, turn, brake and fire, all with momentum and drag, so the ship drifts like a body in space rather than a cursor.
- **Waves** — clear the field and the next one arrives faster: more rocks, quicker spawns, higher speeds. Every cleared field pays a bonus.
- **Rocks that shatter** — a hit splits a rock into two smaller, faster ones; the smallest rocks disappear. Three sizes, each worth more as it shrinks.
- **Lives and shield** — three ships. A collision costs one life; the respawned ship blinks through a few seconds of invulnerability so you are not killed on arrival.
- **Screen shake and debris** — collisions kick the camera and spray line particles tinted by the rock that broke, so hits read instantly.
- **Attract, pause, game over** — a title card with the controls, `Esc` to pause, and a game-over card showing the run's score against your best.
- **Best score persists** — written to `highscore.txt` on the desktop; kept in memory in the browser, where the sandbox has no file to write.

Rocks are drawn as irregular line polygons, not circles, and spin as they drift. Size maps to meaning: cyan is the smallest and most valuable, amber the middle, ivory the largest.

## Stack

| Layer    | Choice                                                                  |
| -------- | ----------------------------------------------------------------------- |
| Language | Python 3.13                                                             |
| Runtime  | pygame 2.6 (desktop), pygbag 0.9 → CPython 3.12 / WebAssembly (browser) |
| Type     | Marcellus (titles), JetBrains Mono (telemetry) — both OFL, bundled      |
| Sound    | Six generated Ogg/Opus effects (`tools/make_sfx.py`)                    |
| Tests    | `unittest` — 10 tests                                                   |
| Tooling  | uv for the environment, ffmpeg for audio encoding                       |

## Screenshots

|                                      |                                              |
| ------------------------------------ | -------------------------------------------- |
| ![Title](docs/screenshots/title.png) | ![Game over](docs/screenshots/game-over.png) |
| Title card, over the live starfield  | End of a run, with the best score            |

The same build, running in a browser from the WebAssembly bundle:

![In the browser](docs/screenshots/browser.png)

## Design notes

The direction is a _celestial plot_: the object lines of an arcade cabinet drawn
by a plotter, on a graded deep field rather than flat black. One idea carries the
look — the parallax starfield behind everything — and the rest stays quiet: thin
outlines, no fills, no glow filters.

The palette is four colours with jobs. Ivory (`#EEE6D6`) is line-art and text,
amber (`#E9A63F`) is score and mid rocks, cyan (`#76D9D2`) is shots and the
smallest rocks, and coral (`#E4624C`) is reserved for danger — the largest rock
and the game-over word. Marcellus, an inscription serif, carries the title;
JetBrains Mono carries every number, because score and wave want tabular figures.

## Running it

Desktop:

```sh
uv sync
uv run python main.py
```

Play it in a browser (Python → WebAssembly). `build_web.sh` stages only the game
files, builds with pygbag, and leaves the result in `build/web`:

```sh
uv sync
./tools/build_web.sh
./tools/serve_web.sh          # then open http://127.0.0.1:8000
```

> **Use `127.0.0.1`, not `localhost`.** pygbag's loader rewrites its CDN to the
> local server only when the hostname is exactly `localhost`, which makes the page
> wait for files that are not there — it looks frozen. Any other hostname uses
> pygbag's public CDN, which is also why GitHub Pages works. Alternatively run
> pygbag's own dev server with `uv run pygbag .`.

The bundle is small (about 360 KB); CPython and the pygame wheel load from
pygbag's public CDN on first run. The canvas is capped to a centred 16:9 box by
`tools/fit_canvas.py`, which `build_web.sh` runs after pygbag (the CI workflow
runs it too) — pygbag's default template otherwise stretches the game to the
whole window.

### Deploy on GitHub Pages

The workflow at `.github/workflows/pygbag.yml` builds the bundle and publishes it
to the `gh-pages` branch. Push this repo to GitHub, let the **pygbag_build**
action run (or trigger it from Actions → pygbag_build → Run workflow), then set
**Settings → Pages → Build and deployment → Deploy from a branch → `gh-pages` /
`(root)`**. The game is then live at `https://<user>.github.io/<repo>/` — a plain
link anyone can click and play, no terminal needed.

Tests and screenshots:

```sh
uv run python -m unittest discover -s tests   # game logic
uv run python tools/capture.py                # regenerate docs/screenshots
uv run python tools/make_sfx.py               # regenerate assets/sfx (needs ffmpeg)
```

Controls:

```
A / D or ← / →   turn
W or ↑           thrust        S or ↓   brake
SPACE            fire          ESC      pause
M                mute          SPACE    start / restart
```

## Layout

```
main.py            async entry (pygbag-compatible); also `python main.py`
game.py            state machine, collision, scoring, waves, rendering
constants.py       palette and every tunable number
player.py          ship: rotation, thrust, drag, shooting, invulnerability
asteroid.py        irregular rocks that split into smaller rocks
asteroidfield.py   edge spawning and per-wave pacing
shot.py            bullets with lifetime and trail
particles.py       explosion debris and engine thrust
background.py      precomputed gradient + three-layer parallax starfield
hud.py             HUD, title, pause and game-over cards
assets.py          cached font loading
audio.py           optional sound effects (no-op if files are missing)
tools/             build_web.sh, serve_web.sh, fit_canvas.py, capture.py, make_sfx.py, shoot_web.cjs
tests/             unit tests for the pure logic
```

The simulation is decoupled from the keyboard: `Player.update` takes a `Controls`
dataclass, so the tests drive the ship without a display. Rendering draws to an
offscreen canvas that is blitted at a small offset while the screen shake is
active.

## Notes

- **Generated assets are committed.** The fonts are original OFL files; the six
  sound effects are synthesised by `tools/make_sfx.py` and encoded to Ogg/Opus
  with ffmpeg, so the repo ships no binary blobs beyond those small files.
- **Sound is best-effort.** `audio.py` loads each effect only if the mixer is
  live and the file is present; missing audio never crashes the game.
- **The web build is the desktop game.** There is one code path; `main.py` is an
  async loop, which the desktop and the browser both run.
- **No sprite sheets.** Everything is drawn with `pygame.draw`, which keeps the
  visual language consistent and the repo text-only.
