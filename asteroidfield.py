"""Spawns asteroids from off-screen edges as a wave goes on."""

import random

import pygame

import constants
from asteroid import Asteroid

# Each edge as a (unit inward direction, position-from-fraction) pair.
_EDGES = (
    (
        pygame.Vector2(1, 0),
        lambda f: pygame.Vector2(
            -constants.ASTEROID_MAX_RADIUS, f * constants.SCREEN_HEIGHT
        ),
    ),
    (
        pygame.Vector2(-1, 0),
        lambda f: pygame.Vector2(
            constants.SCREEN_WIDTH + constants.ASTEROID_MAX_RADIUS,
            f * constants.SCREEN_HEIGHT,
        ),
    ),
    (
        pygame.Vector2(0, 1),
        lambda f: pygame.Vector2(
            f * constants.SCREEN_WIDTH, -constants.ASTEROID_MAX_RADIUS
        ),
    ),
    (
        pygame.Vector2(0, -1),
        lambda f: pygame.Vector2(
            f * constants.SCREEN_WIDTH,
            constants.SCREEN_HEIGHT + constants.ASTEROID_MAX_RADIUS,
        ),
    ),
)


def spawn_rate_for_wave(wave):
    rate = constants.WAVE_SPAWN_RATE - (wave - 1) * constants.WAVE_SPAWN_STEP
    return max(constants.WAVE_SPAWN_RATE_MIN, rate)


class AsteroidField(pygame.sprite.Sprite):
    """Spawns a burst at the start of a wave, then trickles new rocks in."""

    containers: tuple[pygame.sprite.AbstractGroup, ...] = ()

    def __init__(self):
        super().__init__(*self.containers)
        self.spawn_timer = 0.0

    def start_wave(self, wave, asteroids_group, count=None, speed_scale=1.0):
        self.spawn_timer = 0.0
        total = count if count is not None else constants.WAVE_START_COUNT + (wave - 1)
        for _ in range(total):
            asteroid = self._spawn_random(speed_scale)
            asteroids_group.add(asteroid)

    def update(self, dt, wave, asteroids_group, speed_scale=1.0):
        self.spawn_timer += dt
        if self.spawn_timer < spawn_rate_for_wave(wave):
            return
        self.spawn_timer = 0.0
        asteroids_group.add(self._spawn_random(speed_scale))

    def _spawn_random(self, speed_scale):
        edge, position_of = random.choice(_EDGES)
        speed = (
            random.uniform(constants.ASTEROID_SPEED_MIN, constants.ASTEROID_SPEED_MAX)
            * speed_scale
        )
        velocity = edge.rotate(random.uniform(-30.0, 30.0)) * speed
        position = position_of(random.uniform(0.0, 1.0))
        radius = constants.ASTEROID_MIN_RADIUS * random.randint(
            1, constants.ASTEROID_KINDS
        )
        asteroid = Asteroid(position.x, position.y, radius)
        asteroid.velocity = velocity
        return asteroid
