"""On-screen text and overlays: the HUD, title, pause and game-over cards."""

import pygame

import assets
import constants


def _text(font, message, color):
    return font.render(message, True, color)


def _center(surface, rendered, y):
    rect = rendered.get_rect(center=(constants.SCREEN_WIDTH // 2, y))
    surface.blit(rendered, rect)
    return rect


def _panel(surface, width, height, y, alpha=196):
    rect = pygame.Rect(0, 0, width, height)
    rect.center = (constants.SCREEN_WIDTH // 2, y)
    panel = pygame.Surface(rect.size, pygame.SRCALPHA)
    panel.fill((6, 9, 17, alpha))
    pygame.draw.rect(panel, (*constants.MUTED, 120), panel.get_rect(), 1)
    surface.blit(panel, rect.topleft)
    return rect


def draw_hud(surface, score, lives, wave, high_score):
    label = assets.mono_font(15)
    value = assets.mono_font(30)
    small = assets.mono_font(17)

    surface.blit(_text(label, "SCORE", constants.MUTED), (34, 28))
    surface.blit(_text(value, f"{score:05d}", constants.INK), (34, 46))

    best = _text(label, f"BEST {high_score:05d}", constants.MUTED)
    surface.blit(best, (34, 88))

    wave_text = _text(label, f"WAVE {wave}", constants.MUTED)
    surface.blit(wave_text, (constants.SCREEN_WIDTH - 34 - wave_text.get_width(), 28))

    _draw_lives(surface, lives, small)


def _draw_lives(surface, lives, font):
    x = constants.SCREEN_WIDTH - 34
    y = 60
    label = font.render("SHIPS", True, constants.MUTED)
    surface.blit(label, (x - label.get_width(), y))
    for i in range(lives):
        cx = x - label.get_width() - 18 - i * 26
        points = [
            (cx + 9, y + 4),
            (cx - 8, y + 12),
            (cx - 8, y - 4),
        ]
        pygame.draw.polygon(
            surface, constants.CYAN if lives <= 1 else constants.INK, points, 2
        )


def draw_title(surface, elapsed, high_score):
    fade = min(1.0, elapsed / 0.9)
    panel = _panel(
        surface, 620, 380, constants.SCREEN_HEIGHT // 2 + 20, alpha=int(180 * fade)
    )

    title = assets.display_font(96).render(constants.TITLE, True, constants.INK)
    title.set_alpha(int(255 * fade))
    _center(surface, title, panel.top + 96)

    sub = assets.mono_font(20).render(
        "A VECTOR STUDY IN SMALL DEBRIS", True, constants.AMBER
    )
    sub.set_alpha(int(255 * fade))
    _center(surface, sub, panel.top + 158)

    line = assets.mono_font(19)
    for i, row in enumerate(
        ("A / D  TURN", "W  THRUST     S  BRAKE", "SPACE  FIRE     ESC  PAUSE")
    ):
        rendered = line.render(row, True, constants.MUTED)
        rendered.set_alpha(int(255 * fade))
        _center(surface, rendered, panel.top + 222 + i * 30)

    best = assets.mono_font(17).render(f"BEST {high_score:05d}", True, constants.MUTED)
    best.set_alpha(int(255 * fade))
    _center(surface, best, panel.top + 320)

    if int(elapsed * 2) % 2 == 0:
        prompt = assets.display_font(30).render("PRESS SPACE", True, constants.CYAN)
        _center(surface, prompt, panel.bottom + 54)


def draw_wave_banner(surface, wave, elapsed):
    if elapsed > constants.WAVE_CLEAR_DELAY:
        return
    alpha = int(255 * (1 - elapsed / constants.WAVE_CLEAR_DELAY))
    banner = assets.display_font(64).render(f"WAVE {wave}", True, constants.INK)
    banner.set_alpha(alpha)
    _center(surface, banner, constants.SCREEN_HEIGHT // 2)
    sub = assets.mono_font(20).render("FIELD CLEARED", True, constants.AMBER)
    sub.set_alpha(alpha)
    _center(surface, sub, constants.SCREEN_HEIGHT // 2 + 52)


def draw_paused(surface):
    _panel(surface, 420, 180, constants.SCREEN_HEIGHT // 2)
    _center(
        surface,
        assets.display_font(72).render("PAUSED", True, constants.INK),
        constants.SCREEN_HEIGHT // 2 - 20,
    )
    _center(
        surface,
        assets.mono_font(18).render("PRESS ESC TO RESUME", True, constants.MUTED),
        constants.SCREEN_HEIGHT // 2 + 44,
    )


def draw_game_over(surface, score, high_score, is_best):
    _panel(surface, 620, 320, constants.SCREEN_HEIGHT // 2)
    _center(
        surface,
        assets.display_font(78).render("GAME OVER", True, constants.CORAL),
        constants.SCREEN_HEIGHT // 2 - 92,
    )

    score_line = assets.mono_font(34).render(f"SCORE {score:05d}", True, constants.INK)
    _center(surface, score_line, constants.SCREEN_HEIGHT // 2 - 10)

    if is_best:
        note = assets.mono_font(20).render("NEW BEST", True, constants.AMBER)
    else:
        note = assets.mono_font(20).render(
            f"BEST {high_score:05d}", True, constants.MUTED
        )
    _center(surface, note, constants.SCREEN_HEIGHT // 2 + 40)

    if int(pygame.time.get_ticks() / 500) % 2 == 0:
        prompt = assets.display_font(28).render(
            "PRESS SPACE TO FLY AGAIN", True, constants.CYAN
        )
        _center(surface, prompt, constants.SCREEN_HEIGHT // 2 + 104)
