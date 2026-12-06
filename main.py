"""Entry point.

Structured for pygbag: the loop lives in an ``async`` function with a
``await asyncio.sleep(0)`` yield, which the browser runtime needs. The same
file runs on the desktop with ``python main.py``.
"""

import asyncio

import pygame

import audio
import constants
from game import Game


async def main():
    pygame.mixer.pre_init(44100, -16, 1, 512)
    pygame.init()
    pygame.display.set_caption("Deep Field")
    surface = pygame.display.set_mode((constants.SCREEN_WIDTH, constants.SCREEN_HEIGHT))
    pygame.display.set_icon(_build_icon())
    audio.init()
    await Game(surface).run()


def _build_icon():
    icon = pygame.Surface((32, 32), pygame.SRCALPHA)
    pygame.draw.polygon(icon, constants.INK, [(16, 3), (27, 27), (16, 20), (5, 27)], 2)
    return icon


if __name__ == "__main__":
    asyncio.run(main())
