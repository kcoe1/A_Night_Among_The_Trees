"""Paints every flat thing in the woods into one sheet. Run: python sprites.py
Needs: pip install skia-python numpy pillow"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from people import *                                    # noqa: E402
from PIL import Image                                   # noqa: E402

ASSETS = Path(__file__).resolve().parent.parent / "assets"
SHEET = 4096
SPRITES = {}        # name: (w px, h px, width in metres, height in metres, painter)


def sprite(name, w, h, wide, tall):
    def add(function):
        SPRITES[name] = (w, h, wide, tall, function)
        return function
    return add


def face(name):
    if name.startswith("Anton"):
        return skia.Typeface.MakeFromFile(str(Path(__file__).parent / name))
    return skia.Typeface.MakeFromFile(str(ASSETS / "fonts" / name))


for index in range(5):
    def fir(l, k=index):
        pine(l, 230, 1010, 990, ("#16241f", "#131f22", "#1a2620", "#101c1c", "#18211c")[k], 40 + k, "#8fb8a8", 1 if k % 2 else -1,
             width=.34 + .03 * (k % 3), lean=(k - 2) * .012)
    sprite(f"pine{index}", 460, 1024, 5.6 + index * .3, 12.5 + index * .8)(fir)

for index in range(4):
    def trunk(l, k=index):
        r = random.Random(k)
        w = 34 + 7 * k
        l.c.drawPath(curve([(128 - w, 1030), (128 - w * .7, 700), (128 - w * .62, 300), (128 - w * .5, -20), (128 + w * .5, -20),
                            (128 + w * .66, 320), (128 + w * .72, 700), (128 + w * 1.1, 1030)], True),
                     paint(shader=linear(((128 - w, 0), (128 + w, 0)), ["#0c1211", "#33403a", "#0a0f0e"])))
        for _ in range(70):
            x, y = 128 + r.uniform(-.8, .8) * w, r.uniform(0, 1000)
            l.line(curve([(x, y), (x + r.uniform(-4, 4), y + 30), (x, y + r.uniform(50, 110))]), r.choice(["#050807", "#55665c"]), r.uniform(1.5, 4), 150)
        for _ in range(11):
            y, way = r.uniform(20, 660), r.choice((-1, 1))
            n = r.uniform(40, 96)
            l.line(curve([(128 + way * w * .5, y), (128 + way * n * .8, y - 6), (128 + way * (n + 24), y + 24)]), "#0c1211", r.uniform(3, 8))
    sprite(f"trunk{index}", 256, 1024, 3.2, 12.8)(trunk)

for index in range(2):
    def dead(l, k=index):
        bare_tree(l, 256, 1015, 930, "#141a19", 60 + k * 7, "#7f9a90", width=34, spread=.52)
    sprite(f"dead{index}", 512, 1024, 6.5, 13)(dead)

for index in range(3):
    def tuft(l, k=index):
        grass(l, 118, 126, "#1d332b", k, 70, 92, 24, 104, tip="#7fa694", lean=.42)
    sprite(f"grass{index}", 128, 128, 1.1, 1.1)(tuft)


@sprite("fern", 256, 192, 1.9, 1.4)
def fern(l):
    ferns(l, 128, 176, 118, "#20382f", 3, "#86b09c")


@sprite("bush", 256, 224, 2.6, 2.2)
def bush(l):
    r = random.Random(3)
    for _ in range(520):
        a, d = r.uniform(math.pi, math.tau), r.random() ** .6
        x, y = 128 + math.cos(a) * 112 * d, 214 + math.sin(a) * 180 * d
        l.oval(x, y, r.uniform(5, 13), r.uniform(4, 9), mix("#0c1614", "#46645a", r.random() ** 2))


@sprite("stranger", 512, 1024, 1.56, 2.5)
def stranger(l):
    hooded(l, 276, 1012, 860, dark="#040506", rim="#7f9094", eyes="#ffffff")


@sprite("passenger", 512, 512, 1.25, 1.25)
def passenger(l):
    girl(l, Layer(), 250, 512, 1.12)


@sprite("driver", 512, 512, 1.25, 1.25)
def at_the_wheel(l):
    driver(l, Layer(), 250, 512, 1.04)


def shadow_person(l, tall, child=False, hat=False, light="#ffd7a0", balloon=False, seed=1):
    """Someone from 1997. The camera never quite caught their face."""
    r = random.Random(seed)
    cx, base = 128, 505
    s = tall / 460
    head = 46 * s * (1.28 if child else 1)
    top = base - tall
    body = curve([(cx - 26 * s, base), (cx - 34 * s, base - 200 * s), (cx - 66 * s, base - 210 * s), (cx - 70 * s, base - 340 * s),
                  (cx - 20 * s, base - 372 * s), (cx + 20 * s, base - 372 * s), (cx + 70 * s, base - 340 * s), (cx + 66 * s, base - 210 * s),
                  (cx + 34 * s, base - 200 * s), (cx + 26 * s, base), (cx + 4 * s, base), (cx, base - 180 * s), (cx - 4 * s, base)], True)
    l.c.drawPath(body, paint(shader=linear(((cx - 70 * s, 0), (cx + 70 * s, 0)), ["#170c10", "#241318", "#0c0608"])))
    l.oval(cx, top + head, head * .84, head, "#1b0e12")
    l.oval(cx, top + head * 1.04, head * .60, head * .74, light, 235, blur=3)      # a face made only of glare
    if hat:
        l.fill(curve([(cx - head * .9, top + head * .8), (cx - head * .7, top + head * .06), (cx + head * .7, top + head * .06), (cx + head * .9, top + head * .8)], True), "#120a0d")
    for side in (-1, 1):
        l.line(curve([(cx + side * 70 * s, base - 336 * s), (cx + side * 68 * s, base - 210 * s), (cx + side * 34 * s, base - 200 * s)]), light, 3 * s, 120)
    if balloon:
        l.line(curve([(cx + 52 * s, base - 250 * s), (cx + 84, base - 380), (cx + 70, 96)]), "#ffe8c8", 2)
        l.oval(cx + 70, 56, 36, 44, "#ff3030")
        l.oval(cx + 58, 42, 9, 13, "#ffffff", 190)


for index, options in enumerate((dict(tall=440, seed=1), dict(tall=410, hat=True, seed=2), dict(tall=456, seed=3), dict(tall=400, seed=4))):
    sprite(f"guest{index}", 256, 512, 1.05, 2.1)(lambda l, o=options: shadow_person(l, **o))
sprite("lily", 256, 512, 1.0, 2.0)(lambda l: shadow_person(l, 268, child=True, balloon=True))
sprite("philip", 256, 512, 1.05, 2.1)(lambda l: shadow_person(l, 446, hat=True, light="#ffe6c0"))


@sprite("thing", 1024, 1400, 9.4, 12.8)
def thing(l):
    walking_tree(l, Layer(), 530, 1385, 1040, bark="#080706", rim="#6b6a5c", heart="#ff7a50")


@sprite("thing_eyes", 1024, 1400, 9.4, 12.8)
def thing_eyes(l):
    """Only the lit parts, laid over the dark so they never fade into the fog."""
    glow = Layer()
    walking_tree(Layer(), glow, 530, 1385, 1040, heart="#ff7a50")
    a = glow.array()
    l.stamp(glow)


@sprite("wheel_now", 1024, 1024, 17, 17)
def wheel_now(l):
    big_wheel(l, "#1c1a18", "#5d5a52", False)


@sprite("wheel_97", 1024, 1024, 17, 17)
def wheel_97(l):
    big_wheel(l, "#5a1f3c", "#ffb8d8", True)


def big_wheel(l, dark, rim, lit):
    r = random.Random(2)
    cx, cy, q = 512, 470, 420
    for foot in (-.62, .62):
        l.line([(cx, cy), (cx + q * foot, 1015)], dark, 20)
        l.line([(cx + 6, cy), (cx + q * foot + 6, 1015)], rim, 3, 160)
    for ring, w in ((q, 13), (q * .92, 7), (q * .32, 8)):
        l.oval(cx, cy, ring, ring, dark, width=w)
        l.oval(cx, cy, ring + 3, ring + 3, rim, 150, width=2)
    for k in range(16):
        a = k * math.pi / 8 + .1
        if not lit and k in (3, 10):
            continue
        x, y = cx + math.cos(a) * q, cy + math.sin(a) * q
        l.line([(cx, cy), (x, y)], dark, 6)
        l.line([(cx, cy), (x, y)], rim, 1.6, 120)
        swing = 0 if lit else r.uniform(-14, 14)
        if lit or k not in (5, 12):
            l.line([(x, y), (x + swing, y + 30)], dark, 5)
            l.fill(curve([(x - 32 + swing, y + 30), (x + 32 + swing, y + 30), (x + 24 + swing, y + 64), (x - 24 + swing, y + 64)], True), dark)
            l.line([(x - 32 + swing, y + 30), (x + 32 + swing, y + 30)], rim, 3, 190)
        if lit:
            for f in (.35, .5, .65, .8, 1):
                l.oval(cx + math.cos(a) * q * f, cy + math.sin(a) * q * f, 7, 7, ("#ffe27a", "#ff5a9a", "#7affea")[k % 3])
    if not lit:
        for _ in range(26):
            a = r.uniform(.2, 2.9)
            x, y = cx + math.cos(a) * q, cy + math.sin(a) * q
            l.line(curve([(x, y), (x + r.uniform(-20, 20), y + 60), (x + r.uniform(-30, 30), y + r.uniform(80, 220))]), "#141c17", r.uniform(3, 8))


@sprite("sign_stop", 128, 512, .8, 3.2)
def sign_stop(l):
    l.line([(64, 510), (64, 60)], "#4a5456", 12)
    l.rect(10, 12, 108, 108, "#2a4a80", 255, 12)
    l.rect(17, 19, 94, 94, "#e8eef4", 255, 9, width=4)
    l.text("BUS", 64, 82, 44, "#ffffff", font=face("Anton-Regular.ttf"))


@sprite("sign_trail", 256, 256, 1.7, 1.7)
def sign_trail(l):
    l.rect(118, 90, 20, 166, "#3a2a1e")
    l.fill([(14, 30), (200, 22), (246, 66), (202, 112), (16, 106)], "#6a4c32")
    l.line([(14, 30), (200, 22), (246, 66)], "#b08a62", 4)
    l.text("FESTIVAL", 112, 82, 44, "#e8d0a0", font=face("BebasNeue-Regular.ttf"))


@sprite("banner", 1024, 256, 9, 2.25)
def banner(l):
    l.fill(curve([(10, 30), (512, 60), (1014, 24), (1006, 190), (512, 222), (18, 196)], True), "#4a2a20")
    l.text("PAUL BUNYAN DAYS 1997", 512, 172, 118, "#e8c88a", font=face("BebasNeue-Regular.ttf"))


@sprite("shop_sign", 640, 128, 3.2, .64)
def shop_sign(l):
    for blur, alpha, colour in ((12, 190, "#ff3a2a"), (0, 255, "#ffd0b8")):
        l.text("THE LONELY BEAVER", 320, 96, 88, colour, alpha, font=face("BebasNeue-Regular.ttf"), **({"blur": blur} if blur else {}))


@sprite("banner_97", 1024, 256, 9, 2.25)
def banner_97(l):
    l.fill(curve([(10, 30), (512, 60), (1014, 24), (1006, 190), (512, 222), (18, 196)], True), "#d02a4a")
    l.text("PAUL BUNYAN DAYS 1997", 512, 172, 118, "#fff2c8", font=face("BebasNeue-Regular.ttf"))


@sprite("mitten", 128, 128, .5, .5)
def mitten(l):
    l.fill(curve([(34, 118), (30, 60), (46, 18), (80, 18), (96, 58), (92, 118)], True), "#ff4040")
    l.fill(curve([(90, 84), (118, 62), (122, 42), (104, 40), (90, 58)], True), "#ff4040")
    l.rect(30, 100, 66, 22, "#ffffff", 255, 6)


@sprite("cap", 160, 128, .6, .48)
def cap(l):
    l.fill(curve([(20, 84), (28, 34), (74, 14), (118, 34), (124, 84)], True), "#d8b050")
    l.fill(curve([(110, 70), (156, 84), (154, 96), (104, 92)], True), "#8a6a24")
    l.rect(18, 78, 108, 14, "#8a6a24", 255, 5)


@sprite("fuse", 96, 128, .3, .4)
def fuse(l):
    l.rect(28, 24, 40, 80, "#e8f4f0", 220, 6)
    l.rect(24, 10, 48, 22, "#d0a040", 255, 4)
    l.rect(24, 96, 48, 22, "#d0a040", 255, 4)
    l.line([(48, 32), (48, 96)], "#ff8040", 5)


@sprite("tape", 160, 224, .42, .588)
def tape(l):
    l.rect(8, 6, 144, 212, "#140a10", 255, 6)
    l.rect(14, 12, 132, 200, "#7a1428", 255, 4)
    l.oval(80, 88, 44, 44, "#ffd0a0")
    for x, h in ((26, 90), (48, 120), (104, 126), (130, 96), (80, 70)):
        l.fill([(x - 18, 150), (x, 150 - h), (x + 18, 150)], "#0a0408")
    l.rect(14, 148, 132, 64, "#0a0408")
    l.text("A NIGHT", 80, 174, 27, "#ffb060", font=face("BebasNeue-Regular.ttf"))
    l.text("AMONG THE TREES", 80, 198, 20, "#ffb060", font=face("BebasNeue-Regular.ttf"))


@sprite("light", 128, 128, 1, 1)
def halo(l):
    l.light(64, 64, 62, "#ffffff", 1)


@sprite("poster", 256, 340, .62, .82)
def poster(l):
    l.rect(4, 4, 248, 332, "#e8dcc0")
    l.text("MISSING", 128, 62, 66, "#b02020", font=face("Anton-Regular.ttf"))
    for k in range(7):
        x, y = 40 + (k % 4) * 58 + (29 if k > 3 else 0), 100 + (k // 4) * 96
        l.rect(x - 23, y - 12, 46, 62, "#3a3436")
        l.oval(x, y + 12, 11, 14, "#a89c90")
        l.oval(x, y + 46, 18, 16, "#a89c90")
    for k in range(3):
        l.line([(30, 282 + k * 17), (226 - 40 * k, 282 + k * 17)], "#5a4c44", 5)


def title_card():
    """The burned-in title, kept as its own picture."""
    l = Layer((1280, 720))
    font = face("BebasNeue-Regular.ttf")

    def word(text, x, y, size, colour, hot):
        f = skia.Font(font, size)
        at = x - sum(f.measureText(c) + 12 for c in text) / 2
        for c in text:
            path = f.getPath(f.textToGlyphs(c)[0])
            if path:
                path = skia.Path(path)
                path.offset(at, y)
                l.c.drawPath(path, paint(colour, 200, width=26, blur=12))
                l.c.drawPath(path, paint("#050008", 255))
                l.c.drawPath(path, paint(hot, 255, width=9))
            at += f.measureText(c) + 12
    word("A NIGHT", 350, 212, 226, "#ff2a5a", "#ffc0a0")
    word("AMONG THE", 960, 138, 96, "#ff2a5a", "#ffb090")
    word("TREES", 960, 306, 200, "#ff2a5a", "#ffc0a0")
    Image.fromarray(l.array()).crop((60, 20, 1240, 340)).save(ASSETS / "title.png")


def handheld():
    """The little television, seen from the front. The screen is left clear."""
    l = Layer((640, 560))
    l.line([(120, 90), (36, 4)], "#b8c0c4", 7)
    l.line([(520, 90), (606, 4)], "#b8c0c4", 7)
    l.rect(30, 80, 580, 460, "#1a1c20", 255, 38)
    l.rect(30, 80, 580, 460, "#5a626a", 255, 38, width=5)
    l.rect(44, 92, 552, 436, "#24272c", 255, 30)
    l.rect(64, 110, 404, 306, "#050607", 255, 30)
    for k in range(9):
        l.rect(488, 128 + k * 14, 88, 7, "#0b0c0e", 255, 3)
    l.oval(532, 316, 42, 42, "#0d0f11")
    l.oval(532, 316, 34, 34, "#3a4047")
    l.line([(532, 316), (532, 286)], "#ff5a3a", 6)
    l.oval(532, 388, 8, 8, "#ff3a2a")
    l.text("NIGHTMAN", 266, 462, 40, "#9aa4ac", font=face("BebasNeue-Regular.ttf"), spacing=5)
    l.text("LOST PROPERTY  14", 470, 510, 26, "#d8c890", font=face("VT323-Regular.ttf"), centre=False) if False else None
    l.rect(400, 470, 176, 42, "#e0d4a8", 255, 3)
    l.text("LOST PROPERTY", 488, 499, 28, "#2a2420", font=face("VT323-Regular.ttf"))
    l.c.drawRoundRect(skia.Rect.MakeXYWH(82, 128, 368, 270), 24, 24, paint("#000000", 255, blend=CLEAR))
    Image.fromarray(l.array()).save(ASSETS / "handheld.png")


if __name__ == "__main__":
    sheet = Image.new("RGBA", (SHEET, SHEET))
    x = y = row = 0
    places = {}
    for name, (w, h, wide, tall, painter) in sorted(SPRITES.items(), key=lambda item: -item[1][1]):
        layer = Layer((w, h))
        painter(layer)
        if x + w > SHEET:
            x, y, row = 0, y + row + 4, 0
        sheet.paste(Image.fromarray(layer.array()), (x, y))
        places[name] = {"uv": [x / SHEET, y / SHEET, w / SHEET, h / SHEET], "size": [wide, tall]}
        x, row = x + w + 4, max(row, h)
    print("used", y + row, "of", SHEET)
    sheet.save(ASSETS / "sprites.webp", quality=88, method=4)
    (ASSETS / "sprites.json").write_text(json.dumps(places, indent=1))
    title_card()
    handheld()
