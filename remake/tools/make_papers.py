"""Draws the paper textures and the newspaper photo in assets/paper.

Only needed to change how they look: pip install numpy pillow, then run this file.
"""

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = Path(__file__).resolve().parent.parent / "assets" / "paper"
CHANCE = np.random.default_rng(1997)


def clouds(w, h, size):
    """Soft random blotches between -1 and 1."""
    small = CHANCE.random((max(2, h // size + 2), max(2, w // size + 2)))
    picture = Image.fromarray((small * 255).astype("uint8")).resize((w, h), Image.BICUBIC)
    return np.asarray(picture, float) / 127.5 - 1


def fibres(w, h, count, longest):
    picture = Image.new("L", (w, h), 0)
    pen = ImageDraw.Draw(picture)
    for _ in range(count):
        x, y = CHANCE.random() * w, CHANCE.random() * h
        turn, length = CHANCE.random() * np.pi, CHANCE.random() * longest
        pen.line((x, y, x + np.cos(turn) * length, y + np.sin(turn) * length),
                 fill=int(CHANCE.integers(40, 160)))
    return np.asarray(picture.filter(ImageFilter.GaussianBlur(.6)), float) / 255


def crease(w, h, at, across, strength):
    """A fold: a dark valley with a lit ridge beside it, wandering slightly."""
    along, side = (w, h) if across else (h, w)
    wander = np.cumsum(CHANCE.normal(0, .12, along))
    wander -= np.linspace(0, wander[-1], along)
    distance = np.arange(side)[:, None] - (at * side + wander)[None, :]
    wear = .55 + .45 * np.interp(np.arange(along), np.arange(0, along + 40, 40),
                                 CHANCE.random(along // 40 + 2)[:len(np.arange(0, along + 40, 40))])
    shade = (-1.0 * np.exp(-(distance / 1.6) ** 2) + .55 * np.exp(-((distance - 5) / 3.5) ** 2)
             - .35 * np.exp(-((distance + 9) / 11) ** 2)) * wear * strength
    return shade if across else shade.T


def save(shade, tint, name):
    picture = np.clip(shade[..., None] * np.array(tint), 0, 255).astype("uint8")
    Image.fromarray(picture).save(OUT / name, quality=88)


def newsprint(w=1720, h=1440):
    y, x = np.mgrid[0:h, 0:w]
    edge = np.minimum.reduce([x, y, w - x, h - y]) / 200
    shade = (1 + .025 * clouds(w, h, 260) + .02 * clouds(w, h, 60) + CHANCE.normal(0, .02, (h, w))
             - .10 * fibres(w, h, 9000, 26)
             + crease(w, h, .5, True, .16) + crease(w, h, .505, False, .13))
    aged = np.clip(1 - edge, 0, 1) ** 2 * (.8 + .4 * clouds(w, h, 120))     # yellowed rim
    picture = shade[..., None] * np.array([221, 213, 192])
    picture -= aged[..., None] * np.array([14, 26, 48])
    Image.fromarray(np.clip(picture, 0, 255).astype("uint8")).save(OUT / "newsprint.jpg", quality=86)

    # cut out by hand: long, slightly crooked snips
    def side(length):
        points, at, off = [], 0, CHANCE.uniform(4, 14)
        while at < length:
            points.append((at, off))
            at += CHANCE.uniform(90, 260)
            off = np.clip(off + CHANCE.uniform(-9, 9), 2, 22)
        return points + [(length, off)]
    mask = Image.new("L", (w, h), 255)
    pen = ImageDraw.Draw(mask)
    pen.polygon([(a, b) for a, b in side(w)] + [(w, 0), (0, 0)], fill=0)
    pen.polygon([(a, h - b) for a, b in side(w)] + [(w, h), (0, h)], fill=0)
    pen.polygon([(b, a) for a, b in side(h)] + [(0, h), (0, 0)], fill=0)
    pen.polygon([(w - b, a) for a, b in side(h)] + [(w, h), (w, 0)], fill=0)
    mask.filter(ImageFilter.GaussianBlur(.7)).save(OUT / "newsprint_edge.png", optimize=True)


def office(w=1280, h=1380):
    shade = (1 + .008 * clouds(w, h, 300) + CHANCE.normal(0, .006, (h, w))
             + crease(w, h, 1 / 3, True, .07) + crease(w, h, 2 / 3, True, .06))
    specks = Image.new("L", (w, h), 0)      # dirt on the photocopier glass
    pen = ImageDraw.Draw(specks)
    for _ in range(150):
        px, py, r = CHANCE.random() * w, CHANCE.random() * h, CHANCE.exponential(.8) + .3
        pen.ellipse((px - r, py - r, px + r, py + r), fill=int(CHANCE.integers(60, 200)))
    shade -= np.asarray(specks, float) / 255 * .5
    x = np.arange(w)
    shade -= .16 * np.exp(-x / 9.0)[None, :]                    # the copier's dark edge
    for px in (w * .83, w * .835):
        shade[:, int(px)] -= .025                               # a scratch on the drum
    save(shade, (236, 236, 230), "office.jpg")


def ink(w=1024, h=1024):
    """Where ink didn't quite take: white keeps the ink, darker lets paper through."""
    worn = 1 - .30 * np.clip(CHANCE.normal(0, 1, (h, w)) - .9, 0, 1) - .10 * (clouds(w, h, 90) + 1) / 2
    picture = Image.fromarray((np.clip(worn, 0, 1) * 255).astype("uint8"))
    picture.filter(ImageFilter.GaussianBlur(.5)).save(OUT / "ink.png", optimize=True)


def festival_photo(w=1100, h=720):
    """A lumber festival at dusk, as a coarse black and white press photo."""
    up = 2
    W, H = w * up, h * up
    ground = int(H * .80)
    sky = np.linspace(120, 226, ground)[:, None] + 16 * clouds(W, ground, 420) + 9 * clouds(W, ground, 130)
    tones = np.full((H, W), 92.0)
    tones[:ground] = sky
    tones[ground:] += np.linspace(28, -34, H - ground)[:, None] + 10 * clouds(W, H - ground, 50)
    photo = Image.fromarray(np.clip(tones, 0, 255).astype("uint8"))
    pen = ImageDraw.Draw(photo)

    def pine(x, base, tall, tone):
        for i in range(13):
            y0 = base - tall + tall * i / 13
            half = tall * .20 * (i + 1.2) / 13
            drop = tall / 13 * 1.9
            left, right = half * CHANCE.uniform(.8, 1.2), half * CHANCE.uniform(.8, 1.2)
            pen.polygon([(x, y0), (x - left, y0 + drop), (x - left * .3, y0 + drop * .8),
                         (x + right * .3, y0 + drop * .85), (x + right, y0 + drop)], fill=tone)
        pen.rectangle((x - tall * .012, base - tall * .1, x + tall * .012, base), fill=tone)

    for tone, low, high, step in ((128, .20, .34, 46), (84, .24, .46, 74)):
        for x in range(-20, W + 60, step):
            pine(x + CHANCE.uniform(-16, 16), ground + 6, H * CHANCE.uniform(low, high), tone)
    photo = photo.filter(ImageFilter.GaussianBlur(2.6))
    pen = ImageDraw.Draw(photo)

    # the big wheel
    cx, cy, r = int(W * .685), int(H * .395), int(H * .315)
    for foot in (-.62, .62):
        pen.line((cx, cy, cx + r * foot, ground + 10), fill=26, width=13)
    for ring, width in ((r, 9), (r * .93, 5), (r * .30, 5)):
        pen.ellipse((cx - ring, cy - ring, cx + ring, cy + ring), outline=34, width=width)
    for i in range(16):
        turn = i * np.pi / 8 + .13
        px, py = cx + np.cos(turn) * r, cy + np.sin(turn) * r
        pen.line((cx, cy, px, py), fill=48, width=4)
        pen.ellipse((px - 7, py - 7, px + 7, py + 7), fill=250)     # lamps
        pen.pieslice((px - 30, py + 4, px + 30, py + 60), 0, 180, fill=30)
        pen.line((px - 30, py + 32, px, py, px + 30, py + 32), fill=40, width=4)
        if i % 3:
            pen.ellipse((px - 11, py + 10, px + 9, py + 32), fill=22)
    pen.ellipse((cx - 20, cy - 20, cx + 20, cy + 20), fill=22)

    # striped tents
    def tent(x, wide, tall):
        wall = ground + 16
        eave = wall - tall * .45
        stripes = 10
        for i in range(stripes):
            a, b = x + wide * i / stripes, x + wide * (i + 1) / stripes
            tone = 236 if i % 2 else 70
            pen.polygon([(x + wide / 2, wall - tall), (a, eave), (b, eave)], fill=tone)
            pen.rectangle((a, eave, b, wall), fill=int(tone * .82))
            pen.pieslice((a, eave - 12, b, eave + 16), 0, 180, fill=tone)
        pen.polygon([(x + wide * .4, wall), (x + wide * .5, eave + 14), (x + wide * .6, wall)], fill=18)
        pen.line((x + wide / 2, wall - tall, x + wide / 2, wall - tall - 44), fill=30, width=5)
        pen.polygon([(x + wide / 2, wall - tall - 44), (x + wide / 2 + 44, wall - tall - 32),
                     (x + wide / 2, wall - tall - 20)], fill=44)
    tent(W * .36, W * .17, H * .27)
    tent(W * .865, W * .19, H * .25)

    # the giant lumberjack statue
    def figure(shapes, tone):
        x0, base, unit = W * .185, ground + 14, H * .0072
        for shape in shapes:
            pen.polygon([(x0 + a * unit, base - b * unit) for a, b in shape], fill=tone)
    figure([[(-13, 0), (-2, 0), (-1, 34), (-12, 34)], [(2, 0), (13, 0), (12, 34), (1, 34)],
            [(-15, 0), (-2, 0), (-2, 4), (-17, 4)], [(2, 0), (15, 0), (17, 4), (2, 4)]], 40)
    figure([[(-14, 33), (14, 33), (18, 66), (10, 71), (-10, 71), (-18, 66)],
            [(-18, 66), (-24, 48), (-14, 40), (-11, 44), (-17, 50), (-11, 64)],
            [(18, 66), (27, 60), (30, 74), (25, 76), (22, 68), (12, 70)]], 96)
    x0, base, unit = W * .185, ground + 14, H * .0072
    for i in range(-14, 16, 5):         # his checked shirt
        pen.line((x0 + i * unit, base - 34 * unit, x0 + i * 1.15 * unit, base - 69 * unit), fill=48, width=7)
    for i in range(37, 70, 6):
        pen.line((x0 - 15 * unit, base - i * unit, x0 + 15 * unit, base - i * unit), fill=48, width=7)
    pen.ellipse((x0 - 8 * unit, base - 87 * unit, x0 + 8 * unit, base - 69 * unit), fill=196)
    figure([[(-8, 77), (-5, 77), (-3, 75), (3, 75), (5, 77), (8, 77), (7, 70), (0, 65), (-7, 70)]], 34)  # beard
    for side in (-3.4, 3.4):
        pen.ellipse((x0 + (side - 1) * unit, base - 81.5 * unit, x0 + (side + 1) * unit, base - 79.5 * unit), fill=20)
    figure([[(-9, 84), (9, 84), (8, 91), (0, 94), (-8, 91)]], 52)                       # cap
    figure([[(26, 40), (29, 40), (31, 100), (28, 100)]], 60)                            # axe
    figure([[(30, 99), (30, 86), (43, 83), (46, 92), (43, 103)]], 214)

    # strings of lamps, then the crowd
    for a, b, sag in ((.24, .36, 40), (.44, .60, 56), (.80, .95, 40)):
        line = [(W * (a + (b - a) * t), H * .50 + sag * 4 * t * (1 - t)) for t in np.linspace(0, 1, 15)]
        pen.line(line, fill=50, width=3)
        for px, py in line:
            pen.ellipse((px - 7, py, px + 7, py + 15), fill=252)
    for row, (count, size, tone) in enumerate(((60, 34, 74), (36, 52, 48), (17, 82, 18))):
        for _ in range(count):
            px = CHANCE.random() * W
            head = size * CHANCE.uniform(.8, 1.12) * (.62 if CHANCE.random() < .18 else 1)
            foot = ground + 40 + row * 62 + size * 1.3
            y = foot - head * 3.1
            shade = int(np.clip(tone + CHANCE.integers(-10, 34), 0, 255))
            pen.ellipse((px - head * .27, y, px + head * .27, y + head * .62), fill=shade)
            pen.rounded_rectangle((px - head * .5, y + head * .62, px + head * .5, foot + head * 2),
                                  head * .28, fill=shade)
            if CHANCE.random() < .3:
                pen.rectangle((px - head * .36, y + head * .02, px + head * .36, y + head * .16), fill=shade)

    photo = photo.filter(ImageFilter.GaussianBlur(2.2)).resize((w, h), Image.LANCZOS)
    tones = np.asarray(photo, float) / 255
    y, x = np.mgrid[0:h, 0:w]
    middle = ((x / w - .5) ** 2 + (y / h - .5) ** 2) * 2
    tones = np.clip((tones - .5) * 1.1 + .60 - .28 * middle ** 1.5 + CHANCE.normal(0, .03, (h, w)), 0, 1)

    # the dots of a newspaper halftone, at 45 degrees
    big = np.asarray(Image.fromarray((tones * 255).astype("uint8")).resize((w * 2, h * 2), Image.BICUBIC),
                     float) / 255
    y, x = np.mgrid[0:h * 2, 0:w * 2]
    pitch = 7.2
    u, v = (x + y) / 2 ** .5, (x - y) / 2 ** .5
    screen = (np.cos(2 * np.pi * u / pitch) + np.cos(2 * np.pi * v / pitch)) / 4 + .5
    dots = np.clip((big - (screen * .9 + .05)) * 7 + .5, 0, 1)
    small = Image.fromarray((dots * 255).astype("uint8")).resize((w, h), Image.LANCZOS)
    small.save(OUT / "festival.png", optimize=True)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    newsprint()
    office()
    ink()
    festival_photo()
