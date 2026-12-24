"""Colours and fonts."""

from functools import lru_cache

import pygame

from .paths import RESOURCES

TEXT = (229, 224, 209)
OLD_TEXT = (128, 130, 122)
QUIET = (112, 120, 113)
LAMP = (232, 180, 84)       # the streetlight: whatever the player can act on
DANGER = (222, 92, 70)

# Each place tints the window and its art: (background, panel, art)
PLACES = {
    "title": ((9, 14, 13), (15, 23, 21), (150, 190, 156)),
    "bus_stop": ((9, 13, 17), (15, 22, 28), (164, 186, 200)),
    "midnight_bus": ((15, 10, 24), (25, 18, 39), (188, 160, 236)),
    "cabin": ((17, 11, 7), (28, 20, 13), (212, 164, 106)),
    "gift_shop": ((13, 14, 9), (23, 24, 15), (206, 200, 124)),
    "ravenlock": ((18, 9, 13), (30, 17, 22), (220, 160, 160)),
    "rockslide": ((12, 13, 15), (21, 23, 26), (184, 184, 182)),
    "factory": ((15, 12, 10), (25, 21, 18), (212, 160, 122)),
    "woods": ((7, 14, 10), (13, 23, 17), (132, 184, 134)),
    "monster": ((18, 9, 7), (30, 16, 13), (230, 134, 98)),
    "research_base": ((10, 14, 17), (18, 25, 30), (186, 216, 226)),
    "finale": ((9, 12, 19), (16, 21, 32), (150, 178, 222)),
    "endings": ((10, 10, 11), (19, 19, 21), (206, 202, 190)),
    "credits": ((9, 13, 17), (15, 22, 28), (232, 200, 140)),
}

FONT_FILES = {"story": "Spectral-Medium.ttf", "quiet": "Spectral-Italic.ttf",
              "art": "DejaVuSansMono.ttf"}


@lru_cache(maxsize=128)
def font(name, size):
    return pygame.font.Font(str(RESOURCES / "assets" / "fonts" / FONT_FILES[name]), size)


def wrap(text, face, width):
    """Splits text into lines that fit, keeping any spaces it starts with."""
    lines, line = [], ""
    for word in text.split(" "):
        longer = f"{line} {word}" if line else word
        if line.strip() and face.size(longer)[0] > width:
            lines.append(line)
            line = word
        else:
            line = longer
    return lines + [line]
