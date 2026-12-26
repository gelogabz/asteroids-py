"""Player shots: short-lived, fast-moving bullets."""

import pygame

import constants
from circleshape import CircleShape


class Shot(CircleShape):
    def __init__(self, x, y, velocity):
        super().__init__(x, y, constants.SHOT_RADIUS)
        self.velocity = velocity
        self.life = constants.SHOT_LIFETIME

    @property
    def is_alive(self):
        return self.life > 0.0

    def update(self, dt):
        self.position += self.velocity * dt
        self.life -= dt
        if not self.is_alive:
            self.kill()

    def draw(self, surface):
        tip = self.position
        tail = (
            self.position - self.velocity.normalize() * 9
            if self.velocity.length_squared()
            else self.position
        )
        pygame.draw.line(surface, constants.CYAN, tip, tail, 2)
        pygame.draw.circle(surface, constants.INK, (round(tip.x), round(tip.y)), 1)
