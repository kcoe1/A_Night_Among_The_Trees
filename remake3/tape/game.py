"""The first tape: a bus, a road, a fairground, and something that hates the light."""

import json
import math
import random
from types import SimpleNamespace

from . import story
from .paths import keep_folder
from .world import BUS, FAIR, FIRE, HUM, NOW, SHOP, STOP, THEN

WALK, RUN = 2.7, 4.7
EYE = 1.62
CH_NOW, CH_97, CH_44, CH_07 = 0, 1, 2, 3
HIDING = [(FAIR[0] - 17, FAIR[1] + 2.2), (FAIR[0] + 9.6, FAIR[1] - 18), (FAIR[0] + 13, FAIR[1] + 11.6), (FAIR[0] - 8, FAIR[1] - 25)]
CAP_AT = (FAIR[0] - 25.5, FAIR[1] + 5)


class Spot:
    """Something you can look at and use."""

    def __init__(self, name, x, y, z, label, act, when=lambda g: True, reach=2.4, channel=None, wide=.93):
        self.name, self.at, self.label, self.act = name, (x, y, z), label, act
        self.when, self.reach, self.channel, self.wide = when, reach, channel, wide


class Game:
    """What both sides of the tape share, and all of side one."""
    SIDE = 1
    PEOPLE = (("lily", "LILY TURNER"), ("philip", "PHILIP ANDREWS"))
    WAY = -1            # the woods are to the north

    def __init__(self, world, audio):
        self.world, self.audio = world, audio
        self.random = random.Random()
        self.flags = {}
        self.stage = "bus"              # bus, road, coming, home
        self.x, self.z, self.yaw, self.pitch = BUS[0] - 3.45, BUS[1], math.pi / 2, 0.0
        self.time = 0.0
        self.talk = self.line = self.choices = None
        self.speaker, self.shown, self.pick = "", 0.0, 0
        self.after_talk = None
        self.watching, self.lift, self.channel = False, 0.0, CH_NOW
        self.light, self.battery = False, 1.0
        self.walked = self.shake = self.fade = self.static = 0.0
        self.toast, self.toast_until = "", 0
        self.hints = []
        self.thing = None               # [x, z, stride]
        self.stranger = None            # [x, z, seconds seen]
        self.next_stranger = 40.0
        self.safe = None
        self.rewinding = None           # seconds into a rewind
        self.takes = 1
        self.bus_at = None              # (x, y, z, turn) of the bus on the road
        self.screen = "static"          # what the televisions show
        self.screen_time = 0.0
        self.ended = False
        self.queue = []                 # [(when, what to do)]
        self.fog = [.22, .08, .42]
        self.asking, self.code = None, ""    # a keypad, and what has been typed
        self.seated = False
        self.words_after_rewind = None
        self.aboard = []                # who else is on the bus
        self.open()
        self.spots = self._spots()

    def open(self):
        self.say(story.wake)
        self.hints = list(story.CONTROLS)

    # --- little helpers ---

    def at(self, stage):
        return self.stage == stage

    def names(self):
        return [n for n, _ in self.PEOPLE if self.flags.get(n)]

    def say(self, conversation, *more, then=None):
        self.talk = conversation(self, *more)
        self.after_talk = then
        self._next(None)

    def _next(self, answer):
        try:
            step = self.talk.send(answer)
        except StopIteration:
            self.talk = self.line = self.choices = self.asking = None
            then, self.after_talk = self.after_talk, None
            if then:
                then()
            return
        self.asking, self.code = (step["code"], "") if isinstance(step, dict) else (None, "")
        if self.asking:
            self.choices = self.line = None
            return
        self.choices = step if isinstance(step, list) else None
        self.speaker, words = step if isinstance(step, tuple) else ("", step)
        if not self.choices:
            self.line, self.shown = words, 0.0
        self.pick = 0

    def press_on(self):
        """The player wants the next line."""
        if self.asking:
            self._next(self.code)
        elif self.choices:
            self._next(self.pick)
        elif self.line and self.shown < len(self.line):
            self.shown = len(self.line)
        elif self.talk:
            self._next(None)
        self.audio.play("click", .22)

    def announce(self, words, seconds=4.0):
        self.toast, self.toast_until = words, self.time + seconds

    def take(self, flag, label):
        self.flags[flag] = True
        self.audio.play("found", .7)
        self.announce(f"+ {label}")
        if flag == "has_tv":
            self.hints = ["HOLD RIGHT MOUSE (OR TAB)  WATCH", "SCROLL (OR Q)  CHANGE CHANNEL"]
            self.queue.append((self.time + 5, self.bus_leaves))
        self.save()

    def keep(self, who, name):
        self.flags[who] = True
        self.audio.play("found", .9)
        self.audio.play("five_notes", .4)
        self.announce(f"{name}   {len(self.names())} OF {len(self.PEOPLE)} ON THIS SIDE", 6)
        self.kept(who)
        self.save()

    def kept(self, who):
        if who == "philip" or len(self.names()) == 2:
            self.wake_thing()

    def later(self, seconds, action):
        self.queue.append((self.time + seconds, action))

    # --- what can be used ---

    def shared_spots(self):
        """On the bus, and at the stop."""
        s, bx, bz = self.words(), BUS[0], BUS[1]
        talk = lambda c: lambda g: g.say(c)
        on_bus = lambda g: g.stage in ("bus", "home")
        out = lambda g: g.stage == "road"
        sx, sz = STOP
        return [
            Spot("driver", bx + 5.0, 1.15, bz - .72, "TALK TO THE DRIVER", talk(s.driver_talk), on_bus, 2.6),
            Spot("poster", sx + 2.35, 1.5, sz - .74, "READ", talk(s.poster), out, 3.0),
            Spot("schedule", sx - 1.95, 1.6, sz - .78, "READ", talk(s.schedule), out, 3.0),
            Spot("bench", sx - .4, .7, sz - .45, "WAIT FOR THE BUS", talk(s.bench_wait), lambda g: out(g) and g.flags.get("has_tv"), 3.0),
            Spot("board", 4.05, 1.4, -1.3, "GET ON", Game.board, lambda g: g.at("coming") and g.bus_at and g.bus_at[0] == 0, 3.4, wide=.7),
        ]

    def words(self):
        """The module with this side's writing in it."""
        return story

    def _spots(self):
        s, bx, bz = story, BUS[0], BUS[1]
        talk = lambda c: lambda g: g.say(c)
        on_bus = lambda g: g.stage in ("bus", "home")
        out = lambda g: g.stage == "road"
        tv = lambda flag: (lambda g: out(g) and not g.flags.get(flag))
        sx, sz = STOP
        return self.shared_spots() + [
            Spot("tape", bx - 3.4, .62, bz + .84, "TAKE THE TAPE", talk(s.tape_box), lambda g: g.at("bus") and not g.flags.get("has_tape")),
            Spot("girl", bx - .35, 1.05, bz - .85, "TALK", talk(s.girl_talk), on_bus, 2.0),
            Spot("player", bx + 2.05, 1.6, bz, "PLAY THE TAPE", Game.play_tape, lambda g: g.at("bus") and g.flags.get("has_tape") and not g.flags.get("played"), 2.3),
            Spot("empty", bx + 2.05, 1.6, bz, "LOOK", talk(s.player_empty), lambda g: g.at("bus") and not g.flags.get("has_tape"), 2.3),
            Spot("window", bx - 3.4, 1.25, bz - 1.3, "LOOK OUT", talk(s.window), lambda g: g.at("bus"), 1.8),
            Spot("tv", sx + .9, .62, sz - .42, "PICK IT UP", talk(s.handheld), tv("has_tv"), 3.2),
            Spot("mitten", *self._low(HIDING[3], .35), "PICK IT UP", talk(s.mitten), lambda g: out(g) and g.flags.get("lily_seen", 0) == 4 and not g.flags.get("lily"), 3.5),
            Spot("cap", *self._low(CAP_AT, .35), "PICK IT UP", talk(s.cap), lambda g: out(g) and g.flags.get("philip_seen") and not g.flags.get("philip"), 3.5),
            Spot("generator", self.world.generator[0], .8, self.world.generator[1], "USE", talk(s.generator), out, 3.2),
            Spot("fuse", SHOP[0] + 3.3, 1.2, SHOP[1] + .4, "TAKE", talk(s.fuse), tv("has_fuse"), 2.6),
            Spot("shop_tv", SHOP[0] - 2.7, 1.3, SHOP[1] - 1.7, "WATCH", talk(s.shop_tv), out, 3.6),
            Spot("register", SHOP[0] + .4, 1.2, SHOP[1] - 1.8, "OPEN", talk(s.register), out, 3.2),
            Spot("fire", FIRE[0], .3, FIRE[1], "LIGHT IT", talk(s.fire), out, 2.6),
            Spot("note", FIRE[0] + 2.5, .5, FIRE[1] + 1.4, "READ", talk(s.note), out, 2.4),
            Spot("foil", FIRE[0] + 2.5, .5, FIRE[1] - .3, "TAKE", talk(s.foil), lambda g: tv("has_foil")(g) and g.flags.get("has_tv"), 3.0),
        ]

    @staticmethod
    def _low(at, y):
        return at[0], y, at[1]

    def aimed(self):
        """The thing you would use if you pressed E."""
        if self.talk or self.rewinding is not None or self.watching:
            return None
        lx, ly, lz = (math.sin(self.yaw) * math.cos(self.pitch), math.sin(self.pitch), -math.cos(self.yaw) * math.cos(self.pitch))
        best, chosen = 0, None
        for spot in self.spots:
            if spot.when(self):
                dx, dy, dz = spot.at[0] - self.x, spot.at[1] - EYE, spot.at[2] - self.z
                far = math.sqrt(dx * dx + dy * dy + dz * dz)
                if far < spot.reach:
                    dot = (dx * lx + dy * ly + dz * lz) / max(far, .01)
                    if dot > min(spot.wide, .74 + .07 * far) and dot > best:
                        best, chosen = dot, spot
        return chosen

    def use(self):
        if self.talk:
            self.press_on()
        else:
            spot = self.aimed()
            if spot:
                self.audio.play("click", .3)
                spot.act(self)

    # --- the bus ---

    def play_tape(self):
        self.flags["played"] = True
        self.audio.play("clunk")
        self.audio.hush(.6)
        self.screen, self.screen_time = "load", self.time
        self.later(1.4, self._run_video)

    def _run_video(self):
        self.screen, self.screen_time = "video", self.time
        self.audio.play("missing_persons", 1)
        self.later(5.1, self._video_over)

    def _video_over(self):
        self.screen, self.screen_time = "ready", self.time
        self.audio.play("clunk", .6)
        self.later(2.6, self._brakes)

    def _brakes(self):
        self.audio.play("bus_brakes", 1)
        self.shake = 1.2
        self.say(story.after_tape, then=self.step_off)

    def step_off(self):
        self.fade_to(self._outside)

    def fade_to(self, action, seconds=1.1):
        self.flags["fading"] = (self.time, seconds)
        self.later(seconds, action)

    def _outside(self):
        self.stage = "road"
        self.x, self.z, self.yaw, self.pitch = 4.0, -3.0, -.72, 0.0
        self.bus_at = (0, 0, 0, 0)
        self.screen = "psa"
        self.fog = [.10, .34, .36]
        self.flags["fading"] = None
        self.fade = 1.0
        self.audio.hush(2)
        self.safe = (self.x, self.z, self.yaw)
        self.save()

    def bus_leaves(self):
        if self.bus_at and self.stage == "road":
            self.flags["leaving"] = self.time
            self.audio.play("bus_brakes", .3)

    def call_bus(self):
        self.stage = "coming"
        self.flags["dark"] = True
        self.world.lamps["stop"][5] = False
        self.audio.play("clunk", .7)
        self.flags["arriving"] = self.time + 2.5
        self.thing = None

    def board(self):
        self.audio.hush(1)
        self.fade_to(self._home)

    def _home(self):
        self.stage = "home"
        self.flags["fading"] = None
        self.aboard = [("lily", -1.9, .82, .02, .78), ("philip", -3.45, -.82, -.28, .9)]
        self.fade = 1.0
        self.x, self.z, self.yaw, self.pitch = BUS[0] + 3.2, BUS[1] + .1, -math.pi / 2, 0
        self.bus_at = None
        self.watching = self.light = False
        self.screen = "static"
        self.audio.music("midnight_bus", .55)
        self.later(4, lambda: self.say(story.driver_talk))
        self.later(13, self._closing)

    def _closing(self):
        if self.talk:
            self.later(1, self._closing)
        else:
            self.say(story.girl_after, then=self._finish)

    def _finish(self):
        self.screen, self.screen_time = "end", self.time
        self.audio.play("clunk")
        self.later(3.5, lambda: self.fade_to(self._end, 3))

    def _end(self):
        self.ended = True
        self.forget()

    # --- the fair ---

    def start_power(self):
        self.flags["power"] = True
        self.audio.play("clunk")
        self._lights()
        self.announce("CH 97 IS SHOWING SOMETHING NEW", 6)
        self.save()

    def _lights(self):
        for name, lamp in self.world.lamps.items():
            if name.startswith("fair"):
                lamp[5] = True

    def light_fire(self):
        self.flags["fire"] = True
        self.world.lamps["fire"][5] = True
        self.save()

    def _watch_97(self):
        """People who only exist on another channel notice being watched."""
        if self.lift < .9 or self.channel != CH_97 or self.talk:
            return
        step = self.flags.get("lily_seen", 0)
        if step < 4 and self._sees(*HIDING[step], 14, .955, 1.0):
            self.audio.play("five_notes", .8)
            self.say(story.lily, step, then=lambda: self._lily_moves(step + 1))
        elif self.flags.get("power") and not self.flags.get("philip_seen") and self._sees(*CAP_AT, 24, .95, 1.2):
            self.say(story.philip, then=self._philip_gone)

    def _lily_moves(self, step):
        self.flags["lily_seen"] = step
        self.static = max(self.static, .5)
        self.save()

    def _philip_gone(self):
        self.flags["philip_seen"] = True
        self.save()

    def _sees(self, x, z, reach, wide=.93, y=1.2):
        dx, dy, dz = x - self.x, y - EYE, z - self.z
        far = math.sqrt(dx * dx + dy * dy + dz * dz)
        look = (math.sin(self.yaw) * math.cos(self.pitch), math.sin(self.pitch), -math.cos(self.yaw) * math.cos(self.pitch))
        return far < reach and (dx * look[0] + dy * look[1] + dz * look[2]) / max(far, .01) > wide

    # --- what's out there ---

    def in_light(self, x=None, z=None, part=.62):
        x, z = self.x if x is None else x, self.z if z is None else z
        return any(l[5] and n != "then" and math.hypot(l[0] - x, l[2] - z) < l[3] * part for n, l in self.world.lamps.items())

    def no_entry(self, x, z):
        """Where the thing in the trees can't go: into light, or under a roof."""
        return self.in_light(x, z, .80) or any(a - 1.5 < x < b + 1.5 and c - 1.5 < z < d + 1.5 for a, b, c, d in self.world.inside)

    def wake_thing(self):
        """It stands on the path you came by. There is another way round, past the campfire."""
        self.thing = [16.0, -57.0, 0.0]
        self._chase()

    def _chase(self):
        self.audio.play("wood_creak", .9)
        self.later(2.2, lambda: self.audio.music("chase", .42))
        self.later(4, lambda: self.announce("GET BACK TO THE STOP", 6))

    def _move_thing(self, dt):
        t = self.thing
        dx, dz = self.x - t[0], self.z - t[1]
        far = math.hypot(dx, dz)
        held = self.light and self.battery > 0 and far < 24 and self._sees(t[0], t[1], 24, .90, 3.0)
        if held:
            self.battery = max(0, self.battery - dt * .11)
        speed = 0 if held else 1.0 if far > 40 else 3.4 if far > 24 else 3.0
        nx, nz = t[0] + dx / max(far, .1) * speed * dt, t[1] + dz / max(far, .1) * speed * dt
        if self.no_entry(nx, nz):              # it won't cross into the light, only walk around it
            nx, nz = t[0] - dz / max(far, .1) * 1.4 * dt, t[1] + dx / max(far, .1) * 1.4 * dt
            if self.no_entry(nx, nz):
                nx, nz = t[0] - dx / max(far, .1) * 3 * dt, t[1] - dz / max(far, .1) * 3 * dt
        moved = math.hypot(nx - t[0], nz - t[1])
        before = int(t[2] / 2.5)
        t[0], t[1], t[2] = nx, nz, t[2] + moved
        if int(t[2] / 2.5) != before:
            near = max(0, 1 - far / 42)
            side = math.sin(math.atan2(dx, -dz) + math.pi - self.yaw)
            self.audio.play("thump", .25 + .75 * near, side * .6)
            self.shake = max(self.shake, near * 1.1)
            if self.random.random() < .3:
                self.audio.play("wood_creak", near, side * .6)
        if far > 75:
            a = self.random.uniform(0, math.tau)
            t[0], t[1] = self.x + math.cos(a) * 36, self.z + math.sin(a) * 36
        if far < 2.3 and not self.talk:
            self.caught()
        return far

    def caught(self, words=None):
        self.words_after_rewind = words
        self.rewinding = 0.0
        self.takes += 1
        self.talk = self.line = self.choices = self.asking = None
        self.audio.hush(.1)
        self.audio.play("whirr", 1)
        self.watching = False

    def _rewound(self):
        self.rewinding = None
        self.x, self.z, self.yaw = self.safe
        self.pitch = 0
        self.battery = 1.0
        a = self.yaw + math.pi + self.random.uniform(-.7, .7)
        if self.thing:
            self.thing = [self.x + math.sin(a) * 38, self.z - math.cos(a) * 38, 0.0]
            self.audio.music("chase", .42)
        self.audio.play("clunk", .8)
        self.announce(self.words_after_rewind or story.REWOUND[(self.takes - 2) % len(story.REWOUND)], 6)
        self.next_stranger = self.time + 6

    def _stranger(self, dt):
        """Stands where you're about to look. Gone if you look for long."""
        if self.stranger is None:
            away, clear = self.world.ground_at(self.x, self.z)
            if self.time > self.next_stranger and self.z * self.WAY > 22 and clear < .3 and not self.talk and not self.in_light():
                a = self.yaw + self.random.choice((-1, 1)) * self.random.uniform(.18, .5)
                far = self.random.uniform(13, 18)
                x, z = self.x + math.sin(a) * far, self.z - math.cos(a) * far
                if self.world.ground_at(x, z)[1] < .2 and self.world.free(x, z):
                    self.stranger = [x, z, 0.0]
            return
        s = self.stranger
        far = math.hypot(s[0] - self.x, s[1] - self.z)
        if self._sees(s[0], s[1], 40, .86, 1.5):
            if s[2] == 0 and not self.flags.get("met_stranger"):
                self.flags["met_stranger"] = True
                self.audio.play("suspense", .5)
                self.announce("SOMEONE IS STANDING IN THE TREES", 3.5)
            s[2] += dt
        if s[2] > 2.6 or far < 6.5 or far > 34:
            self.stranger = None
            self.next_stranger = self.time + self.random.uniform(45, 100)
            self.static = max(self.static, .65)

    # --- every moment ---

    def update(self, dt, move, run):
        self.time += dt
        if self.fade > 0 and not self.flags.get("fading"):
            self.fade = max(0, self.fade - dt * .8)
        if self.flags.get("fading"):
            start, seconds = self.flags["fading"]
            self.fade = min(1, (self.time - start) / seconds)
        if self.rewinding is not None:
            self.rewinding += dt
            if self.rewinding > 2.7:
                self._rewound()
            return
        for item in [q for q in self.queue if q[0] <= self.time]:
            self.queue.remove(item)
            item[1]()
        for i, want in enumerate(self._mood()[0]):          # the air changes as you walk
            self.fog[i] += (want - self.fog[i]) * min(1, dt * 1.6)
        if self.line:
            self.shown += dt * 46
        self.shake = max(0, self.shake - dt * 1.6)
        self.lift += ((1.0 if self.watching and self.flags.get("has_tv") else 0.0) - self.lift) * min(1, dt * 9)
        if self.light:
            self.battery = max(0, self.battery - dt * .006)
        else:
            self.battery = min(1, self.battery + dt * .035)
        if self.battery <= 0:
            self.light = False
        busy = self.talk or self.flags.get("fading") or (self.flags.get("played") and self.stage == "bus")
        if not busy and not self.seated:
            self._walk(dt, move, run)
        for door in self.world.doors.values():
            door.move(dt)
        self.happen(dt)
        static = 0.0
        if self.stage in ("road", "coming"):
            self._bus_on_road()
            self._watch_97()
            if self.thing:
                far = self._move_thing(dt)
                static = max(0, 1 - far / 30) ** 1.6 * .85
            self._stranger(dt)
            if self.in_light(part=.5):
                self.safe = (self.x, self.z, self.yaw)
                self.battery = min(1, self.battery + dt * .12)
        self.static += (static - self.static) * min(1, dt * 2.5)
        self._listen(dt)

    def happen(self, dt):
        """Whatever only this side of the tape does."""

    def _walk(self, dt, move, run):
        fx, fz = move
        n = math.hypot(fx, fz)
        if not n:
            return
        speed = (RUN if run and self.lift < .3 else WALK) * (.62 if self.stage in ("bus", "home") else 1) * dt / max(1, n)
        dx = (math.cos(self.yaw) * fx + math.sin(self.yaw) * fz) * speed
        dz = (math.sin(self.yaw) * fx - math.cos(self.yaw) * fz) * speed
        if self.stage in ("bus", "home"):
            self.x = min(max(self.x + dx, BUS[0] - 5.2), BUS[0] + 4.9)
            wide = .28 if self.x < BUS[0] + 2.4 else .5
            self.z = min(max(self.z + dz, BUS[1] - wide), BUS[1] + wide)
        else:
            if self.world.free(self.x + dx, self.z):
                self.x += dx
            if self.world.free(self.x, self.z + dz):
                self.z += dz
            self._edges()
        before = int(self.walked / (1.9 if run else 1.45))
        self.walked += math.hypot(dx, dz)
        if int(self.walked / (1.9 if run else 1.45)) != before:
            self.audio.play(f"step{self.random.randrange(4)}", .32 if self.stage == "road" else .12)

    def _edges(self):
        """The road goes round. The woods do too."""
        if abs(self.x) > 108:
            self.x = -math.copysign(104, self.x)
            self.static = .9
            self.announce("YOU HAVE BEEN HERE BEFORE", 4)
        self.z = min(self.z, 12)
        if self.z < -134:
            self.z, self.x = -20, 11
            self.static = .9
            self.announce("YOU HAVE BEEN HERE BEFORE", 4)

    def _bus_on_road(self):
        f = self.flags
        if f.get("leaving") and self.bus_at:
            t = self.time - f["leaving"]
            self.bus_at = (.55 * t * t, 0, 0, 0)
            if self.bus_at[0] > 150:
                self.bus_at, f["leaving"] = None, None
        if self.stage == "coming" and f.get("arriving"):
            t = self.time - f["arriving"]
            if t >= 0:
                self.bus_at = (-140 * max(0, 1 - t / 7) ** 2, 0, 0, 0)
                if t >= 7 and not f.get("stopped"):
                    f["stopped"] = True
                    self.audio.play("bus_brakes", 1)
                    self.audio.music("midnight_bus", .4)

    def _listen(self, dt):
        near = lambda x, z, reach: max(0, 1 - math.hypot(self.x - x, self.z - z) / reach)
        levels = {"static": self.static * .5}
        if self.stage in ("bus", "home"):
            levels["engine"] = .34 if not self.flags.get("played") or self.stage == "home" else .16
        else:
            levels["forest"] = .5 * (1 - self.static * .6)
            levels["buzz"] = .22 * near(self.world.lamps["stop"][0], self.world.lamps["stop"][2], 13) * self.world.lamps["stop"][5]
            self.sounds(levels, near)
            if self.bus_at:
                levels["engine"] = .7 * near(self.bus_at[0], 0, 40)
            if self.thing:
                levels["hum"] = .75 * near(self.thing[0], self.thing[1], 44)
        if self.lift > .5:
            levels["static"] = levels.get("static", 0) + .07
            if self.channel == CH_44:
                levels["hum"] = max(levels.get("hum", 0), .35)
        self.audio.hold(dt, **levels)

    def sounds(self, levels, near):
        if self.flags.get("power"):
            levels["generator"] = .5 * near(*self.world.generator, 26)
        if self.lift > .5 and self.channel == CH_97:
            levels["crowd"] = .3 * near(*FAIR, 46)

    def channels(self):
        return [CH_NOW, CH_97] + ([CH_44] if self.flags.get("has_foil") else [])

    def change_channel(self, way=1):
        if self.flags.get("has_tv"):
            c = self.channels()
            self.channel = c[(c.index(self.channel) + way) % len(c)]
            self.audio.play("click", .5)
            self.flags["flip"] = self.time

    # --- what to draw ---

    def _mood(self):
        """The colour of the air here."""
        if self.stage in ("bus", "home"):
            return [.22, .08, .42], .02
        near = lambda x, z, a, b: min(1, max(0, (b - math.hypot(self.x - x, self.z - z)) / (b - a)))
        c, thick, places = self.airs(near)
        for want, amount, t in places:
            c = [a + (b - a) * amount for a, b in zip(c, want)]
            thick += (t - thick) * amount
        if self.bus_at:
            k = max(0, 1 - abs(self.bus_at[0] - self.x) / 46) * min(1, max(0, (30 - abs(self.z)) / 20))
            c = [a + (b - a) * k for a, b in zip(c, (.24, .10, .50))]
        if self.thing:
            k = max(0, 1 - math.hypot(self.thing[0] - self.x, self.thing[1] - self.z) / 30)
            c = [a + (b - a) * k for a, b in zip(c, (.52, .10, .05))]
        return c, thick

    def airs(self, near):
        """The usual colour and thickness of the air, then the places that change it."""
        return [.075, .40, .255], .034, (
            ([.10, .34, .36], min(1, max(0, (self.z + 26) / 18)), .026), ([.42, .22, .08], near(*FAIR, 22, 44), .027),
            ([.30, .17, .07] if self.flags.get("fire") else [.12, .30, .26], near(*FIRE, 8, 20), .036))

    def roofed(self):
        return any(a < self.x < b and c < self.z < d for a, b, c, d in self.world.inside)

    def view(self, channel=CH_NOW):
        _, thick = self._mood()
        inside = self.stage in ("bus", "home")
        fog, ambient = self.fog, [.23 + f * .20 for f in self.fog]
        if channel == CH_97:
            fog, thick, ambient = (.85, .22, .42), .026, (.34, .16, .22)
        elif channel == CH_07:
            fog, thick, ambient = (.95, .62, .30), .008, (1.35, 1.0, .72)
        elif self.roofed():
            ambient = [a * .55 for a in ambient]
        if inside:
            ambient = (.11, .065, .17)
        bob = math.sin(self.walked * 4.4)
        wobble = self.shake * .02
        r = self.random
        lamps = [tuple(l[:5]) for n, l in self.world.lamps.items()
                 if (channel == CH_97 if n == "then" else l[5]) and math.hypot(l[0] - self.x, l[2] - self.z) < 70]
        flicker = .94 + .06 * math.sin(self.time * 37) * math.sin(self.time * 11)
        if self.thing and self.stage == "road":
            flicker *= .82 + .3 * r.random() * self.static + .12
        lamps = [(x, y, z, reach, tuple(c * flicker for c in colour)) for x, y, z, reach, colour in lamps]
        if self.bus_at:
            bx = self.bus_at[0]
            lamps += [(bx + 8.5, .9, -.9, 13, (1.5, 1.0, 2.2)), (bx + 4.05, 1.6, -2.3, 6, (.7, .3, 1.5))]
        return SimpleNamespace(
            eye=(self.x, EYE + bob * .035 + r.uniform(-1, 1) * wobble, self.z),
            yaw=self.yaw + r.uniform(-1, 1) * wobble * .4 + math.sin(self.time * .7) * .003,
            pitch=self.pitch + math.sin(self.time * .9) * .003 + r.uniform(-1, 1) * wobble * .4,
            tilt=math.sin(self.walked * 2.2) * .005, fov=74 if channel == CH_NOW else 50, time=self.time,
            fog=fog, ambient=ambient, density=thick, moon=(.25, .36, self.WAY), power=self.supply(), doors=[(d.x, d.z, d.turn) for d in self.world.doors.values()],
            flash=(1.0 if self.light and self.battery > 0 else 0.0) * (1 if self.battery > .15 or r.random() > .3 else .3),
            channel=channel, lamps=lamps, indoors=inside, bus=self.bus_at,
            ride=0 if self.stage == "bus" and self.flags.get("played") and self.screen == "ready" and self.time - self.screen_time > 2.6 else .55)

    def supply(self):
        return 0.0

    def actors(self):
        """Everything that moves or comes and goes."""
        out, f, t = [], self.flags, self.time
        add = lambda name, x, z, y=0, scale=1, glow=0, layer=0, sway=0: out.append((name, x, y, z, scale, glow, layer, sway, .1))
        if self.stage in ("bus", "home"):
            bx, bz = BUS
            sway = .012 * math.sin(t * 2.3)
            add("driver", bx + 5.0, bz - .72, .52, 1, .10)
            if not f.get("girl_gone"):
                add("passenger", bx - .35, bz - .85 + sway, .40, 1, .12)
            if not f.get("has_tape") and self.stage == "bus":
                add("tape", bx - 3.42, bz + .82, .44, 1, .35)
            for name, x, z, y, scale in self.aboard:
                add(name, bx + x, bz + z, y, scale, .35)
            return out
        lamp = self.world.lamps["stop"]
        if lamp[5]:
            add("light", lamp[0], lamp[2], 4.6, 3.2, 1.75)
            add("light", lamp[0], lamp[2], 5.7, .9, 2.2)
        if self.bus_at and self.bus_at[0] < 60:
            for side in (-.95, .95):
                out.append(("light", self.bus_at[0] + 6.0, .1, side, 1.8, 1.9, 0, 0, .9))
        if self.stranger:
            x, z = self.stranger[:2]
            out.append(("stranger", x, -.05, z, 1, 0, 0, -1 if self.channel == CH_44 else 0, .1))
        if self.thing:
            x, z, stride = self.thing
            bob = .22 * abs(math.sin(stride * 1.26))
            lean = .4 * math.sin(stride * 1.26)
            out.append(("thing", x + lean * .3, bob - .1, z, 1, 0, 0, -1, .1))
            out.append(("thing_eyes", x + lean * .3, bob - .1, z, 1, 2.5, 0, 0, .1))
        self.things(add, out)
        return out

    def things(self, add, out):
        """The people and objects of side one."""
        f, t = self.flags, self.time
        if f.get("power"):
            for i, (x, y, z) in enumerate(self.world.bulbs):
                if i % 2 == 0:
                    out.append(("light", x, y - .32, z, .7, 1.8 + .2 * math.sin(t * 9 + i), 0, 0, .1))
        for i, (x, y, z) in enumerate(self.world.bulbs):
            if i % 3 == 0:
                out.append(("light", x, y - .32, z, .6, 2.0 if int(t * 3 + i) % 4 else 1.4, THEN, 0, .1))
        if f.get("fire"):
            for k in range(4):
                add("light", FIRE[0] + .12 * math.sin(t * 9 + k * 2), FIRE[1] + .1 * math.cos(t * 7 + k), .05 + .22 * k, .9 - .16 * k, 2.1)
        for name, x, z in self.world.crowd:
            out.append((name, x, 0, z, 1, .22, THEN, 0, .1))
        step = f.get("lily_seen", 0)
        if step < 4:
            x, z = HIDING[step]
            out.append(("lily", x, .04 * abs(math.sin(t * 3)) * (step < 3), z, 1, .55, THEN, 0, .1))
        if f.get("power") and not f.get("philip_seen"):
            out.append(("philip", *self._low(CAP_AT, 0), 1, .5, THEN, 0, .1))
        if not f.get("has_tv"):
            add("light", STOP[0] + .9, STOP[1] - .4, .45, .5, 1.35 + .1 * math.sin(t * 5))
        if step == 4 and not f.get("lily"):
            add("mitten", *HIDING[3], .02, 1, .6)
        if f.get("philip_seen") and not f.get("philip"):
            add("cap", *CAP_AT, .02, 1, .5)
        if not f.get("has_fuse"):
            add("fuse", SHOP[0] + 3.35, SHOP[1] + .4, 1.10, 1, .6)

    # --- keeping your place ---

    KEEP = ("has_tape", "has_flower", "has_gloves", "has_card", "mary", "dave", "carol", "mary_seen", "dave_seen", "carol_seen", "guest", "supply", "has_key", "ch7", "unlocked", "office", "tick_off", "played", "has_tv", "has_foil", "has_fuse", "power", "fire", "lily_seen", "philip_seen", "lily", "philip", "met_girl", "met_stranger", "psa")

    def save(self):
        if self.stage == "road":
            data = {"side": self.SIDE, "flags": {k: self.flags[k] for k in self.KEEP if k in self.flags}, "at": self.safe, "takes": self.takes}
            try:
                keep_folder().mkdir(parents=True, exist_ok=True)
                (keep_folder() / "tape.json").write_text(json.dumps(data))
            except OSError:
                pass

    @staticmethod
    def saved():
        try:
            return json.loads((keep_folder() / "tape.json").read_text())
        except (OSError, ValueError):
            return None

    @staticmethod
    def forget():
        try:
            (keep_folder() / "tape.json").unlink()
        except OSError:
            pass

    def load(self, data):
        self.talk = self.line = self.choices = None
        self._outside()
        self.flags.update(data["flags"])
        self.takes = data["takes"]
        if data["at"]:
            self.x, self.z, self.yaw = self.safe = tuple(data["at"])
        self.bus_at = None if self.flags.get("has_tv") else self.bus_at
        self.hints = []
        if self.flags.get("power"):
            self._lights()
        if self.flags.get("fire"):
            self.world.lamps["fire"][5] = True
        self.loaded()

    def loaded(self):
        if self.flags.get("philip") or len(self.names()) == 2:
            self.wake_thing()
