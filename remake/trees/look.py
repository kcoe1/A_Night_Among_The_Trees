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

# Moments that change the light, until the player moves somewhere else
MOODS = {
    "streetlight": ((18, 14, 8), (32, 26, 14), (240, 204, 128)),    # the power is on
    "danger": ((20, 7, 7), (36, 13, 12), (236, 116, 92)),           # someone wants you dead
    "blood": ((26, 4, 5), (44, 8, 9), (240, 84, 74)),               # too late
    "creek": ((5, 10, 20), (9, 18, 34), (120, 156, 214)),
    "cave": ((6, 7, 13), (12, 13, 23), (142, 150, 190)),
    "surge": ((22, 28, 40), (42, 54, 74), (232, 244, 255)),         # electrocuted
    "machines": ((22, 15, 7), (38, 27, 13), (246, 186, 106)),       # factory running
    "emergency": ((7, 14, 12), (13, 26, 22), (126, 210, 176)),      # behind the bolted door
    "firelight": ((20, 12, 6), (34, 22, 11), (238, 168, 92)),
    "plasma": ((14, 8, 28), (26, 14, 50), (196, 146, 255)),
    "hunter": ((14, 4, 3), (26, 9, 6), (206, 94, 60)),
    "void": ((0, 0, 0), (5, 4, 9), (110, 98, 140)),
    "dawn": ((30, 20, 20), (52, 36, 32), (255, 206, 148)),          # you made it
    "diamond": ((14, 22, 32), (26, 40, 56), (190, 236, 255)),
}

LIGHTS = {**PLACES, **MOODS}      # "mood woods" goes back to the ordinary light

# Writing on paper: (font, size, ink, how shaky from 0 to 1).
# Maggie Glover wrote in the same notebook from childhood to 2003, so their
# writing grows up: big wobbly print, neater print, a hurried joined hand, then a tidy one.
HANDS = {
    "maggie_child": ("PatrickHand-Regular.ttf", 1.12, (120, 44, 128), .34),
    "maggie_older": ("PatrickHand-Regular.ttf", 1.0, (84, 44, 124), .1),
    "margaret_1985": ("Caveat.ttf", 1.16, (44, 46, 58), .18),
    "margaret": ("Caveat.ttf", 1.08, (34, 46, 98), 0),
    "margaret_lost": ("Caveat.ttf", 1.2, (30, 30, 40), 1),
    "alexandra": ("ShadowsIntoLight.ttf", 1.1, (26, 34, 52), 0),    # Alexandra G., at the lab
    "ravenlock": ("HomemadeApple-Regular.ttf", .74, (38, 26, 30), 0),
    "pencil": ("Caveat.ttf", 1.0, (92, 92, 98), 0),
    "girl": ("PatrickHand-Regular.ttf", 1.0, (150, 60, 74), 0),
    "light": ("Spectral-Medium.ttf", .92, (196, 158, 255), 0),
    "player": ("Kalam-Regular.ttf", .94, (32, 58, 60), 0),
    "typed": ("CourierPrime.ttf", .82, (36, 36, 38), 0),
    "printed": ("Tinos-Regular.ttf", .74, (40, 38, 36), 0),
}

# What a "page" line can ask for: (kind of paper, writing)
PAGES = {name: ("notebook", name) for name in HANDS if name.startswith("ma")}
PAGES.update(player=("notebook", "player"), report=("office", "typed"), alexandra=("office", "alexandra"),
             newspaper=("newsprint", "printed"), rules=("card", "ravenlock"),
             sketch=("office", "pencil"), girl=("notebook", "girl"), floor=("floor", "light"))
PAPER = {"notebook": (238, 230, 206), "office": (232, 232, 226), "newsprint": (212, 206, 190),
         "card": (226, 214, 188), "floor": (15, 11, 25)}
COVER = (30, 38, 66)        # the dark blue notebook
RULE, MARGIN = (176, 194, 208), (214, 128, 122)

PLACE_NAMES = {
    "bus_stop": "The bus stop", "midnight_bus": "The Midnight Bus", "cabin": "The cabin",
    "gift_shop": "The Lonely Beaver", "ravenlock": "Ms. Ravenlock's house",
    "rockslide": "The rockslide", "factory": "The factory", "woods": "The woods",
    "monster": "The woods", "research_base": "The research base", "finale": "The Lonely Beaver"}

FONT_FILES = {"story": "Spectral-Medium.ttf", "quiet": "Spectral-Italic.ttf",
              "art": "DejaVuSansMono.ttf"}


@lru_cache(maxsize=128)
def font(name, size):
    file = FONT_FILES.get(name, name)
    return pygame.font.Font(str(RESOURCES / "assets" / "fonts" / file), size)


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
