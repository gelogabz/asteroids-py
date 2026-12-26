"""The player's ship: rotation, thrust, drag, shooting and respawn."""

from dataclasses import dataclass

import pygame

import audio
import constants
from circleshape import CircleShape
from shot import Shot


@dataclass
class Controls:
    """One frame of intent, decoupled from the keyboard for testability."""

    left: bool = False
    right: bool = False
    thrust: bool = False
    reverse: bool = False
    fire: bool = False


class Player(CircleShape):
    def __init__(self, x, y):
        super().__init__(x, y, constants.PLAYER_RADIUS)
        self.rotation = 0.0
        self.shoot_timer = 0.0
        self.invuln_timer = 0.0
        self.blink = 0.0

    # -- lifecycle ---------------------------------------------------------
    def respawn(self, x, y):
        self.position.update(x, y)
        self.velocity.update(0, 0)
        self.rotation = 0.0
        self.shoot_timer = 0.0
        self.invuln_timer = constants.PLAYER_INVULN

    @property
    def invulnerable(self):
        return self.invuln_timer > 0.0

    def forward(self):
        return pygame.Vector2(0, -1).rotate(self.rotation)

    # -- simulation --------------------------------------------------------
    # Extra collaborators are optional so this override stays arity-compatible
    # with CircleShape.update(dt); callers pass them explicitly.
    def update(self, dt, controls=None, shots=None, particles=None, active=True):
        self.shoot_timer = max(0.0, self.shoot_timer - dt)
        self.invuln_timer = max(0.0, self.invuln_timer - dt)
        self.blink = (self.blink + dt) % 0.5

        if active:
            self._read_controls(dt, controls, shots, particles)

        self.position += self.velocity * dt
        self._wrap()

    def _read_controls(self, dt, controls, shots, particles):
        if controls.left:
            self.rotation -= constants.PLAYER_TURN_SPEED * dt
        if controls.right:
            self.rotation += constants.PLAYER_TURN_SPEED * dt

        forward = self.forward()
        if controls.thrust:
            self.velocity += forward * constants.PLAYER_THRUST * dt
            particles.thrust(self.position, forward)
        if controls.reverse:
            self.velocity -= (
                forward * constants.PLAYER_THRUST * constants.PLAYER_REVERSE_SCALE * dt
            )

        if self.velocity.length() > constants.PLAYER_MAX_SPEED:
            self.velocity.scale_to_length(constants.PLAYER_MAX_SPEED)
        self.velocity *= constants.PLAYER_DRAG**dt

        if controls.fire:
            self._shoot(shots)

    def _shoot(self, shots):
        if self.shoot_timer > 0.0 or len(shots) >= constants.MAX_SHOTS:
            return
        velocity = self.forward() * constants.PLAYER_SHOOT_SPEED + self.velocity
        tip = self.position + self.forward() * (self.radius + 2)
        Shot(tip.x, tip.y, velocity)
        self.shoot_timer = constants.PLAYER_SHOOT_COOLDOWN
        audio.play("fire", 0.4)

    def _wrap(self):
        if self.position.x < 0:
            self.position.x += constants.SCREEN_WIDTH
        elif self.position.x > constants.SCREEN_WIDTH:
            self.position.x -= constants.SCREEN_WIDTH
        if self.position.y < 0:
            self.position.y += constants.SCREEN_HEIGHT
        elif self.position.y > constants.SCREEN_HEIGHT:
            self.position.y -= constants.SCREEN_HEIGHT

    # -- rendering ---------------------------------------------------------
    def draw(self, surface):
        if self.invulnerable and self.blink < 0.25:
            return  # flicker while shielded
        color = constants.CYAN if self.invulnerable else constants.INK
        pygame.draw.polygon(surface, color, self._hull(), 2)
        if self.velocity.length() > 6.0:
            self._draw_trail(surface)

    def _hull(self):
        forward = self.forward()
        side = pygame.Vector2(0, -1).rotate(self.rotation + 90) * self.radius * 0.62
        nose = self.position + forward * self.radius
        left = self.position - forward * self.radius * 0.7 - side
        right = self.position - forward * self.radius * 0.7 + side
        notch = self.position - forward * self.radius * 0.15
        return [nose, left, notch, right]

    def _draw_trail(self, surface):
        back = self.position - self.forward() * self.radius
        direction = self.velocity.normalize()
        for offset in (20.0, -20.0):
            tail = back + direction.rotate(offset) * 8
            pygame.draw.line(surface, constants.MUTED, back, tail, 1)
