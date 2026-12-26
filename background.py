"""Graded deep-space backdrop with a parallax starfield and a faint drift."""

import random

import pygame

import constants


def build_gradient(width, height):
    """A vertical gradient drawn once and blitted every frame."""
    surface = pygame.Surface((width, height))
    top = constants.BG_TOP
    bottom = constants.BG_BOTTOM
    for y in range(height):
        t = y / max(1, height - 1)
        color = tuple(int(top[c] + (bottom[c] - top[c]) * t) for c in range(3))
        pygame.draw.line(surface, color, (0, y), (width, y))
    return surface


class Starfield:
    """Three parallax layers of stars that drift slowly and twinkle."""

    LAYERS = ((0.15, 1, 90), (0.35, 2, 150), (0.6, 3, 210))

    def __init__(self, width, height, count=150):
        self.width = width
        self.height = height
        self.stars = []
        for _ in range(count):
            depth, size, _brightness = random.choice(self.LAYERS)
            self.stars.append(
                {
                    "x": random.uniform(0, width),
                    "y": random.uniform(0, height),
                    "depth": depth,
                    "size": size,
                    "phase": random.uniform(0, 6.28),
                    "speed": random.uniform(0.6, 1.4),
                }
            )

    def update(self, dt, scroll):
        for star in self.stars:
            star["y"] += star["depth"] * scroll * dt
            star["phase"] += star["speed"] * dt
            if star["y"] > self.height:
                star["y"] -= self.height
                star["x"] = random.uniform(0, self.width)

    def draw(self, surface, t):
        import math

        for star in self.stars:
            twinkle = 0.55 + 0.45 * math.sin(star["phase"])
            value = int(constants.STAR[0] * star["depth"] * twinkle + 40)
            value = max(20, min(255, value))
            color = (value, int(value * 1.05), int(value * 1.2))
            pygame.draw.circle(
                surface, color, (round(star["x"]), round(star["y"])), star["size"]
            )


class Background:
    """Combines the gradient and starfield into one drawable unit."""

    def __init__(self, width, height):
        self.gradient = build_gradient(width, height)
        self.starfield = Starfield(width, height)
        self.time = 0.0

    def update(self, dt):
        self.time += dt
        self.starfield.update(dt, scroll=14.0)

    def draw(self, surface):
        surface.blit(self.gradient, (0, 0))
        self.starfield.draw(surface, self.time)
