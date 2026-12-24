"""Side two: Ms. Ravenlock's house, the factory, and the cabin."""

import math

from . import story_two as story
from .game import CH_07, CH_44, CH_97, CH_NOW, Game, Spot
from .world import BUS, CABIN, FLOWER, HOUSE, MILL

HX, HZ = HOUSE
MX, MZ = MILL
CX, CZ = CABIN
MARY = [(HX - 5.7, HZ + 2.4), (HX - .3, HZ + 3.0), (HX, HZ + 5.2)]
CAROL = (MX + 3.3, MZ + 4.6)
DAVE = (CX + .1, CZ - 1.7)
SEAT = (CX + 3.0, CZ - .1)
PUSHES = 6                      # how many shoves the cabin window takes


class SideTwo(Game):
    SIDE = 2
    PEOPLE = (("mary", "MARY HEART"), ("dave", "DAVE PETERS"), ("carol", "CAROL McCLAIN"))
    WAY = 1                     # the woods are to the south

    def words(self):
        return story

    def open(self):
        self.flags.update(has_tv=True, has_foil=True, has_tape=True)
        self.aboard = [("lily", -1.9, .82, .02, .78), ("philip", -3.45, -.82, -.28, .9)]
        self.host = None                # Ms. Ravenlock: {x, z, way: [...], bare, look}
        self.visit = None               # door, hall, study, waiting, tea, leaving, out
        self.cabin = None               # table, alone, harvest, done
        self.figure = None              # the figure in the cabin: [x, z]
        self.pushes = 0
        self.stared = 0.0
        self.taunt_at = 0.0
        self.screen = "blue"
        self.say(story.wake)

    # --- what can be used ---

    def _spots(self):
        s, bx, bz = story, BUS[0], BUS[1]
        talk = lambda c: lambda g: g.say(c)
        out = lambda g: g.stage == "road"
        bus = lambda g: g.at("bus")
        lacks = lambda flag, *needs: (lambda g: out(g) and not g.flags.get(flag) and all(g.flags.get(n) for n in needs))
        alone = lambda g: g.cabin in ("alone", "harvest")
        return self.shared_spots() + [
            Spot("girl", bx - .35, 1.05, bz - .85, "TALK", talk(s.girl_talk), bus, 2.0),
            Spot("lily", bx - 1.9, 1.0, bz + .82, "TALK", talk(s.lily), bus, 2.0),
            Spot("philip", bx - 3.45, 1.1, bz - .82, "TALK", talk(s.philip), bus, 2.0),
            Spot("flower", FLOWER[0], .35, FLOWER[1], "PICK IT", talk(s.flower), lacks("has_flower"), 3.4),
            # the house
            Spot("rules", HX + 1.25, 1.5, HZ - 6.3, "READ", talk(s.rules), out, 3.0),
            Spot("knock", HX, 1.3, HZ - 6.1, "KNOCK", SideTwo.knock, lambda g: out(g) and g.visit in (None, "out") and g.z < HZ - 6, 3.6),
            Spot("chair", HX - 4.1, .5, HZ + 4.3, "SIT DOWN", SideTwo.sit, lambda g: g.visit == "waiting", 3.6),
            Spot("bedroom", HX + 1.6, 1.2, HZ - 1.4, "OPEN", talk(s.bedroom), lambda g: g.visit in ("waiting", "leaving", "hall"), 2.2),
            Spot("basement", HX, 1.4, HZ + 5.8, "LISTEN", talk(s.basement), lambda g: g.visit == "waiting", 2.6),
            # the factory
            Spot("mill_door", MX, 1.2, MZ - 9.1, "UNLOCK IT", talk(s.mill_door), lacks("unlocked"), 3.6),
            Spot("planks", MX + 9.6, 1.0, MZ - 5.6, "TOUCH", talk(s.planks), out, 3.0),
            Spot("gloves", MX - 11.2, 1.4, MZ + 3.0, "TAKE", talk(s.gloves), lacks("has_gloves"), 3.0),
            Spot("switch", MX - 8.5, 1.6, MZ + 8.5, "USE", talk(s.switch), out, 3.0),
            Spot("rack", MX + 3.4, 1.4, MZ - 8.7, "READ", talk(s.rack), out, 2.8),
            Spot("clock", MX + 2.2, 1.3, MZ - 8.6, "USE", talk(s.clock), lambda g: out(g) and not g.flags.get("carol"), 2.8),
            Spot("keypad", MX + 3.85, 1.4, MZ + 3.4, "USE THE KEYPAD", talk(s.keypad), lacks("office"), 3.3),
            Spot("manager", MX + 9, 1.1, MZ + 7.0, "LOOK", talk(s.manager), lacks("nothing", "office"), 3.2, wide=.95),
            Spot("letter", MX + 8.6, .8, MZ + 5.5, "READ", talk(s.letter), lacks("nothing", "office"), 2.4),
            Spot("card", MX + 9.6, .85, MZ + 5.5, "TAKE", talk(s.card), lacks("has_card", "office"), 2.6),
            # the cabin
            Spot("cabin_door", CX + 1.6, 1.2, CZ - 3.4, "OPEN", talk(s.cabin_door), alone, 2.4),
            Spot("places", CX + 1.18, .85, CZ - .1, "LOOK", talk(s.places), lambda g: g.cabin == "alone", 2.2),
            Spot("tally", CX - .3, 1.4, CZ - 3.3, "LOOK", talk(s.tally), alone, 2.8),
            Spot("back_room", CX - 1.5, 1.2, CZ + 1.2, "OPEN", talk(s.back_room), lambda g: g.cabin == "alone", 2.4),
            Spot("heap", CX + 4.2, .5, CZ + 2.8, "LOOK", talk(s.heap), alone, 2.4),
            Spot("whistle", CX + 2.55, 1.6, CZ - 3.3, "TAKE IT", talk(s.whistle), lambda g: alone(g) and g.flags.get("dave_seen") and not g.flags.get("dave"), 2.8),
            Spot("window", CX + 4.85, 1.4, CZ + .1, "FORCE IT OPEN", SideTwo.push, alone, 2.6),
        ]

    # --- coming and going ---

    def _outside(self):
        super()._outside()
        self.x, self.z, self.yaw = 2.6, 2.2, math.pi
        self.safe = (self.x, self.z, self.yaw)
        self.fog = [.12, .22, .46]
        self.later(5, self.bus_leaves)
        self.later(9, lambda: self.announce("THREE PEOPLE ON THIS SIDE", 5))

    def _home(self):
        super()._home()
        self.x = BUS[0] + 1.3
        self.aboard = [("lily", -1.9, .82, .02, .78), ("philip", -3.45, -.82, -.28, .9), ("mary", .9, .84, -.25, .9),
                       ("dave", -.35, .84, -.28, .9), ("carol", -1.9, -.84, -.26, .9)]
        self.queue.clear()
        self.audio.music("midnight_bus", .55)
        self.later(3.5, lambda: self.say(story.girl_story, then=self._finish))

    def girl_leaves(self):
        self.flags["girl_gone"] = True
        self.audio.play("bus_brakes", .7)
        self.static = max(self.static, .5)

    def _edges(self):
        if abs(self.x) > 108:
            self.x = -math.copysign(104, self.x)
            self.static = .9
            self.announce("YOU HAVE BEEN HERE BEFORE", 4)
        self.z = max(self.z, -5.6)
        if self.z > 138:
            self.z, self.x = 14, 3
            self.static = .9
            self.announce("YOU HAVE BEEN HERE BEFORE", 4)

    def kept(self, who):
        """Every time you're given something back, it moves to where you have to go next."""
        self.wake_thing()

    def wake_thing(self):
        a = math.atan2(2 - self.x, self.z - 4)
        self.thing = [self.x + math.sin(a) * 34, self.z - math.cos(a) * 34, 0.0]
        self._chase()

    def _chase(self):
        self.audio.play("wood_creak", .9)
        self.later(2.2, lambda: self.audio.music("chase", .42))
        if len(self.names()) == 3:
            self.later(4, lambda: self.announce("GET BACK TO THE STOP", 6))

    def loaded(self):
        for flag, door in (("unlocked", "mill"), ("office", "manager")):
            if self.flags.get(flag):
                self.world.doors[door].want = 1.0
        if self.flags.get("supply"):
            self._supply(True)
        self.flags["fading"] = None
        self.host = self.visit = self.cabin = None
        self.queue.clear()
        if self.names():
            self.wake_thing()

    # --- Ms. Ravenlock ---

    def knock(self):
        self.say(story.knock_done if self.flags.get("mary") else story.knock)

    def _go(self, *points):
        self.host["way"] = list(points)

    def open_front(self):
        self.world.doors["front"].want = 1.0
        self.host = {"x": HX + .1, "z": HZ - 4.9, "way": [], "bare": False}
        self.visit = "door"
        self.audio.play("backroom_door", .5)

    def welcome(self):
        self.visit = "hall"
        self._go((HX, HZ - 1.0))
        self.safe = (HX, HZ - 8.2, math.pi)

    def to_study(self):
        self.visit = "study"
        self.world.doors["study"].want = 1.0
        self._go((HX, HZ + .6), (HX - 3.0, HZ + .6), (HX - 4.4, HZ - .6))

    def host_away(self):
        self.visit = "waiting"
        self.host = None
        self.world.doors["front"].want = 0.0
        self.audio.play("step1", .4)

    def tune_in(self):
        if not self.flags.get("ch7"):
            self.flags["ch7"] = True
            self.announce("+ CHANNEL 07", 6)
            self.audio.play("found", .6)
            self.hints = ["HOLD RIGHT MOUSE (OR TAB)  WATCH", "SIT DOWN WHEN YOU'RE READY"]

    def sit(self):
        self.x, self.z, self.yaw, self.pitch = HX - 4.1, HZ + 3.55, 0.0, 0.0
        self.visit, self.seated, self.watching = "tea", True, False
        self.say(story.sit)

    def host_back(self):
        self.host = {"x": HX - 4.1, "z": HZ + 1.55, "way": [], "bare": False, "sits": True}

    def to_door(self):
        self.visit, self.seated = "leaving", False
        self.host["sits"] = False
        self.x, self.z = HX - 3.1, HZ + 3.3
        self._go((HX - 3.0, HZ + .6), (HX, HZ + .6), (HX - .75, HZ - 4.6))

    def shown_out(self):
        self.visit = "goodbye"
        self.world.doors["front"].want = 1.0

    def uncovered(self):
        self.host["bare"] = True
        self.shown_out()
        self.taunt_at = self.time + 2.5
        self.announce("DO NOT LOOK AT HER", 5)
        self.hints = []

    def stabbed(self, why):
        self.static = 1.0
        self.caught(why)

    def _house(self, dt):
        h = self.host
        if h and h["way"]:
            tx, tz = h["way"][0]
            far = math.hypot(tx - h["x"], tz - h["z"])
            if far < .1:
                h["way"].pop(0)
            else:
                step = min(far, 1.5 * dt)
                h["x"] += (tx - h["x"]) / far * step
                h["z"] += (tz - h["z"]) / far * step
        if self.talk or not h:
            pass
        elif self.visit == "hall" and self.z > HZ - 5.4 and not h["way"] and math.hypot(self.x - h["x"], self.z - h["z"]) < 3.4:
            self.say(story.hall)
        elif self.visit == "study" and self.x < HX - 1.75 and not h["way"]:
            self.say(story.study)
        elif self.visit == "leaving" and not h["way"] and math.hypot(self.x - h["x"], self.z - h["z"]) < 3.0:
            self.say(story.see_out)
        if self.visit == "goodbye" and self.z < HZ - 7.0:
            self.world.doors["front"].want = 0.0
            self.visit, self.host = "out", None
            self.audio.play("clunk", .6)
        if h and h.get("bare"):
            if self.time > self.taunt_at and not self.talk:
                self.announce('"' + story.TAUNTS[int(self.taunt_at) % len(story.TAUNTS)] + '"', 3.5)
                self.taunt_at = self.time + 5
            if self._sees(h["x"], h["z"], 10, .972, 1.5):
                self.stared += dt
                self.static = max(self.static, min(1, self.stared * 1.3))
                if self.stared > .85:
                    self.stabbed("Never look Ms. Ravenlock in the eyes.")
            else:
                self.stared = max(0, self.stared - dt)

    # --- the factory ---

    def unlock(self, door):
        self.world.doors[door].want = 1.0
        self.audio.play("clunk", .8)
        if door == "mill":
            self.flags["unlocked"] = True
        self.save()

    def _supply(self, on):
        self.flags["supply"] = on
        for name, lamp in self.world.lamps.items():
            if name.startswith("mill") or name == "yard":
                lamp[5] = on

    def power_on(self):
        self._supply(True)
        self.audio.play("clunk")
        self.save()

    def shocked(self, why):
        self.audio.play("static", .8)
        self.static = 1.0
        self.caught(why)

    def clock_out(self):
        self.audio.play("clunk", 1)
        self.keep("carol", "CAROL McCLAIN")
        self.later(2.6, self._lights_out)

    def _lights_out(self):
        self._supply(False)
        self.audio.play("clunk", .9)
        self.announce("EVERYTHING STOPS HUMMING AT ONCE", 4)

    def supply(self):
        return 1.0 if self.flags.get("supply") else 0.0

    # --- the cabin ---

    def _wake_at_table(self):
        self.flags["fading"] = None
        self.fade = 1.0
        self.x, self.z, self.yaw, self.pitch = SEAT[0], SEAT[1], -math.pi / 2, -.06
        self.seated, self.light = True, False
        self.world.doors["cabin"].want = self.world.doors["back"].want = 0.0
        self.safe = (self.x, self.z, self.yaw)
        if self.flags.get("fed"):
            self.left_alone()
            self.say(story.meal_again)
        else:
            self.cabin = "table"
            self.figure = [CX + .12, CZ - .1]
            self.say(story.meal)

    def left_alone(self):
        self.flags["fed"] = True
        self.cabin = "alone"
        self.figure = [CX - 3.4, CZ - 2.4]
        self.seated = False
        self.x, self.z = SEAT[0] + .1, SEAT[1] + 1.1
        self.pushes = 0
        self.audio.play("backroom_door", .35)

    def harvest(self):
        self.cabin = "harvest"
        self.flags["harvest"] = self.time
        self.audio.play("suspense", .8)

    def push(self):
        self.pushes += 1
        self.shake = max(self.shake, .7)
        self.audio.play("wood_creak", .8)
        if self.pushes == 1 and self.cabin == "alone":
            self.say(story.window)
        elif self.pushes >= PUSHES:
            self.cabin = "done" if self.flags.get("dave") else None
            self.x, self.z, self.yaw = CX + 7.6, CZ + .1, math.pi / 2
            self.figure = [CX + 4.3, CZ + .1]
            self.static = 1.0
            self.audio.play("thump", 1)
            self.safe = (self.x, self.z, self.yaw)
            self.flags["cabin_rest"] = self.time + 25
            self.say(story.climbed_out)
            self.save()

    def _shack(self, dt):
        if self.cabin is None and not self.flags.get("dave") and not self.talk and self.time > self.flags.get("cabin_rest", 0):
            if math.hypot(self.x - (CX + 1), self.z - (CZ - 5)) < 5.5:
                self.figure = [self.x + math.sin(self.yaw) * 1.9, self.z - math.cos(self.yaw) * 1.9]
                self.thing = None
                self.say(story.struck, then=self._knocked_out)
        if self.cabin == "harvest" and self.rewinding is None:
            t = self.time - self.flags["harvest"]
            if t > 4 and self.world.doors["back"].want == 0:
                self.world.doors["back"].want = 1.0
                self.audio.play("backroom_door", .8)
                self.announce('"I will now prepare you for harvest."', 5)
            if t > 6 and not self.talk:
                f = self.figure
                goal = (CX - 1.2, CZ + 1.2) if f[0] < CX - 1.3 else (self.x, self.z)
                far = math.hypot(goal[0] - f[0], goal[1] - f[1])
                step = min(far, 1.15 * dt)
                f[0] += (goal[0] - f[0]) / max(far, .01) * step
                f[1] += (goal[1] - f[1]) / max(far, .01) * step
                near = math.hypot(self.x - f[0], self.z - f[1])
                self.static = max(self.static, .8 * max(0, 1 - near / 4))
                if near < .95:
                    self.caught("The window sticks. Lean on it.")

    def _knocked_out(self):
        self.audio.play("thump", 1)
        self.static = 1.0
        self.fade_to(self._wake_at_table, 1.4)

    # --- every moment ---

    def happen(self, dt):
        if self.stage != "road":
            return
        self._house(dt)
        self._shack(dt)
        if self.cabin in ("table", "alone", "harvest"):
            self.thing = None

    def _rewound(self):
        """A rewind puts the rooms back the way they were, too."""
        super()._rewound()
        self.stared, self.seated = 0.0, False
        if self.cabin in ("table", "alone", "harvest"):
            self.thing = None
            self.audio.hush(.2)
            if self.flags.get("fed"):
                self.world.doors["back"].want = 0.0
                self.left_alone()
                if self.flags.get("dave"):
                    self.harvest()
            else:
                self._wake_at_table()
                self.fade = 0
            return
        if self.visit not in (None, "out"):
            self.visit, self.host = None, None
            for name in ("front", "study"):
                self.world.doors[name].want = self.world.doors[name].open = 0.0
            self.x, self.z, self.yaw = HX, HZ - 8.2, math.pi
        if self.flags.get("supply") is None:
            self._supply(False)

    def _watch_97(self):
        """The people on the other channels."""
        if self.lift < .9 or self.talk:
            return
        f = self.flags
        if self.channel == CH_07 and self.visit == "waiting":
            step = f.get("mary_seen", 0)
            if step < 3 and self._sees(*MARY[step], 9, .94, 1.0):
                self.audio.play("five_notes", .5)
                self.say(story.mary, step, then=lambda: self._saw("mary_seen", step + 1))
        elif self.channel == CH_97:
            if not f.get("carol_seen") and self._sees(*CAROL, 14, .95, 1.1) and self.roofed():
                self.say(story.carol, then=lambda: self._saw("carol_seen", True))
            elif self.cabin == "alone" and not f.get("dave_seen") and self._sees(*DAVE, 7, .92, 1.0):
                self.say(story.dave, then=lambda: self._saw("dave_seen", True))

    def _saw(self, flag, value):
        self.flags[flag] = value
        self.static = max(self.static, .5)
        self.save()

    def _stranger(self, dt):
        if self.cabin is None and not self.roofed():
            super()._stranger(dt)
        else:
            self.stranger = None

    def in_light(self, x=None, z=None, part=.62):
        x, z = self.x if x is None else x, self.z if z is None else z
        rooms = ("hall1", "hall2", "study", "study2", "cabin", "sink", "exit")
        if not self.roofed():
            return any(l[5] and n not in rooms and n != "then" and not n.startswith("mill")
                       and math.hypot(l[0] - x, l[2] - z) < l[3] * part for n, l in self.world.lamps.items())
        return False

    def channels(self):
        return super().channels() + ([CH_07] if self.flags.get("ch7") else [])

    def save(self):
        if self.cabin in ("table", "alone", "harvest"):
            return                      # nobody wants to come back to this
        super().save()

    def sounds(self, levels, near):
        if self.flags.get("supply"):
            levels["generator"] = .45 * near(*MILL, 26)
        if self.roofed():
            levels["forest"] = .14
        if self.roofed() and math.hypot(self.x - MX, self.z - MZ) < 20:
            levels["hum"] = max(levels.get("hum", 0), .30)
        if self.visit == "waiting":
            levels["hum"] = max(levels.get("hum", 0), .30 * near(HX, HZ + 6, 7))
        if self.lift > .5 and self.channel == CH_07:
            levels["crowd"] = .4 if math.hypot(self.x - HX, self.z - HZ) < 16 else 0

    def airs(self, near):
        in_house = self.roofed() and math.hypot(self.x - HX, self.z - HZ) < 12
        in_cabin = self.roofed() and math.hypot(self.x - CX, self.z - CZ) < 9
        return [.10, .17, .42], .034, (
            ([.12, .22, .46], min(1, max(0, (26 - self.z) / 18)), .026),
            ([.30, .085, .17], near(HX, HZ, 14, 40), .032),
            ([.46, .25, .08] if self.flags.get("supply") else [.24, .17, .13], near(MX, MZ, 14, 36), .026),
            ([.10, .30, .20], near(CX, CZ, 10, 32), .040),
            ([.22, .09, .05], 1.0 if in_house else 0, .030), ([.22, .12, .05], 1.0 if in_cabin else 0, .030))

    def things(self, add, out):
        f, t = self.flags, self.time
        for x, y, z in self.world.candles:
            out.append(("light", x, y - .02, z, .34 + .03 * math.sin(t * 13 + x), 1.9, 0, 0, .1))
        if not f.get("has_flower"):
            out.append(("light", FLOWER[0], .0, FLOWER[1], .9, 1.35 + .1 * math.sin(t * 2), 0, 0, .9))
        h = self.host
        if h:
            sway = .03 * math.sin(t * 1.1)
            add("ravenlock_eyes" if h["bare"] else "ravenlock", h["x"] + sway, h["z"], -.42 if h.get("sits") else 0, 1, .10 if not h["bare"] else .22)
        step = f.get("mary_seen", 0)
        if self.visit in ("waiting", "tea") and step < 3:
            out.append(("mary", MARY[step][0], 0, MARY[step][1], .86, .5, 4, 0, .1))
        if h is None and self.visit == "waiting":
            out.append(("ravenlock", HX - 2.6, 0, HZ - 3.4, 1, .5, 4, 0, .1))
        if not f.get("carol_seen"):
            out.append(("carol", CAROL[0], 0, CAROL[1], .86, .55, 2, 0, .1))
        if self.cabin == "alone" and not f.get("dave_seen"):
            out.append(("dave", DAVE[0], 0, DAVE[1], .86, .55, 2, 0, .1))
        if f.get("dave_seen") and not f.get("dave"):
            add("whistle", CX + 2.55, CZ - 3.28, 1.52, 1, .55)
        if not f.get("has_gloves"):
            add("gloves", MX - 11.0, MZ + 2.7, 1.9, 1, .35)
        if f.get("office") and not f.get("has_card"):
            add("card", MX + 9.6, MZ + 5.5, .79, 1, .5)
        if self.figure and self.cabin != None or (self.figure and self.talk):
            x, z = self.figure
            add("stranger", x, z, -.62 if self.cabin == "table" else -.05, 1 if self.cabin is None else .92, .10)
        if self.visit == "waiting" and f.get("mary_seen", 0) >= 3 and self.channel == CH_07:
            out.append(("glasses", HX + .75, 1.0, HZ + 5.1, 1, .6, 4, 0, .1))
