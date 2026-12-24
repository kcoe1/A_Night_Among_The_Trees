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

BOARD, GLOW, TIN, NIGHT, SCREEN, GLASS, CLOTH, ALIVE, SUPPLY, PAPER = 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
BOTH, NOW, THEN, HUM, VISIT = 0, 1, 2, 3, 4      # which channels a thing exists on
FIXED, FIXED_SIDE, FIXED_SOUTH = -2, -3, -4     # flat pictures that don't turn to face you

# Side two: the other side of the road
HOUSE = (-50.0, 84.0)           # Ms. Ravenlock's
MILL = (58.0, 79.0)             # where you work
CABIN = (5.0, 120.5)
FLOWER = (43.5, 60.0)
PATHS_TWO = [[(4, 4), (3, 16), (-2, 30)],
             [(-2, 30), (20, 42), (42, 55), (57, 63)],
             [(-2, 30), (-20, 44), (-42, 58), (-50, 73)],
             [(-44, 72), (-30, 84), (-14, 102), (4, 111)],
             [(8, 111), (26, 108), (38, 92), (39, 70), (46, 59)],
             [(56, 4), (60, 28), (56, 50), (57, 62)],
             [(-68, 4), (-66, 34), (-56, 60), (-51, 72)]]
BOUNDS_TWO = (-112, 116, -26, 142)
YARDS_TWO = [(-58, -42, 71, 92, 3), (44, 73, 57, 90, 3), (-3, 13, 111, 127, 2.5)]    # kept clear of trees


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


class Door:
    def __init__(self, x, z, along_z, swing):
        self.x, self.z, self.along_z, self.swing = x, z, along_z, swing
        self.open, self.want = 0.0, 0.0
        self.wall = (x - .1, x + .1, z, z + 1.2) if along_z else (x, x + 1.2, z - .1, z + .1)

    def move(self, dt):
        self.open += max(-dt * 1.5, min(dt * 1.5, self.want - self.open))

    @property
    def turn(self):
        return (-math.pi / 2 if self.along_z else 0) + self.swing * 1.75 * self.open


class World:
    def __init__(self, side=1):
        self.side = side
        self.random = random.Random(1996 + side)
        self.build, self.bus, self.leaf = Build(), Build(), Build()
        self.doors = {}                 # name: Door
        self.inside = []                # rooms: (x0, x1, z0, z1)
        self.leaf.box(.58, .02, 0, 1.14, 2.14, .07, (.21, .13, .10), BOARD)
        self.leaf.box(1.02, 1.02, .06, .08, .08, .06, (.8, .62, .3))
        self.leaf.box(1.02, 1.02, -.06, .08, .08, .06, (.8, .62, .3))
        self.sprites = []
        self.trunks = {}                # (cell): [(x, z, radius)]
        self.paths = [smooth(p) for p in (PATHS if side == 1 else PATHS_TWO)]
        self.lamps = {}                 # name: [x, y, z, reach, colour, on]
        self._plan()
        self._stop()
        self.bulbs, self.crowd = [], []
        if side == 1:
            self._fair()
            self._shop()
            self._fire()
        else:
            self._house()
            self._mill()
            self._cabin()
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
        if self.side == 1:
            clear = np.clip((FAIR_REACH - np.hypot(xx - FAIR[0], zz - FAIR[1])) / 5, 0, 1)
            clear = np.maximum(clear, np.clip((8 - np.hypot(xx - FIRE[0], zz - FIRE[1])) / 3, 0, 1))
        else:
            clear = np.zeros((n, n))
            for x0, x1, z0, z1, soft in YARDS_TWO:
                off = np.hypot(np.maximum(np.maximum(x0 - xx, xx - x1), 0), np.maximum(np.maximum(z0 - zz, zz - z1), 0))
                clear = np.maximum(clear, np.clip(1 - off / soft, 0, 1))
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

    # --- side two ---

    def _door(self, name, x, z, along_z=False, swing=1.0):
        """A door hinged at (x, z), closing towards +x, or +z."""
        self.doors[name] = Door(x, z, along_z, swing)

    def _room(self, x0, x1, z0, z1, floor, ceiling=3.0, over=(.10, .08, .08), kind=BOARD):
        b = self.build
        b.box((x0 + x1) / 2, -.03, (z0 + z1) / 2, x1 - x0, .06, z1 - z0, floor, kind)
        b.box((x0 + x1) / 2, ceiling, (z0 + z1) / 2, x1 - x0, .1, z1 - z0, over, BOARD)
        self.inside.append((x0, x1, z0, z1))

    def _wall(self, x0, z0, x1, z1, colour, kind, high=3.0, gap=None, outer=None, thick=.14, low=0.0):
        """A straight wall, with an optional doorway (from, to) and a different outside (colour, kind, dx, dz)."""
        b, across = self.build, abs(x1 - x0) > abs(z1 - z0)
        a, c = (x0, x1) if across else (z0, z1)
        parts = [(a, c, low, high)] if not gap else [(a, gap[0], low, high), (gap[1], c, low, high), (gap[0], gap[1], 2.18, high)]
        for p, q, y0, y1 in parts:
            if q - p < .02:
                continue
            for tint, sort, dx, dz in [(colour, kind, 0, 0)] + ([outer] if outer else []):
                if across:
                    b.box((p + q) / 2 + dx, y0, z0 + dz, q - p, y1 - y0, thick, tint, sort, solid=y0 < 1)
                else:
                    b.box(x0 + dx, y0, (p + q) / 2 + dz, thick, y1 - y0, q - p, tint, sort, solid=y0 < 1)

    def _house(self):
        b, (x, z) = self.build, HOUSE
        r = self.random
        w, d = 7.0, 6.0
        paper, dark, clad = (.20, .075, .085), (.10, .06, .06), (.105, .085, .115)
        self._room(x - w, x + w, z - d, z + d, (.13, .075, .055))
        out = .13
        self._wall(x - w, z - d, x + w, z - d, paper, PAPER, gap=(x - .6, x + .6), outer=(clad, BOARD, 0, -out))
        self._wall(x - w, z + d, x + w, z + d, paper, PAPER, outer=(clad, BOARD, 0, out))
        self._wall(x - w, z - d, x - w, z + d, paper, PAPER, outer=(clad, BOARD, -out, 0))
        self._wall(x + w, z - d, x + w, z + d, paper, PAPER, outer=(clad, BOARD, out, 0))
        self._wall(x - 1.6, z - d, x - 1.6, z + d, paper, PAPER, gap=(z, z + 1.2))
        self._wall(x + 1.6, z - d, x + 1.6, z + d, paper, PAPER, gap=(z - 2, z - .8))
        self._door("front", x - .6, z - d - .04, swing=1.0)
        self._door("study", x - 1.6, z, True, 1.0)
        self._door("bedroom", x + 1.6, z - 2, True, -1.0)
        b.box(x, .02, z, 1.2, .012, 11.4, (.30, .05, .07), CLOTH)                               # runner
        b.box(x, 0, z + d - .10, 1.3, 2.3, .1, (.06, .04, .04), BOARD)                          # the basement door
        b.box(x + .4, 1.05, z + d - .18, .08, .08, .06, (.8, .62, .3))
        for k in range(3):
            b.box(x, .55 + k * .6, z + d - .19, 1.5, .11, .05, (.24, .17, .12), BOARD)          # nailed shut, once
        b.box(x - w / 2 - .8, 3.1, z, w * 2 - 5, 3.6, d * 2, clad, BOARD)                       # upstairs, which is locked
        b.box(x - w / 2 - .8, 6.7, z, w * 2 - 4.2, .3, d * 2 + .8, (.05, .045, .06), TIN)
        b.box(x - w / 2 - .8, 7.0, z, 6, 1.4, 7, (.05, .045, .06), TIN)
        b.box(x + 4.6, 3.1, z - 2.2, 4.6, 6.4, 4.6, clad, BOARD)                                # the tower
        for k in range(4):
            b.box(x + 4.6, 9.5 + k * .8, z - 2.2, 5 - 1.25 * k, .8, 5 - 1.25 * k, (.05, .045, .06), TIN)
        lit, unlit = (1.55, .85, .28), (.03, .03, .045)
        for wx, wy, on in ((x - 5.4, 4.2, 0), (x - 2.6, 4.2, 1), (x + 4.6, 4.2, 0), (x + 4.6, 7.2, 1), (x - 4.6, 1.1, 1), (x + 4.4, 1.1, 0)):
            front = z - 4.5 if wx > x + 2.4 and wy > 3 else z - d - .13
            b.box(wx, wy, front - .09, 1.1, 1.5, .04, lit if on else unlit, GLOW if on else 0)
            for q in (-.57, 0, .57):
                b.box(wx + q, wy, front - .12, .06, 1.5, .03, dark)
            b.box(wx, wy + .75, front - .12, 1.2, .06, .03, dark)
        for px in (-2.2, 2.2):                                                                  # porch
            b.box(x + px, 0, z - d - 2, .18, 2.7, .18, dark, BOARD, solid=True)
        b.box(x, 2.7, z - d - 1.1, 5.2, .16, 2.4, (.05, .045, .06), TIN)
        b.box(x, -.02, z - d - 1.1, 5, .06, 2.2, (.13, .09, .08), BOARD)
        self.put("rules", x + 1.25, z - d - .30, 1.05, 1, .12, sway=FIXED_SOUTH)
        self.put("sign_house", x + 4.2, z - d - 7.5)
        for k, (wall, pz) in enumerate(((-1, -4.4), (1, -4.9), (-1, -1.6), (1, 1.4), (-1, 3.2), (1, 4.0))):
            self.put(f"painting{k % 3}", x + wall * 1.50, z + pz, 1.15, 1, .06, sway=FIXED_SIDE)
        # the study
        sx = x - 4.3
        b.box(sx - 2.4, 0, z + 2.6, .5, 2.4, 4.4, dark, BOARD, solid=True)
        for k in range(40):
            b.box(sx - 2.25, .2 + .55 * (k % 4), z + .7 + .1 * k, .3, r.uniform(.2, .4), .07, r.choice([(.3, .1, .1), (.12, .16, .2), (.24, .2, .12), (.1, .1, .12)]))
        for cx, cz in ((sx + .2, z + 1.4), (sx + .2, z + 4.3)):                                  # two chairs
            b.box(cx, 0, cz, .95, .46, .9, (.22, .07, .10), CLOTH, solid=True)
            side = -.42 if cz < z + 2 else .42
            b.box(cx, .46, cz + side, .95, .72, .14, (.22, .07, .10), CLOTH)
        b.box(sx + .2, 0, z + 2.85, .8, .56, .8, dark, BOARD, solid=True)
        b.box(sx + .05, .56, z + 2.8, .24, .07, .24, (.75, .72, .66))
        b.box(sx + .36, .56, z + 2.95, .3, .03, .3, (.75, .72, .66))
        for k in range(4):
            b.box(sx + .30 + .07 * (k % 2), .59, z + 2.9 + .07 * (k // 2), .06, .03, .06, (.60, .40, .20))
        b.box(sx - .2, 1.0, z - d + .12, 1.5, 1.4, .05, (.02, .02, .035))
        for q in (-.95, .55):
            b.box(sx + q, .3, z - d + .2, .42, 2.5, .12, (.22, .05, .07), CLOTH)
        b.box(sx + 1.6, 0, z - 4.4, .6, 1.05, 1.6, dark, BOARD, solid=True)
        self.candles = [(x - 1.2, 1.55, z - 3.2), (x + 1.2, 1.55, z + 2.6), (sx + .5, .62, z + 2.62), (sx + 1.6, 1.05, z - 4.4)]
        for cx, cy, cz in self.candles:
            b.box(cx, cy, cz, .05, .16, .05, (.85, .80, .66))
        # her bedroom
        b.box(x + 5.2, 0, z + 1.2, 2.2, .55, 3, (.16, .06, .10), CLOTH, solid=True)
        b.box(x + 5.2, .55, z + 2.6, 2.2, .7, .12, dark, BOARD)
        self.lamp("porch", x, 2.4, z - d - 1.2, 8.5, (1.5, .80, .30))
        self.lamp("hall1", x - 1.0, 1.9, z - 3.2, 6, (1.6, .75, .27))
        self.lamp("hall2", x + 1.0, 1.9, z + 2.6, 5.5, (1.35, .62, .22))
        self.lamp("study", sx + .5, 1.2, z + 2.4, 7.5, (2.4, 1.15, .42))
        self.lamp("study2", sx + 1.4, 1.5, z - 4.2, 6.5, (2.0, .95, .34))
        self.put("audience", x - 4.2, z - d + .7, 0, 1, .7, VISIT, FIXED_SOUTH)
        self.put("audience", x, z - d + .9, 0, .45, .7, VISIT, FIXED_SOUTH)

    def _mill(self):
        b, (x, z) = self.build, MILL
        r = self.random
        w, d, high = 12.0, 9.0, 5.6
        brick, steel, conc = (.21, .115, .09), (.15, .16, .18), (.12, .12, .125)
        self._room(x - w, x + w, z - d, z + d, conc, high, (.07, .07, .08), 0)
        for x0, z0, x1, z1, gap in ((x - w, z - d, x + w, z - d, (x - .6, x + .6)), (x - w, z + d, x + w, z + d, None),
                                    (x - w, z - d, x - w, z + d, None), (x + w, z - d, x + w, z + d, None)):
            self._wall(x0, z0, x1, z1, brick, BOARD, high, gap, thick=.3)
        self._door("mill", x - .6, z - d - .1, swing=1.0)
        for k in range(4):                                                                      # sawtooth roof
            b.box(x - w + 3 + k * 6, high, z, 5.8, .8, d * 2, (.06, .06, .075), TIN)
            b.box(x - w + 4.5 + k * 6, high + .8, z, 2.8, .9, d * 2, (.06, .06, .075), TIN)
            b.box(x - w + 5.92 + k * 6, high + .85, z, .04, .75, d * 2 - 1, (1.4, .95, .45), SUPPLY)
        for wx in (-9.5, -6.5, 6.5, 9.5):
            b.box(x + wx, 1.7, z - d - .17, 1.7, 1.6, .05, (1.35, .90, .42), SUPPLY)
            b.box(x + wx, 2.46, z - d - .21, 1.8, .07, .04, steel)
            b.box(x + wx, 1.7, z - d - .21, .07, 1.6, .04, steel)
        b.box(x - 9, high, z + 5, 1.5, 7, 1.5, (.20, .11, .09), BOARD)
        self.put("sign_mill", x, z - d - .3, 3.2, 1, .10, sway=FIXED_SOUTH)
        self._wall(x + 4, z + 1, x + w, z + 1, (.17, .16, .15), 0, 3.2)                          # the manager's office
        self._wall(x + 4, z + 1, x + 4, z + d, (.17, .16, .15), 0, 3.2, gap=(z + 4, z + 5.2))
        b.box(x + 8, 3.2, z + 5, 8, .1, 8, (.08, .08, .09))
        self._door("manager", x + 4, z + 4, True, 1.0)
        b.box(x + 3.88, 1.2, z + 3.4, .05, .42, .28, (.10, .11, .12))
        b.box(x + 3.85, 1.48, z + 3.4, .02, .08, .2, (.2, 1.3, .5), SUPPLY)
        for i in range(9):
            b.box(x + 3.85, 1.24 + .07 * (i // 3), z + 3.33 + .07 * (i % 3), .02, .045, .045, (.6, .6, .58))
        self._wall(x - w, z + 1, x - 5, z + 1, (.17, .16, .15), 0, 3.2)                          # stores and power
        self._wall(x - 5, z + 1, x - 5, z + d, (.17, .16, .15), 0, 3.2, gap=(z + 4, z + 5.2))
        b.box(x - 8.5, 3.2, z + 5, 7, .1, 8, (.08, .08, .09))
        b.box(x - 11.4, 0, z + 3.2, .7, 1.9, 3, steel, 0, solid=True)
        b.box(x - 8.5, .012, z + 7, 5, .008, 3, (.10, .14, .17))                                 # it's wet
        b.box(x - 8.5, .7, z + d - .28, 1.5, 1.9, .3, (.28, .30, .30), TIN, solid=True)
        b.box(x - 8.5, 1.35, z + d - .46, .16, .5, .1, (.85, .12, .08))
        b.box(x - 8.9, 2.3, z + d - .45, .12, .12, .04, (.25, 1.5, .35), SUPPLY)
        # the floor: saws, a belt, and what's on it
        for k in range(3):
            mx = x - 7.5 + k * 5.2
            b.box(mx, 0, z - 4.4, 2.6, .95, 1.5, (.16, .20, .17), solid=True)
            b.box(mx, .95, z - 4.4, .08, .75, 1.1, (.55, .57, .6))
            b.box(mx, 1.0, z - 3.75, 2.2, .5, .1, (.55, .40, .08))
        b.box(x - 1.5, 0, z - 1.6, 17, .72, 1.1, (.09, .09, .10), solid=True)
        for k in range(7):
            b.box(x - 8.8 + k * 2.4, .72, z - 1.6 + r.uniform(-.1, .1), 2.0, .13, .5, (.42, .29, .18), ALIVE)
        for px, pz, n in ((x + 9.6, z - 6.4, 7), (x + 9.6, z - 3.2, 5), (x - 10, z - 7, 4)):
            for k in range(n):
                b.box(px, .02 + k * .22, pz, 3.4, .18, 1.5, (.42, .29, .18), ALIVE)
            self.build.walls.append((px - 1.7, px + 1.7, pz - .75, pz + .75, BOTH))
        # clocking in
        b.box(x + 2.2, 1.0, z - d + .26, .46, .6, .22, (.24, .30, .28))
        b.box(x + 2.2, 1.34, z - d + .38, .30, .2, .02, (.95, .95, .75), SUPPLY)
        b.box(x + 2.2, 1.02, z - d + .39, .22, .04, .03, (0, 0, 0))
        b.box(x + 3.4, .8, z - d + .2, 1.3, 1.3, .06, (.13, .10, .08))
        for k in range(20):
            if k != 17:
                b.box(x + 2.9 + .25 * (k % 5), .9 + .3 * (k // 5), z - d + .25, .17, .22, .02, (.72, .66, .48))
        # the office
        b.box(x + 9, 0, z + 5.6, 2.2, .78, 1.1, (.24, .15, .10), BOARD, solid=True)
        b.box(x + 8.6, .78, z + 5.5, .3, .01, .4, (.85, .84, .78))
        b.box(x + 9, .1, z + 7.05, .7, .45, .6, (.07, .07, .08), CLOTH, solid=True)
        b.box(x + 9, .55, z + 7.4, .7, .85, .12, (.07, .07, .08), CLOTH)
        self.put("manager", x + 9, z + 7.0, .40, 1, .05)
        self.put("sign_mill", x + 9, z + d - .25, 2.0, .5, .08, NOW, FIXED_SOUTH)
        self.put("nightshade", *FLOWER, 0, 1, .55, sway=.02)
        self.lamp("exit", x, 2.7, z - d + 1.4, 9, (1.1, .16, .10))
        self.lamp("yard", x - 5, 5.0, z - d - 4, 17, (1.7, 1.15, .55), False)
        b.box(x - 5, 0, z - d - 4, .16, 5.3, .16, steel, solid=True)
        b.box(x - 5, 5.2, z - d - 4, .7, .1, .3, (1.8, 1.3, .7), SUPPLY)
        for k, (lx, lz) in enumerate(((-7, -4), (1, -4), (8, -4), (-8.5, 5), (8.5, 5))):
            low = 2.9 if lz > 0 else 4.9
            self.lamp(f"mill{k}", x + lx, low, z + lz, 13 if lz < 0 else 9, (2.3, 2.05, 1.4), False)
            b.box(x + lx, low + .2, z + lz, 1.8, .06, .22, (1.6, 1.5, 1.15), SUPPLY)

    def _cabin(self):
        b, (x, z) = self.build, CABIN
        log, dark = (.20, .135, .09), (.09, .065, .05)
        x0, x1, z0, z1, mid = x - 5, x + 5, z - 3.5, z + 3.5, x - 1.5
        self._room(x0, x1, z0, z1, (.15, .10, .07), 2.7)
        self._wall(x0, z0, x1, z0, log, BOARD, 2.7, gap=(x + 1, x + 2.2), thick=.22)
        self._wall(x0, z1, x1, z1, log, BOARD, 2.7, thick=.22)
        self._wall(x0, z0, x0, z1, log, BOARD, 2.7, thick=.22)
        self._wall(x1, z0, x1, z1, log, BOARD, 2.7, thick=.22)
        self._wall(mid, z0, mid, z1, log, BOARD, 2.7, gap=(z + .6, z + 1.8))
        self._door("cabin", x + 1, z0, swing=-1.0)
        self._door("back", mid, z + .6, True, 1.0)
        b.box(x, 2.8, z, 11.2, .2, 8.2, dark, TIN)
        b.box(x, 3.0, z, 8.5, .7, 5.6, dark, TIN)
        b.box(x, 3.7, z, 5.5, .6, 3, dark, TIN)
        b.box(x1 - .13, .95, z + .1, .03, 1.05, 1.2, (.10, .16, .24), GLOW)                      # the window
        b.box(x1 + .13, .95, z + .1, .03, 1.05, 1.2, (1.3, .70, .24), GLOW)
        for q in (-.6, 0, .6):
            b.box(x1 - .16, .95, z + .1 + q, .05, 1.05, .06, dark)
        b.box(x1 - .16, 1.45, z + .1, .05, .06, 1.2, dark)
        tx, tz = x + 1.6, z - .1
        b.box(tx, .70, tz, 1.5, .07, 1.0, (.24, .16, .10), BOARD, solid=True)
        for px in (-.65, .65):
            for pz in (-.4, .4):
                b.box(tx + px, 0, tz + pz, .08, .7, .08, dark)
        for px in (-1.45, 1.45):
            b.box(tx + px, 0, tz, .5, .45, .5, dark, BOARD)
        for px in (-.42, .42):                                                                  # two places, laid
            b.box(tx + px, .77, tz, .30, .06, .30, (.36, .34, .30))
            b.box(tx + px, .825, tz, .22, .012, .22, (.13, .03, .20))
            b.box(tx + px, .775, tz + .24, .03, .012, .2, (.6, .6, .62))
        b.box(tx, 1.95, tz, .34, .12, .34, (.10, .09, .07))
        b.box(tx, 1.90, tz, .12, .05, .12, (2.0, 1.3, .5), GLOW)
        b.box(tx, 2.07, tz, .02, .65, .02, dark)
        b.box(x + 4.3, 0, z + 2.8, 1.0, .35, .9, (.16, .13, .10), BOARD, solid=True)            # a heap of things
        b.box(x + 4.0, .35, z + 2.7, .24, .24, .24, (.8, .76, .68))
        b.box(x + 4.5, .35, z + 2.9, .5, .16, .5, (.50, .40, .24))
        self.put("tally", x - .3, z0 + .14, 1.05, 1, .10, sway=FIXED)
        b.box(x0 + .8, 0, z - 2.6, 1.0, .85, 1.4, (.24, .25, .26), TIN, solid=True)             # the sink
        b.box(x0 + .8, .85, z - 2.6, .8, .02, 1.2, (.05, .01, .08))
        for hx, hz in ((x0 + 1.0, z + .2), (x0 + 2.4, z - 1.4), (x0 + 1.2, z + 2.3), (x0 + 2.5, z + 2.6)):
            self.put("hung", hx, hz, 1.02, 1, .02)
        self.lamp("cabin", tx, 1.8, tz, 7.5, (2.4, 1.4, .55))
        self.lamp("sink", x0 + 1.6, 1.9, z - 1, 4.2, (.32, .46, .72))
        self.lamp("then", x, 2.2, z, 40, (1.5, .55, .75))

    # --- the woods ---

    def _trees(self):
        r = self.random
        x0, x1, z0, z1 = BOUNDS if self.side == 1 else BOUNDS_TWO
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
        if self.side == 1:
            self.put("sign_trail", 9.4, -8.6)

    # --- bumping into things ---

    def free(self, x, z, channel_layer=NOW, radius=.28):
        for door in self.doors.values():
            a, b, c, d = door.wall
            if door.open < .55 and a - radius < x < b + radius and c - radius < z < d + radius:
                return False
        for a, b, c, d, layer in self.build.walls:
            if layer in (BOTH, channel_layer) and a - radius < x < b + radius and c - radius < z < d + radius:
                return False
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for tx, tz, size in self.trunks.get((int(x // 4) + i, int(z // 4) + j), ()):
                    if (tx - x) ** 2 + (tz - z) ** 2 < (size + radius) ** 2:
                        return False
        return True
