"""Optional sound effects.

Every effect is best-effort. If the mixer is unavailable or a file is missing,
the corresponding call becomes a no-op, so the game stays playable in browsers
and headless environments.
"""

import os

import assets

_SOUNDS = {
    "fire": "fire.ogg",
    "boom_large": "boom_large.ogg",
    "boom_small": "boom_small.ogg",
    "thrust": "thrust.ogg",
    "wave": "wave.ogg",
    "game_over": "game_over.ogg",
}

_loaded = {}
_muted = False


def init():
    """Load effects once. Safe to call when audio is not configured."""
    global _muted
    if _loaded:
        return
    try:
        if not pygame_audio_ready():
            _muted = True
            return
        for name, filename in _SOUNDS.items():
            path = os.path.join(assets.SFX_DIR, filename)
            if os.path.isfile(path):
                _loaded[name] = pygame_mixer_sound(path)
    except Exception:  # noqa: BLE001 — audio is best-effort; never crash the game
        _muted = True


def pygame_audio_ready():
    import pygame

    return pygame.mixer.get_init() is not None


def pygame_mixer_sound(path):
    import pygame

    return pygame.mixer.Sound(path)


def play(name, volume=1.0):
    if _muted:
        return
    sound = _loaded.get(name)
    if sound is None:
        return
    sound.set_volume(volume)
    sound.play()


def toggle_mute():
    global _muted
    _muted = not _muted
    return _muted


def is_muted():
    return _muted
