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

from tape import story, story_two                                  # noqa: E402
from tape.game import CAP_AT, CH_07, CH_97, HIDING, Game       # noqa: E402
from tape.side_two import CAROL, DAVE, MARY, SideTwo    # noqa: E402
from tape.world import PATHS, PATHS_TWO, World                     # noqa: E402

STEP = .033
SHOP_WAY = [(46, -104), (56, -98), (59.4, -98), (59.4, -101.5)]


class Silence:
    def __getattr__(self, name):
        return lambda *a, **k: None


class Player:
    """Walks, looks and presses E."""

    def __init__(self, side=1):
        self.world = World(side)
        self.game = (Game if side == 1 else SideTwo)(self.world, Silence())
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
                if g.talk:
                    return True         # somebody has started talking
                assert spent < 60, f"stuck at {g.x:.1f}, {g.z:.1f} on the way to {x}, {z}"
        return True

    def talk(self, *picks):
        g, picks = self.game, list(picks)
        for _ in range(90):
            if not g.talk:
                return
            if g.asking:
                g.code = picks.pop(0)
            elif g.choices:
                wanted = picks.pop(0) if picks else len(g.choices) - 1
                if isinstance(wanted, str):
                    wanted = next(i for i, c in enumerate(g.choices) if wanted in c)
                g.pick = wanted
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

    def watch(self, x, z, channel=CH_97):
        g = self.game
        self.face(x, z, 1)
        g.channel, g.watching = channel, True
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
        for side, paths in ((1, PATHS), (2, PATHS_TWO)):
            world = World(side)
            for path in paths:
                for x, z in path:
                    self.assertTrue(world.free(x, z), (side, x, z))

    def test_nobody_names_the_stranger(self):
        """The surprise about the stranger is kept for later tapes."""
        words = "".join(Path(m.__file__).read_text().lower() for m in (story, story_two))
        for name in ("margaret", "maggie", "glover", "journalist", "researcher"):
            self.assertNotIn(name, words)


class SecondSide(unittest.TestCase):
    def start(self):
        p = Player(2)
        p.talk()
        p.game._outside()
        p.wait(1)
        p.game.queue.clear()
        p.game.bus_at = None
        p.next_stranger = 9999
        return p

    def visit(self, p, truthful=True):
        """Goes calling on Ms. Ravenlock, with good manners."""
        g = p.game
        g.x, g.z = -50, 74.5
        p.use("knock", "nightshade")
        self.assertEqual(g.visit, "hall")
        p.wait(4)
        p.go((-50, 80.6))
        p.wait(1)
        p.talk("If I may, I do not")
        p.wait(3)
        p.go((-50, 84.6), (-52.6, 84.6))
        p.wait(2)
        p.talk("quietly")
        self.assertEqual(g.visit, "waiting")
        if truthful:
            for step, at in enumerate(((-52.8, 84.8), (-50, 83.2), (-50, 85.6))):
                p.go(at)
                p.watch(*MARY[step], channel=CH_07)
                self.assertEqual(g.flags["mary_seen"], step + 1)
        p.go((-50, 84.6), (-52.6, 84.6), (-52.8, 86.6))
        p.use("chair", "Don't eat", "imprudent")
        self.assertEqual(g.visit, "leaving")
        p.wait(8)
        p.go((-52.6, 84.6), (-50, 84.6), (-50, 81.6))
        p.wait(.3)
        p.talk("Take it", "Mary Heart" if truthful else "hand them back")

    def test_from_the_bus_and_back(self):
        p = Player(2)
        g = p.game
        p.talk()
        g.x = 999.0
        p.use("girl", 0)
        g.x = 1004
        p.use("driver", "Get off")
        p.wait(2)
        self.assertEqual(g.stage, "road")
        p.wait(4)
        p.go((4, 4), *p.world.paths[0], *p.world.paths[1][:-2])
        p.go((44.5, 58.5))
        p.use("flower")
        # the factory
        p.go((57, 63), (58, 67.5))
        p.use("mill_door")
        p.wait(1.5)
        p.go((58, 71.5), (60.8, 71.4))
        p.use("rack")
        p.go((58, 73), (48, 73), (47, 78.9), (52, 79), (54.4, 83.6), (51.5, 83.6))
        p.go((48.6, 82.4))
        p.use("gloves")
        p.go((49.6, 85.6))
        p.use("switch", 0)
        self.assertEqual(g.supply(), 1)
        p.go((51.4, 83.6), (54.4, 83.6), (59.6, 83.2))
        p.watch(*CAROL)
        self.assertTrue(g.flags["carol_seen"])
        p.use("keypad", "1849562")
        p.wait(1.5)
        p.go((61, 83.6), (64.6, 83.6), (66.8, 83.4))
        p.use("manager")
        p.use("card")
        p.go((64.6, 83.6), (60.6, 83.6), (54.4, 82), (53.6, 78.9), (47, 78.9), (48, 73), (58, 73), (60.2, 72))
        p.use("clock")
        self.assertIn("carol", g.names())
        p.wait(3)
        self.assertEqual(g.supply(), 0)
        g.thing = None
        # the house
        p.go((58, 72), (58, 67))
        self.visit(p)
        self.assertIn("mary", g.names())
        g.thing = None
        p.go((-49.6, 78.2), (-50, 75))
        p.wait(1)
        self.assertEqual(g.visit, "out")
        # the cabin
        g.x, g.z = 3.5, 110.6
        for _ in range(60):
            if g.talk:
                break
            g.update(STEP, (0, 0), False)
        p.go((5, 112.5)) if not g.talk else None
        p.talk()
        p.wait(2)
        self.assertEqual(g.cabin, "table")
        p.talk("Eat the slop", "Thank you")
        self.assertEqual(g.cabin, "alone")
        p.watch(*DAVE)
        self.assertTrue(g.flags["dave_seen"])
        p.go((7.8, 118.6))
        p.use("whistle")
        self.assertEqual(g.cabin, "harvest")
        p.go((8.9, 120.4))
        for _ in range(6):
            p.use("window")
            p.wait(.3)
        self.assertEqual(g.cabin, "done")
        self.assertEqual(len(g.names()), 3)
        g.thing = None
        g.x, g.z = 1.5, 3
        p.go((.4, -4.9))
        p.use("bench")
        p.wait(11)
        p.go((4.05, -2.6))
        p.use("board")
        for _ in range(4):
            p.wait(6)
            p.talk(0)
        self.assertTrue(g.ended)

    def test_looking_at_her_rewinds(self):
        p = self.start()
        p.game.flags["has_flower"] = True
        self.visit(p)
        h = p.game.host
        for _ in range(60):
            p.face(h["x"], h["z"], 1.5)
            p.game.update(STEP, (0, 0), False)
        self.assertEqual(p.game.takes, 2)
        p.wait(4)
        self.assertIsNone(p.game.visit)
        self.assertIn("mary", p.game.names())       # what she gave you stays given

    def test_handing_the_glasses_back_lets_you_try_again(self):
        p = self.start()
        p.game.flags["has_flower"] = True
        self.visit(p, truthful=False)
        self.assertEqual(p.game.names(), [])
        p.go((-49.6, 78.2), (-50, 75))
        p.wait(2)
        p.use("knock")
        self.assertEqual(p.game.visit, "hall")

    def test_bad_manners(self):
        for picks in (["Do nothing"], ["television"]):
            p = self.start()
            p.game.x, p.game.z = -50, 74.5
            p.use("knock", *picks)
            self.assertEqual(p.game.takes, 2)
            p.wait(4)
            p.use("knock", *picks)                  # she's back at the door as if nothing happened
            self.assertEqual(p.game.takes, 3)

    def test_staying_for_harvest(self):
        p = self.start()
        g = p.game
        g.flags.update(fed=True, dave_seen=True)
        g._wake_at_table()
        p.talk()
        p.go((7.8, 118.6))
        p.use("whistle")
        p.wait(24)
        self.assertGreaterEqual(g.takes, 2)
        self.assertIn("dave", g.names())
        while g.rewinding is not None:
            p.wait(.2)
        p.go((8.9, 120.4))
        for _ in range(6):
            p.use("window")
        self.assertEqual(g.cabin, "done")

    def test_the_wet_floor(self):
        p = self.start()
        p.game.flags["unlocked"] = True
        p.game.x, p.game.z = 49.6, 85.6
        p.use("switch", 0)
        self.assertEqual(p.game.takes, 2)
        self.assertEqual(p.game.supply(), 0)

    def test_a_kept_place_comes_back(self):
        p = self.start()
        p.game.flags.update(has_flower=True, unlocked=True, carol=True)
        p.game.save()
        again = SideTwo(World(2), Silence())
        again.load(Game.saved())
        self.assertEqual(again.names(), ["carol"])
        self.assertEqual(again.world.doors["mill"].want, 1)


if __name__ == "__main__":
    unittest.main()
