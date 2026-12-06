"""Unit tests for the parts of the game that are pure logic.

Run with ``uv run python -m unittest discover -s tests``. No display is
required; everything here works on sprites, vectors and groups only.
"""

import os
import sys
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import constants  # noqa: E402
from asteroid import Asteroid  # noqa: E402
from asteroidfield import spawn_rate_for_wave  # noqa: E402
from circleshape import CircleShape  # noqa: E402
from player import Controls, Player  # noqa: E402
from shot import Shot  # noqa: E402


class TestCollision(unittest.TestCase):
    def setUp(self):
        self.a = CircleShape(0, 0, 10)
        self.b = CircleShape(15, 0, 10)
        self.c = CircleShape(100, 0, 10)

    def test_overlapping_circles_collide(self):
        self.assertTrue(self.a.collides_with(self.b))

    def test_distant_circles_do_not_collide(self):
        self.assertFalse(self.a.collides_with(self.c))


class TestAsteroidSplit(unittest.TestCase):
    def test_large_rock_splits_into_two(self):
        rock = Asteroid(0, 0, constants.ASTEROID_MIN_RADIUS * 3)
        rock.velocity = pygame.Vector2(10, 0)
        children = rock.split()
        self.assertEqual(len(children), 2)
        self.assertTrue(all(child.radius == constants.ASTEROID_MIN_RADIUS * 2 for child in children))
        self.assertTrue(all(child.velocity.length() > 10 for child in children))

    def test_smallest_rock_vanishes(self):
        rock = Asteroid(0, 0, constants.ASTEROID_MIN_RADIUS)
        self.assertEqual(rock.split(), [])

    def test_kind_tracks_radius(self):
        self.assertEqual(Asteroid(0, 0, constants.ASTEROID_MIN_RADIUS).kind, 1)
        self.assertEqual(Asteroid(0, 0, constants.ASTEROID_MIN_RADIUS * 3).kind, 3)


class TestPlayerWeapon(unittest.TestCase):
    def setUp(self):
        pygame.init()
        self.shots = pygame.sprite.Group()
        Shot.containers = (self.shots,)
        self.player = Player(0, 0)

    def test_cooldown_blocks_rapid_fire(self):
        self.player._shoot(self.shots)
        self.player._shoot(self.shots)
        self.assertEqual(len(self.shots), 1)

    def test_fire_after_cooldown(self):
        self.player._shoot(self.shots)
        self.player.shoot_timer = 0.0
        self.player._shoot(self.shots)
        self.assertEqual(len(self.shots), 2)

    def test_thrust_changes_velocity(self):
        self.player.update(1 / 60, Controls(thrust=True), self.shots, _NullParticles())
        self.assertGreater(self.player.velocity.length(), 0)

    def test_invulnerable_after_respawn(self):
        self.player.respawn(100, 100)
        self.assertTrue(self.player.invulnerable)


class _NullParticles:
    def thrust(self, *args, **kwargs):
        pass


class TestWavePacing(unittest.TestCase):
    def test_spawn_rate_shrinks_then_floors(self):
        self.assertLess(spawn_rate_for_wave(5), spawn_rate_for_wave(1))
        self.assertEqual(spawn_rate_for_wave(999), constants.WAVE_SPAWN_RATE_MIN)


if __name__ == "__main__":
    unittest.main()
