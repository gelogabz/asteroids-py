"""Base class for every circular game object."""

import pygame


class CircleShape(pygame.sprite.Sprite):
    """A sprite with a position, velocity and radius.

    Collision is circle-to-circle, which is all the game needs and keeps the
    maths cheap. Subclasses provide their own ``draw`` and ``update``.
    """

    containers: tuple[pygame.sprite.AbstractGroup, ...] = ()
    position: pygame.Vector2
    velocity: pygame.Vector2
    radius: float

    def __init__(self, x, y, radius):
        super().__init__(*self.containers)
        self.position = pygame.Vector2(x, y)
        self.velocity = pygame.Vector2(0, 0)
        self.radius = radius

    def collides_with(self, other):
        return self.position.distance_to(other.position) < self.radius + other.radius

    def update(self, dt):
        raise NotImplementedError

    def draw(self, surface):
        raise NotImplementedError
