"""The game window: shows what the engine says and passes answers back."""

import pygame

from . import TITLE, look, progress
from . import engine as events
from .audio import Audio
from .engine import Game
from .pages import PaperPage
from .panels import ArtPanel, ChoicePanel, SidePanel, StoryPanel
from .paths import RESOURCES
from .story import load_story

DESIGN_SIZE = (1280, 800)
TAPE_SPEED = 15             # video frames per second
QUICK = 0.2                 # how much of a pause is left when rereading
FULL_PAUSES = {"monster", "finale", "credits"}  # never hurried
CLICK_GUARD = 0.25          # stops a click meant to skip from picking a choice


class App:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption(TITLE)
        pygame.display.set_icon(pygame.image.load(str(RESOURCES / "assets" / "icon.png")))
        self.screen = pygame.display.set_mode(DESIGN_SIZE, pygame.RESIZABLE)
        self.clock = pygame.time.Clock()
        self.full_screen = False

        saved = progress.load()
        self.game = Game(load_story(RESOURCES))
        self.game.restore(saved.get("game", {}))
        self.seen = set(saved.get("seen", []))
        self.quick = saved.get("quick", True)
        self.audio = Audio(saved.get("muted", False))

        self.art = ArtPanel(self.game.story.art)
        self.text = StoryPanel()
        self.side = SidePanel(self.game.story.endings)
        self.place = "title"
        self.now = 0.0
        self.page = None            # a sheet of paper held up in front
        self.colours = look.PLACES["title"]
        self.mood = None

        self.waiting = None         # the event we are waiting on
        self.until = 0.0
        self.wait_started = 0.0
        self.menu = None
        self.typed = ""
        self.tape = []
        self.reread = False         # were the latest lines all seen before?
        self.script = self.game.play()
        self.running = True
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
            self.page.write(event.text)
            return
        # a new paragraph starts after every pause or answer
        if self.paragraph_over:
            self.text.gap()
            self.reread = True
            self.paragraph_over = False
        self.reread = self.reread and event.text in self.seen
        self.seen.add(event.text)
        self.text.say(event.text)

    paragraph_over = True

    def on_art(self, event):
        if self.page:
            self.page.draw_on(self.game.story.art[event.name])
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
        if self.quick and self.reread and self.place not in FULL_PAUSES:
            seconds *= QUICK
        self.start_waiting(event, seconds)

    def start_waiting(self, event, seconds=0.0):
        self.waiting, self.wait_started = event, self.now
        self.until = self.now + seconds
        self.paragraph_over = True

    def on_video(self, event):
        folder = RESOURCES / "assets" / "video"
        self.tape = sorted(folder.glob(f"{event.name}_*.jpg"))
        self.start_waiting(event, len(self.tape) / TAPE_SPEED)

    def on_read(self, event):
        prompt = event.prompt.replace("Press enter", "Press space")
        if self.page:
            self.page.prompt = prompt
            self.start_waiting(event)
            return
        self.menu = ChoicePanel(prompt, ["Continue"], None, False, self.now)
        self.start_waiting(event)

    def on_choose(self, event):
        self.menu = ChoicePanel(event.prompt, event.options, event.seconds, event.grid, self.now)
        self.start_waiting(event)
        self.save()

    def on_ask(self, event):
        self.typed = ""
        self.start_waiting(event)
        pygame.key.set_repeat(400, 35)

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
        if self.page.turn(step) or step < 0:
            return
        page, self.page = self.page, None
        if not page.bound:  # a loose paper may not turn up again, so keep its words
            for line in page.lines:
                if isinstance(line, str):
                    self.text.say(line)
        self.advance()

    def answer_typed(self):
        pygame.key.set_repeat()
        self.text.chose(self.typed or "...")
        self.advance(self.typed)

    def save(self):
        progress.save({"game": self.game.export(), "seen": sorted(self.seen),
                       "quick": self.quick, "muted": self.audio.muted})

    # --- the player ---

    def handle(self, event):
        if event.type == pygame.QUIT:
            self.running = False
        elif event.type == pygame.MOUSEWHEEL:
            self.text.scroll_by(event.y * 48 * self.scale)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.click(event.pos)
        elif event.type == pygame.KEYDOWN:
            self.key(event)

    def click(self, position):
        if self.page:
            if self.now - self.page.opened > PaperPage.RISE:
                self.turn_page(-1 if position[0] < self.screen.get_width() * .3 else 1)
            return
        for name, box in self.side.controls.items():
            if box.collidepoint(position):
                self.control(name)
                return
        if self.menu:
            picked = self.menu.at(position)
            if picked is not None and self.now - self.menu.appeared > CLICK_GUARD:
                self.answer(picked)
        else:
            self.skip()

    def control(self, name):
        if name == "mute":
            self.audio.toggle_mute()
        elif name == "quick":
            self.quick = not self.quick
        else:
            self.full_screen = not self.full_screen
            if self.full_screen:
                self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
            else:
                self.screen = pygame.display.set_mode(DESIGN_SIZE, pygame.RESIZABLE)

    def key(self, event):
        if event.key == pygame.K_F11:
            self.control("full")
        elif event.key == pygame.K_ESCAPE and self.full_screen:
            self.control("full")
        elif event.key in (pygame.K_PAGEUP, pygame.K_PAGEDOWN):
            self.text.scroll_by((1 if event.key == pygame.K_PAGEUP else -1) * 240 * self.scale)
        elif isinstance(self.waiting, events.Ask):
            if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self.answer_typed()
            elif event.key == pygame.K_BACKSPACE:
                self.typed = self.typed[:-1]
            elif event.unicode.isprintable() and len(self.typed) < 60:
                self.typed += event.unicode
        elif self.page:
            if event.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_RIGHT):
                self.turn_page()
            elif event.key == pygame.K_LEFT:
                self.turn_page(-1)
        elif event.key == pygame.K_m:
            self.control("mute")
        elif event.key == pygame.K_q:
            self.control("quick")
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

    def update(self):
        event = self.waiting
        if isinstance(event, events.Video):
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

    def blend_colours(self, seconds):
        """Drifts towards the colours of this moment, so the light never jumps."""
        target = look.PLACES[self.place] if self.mood is None else look.LIGHTS[self.mood]
        if self.colours != target:
            part = min(1, seconds * 3)
            blended = tuple(tuple(a + (b - a) * part for a, b in zip(old, new))
                            for old, new in zip(self.colours, target))
            near = all(abs(a - b) < 1 for old, new in zip(blended, target)
                       for a, b in zip(old, new))
            self.colours = target if near else blended

    def draw(self):
        width, height = self.screen.get_size()
        self.scale = scale = min(width / DESIGN_SIZE[0], height / DESIGN_SIZE[1])
        background, panel, art_colour = self.colours
        mouse = pygame.mouse.get_pos()
        self.screen.fill(background)
        edge = round(18 * scale)
        side_width = round(262 * scale)
        side = pygame.Rect(width - side_width - edge, edge, side_width, height - 2 * edge)
        main = pygame.Rect(edge, edge, side.x - 2 * edge, height - 2 * edge)

        art = pygame.Rect(main.x, main.y, main.w, round(main.h * .46))
        pygame.draw.rect(self.screen, panel, art)
        self.art.draw(self.screen, art.inflate(-edge * 2, -edge), art_colour, self.now)
        pygame.draw.rect(self.screen, panel, side)
        self.side.draw(self.screen, side.inflate(-edge * 2, -edge * 2), scale, mouse,
                       self.game.state, self.audio.muted, self.quick)

        story = pygame.Rect(main.x + edge, art.bottom + round(14 * scale), main.w - 2 * edge, 0)
        if self.menu:
            menu_height = self.menu.height(story.w, scale)
        else:
            menu_height = round((56 if isinstance(self.waiting, events.Ask) else 14) * scale)
        story.h = main.bottom - menu_height - round(10 * scale) - story.y
        self.text.draw(self.screen, story, scale)
        below = pygame.Rect(story.x, main.bottom - menu_height, story.w, menu_height)
        if self.menu:
            self.menu.draw(self.screen, below, scale, self.now, mouse, self.game.state.endings)
        elif isinstance(self.waiting, events.Ask):
            self.draw_typing(below, scale)
        else:
            self.draw_pause(below, scale)
        if self.page:
            self.page.draw(self.screen, scale, self.now)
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
            passed = min(self.clock.tick(60) / 1000, .25)
            self.now += passed
            self.blend_colours(passed)
            for event in pygame.event.get():
                self.handle(event)
            self.update()
            self.draw()
        self.save()
        pygame.quit()
