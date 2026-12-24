"""The window, the controls and everything written on the glass."""

import json
import math
import random
import time

import pygame

from .audio import Audio
from .game import CH_07, CH_44, CH_97, CH_NOW, Game
from .paths import ASSETS, keep_folder
from .render import LOW, Renderer
from .side_two import SideTwo
from .world import HOUSE, World

TITLE = "A Night Among the Trees"
PAPER, HOT, DIM = (236, 246, 232), (255, 92, 92), (150, 178, 160)
SCREEN_HOLE = (82, 128, 368, 270)       # where the glass is in handheld.png
CHANNEL_NAMES = {CH_NOW: "03", CH_97: "97", CH_44: "44", CH_07: "07"}
SIDES = {1: Game, 2: SideTwo}
LIT = ("stop", "shop", "then", "bus1", "bus2", "bus3", "porch", "hall1", "hall2", "study", "study2", "cabin", "sink", "exit")
TRACKING = [("GOOD", .55), ("WORN", 1.0), ("CLEAN", .18)]


class App:
    def __init__(self):
        pygame.init()
        for name, value in ((pygame.GL_CONTEXT_MAJOR_VERSION, 3), (pygame.GL_CONTEXT_MINOR_VERSION, 3),
                            (pygame.GL_CONTEXT_PROFILE_MASK, pygame.GL_CONTEXT_PROFILE_CORE)):
            pygame.display.gl_set_attribute(name, value)
        pygame.display.set_caption(TITLE)
        self.window = (1280, 720)
        self.full = False
        self._open_window()
        self.clock = pygame.time.Clock()
        self.options = {"tracking": 1, "mouse": 5, "sound": 8}
        try:
            self.options.update(json.loads((keep_folder() / "options.json").read_text()))
        except (OSError, ValueError):
            pass
        self.world = World()
        self.renderer = Renderer(self.world)
        self.audio = Audio()
        self.audio.volume = self.options["sound"] / 8
        self.fonts = {size: pygame.font.Font(str(ASSETS / "fonts" / "VT323-Regular.ttf"), size) for size in (16, 20, 26, 40, 60)}
        self.words = pygame.Surface(LOW, pygame.SRCALPHA)
        self.title = pygame.image.load(str(ASSETS / "title.png")).convert_alpha()
        self.title = pygame.transform.smoothscale(self.title, (430, int(430 * self.title.get_height() / self.title.get_width())))
        frame = pygame.image.load(str(ASSETS / "handheld.png")).convert_alpha()
        self.frame_scale = .60
        self.frame = pygame.transform.smoothscale(frame, (int(640 * .60), int(560 * .60)))
        self.tape_frames = sorted((ASSETS / "video").glob("*.jpg"))
        self.small_picture = None
        self.now, self.last_kept = 0.0, 0.0
        self.running = True
        self.game = None
        self.mode = "warning"           # warning, title, play, pause
        self.menu = 0
        self.screen_shown = None
        self.hinted, self.hinted_at = None, 0.0
        self.jump = 0.0                 # a burst of static when things cut
        self._attract()

    def _open_window(self):
        flags = pygame.OPENGL | pygame.DOUBLEBUF | (pygame.FULLSCREEN if self.full else pygame.RESIZABLE)
        pygame.display.set_mode((0, 0) if self.full else self.window, flags, vsync=1)

    def _attract(self):
        """The title plays over a slow look at the woods."""
        self.turn_to(1)
        self.quiet = Game(self.world, Silence())
        q = self.quiet
        q.talk = q.line = None
        q.stage, q.flags, q.screen = "road", {"has_tv": True}, "psa"
        q.x, q.z, q.yaw, q.pitch = 34, -70, .12, .10
        q.fog = [.42, .22, .08]
        self.audio.music("title", .5)

    def grab(self, on):
        pygame.event.set_grab(on)
        pygame.mouse.set_visible(not on)
        pygame.mouse.get_rel()

    # --- menus ---

    def title_rows(self):
        rows = [("PLAY SIDE ONE", self.begin), ("PLAY SIDE TWO", lambda: self.begin(2))]
        if Game.saved():
            rows = [("PLAY FROM WHERE YOU STOPPED", self.resume)] + rows
        return rows + self.option_rows() + [("EJECT", self.quit)]

    def pause_rows(self):
        return [("PLAY", self.unpause)] + self.option_rows() + [("BACK TO THE TITLE", self.to_title), ("EJECT", self.quit)]

    def option_rows(self):
        o = self.options
        bar = lambda n: "|" * n + "." * (8 - n)
        return [(f"TRACKING  {TRACKING[o['tracking']][0]}", lambda: self.change("tracking", 1, 3)),
                (f"MOUSE     {bar(o['mouse'])}", lambda: self.change("mouse", 1, 9, 1)),
                (f"SOUND     {bar(o['sound'])}", lambda: self.change("sound", 1, 9))]

    def change(self, name, by, limit, least=0):
        self.options[name] = max(least, (self.options[name] + by) % limit)
        self.audio.volume = self.options["sound"] / 8
        if self.audio.on:
            pygame.mixer.music.set_volume(.5 * self.audio.volume)
        try:
            keep_folder().mkdir(parents=True, exist_ok=True)
            (keep_folder() / "options.json").write_text(json.dumps(self.options))
        except OSError:
            pass

    def begin(self, side=1):
        Game.forget()
        self._start(side)
        self.audio.music("midnight_bus", .55)

    def resume(self):
        data = Game.saved()
        self._start(data.get("side", 1))
        self.audio.hush(.5)
        self.game.load(data)

    def turn_to(self, side):
        """Puts a side of the tape in, with its lights as they were at the start."""
        if self.world.side != side:
            self.world = World(side)
            self.renderer.load(self.world)
        for name, lamp in self.world.lamps.items():
            lamp[5] = name in LIT
        for door in self.world.doors.values():
            door.open = door.want = 0.0

    def _start(self, side=1):
        self.turn_to(side)
        self.audio.play("clunk")
        self.game = SIDES[side](self.world, self.audio)
        self.game.fade = 1.0
        self.mode, self.jump = "play", 1.0
        self.grab(True)

    def unpause(self):
        self.mode = "play"
        self.grab(True)

    def to_title(self):
        if self.game:
            self.game.save()
        self.game, self.mode, self.menu, self.jump = None, "title", 0, 1.0
        self.audio.hold(9)
        self.grab(False)
        self._attract()

    def quit(self):
        if self.game:
            self.game.save()
        self.running = False

    # --- the player ---

    def handle(self, event):
        if event.type == pygame.QUIT:
            self.quit()
        elif event.type == pygame.VIDEORESIZE and not self.full:
            self.window = (max(640, event.w), max(360, event.h))
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
            self.full = not self.full
            pygame.display.toggle_fullscreen()
        elif event.type == pygame.WINDOWFOCUSLOST and self.mode == "play":
            self.mode, self.menu = "pause", 0
            self.grab(False)
        elif self.mode == "warning":
            if event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
                self.mode, self.jump = "title", .8
        elif self.mode in ("title", "pause"):
            self._menu(event)
        else:
            self._play(event)

    def _menu(self, event):
        rows = self.title_rows() if self.mode == "title" else self.pause_rows()
        chosen = None
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self.menu = (self.menu - 1) % len(rows)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.menu = (self.menu + 1) % len(rows)
            elif event.key in (pygame.K_RETURN, pygame.K_e, pygame.K_SPACE, pygame.K_KP_ENTER):
                chosen = self.menu
            elif event.key == pygame.K_ESCAPE and self.mode == "pause":
                self.unpause()
            self.audio.play("click", .3)
        elif event.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN):
            row = self._row_under(event.pos, len(rows))
            if row is not None:
                self.menu = row
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    chosen = row
        if chosen is not None:
            self.audio.play("clunk", .4)
            rows[chosen][1]()

    def _row_under(self, pos, count):
        w, h = pygame.display.get_window_size()
        s = min(w / 16, h / 9) * 16 / LOW[0]
        x, y = (pos[0] - (w - LOW[0] * s) / 2) / s, (pos[1] - (h - LOW[1] * s) / 2) / s
        row = int((y - self.rows_top) // 22)
        return row if 0 <= row < count and 150 < x < 500 else None

    rows_top = 200

    def _play(self, event):
        g = self.game
        if event.type == pygame.MOUSEMOTION:
            speed = .00042 * self.options["mouse"] * (1 - .45 * g.lift)
            if g.rewinding is None:
                g.yaw += event.rel[0] * speed
                g.pitch = max(-1.25, min(1.25, g.pitch - event.rel[1] * speed))
        elif event.type == pygame.MOUSEWHEEL:
            if g.choices:
                g.pick = (g.pick - event.y) % len(g.choices)
            else:
                g.change_channel(1 if event.y > 0 else -1)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                g.use()
            elif event.button == 3:
                g.watching = True
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 3:
            g.watching = False
        elif event.type == pygame.KEYDOWN:
            k = event.key
            if g.asking and k != pygame.K_ESCAPE:
                self._keypad(event)
            elif k == pygame.K_ESCAPE:
                self.mode, self.menu = "pause", 0
                self.grab(False)
            elif g.choices and k in (pygame.K_UP, pygame.K_w, pygame.K_DOWN, pygame.K_s):
                g.pick = (g.pick + (-1 if k in (pygame.K_UP, pygame.K_w) else 1)) % len(g.choices)
            elif g.choices and pygame.K_1 <= k <= pygame.K_9 and k - pygame.K_1 < len(g.choices):
                g.pick = k - pygame.K_1
                g.press_on()
            elif k in (pygame.K_e, pygame.K_RETURN) or (k == pygame.K_SPACE and g.talk):
                g.use()
            elif k == pygame.K_f:
                g.light = not g.light and g.battery > .05
                self.audio.play("click", .5)
            elif k == pygame.K_q:
                g.change_channel()
            elif k == pygame.K_TAB:
                g.watching = not g.watching

    def _keypad(self, event):
        g = self.game
        if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_e):
            g.press_on()
        elif event.key == pygame.K_BACKSPACE:
            g.code = g.code[:-1]
        elif event.unicode and event.unicode in "0123456789" and len(g.code) < 8:
            g.code += event.unicode
            self.audio.play("click", .6)

    def steps(self):
        keys = pygame.key.get_pressed()
        x = (keys[pygame.K_d] or keys[pygame.K_RIGHT]) - (keys[pygame.K_a] or keys[pygame.K_LEFT])
        z = (keys[pygame.K_w] or keys[pygame.K_UP]) - (keys[pygame.K_s] or keys[pygame.K_DOWN])
        return (x, z), keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]

    # --- pictures ---

    def frame_step(self, dt, move=(0, 0), run=False):
        """One moment: the world moves, then it is drawn."""
        self.now += dt
        self.jump = max(0, self.jump - dt * 1.6)
        g = self.game if self.mode in ("play", "pause") and self.game else self.quiet
        if self.mode == "play":
            g.update(dt, move, run)
            if g.ended:
                self.to_title()
                g = self.quiet
        elif g is self.quiet:
            g.time += dt
            g.yaw = .12 + .20 * math.sin(self.now * .07)
        self._televisions(g)
        r = self.renderer
        static, rewind, strength = g.static, -1.0, TRACKING[self.options["tracking"]][1]
        if g.rewinding is None:
            r.scene(r.low, g.view(CH_NOW), g.actors())
            if self.mode == "play" and self.now - self.last_kept > 1 / 13:
                self.last_kept = self.now
                r.remember()
        else:                           # what you just saw, backwards
            t = g.rewinding / 2.7
            count = min(r.kept, 72)
            frame = r.kept - 1 - int(t * count)
            rewind = float(frame % 72)
            static = .25 + .5 * abs(math.sin(t * 9))
        if g.lift > .06 and g.flags.get("has_tv"):
            r.scene(r.small, g.view(g.channel), g.actors())
            self.small_picture = r.read_small()
        self.words.fill((0, 0, 0, 0))
        if self.mode == "warning":
            self._warning()
        elif self.mode == "title":
            self._title()
        else:
            self._heads_up(g)
            if self.mode == "pause":
                self._pause()
        roll = 0.0
        if self.jump > .55:
            roll = (self.jump - .55) * 1.3
        dark = g.fade if self.mode in ("play", "pause") else (.97 if self.mode == "warning" else 0)
        r.tube_out(pygame.display.get_window_size(), self.words, self.now, max(static, self.jump * .8) * (.35 + .65 * strength),
                   rewind, roll, strength, dark)

    def _televisions(self, g):
        """Draws whatever is on the televisions in the world."""
        t = g.time - g.screen_time
        s = pygame.Surface((320, 180))
        what = g.screen
        if what == "video":
            frame = min(len(self.tape_frames) - 1, int(t * 15))
            s.blit(pygame.transform.smoothscale(pygame.image.load(str(self.tape_frames[frame])), (320, 180)), (0, 0))
        elif what == "blue":
            s.fill((14, 24, 150))
            for i, w in enumerate(("SIDE TWO", "PLAY >")):
                s.blit(self.fonts[40].render(w, False, (230, 240, 255)), (24, 20 + i * 112))
        elif what in ("load", "ready", "end"):
            s.fill((10, 20, 120) if what == "load" else (0, 0, 0))
            words = {"load": ["PLAY", ""], "ready": ["PLAYER 1", "READY"], "end": ["END OF SIDE ONE", "TURN TAPE OVER"] if g.SIDE == 1 else ["END OF SIDE TWO", "TAPE 2 FOLLOWS"]}[what]
            for i, w in enumerate(words):
                if what != "ready" or int(t * 3) % 2 == 0 or i == 0:
                    text = self.fonts[40].render(w, False, (230, 240, 255) if what == "load" else (255, 90, 90))
                    s.blit(text, text.get_rect(center=(160, 66 + 46 * i)))
        elif what == "psa":
            slide = int(g.time / 4) % 4
            s.fill(((20, 120, 70), (30, 60, 130), (150, 60, 40), (0, 0, 0))[slide])
            for k in range(5):
                x = 32 + k * 64
                pygame.draw.polygon(s, (8, 30, 20), [(x, 60), (x - 26, 150), (x + 26, 150)])
                if slide < 3:
                    pygame.draw.circle(s, (240, 250, 220), (x - 7, 112), 4)
                    pygame.draw.circle(s, (240, 250, 220), (x + 7, 112), 4)
                    pygame.draw.arc(s, (240, 250, 220), (x - 10, 112, 20, 18), 3.3, 6.1, 2)
            for i, w in enumerate((("A TREE", "LISTENS"), ("A TREE", "NEVER LEAVES"), ("A TREE", "KNOWS YOUR NAME"), ("", "STAND BY"))[slide]):
                text = self.fonts[40].render(w, False, (255, 250, 200))
                s.blit(text, text.get_rect(center=(160, 24 + 144 * i * .98)))
        else:
            for y in range(0, 180, 4):
                for x in range(0, 320, 10):
                    v = random.randrange(20, 190)
                    s.fill((v, v, min(255, v + 20)), (x + random.randrange(-3, 3), y, 11, 4))
        self.renderer.show_on_screens(s)

    # --- words on the glass ---

    def write(self, words, x, y, size=20, colour=PAPER, centre=False, alpha=255):
        text = self.fonts[size].render(words, False, colour)
        if alpha < 255:
            text.set_alpha(alpha)
        self.words.blit(text, (x - text.get_width() // 2 if centre else x, y))
        return text.get_width()

    def wrapped(self, words, width, size=20):
        lines, line = [], ""
        for word in words.split():
            longer = f"{line} {word}".strip()
            if self.fonts[size].size(longer)[0] > width:
                lines.append(line)
                line = word
            else:
                line = longer
        return lines + [line]

    def _warning(self):
        for i, line in enumerate(("THIS TAPE CONTAINS FLASHING IMAGES AND STATIC.", "TRACKING CAN BE SET TO \"CLEAN\" IN THE MENU.", "",
                                  "BEST WATCHED ALONE, WITH THE SOUND UP.")):
            self.write(line, 320, 128 + i * 24, 20, PAPER, True)
        if int(self.now * 2) % 2:
            self.write("PRESS ANY KEY", 320, 268, 20, HOT, True)

    def _rows(self, rows, top):
        self.rows_top = top
        for i, (label, _) in enumerate(rows):
            on = i == self.menu
            self.write(("> " if on else "  ") + label, 212, top + i * 22, 20, (255, 240, 190) if on else (232, 134, 116))

    def _title(self):
        self.words.blit(self.title, self.title.get_rect(midtop=(320, 34)))
        self._rows(self.title_rows(), 206)
        self.write("A RENTAL. DUE BACK JAN 2 1998", 28, 326, 16, DIM)
        self.write("BE KIND, REWIND", 612 - self.fonts[16].size("BE KIND, REWIND")[0], 326, 16, DIM)

    def _pause(self):
        shade = pygame.Surface(LOW, pygame.SRCALPHA)
        shade.fill((0, 0, 0, 176))
        self.words.blit(shade, (0, 0))
        self.write("PAUSE", 320, 92, 60, PAPER, True)
        self._rows(self.pause_rows(), 172)

    def _heads_up(self, g):
        minutes = 12 * 60 - 13 + min(12, int(g.time / 40)) if g.stage not in ("bus", "home") else 0
        clock = f"PM 11:{47 + min(12, int(g.time / 40)):02d}" if g.stage == "road" else "AM 12:00"
        if g.rewinding is not None:
            self.write("<< REW", 28, 22, 40)
            self.write(f"TAKE {g.takes}", 30, 58, 20)
            return
        self.write("PLAY >", 28, 20, 20)
        self.write(clock, 28, 38, 16, DIM)
        counter = f"{int(g.time) // 3600:01d}:{int(g.time) // 60 % 60:02d}:{int(g.time) % 60:02d}"
        self.write(counter, 612 - self.fonts[20].size(counter)[0], 20)
        names = [n for f, n in g.PEOPLE if g.flags.get(f)]
        for i, n in enumerate(names):
            self.write(n, 612 - self.fonts[16].size(n)[0], 40 + i * 14, 16, (255, 214, 150))
        if g.light or g.battery < .98:
            n = int(g.battery * 10 + .5)
            self.write("LIGHT " + "|" * n + "." * (10 - n), 28, 326, 16, HOT if g.battery < .25 else DIM)
        if g.lift > .03:
            self._handheld(g)
        if g.time < g.toast_until and not g.talk:
            self.write(g.toast, 320, 66, 20, (255, 236, 170), True, int(255 * min(1, (g.toast_until - g.time) * 2)))
        if g.talk:
            self._talk(g)
            return
        if g.hints and g.stage != "home":
            if self.hinted is not g.hints:
                self.hinted, self.hinted_at = g.hints, g.time
            if g.time - self.hinted_at > 12:
                g.hints = []
            for i, line in enumerate(g.hints):
                self.write(line, 320, (270 if g.lift < .3 else 34) + i * 19, 20, DIM, True)
        spot = g.aimed()
        if spot:
            self.write(f"[E] {spot.label}", 320, 226, 20, PAPER, True)
            self.words.fill((255, 255, 255, 220), (319, 179, 2, 2))
        elif g.lift < .3 and g.fade < .5:
            self.words.fill((255, 255, 255, 90), (319, 179, 2, 2))

    def _talk(self, g):
        shade = pygame.Surface((LOW[0], 92), pygame.SRCALPHA)
        for y in range(92):
            shade.fill((0, 0, 0, int(190 * min(1, y / 34))), (0, y, LOW[0], 1))
        self.words.blit(shade, (0, 268))
        if g.asking:
            pygame.draw.rect(self.words, (16, 12, 6, 240), (206, 128, 228, 84))
            pygame.draw.rect(self.words, (232, 180, 84, 255), (206, 128, 228, 84), 1)
            self.write(g.asking, 320, 136, 16, (232, 180, 84), True)
            self.write(g.code + ("_" if int(self.now * 2) % 2 else " "), 320, 156, 40, (255, 214, 130), True)
            self.write("TYPE THE NUMBER, THEN ENTER", 320, 302, 20, DIM, True)
            return
        if g.choices:
            top = 326 - 19 * len(g.choices)
            for i, option in enumerate(g.choices):
                on = i == g.pick
                self.write(("> " if on else "  ") + option, 96, top + i * 19, 20, (255, 240, 190) if on else DIM)
            return
        words = g.line[:int(g.shown)]
        colour = {"GIRL": (255, 176, 190), "DRIVER": (206, 178, 255), "MS. RAVENLOCK": (255, 206, 150)}.get(g.speaker, PAPER)
        lines = self.wrapped(g.line, 470)
        if g.speaker:
            self.write(g.speaker, 86, 282, 16, DIM)
        left = len(words)
        for i, line in enumerate(lines):
            self.write(line[:max(0, left)], 86, 297 + i * 19, 20, colour)
            left -= len(line) + 1
        if g.shown >= len(g.line) and int(self.now * 2.4) % 2:
            self.write(">", 566, 316, 20, PAPER)

    def _handheld(self, g):
        w, h = self.frame.get_size()
        rise = 1 - (1 - g.lift) ** 2
        x, y = 128 + int(3 * math.sin(self.now * 1.3)), int(352 - rise * 312 + 3 * math.sin(self.now * 1.9))
        hole = [int(v * self.frame_scale) for v in SCREEN_HOLE]
        place = pygame.Rect(x + hole[0], y + hole[1], hole[2] + 2, hole[3] + 2)
        flip = g.time - (g.flags.get("flip") or -9)
        off_air = g.channel == CH_07 and math.hypot(g.x - HOUSE[0], g.z - HOUSE[1]) > 16
        if off_air and flip > .22:          # nobody's home on this one
            for i, c in enumerate(((190, 190, 190), (190, 190, 30), (30, 190, 190), (30, 190, 30), (190, 30, 190), (190, 30, 30), (30, 30, 190))):
                self.words.fill(c, (place.x + i * place.w // 7, place.y, place.w // 7 + 1, place.h))
            self.write("VISITING HOURS ARE OVER", place.centerx, place.centery - 8, 16, PAPER, True)
        elif self.small_picture and flip > .22:
            self.words.blit(pygame.transform.scale(self.small_picture, place.size), place)
        else:
            for yy in range(0, place.h, 3):
                for xx in range(0, place.w, 7):
                    v = random.randrange(10, 230)
                    self.words.fill((v, v, v, 255), (place.x + xx, place.y + yy, 7, 3))
        self.words.blit(self.frame, (x, y))
        if flip < 2.6 or g.channel != CH_NOW:
            self.write(f"CH {CHANNEL_NAMES[g.channel]}", place.x + 12, place.y + 8, 26, (130, 255, 140))
        if g.channel == CH_07 and not off_air and int(self.now / 3) % 3 == 0:
            self.write("(APPLAUSE)", place.centerx, place.bottom - 26, 16, (255, 236, 170), True)
        if g.channel == CH_97:
            self.write("OCT 4 1997", place.x + 12, place.bottom - 26, 16, (255, 230, 170))

    def run(self):
        while self.running:
            dt = min(self.clock.tick(60) / 1000, .05)
            for event in pygame.event.get():
                self.handle(event)
            move, run = self.steps() if self.mode == "play" else ((0, 0), False)
            self.frame_step(dt, move, run)
            pygame.display.flip()
        pygame.quit()


class Silence:
    on, volume = False, 0

    def __getattr__(self, name):
        return lambda *a, **k: None
