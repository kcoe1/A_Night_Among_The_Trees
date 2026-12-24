"""The place itself: one road, too many trees, and what was left among them.

Metres. x runs east along the road, z runs south, so north (into the woods) is -z."""

import math
import random

import numpy as np

SIZE = 320                      # the map covers this many metres each way
STOP = (0.0, -6.4)              # the bus shelter
FAIR = (42.0, -92.0)            # the festival ground
FAIR_REACH = 27.0
FIRE = (-50.0, -72.0)           # the campfire
SHOP = (60.0, -104.0)           # The Lonely Beaver
BUS = (1000.0, 0.0)             # the inside of the bus, a long way from anywhere

PATHS = [[(7, -5), (12, -20), (3, -36), (15, -54), (30, -68), (40, -80)],
         [(3, -36), (-20, -46), (-40, -60), (-50, -70)],
         [(-52, -76), (-34, -98), (-4, -104), (18, -98)]]
BOUNDS = (-112, 116, -138, 34)

BOARD, GLOW, TIN, NIGHT, SCREEN, GLASS, CLOTH = 1, 2, 3, 4, 5, 6, 7
BOTH, NOW, THEN, HUM = 0, 1, 2, 3
FIXED = -2                      # a flat picture that doesn't turn to face you


class Build:
    """Collects boxes, and what you can bump into."""

    def __init__(self):
        self.rows = []
        self.walls = []

    def box(self, x, y, z, w, h, d, colour, kind=0, layer=BOTH, solid=False):
        """A box standing on (x, y, z), w wide (x), h tall, d deep (z)."""
        a, b = np.array([x - w / 2, y, z - d / 2]), np.array([x + w / 2, y + h, z + d / 2])
        faces = (((0, 0, 1), (0, 1, 2), 1, w, h), ((0, 0, -1), (0, 1, 2), 0, w, h), ((1, 0, 0), (2, 1, 0), 1, d, h),
                 ((-1, 0, 0), (2, 1, 0), 0, d, h), ((0, 1, 0), (0, 2, 1), 1, w, d), ((0, -1, 0), (0, 2, 1), 0, w, d))
        for normal, (u, v, n), high, lu, lv in faces:
            corners = []
            for s, t in ((0, 0), (1, 0), (0, 1), (0, 1), (1, 0), (1, 1)):
                p = [0, 0, 0]
                p[u], p[v], p[n] = (b if s else a)[u], (b if t else a)[v], (b if high else a)[n]
                on = (s, t) if kind in (SCREEN,) else (s * lu, t * lv) if kind != NIGHT else (p[u], t)
                corners.append([*p, *normal, *colour, *on, kind, layer])
            self.rows += corners
        if solid:
            self.walls.append((x - w / 2, x + w / 2, z - d / 2, z + d / 2, layer))

    def data(self):
        return np.array(self.rows, "f4")


def along(points, step=1.0):
    for (x0, z0), (x1, z1) in zip(points, points[1:]):
        n = max(1, int(math.hypot(x1 - x0, z1 - z0) / step))
        for i in range(n):
            yield x0 + (x1 - x0) * i / n, z0 + (z1 - z0) * i / n
    yield points[-1]


def smooth(points):
    """Rounds the corners of a path."""
    for _ in range(3):
        out = [points[0]]
        for (x0, z0), (x1, z1) in zip(points, points[1:]):
            out += [(x0 * .75 + x1 * .25, z0 * .75 + z1 * .25), (x0 * .25 + x1 * .75, z0 * .25 + z1 * .75)]
        points = out + [points[-1]]
    return points


class World:
    def __init__(self):
        self.random = random.Random(1997)
        self.build, self.bus = Build(), Build()
        self.sprites = []
        self.trunks = {}                # (cell): [(x, z, radius)]
        self.paths = [smooth(p) for p in PATHS]
        self.lamps = {}                 # name: [x, y, z, reach, colour, on]
        self._plan()
        self._stop()
        self._fair()
        self._shop()
        self._fire()
        self._bus_inside()
        self._bus_outside()
        self._trees()

    # --- the ground ---

    def _plan(self):
        n = 640
        zz, xx = np.mgrid[0:n, 0:n] * (SIZE / n) - SIZE / 2
        away = np.full((n, n), 99.0)
        for path in self.paths:
            for x, z in along(path, 1.2):
                away = np.minimum(away, np.hypot(xx - x, zz - z))
        path = np.clip(1.6 - away, 0, 1)
        clear = np.clip((FAIR_REACH - np.hypot(xx - FAIR[0], zz - FAIR[1])) / 5, 0, 1)
        clear = np.maximum(clear, np.clip((8 - np.hypot(xx - FIRE[0], zz - FIRE[1])) / 3, 0, 1))
        clear = np.maximum(clear, np.clip((9 - np.hypot(xx - STOP[0], (zz - STOP[1]) * 2.2)) / 3, 0, 1) * .6)
        road = (abs(zz) < 3.6).astype(float)
        self.away, self.clear = away, clear
        self.plan = (np.dstack([road, path, clear]) * 255).astype("u1")

    def ground_at(self, x, z):
        """(metres from a path, how open it is) at a spot."""
        n = self.away.shape[0]
        i, j = int((z + SIZE / 2) * n / SIZE), int((x + SIZE / 2) * n / SIZE)
        if 0 <= i < n and 0 <= j < n:
            return self.away[i, j], self.clear[i, j]
        return 99, 0

    # --- things ---

    def put(self, name, x, z, y=0.0, scale=1.0, glow=0.0, layer=BOTH, sway=0.0, seed=None):
        self.sprites.append((name, x, y, z, scale, glow, layer, sway, self.random.random() if seed is None else seed))

    def lamp(self, name, x, y, z, reach, colour, on=True):
        self.lamps[name] = [x, y, z, reach, colour, on]

    def _stop(self):
        b, (x, z) = self.build, STOP
        steel, dark = (.20, .23, .27), (.09, .10, .12)
        for px in (-2.6, 2.6):
            for pz in (-.8, .8):
                b.box(x + px, 0, z + pz, .11, 2.5, .11, steel, solid=True)
        b.box(x, 2.5, z, 5.9, .16, 2.3, dark, TIN)
        b.box(x, .15, z - .84, 5.1, 2.1, .05, (.16, .20, .24), solid=True)
        b.box(x + .5, .46, z - .42, 3.4, .07, .44, (.42, .27, .16), BOARD, solid=True)
        b.box(x + .5, .78, z - .68, 3.4, .30, .05, (.42, .27, .16), BOARD)
        for px in (-1, 2):
            b.box(x + px, 0, z - .42, .08, .46, .38, dark)
        b.box(x - 1.95, 1.0, z - .78, .9, 1.15, .05, (.72, .68, .56))
        for k in range(8):
            b.box(x - 1.95 - .05 * (k % 3), 1.12 + k * .12, z - .75, .62 - .1 * (k % 3), .035, .012, (.12, .12, .14))
        self.put("sign_stop", x - 3.9, z + 1.2)
        self.put("poster", x + 2.35, z - .74, 1.15, 1.0, sway=FIXED)
        b.box(x + 5.2, 0, z + .8, .16, 6.4, .16, steel, solid=True)
        b.box(x + 4.5, 6.3, z + .8, 1.6, .12, .14, steel)
        b.box(x + 3.75, 6.2, z + .8, .55, .10, .28, (1.6, 1.35, .9), GLOW)
        self.lamp("stop", x + 3.75, 6.0, z + .8, 15, (2.1, 1.55, .85))

    def _fair(self):
        b, (cx, cz) = self.build, FAIR
        r = self.random
        for x, z, turned in ((cx - 13, cz + 8, 0), (cx - 17, cz - 1, 1), (cx - 13, cz - 11, 0), (cx + 1, cz + 14, 0)):
            wood = (.30, .22, .16)
            b.box(x, 0, z, 3.6, 1.0, 2.2, wood, BOARD, solid=True)
            for px, pz in ((-1.7, -1), (1.7, -1), (-1.7, 1), (1.7, 1)):
                b.box(x + px, 0, z + pz, .1, 2.6, .1, wood)
            for k in range(6):
                stripe = (.34, .27, .24) if k % 2 else (.28, .11, .10)
                b.box(x - 1.55 + k * .62, 2.5 - .05 * (k % 2), z, .6, .1, 2.6, stripe, layer=NOW)
                stripe = (1.1, .95, .75) if k % 2 else (1.2, .18, .22)
                b.box(x - 1.55 + k * .62, 2.6, z, .6, .1, 2.6, stripe, GLOW, layer=THEN)
        b.box(cx + 13, 0, cz + 8, 8, .8, 5, (.28, .21, .16), BOARD, solid=True)                 # the stage
        for px in (-3.9, 3.9):
            b.box(cx + 13 + px, 0, cz + 5.7, .16, 4.2, .16, (.24, .18, .14), solid=True)
        self.put("banner", cx + 13, cz + 5.6, 3.1, .9, layer=NOW, sway=FIXED)
        self.put("banner_97", cx + 13, cz + 5.6, 3.1, .9, glow=.7, layer=THEN, sway=FIXED)
        self.put("wheel_now", cx + 1, cz - 20, -.1, layer=NOW, sway=FIXED, seed=.1)
        self.put("wheel_97", cx + 1, cz - 20, -.1, glow=.9, layer=THEN, sway=FIXED, seed=.1)
        for px in (-4.8, 6.8):
            self.build.walls.append((cx + px - .5, cx + px + .5, cz - 20.6, cz - 19.4, BOTH))
        poles = [(cx + math.cos(a) * 21, cz + math.sin(a) * 19) for a in (.5, 1.25, 2.0, 2.7, 3.5, 4.2, 5.4, 6.1)]
        self.bulbs = []
        for i, (x, z) in enumerate(poles):
            b.box(x, 0, z, .12, 4.4, .12, (.2, .16, .13), solid=True)
            nx, nz = poles[(i + 1) % len(poles)]
            for k in range(1, 9):
                t = k / 9
                y = 4.3 - 1.1 * 4 * t * (1 - t)
                self.bulbs.append((x + (nx - x) * t, y, z + (nz - z) * t))
        for k, a in enumerate((.9, 2.35, 3.85, 5.8)):
            self.lamp(f"fair{k}", cx + math.cos(a) * 15, 3.8, cz + math.sin(a) * 14, 17, (1.9, 1.05, .45), False)
        self.lamp("then", cx, 7, cz, 46, (1.5, .55, .75), True)
        b.box(cx - 21.5, 0, cz + 13.5, 1.6, 1.15, 1.0, (.42, .20, .12), TIN, solid=True)        # generator
        b.box(cx - 21.5, 1.15, cz + 13.5, .5, .28, .5, (.12, .12, .12))
        b.box(cx - 20.95, .55, cz + 14.02, .3, .3, .03, (.9, .75, .3))
        self.generator = (cx - 21.5, cz + 13.5)
        for _ in range(26):
            a, d = r.uniform(0, math.tau), r.uniform(4, 25)
            self.put(r.choice(["grass0", "grass1", "grass2"]), cx + math.cos(a) * d, cz + math.sin(a) * d, sway=.05)
        # everyone who was there
        spots = [(-10, 6), (-9, 9), (-14, 4), (-12, -7), (-15, -8), (-4, 11), (4, 11), (10, 3), (14, 2), (8, -4), (2, -8), (-3, -12), (6, -13), (17, 3), (-7, 1), (0, 4), (4, 0)]
        self.crowd = [(f"guest{i % 4}", cx + x, cz + z) for i, (x, z) in enumerate(spots)]

    def _shop(self):
        b, (x, z) = self.build, SHOP
        wall, trim = (.36, .25, .17), (.20, .14, .10)
        w, d, h = 9.0, 7.0, 3.1
        b.box(x, -.04, z, w, .08, d, (.24, .18, .13), BOARD)
        b.box(x, 0, z - d / 2, w, h, .16, wall, BOARD, solid=True)
        b.box(x + w / 2, 0, z, .16, h, d, wall, BOARD, solid=True)
        b.box(x - w / 2, 0, z, .16, h, d, wall, BOARD, solid=True)
        b.box(x - 2.95, 0, z + d / 2, 3.1, h, .16, wall, BOARD, solid=True)                     # front, with a doorway
        b.box(x + 2.35, 0, z + d / 2, 4.3, h, .16, wall, BOARD, solid=True)
        b.box(x - .6, 2.2, z + d / 2, 1.7, .9, .16, wall, BOARD)
        b.box(x, h, z, w + .9, .18, d + 1.2, trim, TIN)
        b.box(x, h + .18, z, w * .62, .7, d * .7, trim, TIN)
        b.box(x + 2.4, 3.5, z + d / 2 + .5, 3.6, .9, .1, (.10, .07, .06))
        self.put("shop_sign", x + 2.4, z + d / 2 + .62, 3.62, 1, .9, sway=FIXED)
        b.box(x + 2.4, 3.58, z + d / 2 + .56, 3.3, .06, .02, (2.0, .30, .22), GLOW)
        b.box(x + 2.4, 4.26, z + d / 2 + .56, 3.3, .06, .02, (2.0, .30, .22), GLOW)
        b.box(x - 1.2, 0, z - 1.9, 4.8, 1.0, .8, trim, BOARD, solid=True)                       # counter
        b.box(x + .4, 1.0, z - 1.9, .6, .45, .5, (.3, .31, .33))
        for k in range(3):
            b.box(x + 3.7, .25 + k * .8, z - .6, 1.1, .06, 4.6, trim, BOARD)
        b.box(x + 3.7, 0, z - .6, 1.0, .02, 4.4, trim, solid=True)
        b.box(x - 2.7, 1.0, z - 1.95, .82, .66, .62, (.07, .07, .08))                           # a television on the counter
        b.box(x - 2.7, 1.07, z - 1.63, .68, .50, .02, (1, 1, 1), SCREEN)
        self.lamp("shop", x - 2.7, 1.5, z - .9, 6.5, (.45, .75, 1.15))
        for k in range(7):
            self.put("grass%d" % (k % 3), x - 5 + k * 1.6, z + d / 2 + .7, sway=.05)

    def _fire(self):
        b, (x, z) = self.build, FIRE
        for k in range(9):
            a = math.tau * k / 9
            b.box(x + math.cos(a) * .8, 0, z + math.sin(a) * .8, .34, .24, .34, (.26, .27, .29))
        b.box(x + 2.6, 0, z + .6, .5, .42, 2.6, (.24, .17, .12), BOARD, solid=True)
        b.box(x, 0, z, .12, .16, .9, (.08, .06, .05))
        b.box(x, .05, z, .9, .12, .12, (.08, .06, .05))
        self.lamp("fire", x, .8, z, 13, (2.4, 1.0, .3), False)

    def _seat(self, x, z):
        b = self.build
        b.box(x, .28, z, .50, .16, .95, (.20, .06, .34), CLOTH)
        b.box(x - .25, .42, z, .14, .78, .95, (.22, .07, .38), CLOTH, solid=True)
        b.box(x, 0, z, .3, .28, .8, (.05, .03, .08))
        b.box(x - .25, 1.2, z, .16, .05, .95, (.50, .30, .85))

    def _bus_inside(self):
        """Faces east (+x). The driver is at the front."""
        b, (x, z) = self.build, BUS
        half, long = 1.32, 6.2
        b.box(x, -.06, z, long * 2, .06, half * 2, (.09, .06, .13))
        b.box(x, .001, z, long * 2, .004, .5, (.16, .09, .26))
        b.box(x, 2.25, z, long * 2, .06, half * 2, (.10, .06, .16))
        for side in (-1, 1):
            b.box(x, 0, z + side * half, long * 2, .85, .06, (.13, .07, .22), solid=True)
            b.box(x, .84, z + side * (half - .03), long * 2, .04, .05, (.75, .35, 1.6), GLOW)
            b.box(x, 1.75, z + side * half, long * 2, .5, .06, (.13, .07, .22))
            b.box(x, .85, z + side * (half + .05), long * 2, .9, .01, (1, 1, 1), NIGHT)
            for k in range(8):
                b.box(x - long + .1 + k * 1.72, .85, z + side * half, .10, .92, .07, (.10, .05, .17))
            b.box(x, 2.17, z + side * .95, long * 1.9, .05, .10, (1.15, .55, 2.0), GLOW)
        b.box(x - long, 0, z, .06, 2.3, half * 2, (.12, .07, .20), solid=True)
        b.box(x + long, 0, z, .06, .9, half * 2, (.09, .05, .15), solid=True)
        b.box(x + long + .04, .9, z, .02, 1.3, half * 2, (1, 1, 1), NIGHT)
        for k in range(5):
            for side in (-1, 1):
                self._seat(x - 5.2 + k * 1.55, z + side * .82)
        b.box(x + 4.0, .0, z - .75, .12, 1.25, 1.1, (.16, .09, .26), solid=True)                # behind the driver
        for px, pz in ((x + 3.6, z + .45), (x - .3, z - .33), (x - .3, z + .33)):
            b.box(px, 0, pz, .045, 2.25, .045, (.75, .60, 1.05))
        b.box(x + 5.55, .82, z - .5, .5, .1, 1.3, (.07, .04, .11))
        b.box(x + 5.2, .75, z - .62, .06, .5, .52, (.05, .03, .08))
        b.box(x + 2.3, 1.62, z, .52, .48, .66, (.06, .05, .08))                                 # the television over the aisle
        b.box(x + 2.03, 1.68, z, .02, .36, .54, (1, 1, 1), SCREEN)
        b.box(x + 2.3, 1.50, z, .5, .11, .6, (.10, .09, .12))
        b.box(x + 2.04, 1.53, z, .02, .035, .34, (0, 0, 0))
        b.box(x + 2.04, 1.535, z - .24, .015, .02, .06, (2.2, .3, .2), GLOW)
        self.lamp("bus1", x - 3, 2.0, z, 5.5, (.62, .30, 1.10))
        self.lamp("bus2", x + 1.4, 2.0, z, 5.5, (.62, .30, 1.10))
        self.lamp("bus3", x + 4.8, 1.7, z, 3.6, (.75, .42, 1.15))

    def _bus_outside(self):
        """Points along +x, with its door on the north side."""
        b = self.bus
        body, line = (.060, .030, .105), (.95, .42, 2.2)
        b.box(0, .5, 0, 11.6, 2.6, 2.6, body)
        b.box(0, 3.1, 0, 11.0, .16, 2.3, (.045, .022, .08))
        for side in (-1, 1):
            b.box(0, 1.42, side * 1.31, 11.6, .07, .02, line, GLOW)
            for k in range(6):
                if side == -1 and k == 5:
                    continue
                b.box(-4.6 + k * 1.72, 1.7, side * 1.31, 1.44, 1.0, .02, (.018, .008, .035))
                b.box(-4.6 + k * 1.72, 2.68, side * 1.315, 1.44, .03, .02, (.50, .24, 1.0), GLOW)
        b.box(4.05, .45, -1.315, 1.0, 2.35, .02, (0, 0, 0), GLOW)                               # the way in
        for px in (-.52, .52):
            b.box(4.05 + px, .45, -1.33, .05, 2.4, .02, line, GLOW)
        b.box(4.05, 2.82, -1.33, 1.09, .05, .02, line, GLOW)
        b.box(5.81, 1.55, 0, .02, 1.25, 2.3, (.03, .012, .06))
        b.box(5.82, 2.86, 0, .02, .2, 1.6, (1.5, .95, .35), GLOW)
        for pz in (-.95, .95):
            b.box(5.83, .82, pz, .03, .26, .36, (3.2, 2.6, 3.6), GLOW)
        for px in (-3.6, 3.0):
            for pz in (-1.2, 1.2):
                b.box(px, 0, pz, 1.0, .95, .3, (.01, .01, .015))

    # --- the woods ---

    def _trees(self):
        r = self.random
        x0, x1, z0, z1 = BOUNDS
        step = 3.0
        for i in range(int((x1 - x0 + 36) / step)):
            for j in range(int((z1 - z0 + 36) / step)):
                x, z = x0 - 18 + (i + r.uniform(.05, .95)) * step, z0 - 18 + (j + r.uniform(.05, .95)) * step
                away, clear = self.ground_at(x, z)
                if away < 2.1 or clear > .05 or abs(z) < 7.5 or (abs(x - STOP[0]) < 8 and -13 < z < 0):
                    continue
                if r.random() < .16:
                    continue
                roll = r.random()
                name = f"trunk{r.randrange(4)}" if roll < (.62 if away < 14 else .42) else f"dead{r.randrange(2)}" if roll < .70 else f"pine{r.randrange(5)}"
                scale = r.uniform(.82, 1.35)
                if name[0] == "p" and away < 4.4:
                    name, scale = f"trunk{r.randrange(4)}", 1.1
                self.put(name, x, z, -.1, scale, sway=.12)
                self.trunks.setdefault((int(x // 4), int(z // 4)), []).append((x, z, .34 * scale))
        for _ in range(5200):
            x, z = r.uniform(x0 - 8, x1 + 8), r.uniform(z0 - 8, z1 + 8)
            away, clear = self.ground_at(x, z)
            if away < 1.3 or clear > .5 or abs(z) < 4.4:
                continue
            name = r.choice(["grass0", "grass1", "grass2", "grass0", "grass1", "grass2", "fern", "bush"])
            self.put(name, x, z, -.03, r.uniform(.6, 1.25), sway=.06)
        self.put("sign_trail", 9.4, -8.6)

    # --- bumping into things ---

    def free(self, x, z, channel_layer=NOW, radius=.28):
        for a, b, c, d, layer in self.build.walls:
            if layer in (BOTH, channel_layer) and a - radius < x < b + radius and c - radius < z < d + radius:
                return False
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for tx, tz, size in self.trunks.get((int(x // 4) + i, int(z // 4) + j), ()):
                    if (tx - x) ** 2 + (tz - z) ** 2 < (size + radius) ** 2:
                        return False
        return True
