"""The game window: shows what the engine says and passes answers back."""

import copy
import time

import pygame

from . import TITLE, look, progress
from . import engine as events
from .audio import Audio
from .engine import Game
from .light import Light
from .pages import PaperPage
from .panels import ArtPanel, ChoicePanel, SidePanel, StoryPanel, draw_controls
from .paths import RESOURCES
from .popups import Documents, GameMenu, Keypad, SlotMenu
from .story import load_story

DESIGN_SIZE = (1280, 800)
SLOTS = 6
TAPE_SPEED = 15             # video frames per second
QUICK = 0.2                 # how much of a pause is left when rereading
FULL_PAUSES = {"monster", "finale", "credits"}  # never hurried
MENU_PLACES = {"title", "credits"}      # no side panel here
CLICK_GUARD = 0.25          # stops a click meant to skip from picking a choice
WORDS_A_SECOND = 3.8        # a comfortable reading speed, about 230 words a minute
LONGEST_HEAD_START = 4      # seconds to read before a chase timer starts


def reading_time(words):
    return .7 + words / WORDS_A_SECOND


class App:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption(TITLE)
        pygame.display.set_icon(pygame.image.load(str(RESOURCES / "assets" / "icon.png")))
        self.screen = pygame.display.set_mode(DESIGN_SIZE, pygame.RESIZABLE)
        self.clock = pygame.time.Clock()
        self.full_screen = False

        saved = progress.load()
        self.story = load_story(RESOURCES)
        self.seen = set(saved.get("seen", []))
        self.quick = saved.get("quick", True)
        self.audio = Audio(saved.get("muted", False))
        slots = saved.get("slots", [])[:SLOTS]
        self.slots = slots + [None] * (SLOTS - len(slots))

        self.art = ArtPanel(self.story.art)
        self.text = StoryPanel()
        self.side = SidePanel(self.story.endings)
        self.controls = {}
        self.light = Light(look.PLACES["title"])
        self.now = 0.0
        self.running = True
        self.popups = []            # menus open in front of the story, newest last
        self.begin(saved.get("game", {}))

    def begin(self, saved, night=None):
        """Starts at the title screen, or in the middle of a saved night."""
        self.game = Game(self.story)
        self.game.restore(copy.deepcopy(saved))
        self.game.saves = sum(slot is not None for slot in self.slots)
        self.place, self.mood = "title", None
        self.page = self.keypad = None      # what the story itself is holding up
        self.waiting = None                 # the event we are waiting on
        self.until = self.wait_started = 0.0
        self.menu = None
        self.typed = ""
        self.tape, self.art.frame = [], None
        self.paragraph_over = True
        self.reread = False                 # were the latest lines all seen before?
        self.unread = 0                     # words shown since the last pause
        self.text.clear()
        pygame.key.set_repeat()
        self.script = self.game.play_from(night) if night else self.game.play()
        self.advance()

    # --- following the story ---

    def advance(self, answer=None):
        """Plays events until one needs time or an answer."""
        self.waiting = self.menu = None
        while self.waiting is None:
            event = self.script.send(answer)
            answer = None
            getattr(self, "on_" + type(event).__name__.lower())(event)

    def on_page(self, event):
        self.page = PaperPage(event.style, event.torn, self.now)

    def on_mood(self, event):
        self.mood = event.name

    def on_say(self, event):
        if self.page:
            self.page.write(event.text, event.heading)
            return
        # a new paragraph starts after every pause or answer
        if self.paragraph_over:
            self.text.gap()
            self.reread = True
            self.paragraph_over = False
        self.reread = self.reread and event.text in self.seen
        self.seen.add(event.text)
        self.unread += len(event.text.split())
        self.text.say(event.text)

    def on_art(self, event):
        if self.page:
            self.page.draw_on(self.story.art[event.name])
            return
        self.art.show(event.name, self.now)

    on_backdrop = on_art

    def on_place(self, event):
        if event.name in ("title", "bus_stop") and self.place in ("title", "endings", "credits"):
            self.text.clear()
        self.place, self.mood = event.name, None

    def on_music(self, event):
        self.audio.play(event.name, event.loop, event.volume)

    def on_volume(self, event):
        self.audio.set_level(event.level)

    def on_fadeout(self, event):
        self.audio.fade_out(event.seconds)

    def on_silence(self, event):
        self.audio.stop()

    def on_replay(self, event):
        self.audio.replay()

    def on_wait(self, event):
        seconds = event.seconds
        if self.unread:
            # never less time than it takes to read, and no long wait on a short line
            needed = reading_time(self.unread)
            seconds = max(needed, min(seconds, max(5, needed * 1.8)))
        if self.quick and self.reread and self.place not in FULL_PAUSES:
            seconds *= QUICK
        self.start_waiting(event, seconds)

    def start_waiting(self, event, seconds=0.0):
        self.waiting, self.wait_started = event, self.now
        self.until = self.now + seconds
        self.paragraph_over = True
        self.unread = 0

    def on_video(self, event):
        folder = RESOURCES / "assets" / "video"
        self.tape = sorted(folder.glob(f"{event.name}_*.jpg"))
        self.start_waiting(event, len(self.tape) / TAPE_SPEED)

    def on_read(self, event):
        prompt = event.prompt.replace("Press enter", "Press space")
        if self.page:
            self.page.prompt = prompt
        else:
            self.menu = ChoicePanel(prompt, ["Continue"], None, False, self.now)
        self.start_waiting(event)

    def on_choose(self, event):
        head_start = 0
        if event.seconds:
            words = self.unread + sum(len(option.split()) for option in event.options)
            head_start = min(LONGEST_HEAD_START, reading_time(words))
        self.menu = ChoicePanel(event.prompt, event.options, event.seconds, event.grid,
                                self.now + head_start)
        self.start_waiting(event)
        self.save()

    def on_ask(self, event):
        self.start_waiting(event)
        if event.codes:
            self.keypad = Keypad(self.now, event.prompt, event.codes)
        else:
            self.typed = ""
            pygame.key.set_repeat(400, 35)

    def on_open(self, event):
        self.start_waiting(event)
        self.open_popup(event.screen)

    def answer(self, number):
        event = self.waiting
        if isinstance(event, events.Read):
            self.advance()
            return
        if number is not None and number != events.UNLISTED:
            self.text.chose(event.options[number])
        else:
            self.text.gap()
        self.advance(number)

    def turn_page(self, step=1):
        if not self.page.turn(step) and step > 0:
            self.page.close(self.now)

    def put_page_away(self):
        page, self.page = self.page, None
        if not page.bound:  # keep a loose paper's words where they can be scrolled back to
            for line in page.lines:
                if isinstance(line, str):
                    self.text.say(line)
        self.advance()

    def answer_typed(self):
        pygame.key.set_repeat()
        self.text.chose(self.typed or "...")
        self.advance(self.typed)

    # --- saving ---

    def save(self):
        progress.save({"game": self.game.export(), "seen": sorted(self.seen), "quick": self.quick,
                       "muted": self.audio.muted, "slots": self.slots})

    def can_save(self):
        return self.game.export()["night"] is not None and self.place not in events.OUTSIDE_PLACES

    def save_slot(self, n):
        night = copy.deepcopy(self.game.checkpoint)
        self.slots[n] = {"night": night, "when": time.time(), "place": self.place}
        self.game.saves = sum(slot is not None for slot in self.slots)
        self.save()

    def load_slot(self, n):
        saved = self.game.export()
        self.audio.stop()
        self.begin(saved, copy.deepcopy(self.slots[n]["night"]))

    # --- menus ---

    def open_popup(self, name):
        colour = look.PLACES[self.place][1]
        if name == "menu":
            popup = GameMenu(self.now, colour, self)
        elif name == "documents":
            popup = Documents(self.now, colour, self.game, self.open_document)
        else:
            popup = SlotMenu(self.now, colour, self, saving=name == "save")
        self.popups.append(popup)

    def open_document(self, document):
        paper = PaperPage(document.style, document.torn, self.now)
        paper.prompt = "Press space when you're done reading."
        for event in self.game.read_document(document):
            if isinstance(event, events.Art):
                paper.draw_on(self.story.art[event.name])
            else:
                paper.write(event.text, event.heading)
        return paper

    def picked(self, popup, name):
        """The player picked something in a menu."""
        if name is None:
            return
        if name == "back":
            popup.close(self.now)
        elif isinstance(popup, Documents):
            self.popups.append(self.open_document(self.story.documents[name]))
        elif isinstance(popup, SlotMenu):
            if not popup.pick(name):
                return
            if popup.saving:
                self.save_slot(name)
                popup.armed, popup.note = None, "Saved."
            else:
                for each in self.popups:
                    each.close(self.now)
                self.load_slot(name)
        elif name in ("save", "load", "documents"):
            self.open_popup(name)
        elif name == "title":
            popup.close(self.now)
            self.save()
            self.audio.stop()
            self.begin(self.game.export())
        elif name == "quit":
            self.running = False
        else:
            self.control(name)

    def control(self, name):
        if name == "mute":
            self.audio.toggle_mute()
        elif name == "quick":
            self.quick = not self.quick
        elif name in ("menu", "documents"):
            self.open_popup(name)
        else:
            self.full_screen = not self.full_screen
            if self.full_screen:
                self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
            else:
                self.screen = pygame.display.set_mode(DESIGN_SIZE, pygame.RESIZABLE)

    # --- the player ---

    def handle(self, event):
        if event.type == pygame.QUIT:
            self.running = False
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
            self.control("full")
        elif self.popups:
            self.handle_popup(event)
        elif event.type == pygame.MOUSEWHEEL:
            self.text.scroll_by(event.y * 48 * self.scale)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.click(event.pos)
        elif event.type == pygame.KEYDOWN:
            self.key(event)

    def handle_popup(self, event):
        popup = self.popups[-1]
        if not popup.ready(self.now):
            return
        if isinstance(popup, PaperPage):
            step = self.page_step(event)
            if step and not popup.turn(step) and step > 0:
                popup.close(self.now)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if popup.box.collidepoint(event.pos):
                self.picked(popup, popup.click(event.pos))
            else:
                popup.close(self.now)
        elif event.type == pygame.KEYDOWN:
            self.picked(popup, popup.key(event))

    def page_step(self, event):
        """Which way a click or key turns a page: 1, -1 or 0."""
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            return -1 if event.pos[0] < self.screen.get_width() * .3 else 1
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_RIGHT,
                             pygame.K_ESCAPE):
                return 1
            if event.key == pygame.K_LEFT:
                return -1
        return 0

    def hold_up(self, event):
        """Passes a click or key to the paper or keypad the story is holding up."""
        if self.page:
            step = self.page_step(event)
            if step and isinstance(self.waiting, events.Read) and self.page.ready(self.now):
                self.turn_page(step)
            return True
        if self.keypad:
            if self.keypad.ready(self.now):
                if event.type == pygame.KEYDOWN:
                    self.keypad.key(event)
                else:
                    self.keypad.click(event.pos)
            return True
        return False

    def click(self, position):
        if self.hold_up(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=position)):
            return
        for name, box in self.controls.items():
            if box.collidepoint(position):
                self.control(name)
                return
        if self.menu:
            picked = self.menu.at(position)
            if picked is not None and self.now - self.wait_started > CLICK_GUARD:
                self.answer(picked)
        else:
            self.skip()

    def key(self, event):
        if self.hold_up(event):
            return
        if event.key == pygame.K_ESCAPE:
            self.control("menu")
        elif event.key in (pygame.K_PAGEUP, pygame.K_PAGEDOWN):
            self.text.scroll_by((1 if event.key == pygame.K_PAGEUP else -1) * 240 * self.scale)
        elif isinstance(self.waiting, events.Ask):
            if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self.answer_typed()
            elif event.key == pygame.K_BACKSPACE:
                self.typed = self.typed[:-1]
            elif event.unicode.isprintable() and len(self.typed) < 60:
                self.typed += event.unicode
        elif event.key in (pygame.K_m, pygame.K_q, pygame.K_d):
            self.control({pygame.K_m: "mute", pygame.K_q: "quick", pygame.K_d: "documents"}[event.key])
        elif self.menu:
            self.menu_key(event)
        elif event.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_KP_ENTER):
            self.skip()

    def menu_key(self, event):
        arrows = {pygame.K_UP: (0, -1), pygame.K_DOWN: (0, 1),
                  pygame.K_LEFT: (-1, 0), pygame.K_RIGHT: (1, 0)}
        enter = event.key in (pygame.K_RETURN, pygame.K_KP_ENTER)
        if isinstance(self.waiting, events.Read):
            if enter or event.key in (pygame.K_SPACE, pygame.K_1, pygame.K_KP1):
                self.answer(0)
        elif event.key in arrows:
            self.menu.move(*arrows[event.key])
        elif enter and self.menu.chosen_by_keys is not None:
            self.answer(self.menu.chosen_by_keys)
        elif event.unicode and event.unicode in "0123456789" and not self.menu.grid:
            number = int(event.unicode) - 1
            if 0 <= number < len(self.menu.options):
                self.answer(number)
            elif self.waiting.allows_unlisted:
                self.answer(events.UNLISTED)

    def skip(self):
        if isinstance(self.waiting, (events.Wait, events.Video)):
            self.until = self.now

    # --- every frame ---

    def pass_time(self, seconds):
        self.now += seconds
        if self.popups:         # the story stands still behind a menu
            self.until += seconds
            self.wait_started += seconds
            if self.menu:
                self.menu.appeared += seconds

    def update(self):
        if self.popups:
            self.popups = [popup for popup in self.popups if not popup.gone(self.now)]
            if self.popups:
                return
        event = self.waiting
        if isinstance(event, events.Open):
            self.advance()
        elif self.page and self.page.gone(self.now):
            self.put_page_away()
        elif self.keypad:
            if self.keypad.done(self.now):
                self.keypad.close(self.now)
            if self.keypad.gone(self.now):
                typed, self.keypad = self.keypad.typed, None
                self.text.chose(typed or "...")
                self.advance(typed)
        elif isinstance(event, events.Video):
            frame = int((self.now - self.wait_started) * TAPE_SPEED)
            if self.now >= self.until or frame >= len(self.tape):
                self.art.frame = None
                self.advance()
            else:
                self.art.frame = pygame.image.load(str(self.tape[frame]))
        elif isinstance(event, events.Wait) and self.now >= self.until:
            self.advance()
        elif isinstance(event, events.Choose) and event.seconds \
                and self.menu.time_left(self.now) <= 0:
            self.answer(None)

    def draw(self):
        width, height = self.screen.get_size()
        self.scale = scale = min(width / DESIGN_SIZE[0], height / DESIGN_SIZE[1])
        self.light.shift(look.PLACES[self.place] if self.mood is None else look.LIGHTS[self.mood],
                         self.now)
        background, panel, ink = self.light.layers((width, height), self.now)
        covered = self.popups or self.page or self.keypad
        mouse = (-1, -1) if covered else pygame.mouse.get_pos()
        self.screen.blit(background, (0, 0))
        edge = round(18 * scale)
        side_width = round(262 * scale)
        side = pygame.Rect(width - side_width - edge, edge, side_width, height - 2 * edge)
        alone = self.place in MENU_PLACES
        main = pygame.Rect(edge, edge, (width if alone else side.x) - 2 * edge, height - 2 * edge)

        art = pygame.Rect(main.x, main.y, main.w, round(main.h * .46))
        self.screen.blit(panel, art, art)
        self.art.draw(self.screen, art.inflate(-edge * 2, -edge), ink, self.now)
        rows = [("menu", "Esc", "Menu"), ("documents", "D", "Documents"),
                ("mute", "M", "Sound: off" if self.audio.muted else "Sound: on")]
        if alone:
            step = round(142 * scale)
            places = [pygame.Rect(main.right - step * (len(rows) - n) + round(20 * scale),
                                  main.bottom - round(27 * scale), step, round(25 * scale))
                      for n in range(len(rows))]
            self.controls = draw_controls(self.screen, places, rows, scale, mouse)
            main.h -= round(34 * scale)
        else:
            self.screen.blit(panel, side, side)
            self.side.draw(self.screen, side.inflate(-edge * 2, -edge * 2), scale, mouse,
                           self.game.state, rows, items_shown=self.place != "endings")
            self.controls = self.side.controls

        story = pygame.Rect(main.x + edge, art.bottom + round(14 * scale), main.w - 2 * edge, 0)
        typing = isinstance(self.waiting, events.Ask) and not self.keypad
        if self.menu:
            menu_height = self.menu.height(story.w, scale)
        else:
            menu_height = round((56 if typing else 14) * scale)
        story.h = main.bottom - menu_height - round(10 * scale) - story.y
        self.text.draw(self.screen, story, scale)
        below = pygame.Rect(story.x, main.bottom - menu_height, story.w, menu_height)
        if self.menu:
            self.menu.draw(self.screen, below, scale, self.now, mouse, self.game.state.endings)
        elif typing:
            self.draw_typing(below, scale)
        else:
            self.draw_pause(below, scale)
        pointer = pygame.mouse.get_pos()
        for popup in [self.page, self.keypad, *self.popups]:
            if popup:
                popup.draw(self.screen, scale, self.now, pointer)
        pygame.display.flip()

    def draw_typing(self, box, scale):
        prompt = look.font("quiet", round(17 * scale)).render(self.waiting.prompt, True, look.QUIET)
        self.screen.blit(prompt, box)
        cursor = "_" if int(self.now * 2) % 2 == 0 else " "
        line = look.font("art", round(20 * scale)).render("> " + self.typed + cursor, True, look.LAMP)
        self.screen.blit(line, (box.x, box.y + round(26 * scale)))

    def draw_pause(self, box, scale):
        """A thin line that runs down, so a long pause never looks like a freeze."""
        length = self.until - self.wait_started
        if length > .5:
            left = max(0, (self.until - self.now) / length)
            pygame.draw.rect(self.screen, (52, 60, 56),
                             (box.x, box.bottom - 3, round(box.w * left), max(2, round(2 * scale))))
            if self.now - self.wait_started > .4:
                hint = look.font("quiet", round(14 * scale)).render("space to skip", True, look.QUIET)
                self.screen.blit(hint, (box.right - hint.get_width(), box.y - round(8 * scale)))

    scale = 1.0

    def run(self):
        while self.running:
            self.pass_time(min(self.clock.tick(60) / 1000, .25))
            for event in pygame.event.get():
                self.handle(event)
            self.update()
            self.draw()
        self.save()
        pygame.quit()
