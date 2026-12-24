"""Plays the first tape from the bus and back to it, without opening a window.
Run: python -m unittest discover tests"""

import math
import os
import sys
import tempfile
import unittest
from pathlib import Path

os.environ["XDG_DATA_HOME"] = os.environ["APPDATA"] = tempfile.mkdtemp()
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tape import story                                  # noqa: E402
from tape.game import CAP_AT, CH_97, HIDING, Game       # noqa: E402
from tape.world import PATHS, World                     # noqa: E402

STEP = .033
SHOP_WAY = [(46, -104), (56, -98), (59.4, -98), (59.4, -101.5)]


class Silence:
    def __getattr__(self, name):
        return lambda *a, **k: None


class Player:
    """Walks, looks and presses E."""

    def __init__(self):
        self.world = World()
        self.game = Game(self.world, Silence())
        self.heard = []

    def wait(self, seconds):
        for _ in range(int(seconds / STEP)):
            self.game.update(STEP, (0, 0), False)

    def face(self, x, z, y=1.2):
        g = self.game
        g.yaw = math.atan2(x - g.x, -(z - g.z))
        g.pitch = math.atan2(y - 1.62, max(.3, math.hypot(x - g.x, z - g.z)))

    def go(self, *points):
        g = self.game
        for x, z in points:
            spent = 0
            while math.hypot(x - g.x, z - g.z) > .7:
                if g.rewinding is not None:
                    return False
                self.face(x, z)
                was = g.x, g.z
                g.update(STEP, (0, 1), True)
                if math.hypot(g.x - was[0], g.z - was[1]) < .02:
                    g.update(STEP, (1 if int(spent) % 2 else -1, .3), True)
                spent += STEP
                assert spent < 60, f"stuck at {g.x:.1f}, {g.z:.1f} on the way to {x}, {z}"
        return True

    def talk(self, *picks):
        g, picks = self.game, list(picks)
        for _ in range(90):
            if not g.talk:
                return
            if g.choices:
                g.pick = picks.pop(0) if picks else len(g.choices) - 1
            elif g.line:
                self.heard.append(g.line)
                g.shown = 999
            g.press_on()
        raise AssertionError("a conversation never ends")

    def use(self, name, *picks):
        spot = next(s for s in self.game.spots if s.name == name)
        self.face(spot.at[0], spot.at[2], spot.at[1])
        aimed = self.game.aimed()
        assert aimed and aimed.name == name, f"can't use {name} from {self.game.x:.1f}, {self.game.z:.1f}"
        self.game.use()
        self.talk(*picks)

    def watch(self, x, z):
        g = self.game
        self.face(x, z, 1)
        g.channel, g.watching = CH_97, True
        self.wait(1.2)
        self.talk()
        g.watching = False
        self.wait(.4)


class FirstTape(unittest.TestCase):
    def test_from_the_bus_and_back(self):
        p = Player()
        g = p.game
        p.talk()
        g.x = 999.0
        p.use("girl", 0, 1, 2, 3)
        g.x = 996.6
        p.use("tape")
        g.x = 1004
        p.use("driver")
        g.x = 1000.4
        p.use("player")
        p.wait(12)
        p.talk()
        p.wait(2)
        self.assertEqual(g.stage, "road")
        p.go((1.2, -4.6))
        p.use("tv")
        p.wait(26)
        self.assertIsNone(g.bus_at)
        p.go((7, -5.5), *p.world.paths[0])
        for step, at in enumerate(((26, -86), (46, -100), (50, -86), (36, -108))):
            p.go(at)
            p.watch(*HIDING[step])
            self.assertEqual(g.flags["lily_seen"], step + 1)
        p.go((35, -115))
        p.use("mitten")
        p.go(*SHOP_WAY, (62.3, -102))
        p.use("fuse")
        p.go((59.4, -101.5), (59.4, -98), (44, -94), (24, -82), (21.5, -76.5))
        p.use("generator")
        p.watch(*CAP_AT)
        p.go((18.5, -86))
        p.use("cap")
        self.assertEqual(g.names(), ["lily", "philip"])
        self.assertIsNotNone(g.thing)
        self.assertTrue(p.go((18, -98), *p.world.paths[2][::-1], *p.world.paths[1][::-1], (7, -10), (.6, -4.6)),
                        "the way past the campfire should be safe if you run")
        p.use("bench")
        p.wait(11)
        p.go((4.05, -2.6))
        p.use("board")
        for _ in range(4):
            p.wait(9)
            p.talk()
        self.assertTrue(g.ended)
        self.assertIn("Six.", p.heard)

    def test_being_caught_rewinds_and_loses_nothing(self):
        p = Player()
        g = p.game
        p.talk()
        g._outside()
        g.flags.update(has_tv=True, lily=True)
        p.wait(1)
        g.x, g.z = 15, -54
        g.thing = [15, -50, 0]
        p.wait(3)
        self.assertEqual(g.takes, 2)
        p.wait(3)
        self.assertIsNone(g.rewinding)
        self.assertEqual(g.names(), ["lily"])
        self.assertLess(math.hypot(g.x - 4, g.z + 5), 9)

    def test_it_will_not_come_into_the_light(self):
        p = Player()
        g = p.game
        p.talk()
        g._outside()
        g.x, g.z = 3.5, -4.5
        g.thing = [4, -30, 0]
        p.wait(40)
        self.assertEqual(g.takes, 1)

    def test_a_kept_place_comes_back(self):
        p = Player()
        p.talk()
        p.game._outside()
        p.game.flags.update(has_tv=True, power=True, lily=True)
        p.wait(1)
        p.game.save()
        again = Game(World(), Silence())
        again.load(Game.saved())
        self.assertEqual(again.names(), ["lily"])
        self.assertTrue(again.world.lamps["fair0"][5])

    def test_every_way_is_clear(self):
        world = World()
        for path in PATHS:
            for x, z in path:
                self.assertTrue(world.free(x, z), (x, z))

    def test_nobody_names_the_stranger(self):
        """The surprise about the stranger is kept for later tapes."""
        words = Path(story.__file__).read_text().lower()
        for name in ("margaret", "maggie", "glover", "journalist", "researcher"):
            self.assertNotIn(name, words)


if __name__ == "__main__":
    unittest.main()
