"""Asset loading with caching and graceful degradation.

Fonts are bundled under ``assets/fonts``. Sound effects are optional: if the
``assets/sfx`` folder is missing or a file will not load, the game runs silently
rather than crashing.
"""

import os

import pygame

import constants

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(BASE_DIR, "assets", "fonts")
SFX_DIR = os.path.join(BASE_DIR, "assets", "sfx")

_font_cache = {}


def _font(filename, size):
    key = (filename, size)
    if key not in _font_cache:
        _font_cache[key] = pygame.font.Font(os.path.join(FONT_DIR, filename), size)
    return _font_cache[key]


def display_font(size):
    return _font(constants.FONT_DISPLAY, size)


def mono_font(size):
    return _font(constants.FONT_MONO, size)
