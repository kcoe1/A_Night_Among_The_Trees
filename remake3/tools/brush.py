"""Painting tools shared by every scene. Everything is drawn at 1600x900 in layers:
far (opaque), mid and near (with holes), and glow (light, added on top and flickering)."""

import math
import random

import numpy as np
import skia

W, H = 1600, 900


def rgb(value, alpha=255):
    if isinstance(value, str):
        value = value.lstrip("#")
        value = tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))
    r, g, b = (max(0, min(255, int(c))) for c in value[:3])
    return skia.Color(r, g, b, max(0, min(255, int(alpha))))


def hexed(value):
    value = value.lstrip("#")
    return np.array([int(value[i:i + 2], 16) for i in (0, 2, 4)], float)


def mix(a, b, t):
    a = hexed(a) if isinstance(a, str) else np.array(a, float)
    b = hexed(b) if isinstance(b, str) else np.array(b, float)
    return tuple(a + (b - a) * t)


def paint(colour=None, alpha=255, blur=0, width=0, blend=None, shader=None, cap=True):
    p = skia.Paint(AntiAlias=True)
    if colour is not None:
        p.setColor(rgb(colour, alpha))
    if shader is not None:
        p.setShader(shader)
        p.setAlpha(int(alpha))
    if blur:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    if width:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(width)
        if cap:
            p.setStrokeCap(skia.Paint.kRound_Cap)
            p.setStrokeJoin(skia.Paint.kRound_Join)
    if blend:
        p.setBlendMode(blend)
    return p


PLUS, SCREEN, MULTIPLY = skia.BlendMode.kPlus, skia.BlendMode.kScreen, skia.BlendMode.kMultiply
CLEAR, ATOP, OVERLAY = skia.BlendMode.kClear, skia.BlendMode.kSrcATop, skia.BlendMode.kOverlay


def linear(points, colours, stops=None):
    return skia.GradientShader.MakeLinear(
        points=[skia.Point(*p) for p in points],
        colors=[c if isinstance(c, int) else rgb(c) for c in colours], positions=stops)


def radial(centre, radius, colours, stops=None):
    return skia.GradientShader.MakeRadial(
        center=skia.Point(*centre), radius=radius,
        colors=[c if isinstance(c, int) else rgb(c) for c in colours], positions=stops)


def shape(points, close=True):
    path = skia.Path()
    path.moveTo(*points[0])
    for p in points[1:]:
        path.lineTo(*p)
    if close:
        path.close()
    return path


def curve(points, close=False):
    """A smooth line through the points."""
    path = skia.Path()
    path.moveTo(*points[0])
    n = len(points)
    for i in range(n - 1 if not close else n):
        p0, p1 = points[i - 1 if i or close else 0], points[i]
        p2 = points[(i + 1) % n]
        p3 = points[(i + 2) % n] if i + 2 < n or close else p2
        path.cubicTo(p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6,
                     p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6, *p2)
    if close:
        path.close()
    return path


class Layer:
    def __init__(self, size=(W, H)):
        self.surface = skia.Surface(*size)
        self.c = self.surface.getCanvas()
        self.c.clear(0)

    # quick shapes ------------------------------------------------------

    def fill(self, points, colour, alpha=255, **more):
        self.c.drawPath(points if isinstance(points, skia.Path) else shape(points), paint(colour, alpha, **more))

    def line(self, points, colour, width=2, alpha=255, **more):
        path = points if isinstance(points, skia.Path) else shape(points, False)
        self.c.drawPath(path, paint(colour, alpha, width=width, **more))

    def rect(self, x, y, w, h, colour=None, alpha=255, r=0, **more):
        self.c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, paint(colour, alpha, **more))

    def oval(self, x, y, rx, ry, colour=None, alpha=255, **more):
        self.c.drawOval(skia.Rect.MakeLTRB(x - rx, y - ry, x + rx, y + ry), paint(colour, alpha, **more))

    def grad(self, x, y, w, h, colours, stops=None, sideways=False, alpha=255, blend=None, **more):
        ends = ((x, y), (x + w, y)) if sideways else ((x, y), (x, y + h))
        self.c.drawRect(skia.Rect.MakeXYWH(x, y, w, h),
                        paint(shader=linear(ends, colours, stops), alpha=alpha, blend=blend, **more))

    def light(self, x, y, radius, colour, strength=1.0, squash=1.0, blend=PLUS):
        """A soft pool of light."""
        a = int(255 * min(1, strength))
        self.c.save()
        self.c.translate(x, y)
        self.c.scale(1, squash)
        col = colour if not isinstance(colour, str) else tuple(hexed(colour))
        shader = radial((0, 0), radius, [rgb(col, a), rgb(col, a * .42), rgb(col, a * .13), rgb(col, 0)],
                        [0, .28, .6, 1])
        self.c.drawCircle(0, 0, radius, paint(shader=shader, blend=blend))
        self.c.restore()

    def beam(self, points, colour, top=.5, bottom=0.0, blur=14, blend=PLUS):
        """A shaft of light between four points, fading along its length."""
        a, b = points[0], points[2]
        start = ((points[0][0] + points[1][0]) / 2, (points[0][1] + points[1][1]) / 2)
        end = ((points[2][0] + points[3][0]) / 2, (points[2][1] + points[3][1]) / 2)
        shader = linear((start, end), [rgb(tuple(hexed(colour)), 255 * top), rgb(tuple(hexed(colour)), 255 * bottom)])
        self.c.drawPath(shape(points), paint(shader=shader, blur=blur, blend=blend))

    def text(self, words, x, y, size, colour, alpha=255, font=None, centre=True, spacing=0, **more):
        face = skia.Font(font or skia.Typeface("DejaVu Serif"), size)
        if spacing:
            width = sum(face.measureText(c) + spacing for c in words) - spacing
            at = x - width / 2 if centre else x
            for c in words:
                self.c.drawString(c, at, y, face, paint(colour, alpha, **more))
                at += face.measureText(c) + spacing
            return
        at = x - face.measureText(words) / 2 if centre else x
        self.c.drawString(words, at, y, face, paint(colour, alpha, **more))

    # whole-layer work --------------------------------------------------

    def array(self):
        return self.surface.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)

    def put(self, array):
        image = skia.Image.fromarray(np.ascontiguousarray(array.astype("uint8")), skia.kRGBA_8888_ColorType)
        self.c.drawImage(image, 0, 0)

    def stamp(self, other, x=0, y=0, alpha=255, blur=0, scale=1.0, blend=None, flip=False):
        p = skia.Paint(AntiAlias=True)
        p.setAlpha(int(alpha))
        if blur:
            p.setImageFilter(skia.ImageFilters.Blur(blur, blur))
        if blend:
            p.setBlendMode(blend)
        image = other.surface.makeImageSnapshot()
        self.c.save()
        self.c.translate(x, y)
        self.c.scale(-scale if flip else scale, scale)
        self.c.drawImage(image, 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), p)
        self.c.restore()


# --- noise and brushwork -----------------------------------------------------

def noise(w, h, size, seed=0, octaves=4):
    """Cloudy noise between 0 and 1."""
    r = np.random.default_rng(seed)
    total, weight, amount = np.zeros((h, w)), 0, 1.0
    from PIL import Image
    for _ in range(octaves):
        grid = r.random((max(2, int(h / size) + 3), max(2, int(w / size) + 3))).astype("float32")
        big = Image.fromarray(grid).resize((int(grid.shape[1] * size), int(grid.shape[0] * size)), Image.BICUBIC)
        total += np.asarray(big)[:h, :w] * amount
        weight += amount
        amount *= .52
        size = max(2, size / 2)
    total /= weight
    return np.clip((total - total.min()) / (total.max() - total.min()), 0, 1)


def clouds(layer, colour, seed, size=420, low=.48, high=.85, top=0, bottom=H, alpha=200, squash=2.6):
    """Drifting cloud, thicker where the noise is high."""
    from PIL import Image
    h = bottom - top
    field = noise(int(W / squash) + 2, h, size / squash, seed, 5)
    field = np.asarray(Image.fromarray(field.astype("float32")).resize((W, h), Image.BICUBIC))
    a = np.clip((field - low) / (high - low), 0, 1) ** 1.3
    fade = np.clip(np.minimum(np.arange(h), np.arange(h)[::-1]) / (h * .3), 0, 1)[:, None]
    out = np.zeros((h, W, 4))
    col = hexed(colour) if isinstance(colour, str) else np.array(colour)
    a = a * fade * alpha / 255
    out[..., :3] = col * a[..., None]
    out[..., 3] = a * 255
    image = skia.Image.fromarray(np.ascontiguousarray(out.astype("uint8")), skia.kRGBA_8888_ColorType,
                                 skia.kPremul_AlphaType)
    layer.c.drawImage(image, 0, top)


def brushed(layer, seed=1, amount=.05, size=26):
    """Uneven paint: soft lighter and darker dabs over what is already there."""
    a = layer.array().astype(float)
    h, w = a.shape[:2]
    dabs = (noise(w, h, size, seed, 3) - .5) * 2
    grain = (noise(w, h, 5, seed + 9, 2) - .5) * .8
    a[..., :3] = np.clip(a[..., :3] * (1 + (dabs + grain)[..., None] * amount * 2), 0, 255)
    layer.c.clear(0)
    layer.put(a)


def stars(layer, seed, count=260, bottom=460, colour="#cfe0ff"):
    r = random.Random(seed)
    for _ in range(count):
        x, y = r.random() * W, (r.random() ** 1.4) * bottom
        size = r.random() ** 4 * 1.9 + .45
        a = 60 + 180 * r.random() * (1 - y / bottom)
        layer.oval(x, y, size, size, colour, a)
        if size > 1.7:
            layer.light(x, y, size * 9, colour, .28)


def moon(layer, glow, x, y, r, colour="#f3ead0", halo="#9fb6d8"):
    layer.light(x, y, r * 7, halo, .42)
    layer.light(x, y, r * 2.7, colour, .5)
    layer.oval(x, y, r, r, colour, 255)
    for dx, dy, s, a in ((-.3, -.2, .28, 26), (.25, .1, .36, 22), (-.1, .42, .22, 24), (.4, -.4, .14, 26)):
        layer.oval(x + dx * r, y + dy * r, s * r, s * r * .9, "#a59d8a", a, blur=r * .06)
    glow.light(x, y, r * 4, halo, .20)


# --- plants ------------------------------------------------------------------

def pine(layer, x, base, tall, colour, seed, rim=None, side=1, width=.36, lean=0.0, detail=1.0):
    """A shaggy fir. `rim` lights the edge that faces `side` (-1 left, 1 right)."""
    r = random.Random(seed)
    top = base - tall
    trunk = tall * .022
    layer.fill([(x - trunk, base + 6), (x - trunk * .4, top + tall * .2),
                (x + trunk * .4, top + tall * .2), (x + trunk, base + 6)], mix(colour, "#000000", .35))
    tiers = int(max(9, tall / 24) * detail)
    rows = []
    for i in range(tiers):
        t = i / (tiers - 1)
        y = top + tall * .90 * t ** 1.05
        reach = tall * width * (.05 + .95 * t ** .82) * r.uniform(.78, 1.14) * .62
        rows.append((t, y, reach, x + lean * tall * (1 - t)))
    for t, y, reach, cx in rows:
        drop = reach * r.uniform(.42, .62) + tall * .02
        for way in (-1, 1):
            span = reach * r.uniform(.82, 1.12)
            points = [(cx, y - drop * .30)]
            teeth = max(4, int(span / 9))
            for k in range(1, teeth + 1):
                f = k / teeth
                points.append((cx + way * span * f, y + drop * f ** 1.5 + r.uniform(-.06, .10) * drop))
            for k in range(teeth, 0, -1):
                f = k / teeth
                sag = drop * (.34 + .5 * (1 - f)) * r.uniform(.55, 1.3)
                points.append((cx + way * span * (f - .5 / teeth), y + drop * f ** 1.5 + sag))
            points.append((cx, y + drop * .7))
            shade = mix(colour, "#000000", r.uniform(0, .22) + (.10 if way != side else 0))
            layer.fill(points, shade)
            if rim and way == side:
                edge = points[1:teeth + 1]
                for a, b in zip(edge, edge[1:]):
                    if r.random() < .8:
                        layer.line([a, b], rim, max(1, tall / 420), r.randint(40, 150) * (.35 + .65 * t))
            if rim and r.random() < .55:
                f = r.uniform(.25, .8)
                px, py = cx + way * span * f, y + drop * f ** 1.5 + drop * .15
                layer.line([(px, py), (px + way * span * .16, py + drop * .2)], rim,
                           max(1, tall / 500), r.randint(12, 55))


def treeline(layer, base, low, high, colour, seed, step=46, rim=None, side=1, gap=None, wobble=10):
    r = random.Random(seed)
    x = -40.0
    while x < W + 60:
        if not (gap and gap[0] < x < gap[1]):
            pine(layer, x, base + r.uniform(-wobble, wobble), r.uniform(low, high), colour, r.random(),
                 rim, side, detail=.8)
        x += step * r.uniform(.6, 1.4)


def bare_tree(layer, x, base, tall, colour, seed, rim=None, width=None, spread=.5, depth=7):
    r = random.Random(seed)

    def grow(px, py, angle, length, thick, left):
        if left == 0 or length < 4:
            return
        bend = r.uniform(-.16, .16)
        ex, ey = px + math.cos(angle) * length, py + math.sin(angle) * length
        mx, my = (px + ex) / 2 + math.sin(angle) * length * bend, (py + ey) / 2 - math.cos(angle) * length * bend
        path = skia.Path()
        path.moveTo(px, py)
        path.quadTo(mx, my, ex, ey)
        layer.line(path, colour, max(.8, thick))
        if rim and thick > 1.5:
            edge = skia.Path()
            edge.moveTo(px + thick * .36, py)
            edge.quadTo(mx + thick * .36, my, ex + thick * .3, ey)
            layer.line(edge, rim, max(.7, thick * .13), 80)
        for _ in range(2 if r.random() < .75 else 3):
            grow(ex, ey, angle + r.uniform(-spread, spread) * 1.3, length * r.uniform(.62, .84), thick * .64, left - 1)
    grow(x, base, -math.pi / 2 + r.uniform(-.1, .1), tall * .27, width or tall * .05, depth)


def grass(layer, y0, y1, colour, seed, count=1500, tall=26, x0=-20, x1=W + 20, tip=None, lean=.3):
    r = random.Random(seed)
    for _ in range(count):
        t = r.random()
        y = y0 + (y1 - y0) * t
        x = r.uniform(x0, x1)
        size = tall * (.45 + .9 * t) * r.uniform(.5, 1.3)
        bend = r.uniform(-1, 1) * size * lean + size * .12
        path = skia.Path()
        path.moveTo(x, y)
        path.quadTo(x + bend * .3, y - size * .6, x + bend, y - size)
        shade = mix(colour, tip, r.random() * .8) if tip else mix(colour, "#000000", r.random() * .4)
        layer.line(path, shade, r.uniform(1, 2.2) * (.6 + t * .7), r.randint(120, 235))


def ferns(layer, x, y, size, colour, seed, rim=None):
    r = random.Random(seed)
    for k in range(9):
        angle = -math.pi * (.08 + .84 * k / 8) + r.uniform(-.1, .1)
        length = size * r.uniform(.7, 1.1)
        spine = [(x + math.cos(angle) * length * f, y + math.sin(angle) * length * f + size * .55 * f * f)
                 for f in np.linspace(0, 1, 12)]
        layer.line(curve(spine), colour, size * .02 + 1)
        for i, (px, py) in enumerate(spine[1:], 1):
            leaf = size * .2 * (1 - i / 13) + 2
            for way in (-1, 1):
                a = angle + way * 1.05 + .5 * i / 12
                layer.line([(px, py), (px + math.cos(a) * leaf, py + math.sin(a) * leaf + leaf * .3)],
                           rim if rim and way < 0 and r.random() < .5 else colour, max(1, size * .022), 220)


def mist(layer, y, tall, colour, seed, alpha=120, count=26):
    r = random.Random(seed)
    for _ in range(count):
        layer.oval(r.uniform(-100, W + 100), y + r.uniform(-.5, .5) * tall, r.uniform(160, 420),
                   tall * r.uniform(.14, .4), colour, alpha * r.uniform(.2, .55), blur=38)


# --- places ------------------------------------------------------------------

def night_sky(far, glow, top, middle, low, seed=1, star=True, horizon=560):
    far.grad(0, 0, W, horizon + 60, [top, middle, low], [0, .55, 1])
    if star:
        stars(far, seed)


def road(layer, horizon, vx, colour="#1a1d2a", edge="#2a2f40", line="#c9b27a", left=-420, right=W + 420, dash=True,
         sheen=None):
    """A road running away from the viewer to (vx, horizon)."""
    layer.c.drawPath(shape([(vx - 9, horizon), (vx + 9, horizon), (right, H + 40), (left, H + 40)]),
                     paint(shader=linear(((0, horizon), (0, H)), [edge, colour])))
    if sheen:
        layer.c.drawPath(shape([(vx - 5, horizon), (vx + 5, horizon), (vx + 330, H + 20), (vx - 250, H + 20)]),
                         paint(shader=linear(((0, horizon), (0, H)), [rgb(tuple(hexed(sheen)), 120),
                                                                      rgb(tuple(hexed(sheen)), 6)]), blur=26))
    if dash:
        y = horizon + 7.0
        while y < H + 30:
            t = (y - horizon) / (H - horizon)
            size = 5 + 74 * t
            w0, w1 = 1 + 10 * t, 1 + 10 * (t + .08)
            slip = ((left + right) / 2 - vx)
            layer.fill([(vx + slip * t - w0, y), (vx + slip * t + w0, y),
                        (vx + slip * (t + size / (H - horizon)) + w1, y + size),
                        (vx + slip * (t + size / (H - horizon)) - w1, y + size)], line, 50 + 110 * t)
            y += size * 2.1


def cross_road(layer, top, bottom, colour="#1b1e2c", edge="#30364a", line="#bfa974", seed=3):
    """A road passing from left to right in front of the viewer."""
    layer.grad(0, top, W, bottom - top, [edge, colour, mix(colour, "#000000", .35)] if False else
               [rgb(tuple(hexed(edge))), rgb(tuple(hexed(colour))), rgb(mix(colour, "#000000", .3))])
    r = random.Random(seed)
    for _ in range(420):
        y = r.uniform(top, bottom)
        layer.line([(x := r.uniform(0, W), y), (x + r.uniform(8, 60), y)], r.choice(["#39405a", "#0d0f18"]), 1,
                   r.randint(20, 70))
    y = top + (bottom - top) * .46
    for x in range(-40, W, 190):
        layer.fill([(x, y), (x + 104, y), (x + 100, y + 9), (x - 4, y + 9)], line, 120)
    layer.line([(0, top + 5), (W, top + 5)], line, 2, 60)


def room(layer, back, floor, wall, ceiling, seed=1, boards=True, vp=None, board_line="#000000"):
    """An empty room in one-point perspective. `back` is the far wall (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = back
    layer.c.drawPath(shape([(0, 0), (W, 0), (x1, y0), (x0, y0)]), paint(shader=linear(((0, 0), (0, y0)), ceiling)))
    layer.c.drawPath(shape([(0, H), (W, H), (x1, y1), (x0, y1)]), paint(shader=linear(((0, y1), (0, H)), floor)))
    layer.c.drawPath(shape([(0, 0), (x0, y0), (x0, y1), (0, H)]), paint(shader=linear(((0, 0), (x0, 0)), [wall[0], wall[1]])))
    layer.c.drawPath(shape([(W, 0), (x1, y0), (x1, y1), (W, H)]), paint(shader=linear(((W, 0), (x1, 0)), [wall[0], wall[1]])))
    layer.c.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), paint(shader=linear(((0, y0), (0, y1)), [wall[1], wall[2]])))
    if boards:
        cx = (x0 + x1) / 2
        for i in range(-16, 17):
            fx = cx + (x1 - x0) / 2 * i / 7
            tx = cx + (fx - cx) * (W / (x1 - x0)) * 1.15
            layer.line([(fx, y1), (tx, H)], board_line, 1.6, 90)
        r = random.Random(seed)
        for _ in range(60):
            i, t = r.randint(-16, 15), r.random()
            a = cx + (x1 - x0) / 2 * i / 7
            b = cx + (x1 - x0) / 2 * (i + 1) / 7
            y = y1 + (H - y1) * t
            s = 1 + (W / (x1 - x0) * 1.15 - 1) * t
            layer.line([(cx + (a - cx) * s, y), (cx + (b - cx) * s, y)], board_line, 1.4, 80)
    for a, b in (((0, 0), (x0, y0)), ((W, 0), (x1, y0)), ((0, H), (x0, y1)), ((W, H), (x1, y1))):
        layer.line([a, b], "#000000", 5, 80, blur=5)
    for a, b in (((x0, y0), (x1, y0)), ((x0, y1), (x1, y1)), ((x0, y0), (x0, y1)), ((x1, y0), (x1, y1))):
        layer.line([a, b], "#000000", 6, 90, blur=6)


def frame_dark(layer, colour="#000000", strength=.6, inner=.55):
    """Darkness gathering at the edges."""
    shader = radial((W / 2, H / 2), W * .64, [rgb(tuple(hexed(colour)), 0), rgb(tuple(hexed(colour)), 0),
                                              rgb(tuple(hexed(colour)), 255 * strength)], [0, inner, 1])
    layer.c.drawRect(skia.Rect.MakeWH(W, H), paint(shader=shader))


def leaves_frame(near, colour, seed, corners="tl tr", size=300):
    """Dark out-of-focus branches hanging into the picture."""
    r = random.Random(seed)
    soft = Layer()
    for corner in corners.split():
        ox, oy = (0 if "l" in corner else W), (0 if "t" in corner else H)
        sx, sy = (1 if "l" in corner else -1), (1 if "t" in corner else -1)
        for _ in range(16):
            x, y = ox + sx * r.uniform(-60, size * 1.3), oy + sy * r.uniform(-50, size * .35)
            length, angle = r.uniform(120, 260), r.uniform(.15, 1.1)
            for k in range(22):
                f = k / 21
                px, py = x + sx * math.cos(angle) * length * f, y + sy * math.sin(angle) * length * f
                for way in (-1, 1):
                    a = angle + way * .8
                    n = 34 * (1 - f * .6)
                    soft.line([(px, py), (px + sx * math.cos(a) * n, py + sy * math.sin(a) * n)], colour, 4)
    near.stamp(soft, blur=3.2)
