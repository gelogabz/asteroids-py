"""The game object: state machine, simulation, scoring and rendering."""

import asyncio
import random
import sys

import pygame

import audio
import constants
import hud
from asteroid import Asteroid
from asteroidfield import AsteroidField
from background import Background
from particles import ParticleSystem
from player import Controls, Player
from shot import Shot

TITLE = "title"
PLAYING = "playing"
PAUSED = "paused"
GAME_OVER = "game_over"

_HIGH_SCORE_FILE = "highscore.txt"


class Game:
    def __init__(self, surface):
        self.surface = surface
        self.canvas = pygame.Surface((constants.SCREEN_WIDTH, constants.SCREEN_HEIGHT))
        self.running = True
        self.state = TITLE
        self.elapsed = 0.0
        self.high_score = self._load_high_score()

        self.background = Background(constants.SCREEN_WIDTH, constants.SCREEN_HEIGHT)
        self.particles = ParticleSystem()

        self.drawable = pygame.sprite.Group()
        self.asteroids = pygame.sprite.Group()
        self.shots = pygame.sprite.Group()
        Player.containers = (self.drawable,)
        Shot.containers = (self.shots, self.drawable)
        Asteroid.containers = (self.asteroids, self.drawable)

        self.player = Player(constants.SCREEN_WIDTH / 2, constants.SCREEN_HEIGHT / 2)
        self.field = AsteroidField()

        self.score = 0
        self.lives = constants.PLAYER_START_LIVES
        self.wave = 1
        self.pending_wave = False
        self.clear_timer = 0.0
        self.shake_timer = 0.0
        self._shake_magnitude = 4.0

    # -- input -------------------------------------------------------------
    def handle_event(self, event):
        if event.type == pygame.QUIT:
            self.running = False
            return
        if event.type != pygame.KEYDOWN:
            return

        if event.key in (pygame.K_SPACE, pygame.K_RETURN):
            self._on_confirm()
        elif event.key == pygame.K_ESCAPE:
            self._on_pause_toggle()
        elif event.key == pygame.K_m:
            audio.toggle_mute()

    def _on_confirm(self):
        if self.state in (TITLE, GAME_OVER):
            self.start_run()

    def _on_pause_toggle(self):
        if self.state == PLAYING:
            self.state = PAUSED
        elif self.state == PAUSED:
            self.state = PLAYING

    def _controls(self):
        keys = pygame.key.get_pressed()
        return Controls(
            left=keys[pygame.K_a] or keys[pygame.K_LEFT],
            right=keys[pygame.K_d] or keys[pygame.K_RIGHT],
            thrust=keys[pygame.K_w] or keys[pygame.K_UP],
            reverse=keys[pygame.K_s] or keys[pygame.K_DOWN],
            fire=keys[pygame.K_SPACE],
        )

    # -- lifecycle ---------------------------------------------------------
    def start_run(self):
        self.score = 0
        self.lives = constants.PLAYER_START_LIVES
        self.wave = 1
        self.pending_wave = False
        self.clear_timer = 0.0
        self.shake_timer = 0.0
        self.asteroids.empty()
        self.shots.empty()
        self.player.respawn(constants.SCREEN_WIDTH / 2, constants.SCREEN_HEIGHT / 2)
        self.field.start_wave(self.wave, self.asteroids)
        self.state = PLAYING

    def _game_over(self):
        self.state = GAME_OVER
        self._save_high_score()
        audio.play("game_over", 0.7)

    # -- simulation --------------------------------------------------------
    def update(self, dt):
        self.elapsed += dt
        self.background.update(dt)
        self.particles.update(dt)
        self.shake_timer = max(0.0, self.shake_timer - dt)

        if self.state == PLAYING:
            self._update_playing(dt)

    def _update_playing(self, dt):
        self.player.update(dt, self._controls(), self.shots, self.particles)
        self.field.update(
            dt, self.wave, self.asteroids, speed_scale=1.0 + (self.wave - 1) * 0.06
        )

        for shot in self.shots:
            shot.update(dt)
        for asteroid in self.asteroids:
            asteroid.update(dt)

        self._resolve_shot_hits()
        self._resolve_player_hits()
        self._advance_wave(dt)

    def _resolve_shot_hits(self):
        for asteroid in list(self.asteroids):
            for shot in list(self.shots):
                if not asteroid.collides_with(shot):
                    continue
                shot.kill()
                self.particles.burst(
                    asteroid.position, asteroid.color, count=10 + asteroid.kind * 4
                )
                self.score += constants.SCORE_BY_KIND.get(asteroid.kind, 0)
                self._shake(3.0 if asteroid.kind >= 3 else 2.0)
                audio.play("boom_small" if asteroid.kind <= 1 else "boom_large", 0.5)
                self.asteroids.add(*asteroid.split())
                break

    def _resolve_player_hits(self):
        if self.player.invulnerable:
            return
        for asteroid in self.asteroids:
            if not self.player.collides_with(asteroid):
                continue
            self.particles.burst(
                self.player.position, constants.CORAL, count=26, speed=(90.0, 320.0)
            )
            self._shake(9.0)
            self.lives -= 1
            audio.play("boom_large", 0.8)
            self.shots.empty()
            if self.lives <= 0:
                self._game_over()
                return
            self.player.respawn(constants.SCREEN_WIDTH / 2, constants.SCREEN_HEIGHT / 2)
            return

    def _advance_wave(self, dt):
        if self.pending_wave:
            self.clear_timer -= dt
            if self.clear_timer <= 0.0:
                self.pending_wave = False
                self.field.start_wave(
                    self.wave, self.asteroids, speed_scale=1.0 + (self.wave - 1) * 0.06
                )
            return
        if not self.asteroids:
            self.wave += 1
            self.score += constants.WAVE_CLEAR_BONUS
            self.pending_wave = True
            self.clear_timer = constants.WAVE_CLEAR_DELAY
            audio.play("wave", 0.6)

    def _shake(self, magnitude):
        self.shake_timer = 0.3
        self._shake_magnitude = magnitude

    # -- rendering ---------------------------------------------------------
    def draw(self):
        self.background.draw(self.canvas)
        self.particles.draw(self.canvas)
        for obj in self.drawable:
            obj.draw(self.canvas)
        self._draw_overlays()
        self._blit_canvas()

    def _draw_overlays(self):
        if self.state == TITLE:
            hud.draw_title(self.canvas, self.elapsed, self.high_score)
            return
        hud.draw_hud(self.canvas, self.score, self.lives, self.wave, self.high_score)
        if self.pending_wave:
            hud.draw_wave_banner(
                self.canvas, self.wave, constants.WAVE_CLEAR_DELAY - self.clear_timer
            )
        if self.state == PAUSED:
            hud.draw_paused(self.canvas)
        elif self.state == GAME_OVER:
            hud.draw_game_over(
                self.canvas,
                self.score,
                self.high_score,
                is_best=self.score >= self.high_score,
            )

    def _blit_canvas(self):
        offset = (0, 0)
        if self.shake_timer > 0.0:
            magnitude = self._shake_magnitude * (self.shake_timer / 0.3)
            offset = (
                random.uniform(-magnitude, magnitude),
                random.uniform(-magnitude, magnitude),
            )
        self.surface.fill(constants.BG_BOTTOM)
        self.surface.blit(self.canvas, offset)

    # -- persistence -------------------------------------------------------
    def _load_high_score(self):
        if sys.platform == "emscripten":
            return 0
        try:
            with open(_HIGH_SCORE_FILE) as handle:
                return int(handle.read().strip())
        except (OSError, ValueError):
            return 0

    def _save_high_score(self):
        if self.score <= self.high_score or sys.platform == "emscripten":
            return
        self.high_score = self.score
        try:
            with open(_HIGH_SCORE_FILE, "w") as handle:
                handle.write(str(self.high_score))
        except OSError:
            pass

    # -- loop --------------------------------------------------------------
    async def run(self):
        clock = pygame.time.Clock()
        while self.running:
            dt = min(clock.tick(constants.FPS) / 1000.0, 0.05)
            for event in pygame.event.get():
                self.handle_event(event)
            self.update(dt)
            self.draw()
            pygame.display.flip()
            await asyncio.sleep(0)
        pygame.quit()
