"""Asteroids: irregular drifting rocks that shatter into smaller rocks."""

import math
import random

import pygame

import constants
from circleshape import CircleShape

_COLOR_BY_KIND = {1: constants.CYAN, 2: constants.AMBER, 3: constants.INK}


class Asteroid(CircleShape):
    def __init__(self, x, y, radius):
        super().__init__(x, y, radius)
        self.kind = max(
            1,
            min(
                constants.ASTEROID_KINDS, round(radius / constants.ASTEROID_MIN_RADIUS)
            ),
        )
        self.rotation = random.uniform(0.0, 360.0)
        self.spin = random.uniform(
            -constants.ASTEROID_SPIN_MAX, constants.ASTEROID_SPIN_MAX
        )
        self._vertices = self._make_vertices()

    @property
    def color(self):
        return _COLOR_BY_KIND.get(self.kind, constants.INK)

    def _make_vertices(self):
        count = random.randint(9, 12)
        vertices = []
        for i in range(count):
            angle = (math.tau / count) * i
            jitter = random.uniform(0.76, 1.12)
            vertices.append(
                pygame.Vector2(math.cos(angle), math.sin(angle)) * self.radius * jitter
            )
        return vertices

    def update(self, dt):
        self.position += self.velocity * dt
        self.rotation = (self.rotation + self.spin * dt) % 360.0

    def split(self):
        """Destroy this rock and return the smaller rocks it breaks into."""
        self.kill()
        if self.radius <= constants.ASTEROID_MIN_RADIUS:
            return []

        spread = random.uniform(*constants.SPLIT_SPREAD)
        child_radius = self.radius - constants.ASTEROID_MIN_RADIUS
        children = []
        for angle in (spread, -spread):
            child = Asteroid(self.position.x, self.position.y, child_radius)
            child.velocity = self.velocity.rotate(angle) * constants.SPLIT_SPEEDUP
            children.append(child)
        return children

    def draw(self, surface):
        points = [
            self.position + vertex.rotate(self.rotation) for vertex in self._vertices
        ]
        pygame.draw.polygon(surface, self.color, points, 2)
