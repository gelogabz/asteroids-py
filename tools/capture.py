"""Render deterministic screenshots of the game to ``docs/screenshots``.

Run with ``uv run python tools/capture.py``. Uses a headless SDL driver, so it
works in CI and on a machine without a display. Scenes are seeded so repeated
runs produce identical images.
"""

import os
import random
import sys

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import constants  # noqa: E402
from asteroid import Asteroid  # noqa: E402
from game import GAME_OVER, TITLE, Game  # noqa: E402
from shot import Shot  # noqa: E402

OUT_DIR = os.path.join(ROOT, "docs", "screenshots")


def _rock(game, x, y, kind, velocity):
    rock = Asteroid(x, y, constants.ASTEROID_MIN_RADIUS * kind)
    rock.velocity = pygame.Vector2(velocity)
    game.asteroids.add(rock)
    return rock


def _scene_title():
    game = Game(pygame.Surface((constants.SCREEN_WIDTH, constants.SCREEN_HEIGHT)))
    game.state = TITLE
    game.elapsed = 3.0
    game.high_score = 4820
    return game


def _scene_gameplay():
    game = Game(pygame.Surface((constants.SCREEN_WIDTH, constants.SCREEN_HEIGHT)))
    game.start_run()
    game.asteroids.empty()
    game.shots.empty()
    game.pending_wave = False
    game.score = 1370
    game.high_score = 4820
    game.lives = 3
    game.wave = 3

    game.player.position.update(430, 430)
    game.player.rotation = -62
    game.player.velocity.update(150, -60)
    game.player.invuln_timer = 0.0

    _rock(game, 900, 210, 3, (-70, 34))
    _rock(game, 620, 500, 2, (58, -40))
    _rock(game, 1080, 560, 1, (-40, -52))
    _rock(game, 210, 150, 2, (46, 60))
    _rock(game, 760, 330, 1, (-30, 70))

    Shot(500, 384, pygame.Vector2(600, -260))
    Shot(560, 340, pygame.Vector2(600, -180))

    game.particles.burst((900, 210), constants.INK, count=22, speed=(70, 260))
    game.particles.burst((1080, 560), constants.CYAN, count=10, speed=(70, 200))
    for _ in range(14):
        game.particles.thrust(game.player.position, game.player.forward())
    return game


def _scene_game_over():
    game = Game(pygame.Surface((constants.SCREEN_WIDTH, constants.SCREEN_HEIGHT)))
    game.start_run()
    game.asteroids.empty()
    game.score = 2960
    game.high_score = 2960
    game.state = GAME_OVER
    _rock(game, 300, 250, 3, (30, 20))
    _rock(game, 980, 480, 2, (-40, 10))
    game.particles.burst(game.player.position, constants.CORAL, count=30, speed=(90, 340))
    return game


def capture():
    pygame.init()
    pygame.display.set_mode((1, 1))
    os.makedirs(OUT_DIR, exist_ok=True)

    for name, game in _build_scenes().items():
        game.draw()
        path = os.path.join(OUT_DIR, f"{name}.png")
        pygame.image.save(game.surface, path)
        print(f"wrote {path}")


def _build_scenes():
    """Seeded so starfields and jitter are identical between runs."""
    random.seed(3)
    title = _scene_title()
    random.seed(11)
    gameplay = _scene_gameplay()
    random.seed(5)
    game_over = _scene_game_over()
    return {"title": title, "gameplay": gameplay, "game-over": game_over}


if __name__ == "__main__":
    capture()
