"""A light particle system for explosions, debris and engine thrust."""

import math
import random

import pygame


class Particle:
    __slots__ = (
        "color",
        "length",
        "life",
        "max_life",
        "position",
        "size",
        "velocity",
    )

    def __init__(self, position, velocity, life, color, size=2.0, length=0.0):
        self.position = pygame.Vector2(position)
        self.velocity = pygame.Vector2(velocity)
        self.life = life
        self.max_life = life
        self.color = color
        self.size = size
        self.length = length

    @property
    def alive(self):
        return self.life > 0

    def update(self, dt):
        self.position += self.velocity * dt
        self.velocity *= 0.96 ** (dt * 60)
        self.life -= dt

    def draw(self, surface):
        fade = max(0.0, self.life / self.max_life)
        color = tuple(int(channel * fade) for channel in self.color)
        if self.length > 0.0:
            tail = (
                self.position - self.velocity.normalize() * self.length
                if self.velocity.length_squared()
                else self.position
            )
            pygame.draw.line(
                surface, color, self.position, tail, max(1, int(self.size))
            )
        else:
            pygame.draw.circle(
                surface,
                color,
                (round(self.position.x), round(self.position.y)),
                max(1, int(self.size * fade)),
            )


class ParticleSystem:
    def __init__(self, limit=600):
        self._particles = []
        self._limit = limit

    def __len__(self):
        return len(self._particles)

    def _add(self, particle):
        if len(self._particles) < self._limit:
            self._particles.append(particle)

    def burst(
        self, position, color, count=14, speed=(60.0, 260.0), life=(0.3, 0.9), size=2.0
    ):
        for _ in range(count):
            angle = random.uniform(0.0, math.tau)
            magnitude = random.uniform(*speed)
            velocity = pygame.Vector2(math.cos(angle), math.sin(angle)) * magnitude
            self._add(
                Particle(
                    position, velocity, random.uniform(*life), color, size, length=6.0
                )
            )

    def thrust(self, position, direction):
        spread = direction.rotate(random.uniform(-16.0, 16.0))
        velocity = -spread * random.uniform(90.0, 190.0)
        offset = spread * 12.0
        self._add(
            Particle(
                position + offset,
                velocity,
                random.uniform(0.18, 0.4),
                (118, 217, 210),
                2.0,
                length=5.0,
            )
        )

    def update(self, dt):
        for particle in self._particles:
            particle.update(dt)
        self._particles = [p for p in self._particles if p.alive]

    def draw(self, surface):
        for particle in self._particles:
            particle.draw(surface)
