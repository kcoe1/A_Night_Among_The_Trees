"""Everything that opens in front of the story and slides away again."""

import time

import pygame

from . import look
from .light import ease


class Popup:
    """A window in the window. Slides up as it fades in, and drops as it fades out."""
    IN, OUT = .34, .26
    SLIDE = 70

    def __init__(self, now):
        self.opened, self.closing = now, None
        self.box = pygame.Rect(0, 0, 0, 0)      # where it rests on the screen
        self.buttons = []                       # [(rect on the screen, name)]
        self.chosen = 0

    def close(self, now):
        if self.closing is None:
            self.closing = now

    def ready(self, now):
        """Fully open, so clicks and keys count."""
        return self.closing is None and now - self.opened >= self.IN

    def gone(self, now):
        return self.closing is not None and now - self.closing >= self.OUT

    def amount(self, now):
        if self.closing is not None:
            return 1 - ease((now - self.closing) / self.OUT)
        return ease((now - self.opened) / self.IN)

    def show(self, screen, picture, scale, now, shadow=None, lift=0):
        """Puts a picture mid-screen, part-way through its entrance or exit."""
        amount = self.amount(now)
        dark = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        dark.fill((0, 0, 0, round(172 * amount)))
        screen.blit(dark, (0, 0))
        self.box = picture.get_rect(center=screen.get_rect().center).move(0, -round(lift * scale))
        place = self.box.move(0, round((1 - amount) * self.SLIDE * scale))
        for layer, offset in ((shadow, (round(8 * scale), round(10 * scale))), (picture, (0, 0))):
            if layer:
                layer.set_alpha(round(255 * amount))
                screen.blit(layer, place.move(offset))

    def at(self, position):
        for box, name in self.buttons:
            if box.collidepoint(position):
                return name

    # Each popup answers these with the name of what was picked, or None.

    def click(self, position):
        return self.at(position)

    def key(self, event):
        names = [name for _, name in self.buttons]
        if event.key == pygame.K_ESCAPE:
            return "back"
        if not names:
            return None
        self.chosen = min(self.chosen, len(names) - 1)
        if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
            return names[self.chosen]
        move = {pygame.K_UP: -1, pygame.K_LEFT: -1, pygame.K_DOWN: 1, pygame.K_RIGHT: 1}
        self.chosen = (self.chosen + move.get(event.key, 0)) % len(names)
        return None


def panel(size, colour, scale):
    surface = pygame.Surface(size, pygame.SRCALPHA)
    surface.fill((*colour, 255))
    pygame.draw.rect(surface, [min(255, c + 34) for c in colour], surface.get_rect(),
                     max(1, round(scale)))
    return surface


class ListPopup(Popup):
    """A title and a column of buttons."""
    WIDTH = 460

    def __init__(self, now, colour, title):
        super().__init__(now)
        self.colour, self.title = colour, title
        self.note = ""

    def rows(self):
        """[(name, label, usable), ...]"""
        return []

    def row_height(self):
        return 44

    def draw_row(self, surface, rect, name, label, colour, scale):
        face = look.font("story", round(21 * scale))
        surface.blit(face.render(label, True, colour),
                     (rect.x + round(18 * scale), rect.y + round(7 * scale)))

    def draw(self, screen, scale, now, mouse):
        rows = self.rows()
        w, tall = round(self.WIDTH * scale), round(self.row_height() * scale)
        head, edge = round(76 * scale), round(28 * scale)
        h = head + len(rows) * tall + round((52 if self.note else 26) * scale)
        surface = panel((w, h), self.colour, scale)
        title = look.font("quiet", round(27 * scale)).render(self.title, True, look.LAMP)
        surface.blit(title, (edge, round(22 * scale)))
        rest = surface.get_rect(center=screen.get_rect().center)
        usable = [name for name, _, ok in rows if ok]
        self.buttons = []
        for n, (name, label, ok) in enumerate(rows):
            rect = pygame.Rect(edge, head + n * tall, w - 2 * edge, tall - round(6 * scale))
            on_screen = rect.move(rest.topleft)
            if ok:
                self.buttons.append((on_screen, name))
            lit = ok and (on_screen.collidepoint(mouse)
                          or self.chosen < len(usable) and usable[self.chosen] == name)
            shade = pygame.Surface(rect.size, pygame.SRCALPHA)
            shade.fill((*look.LAMP, 46 if lit else 14 if ok else 5))
            surface.blit(shade, rect)
            self.draw_row(surface, rect, name, label, look.TEXT if ok else look.QUIET, scale)
        if self.note:
            face = look.font("quiet", round(17 * scale))
            surface.blit(face.render(self.note, True, look.QUIET), (edge, h - round(40 * scale)))
        self.show(screen, surface, scale, now)


class GameMenu(ListPopup):
    def __init__(self, now, colour, app):
        super().__init__(now, colour, "Menu" if app.place == "title" else "Paused")
        self.app = app

    def rows(self):
        app = self.app
        rows = [("back", "Keep going", True),
                ("save", "Save game", app.can_save()),
                ("load", "Load game", any(app.slots)),
                ("documents", "Documents", True),
                ("mute", "Sound: off" if app.audio.muted else "Sound: on", True),
                ("quick", "Text you've read: quick" if app.quick else "Text you've read: slow", True),
                ("full", "Full screen: on" if app.full_screen else "Full screen: off", True)]
        if app.place != "title":
            rows.append(("title", "Return to the title screen", True))
        return rows + [("quit", "Quit game", True)]


class SlotMenu(ListPopup):
    """Save or load: six places to keep a night."""
    WIDTH = 760

    def __init__(self, now, colour, app, saving):
        super().__init__(now, colour, "Save game" if saving else "Load game")
        self.app, self.saving = app, saving
        self.armed = None       # a slot waiting for a second click

    def row_height(self):
        return 82

    def rows(self):
        return [(n, "", self.saving or slot is not None)
                for n, slot in enumerate(self.app.slots)]

    def pick(self, n):
        """True once the choice is certain: replacing or leaving a night takes two clicks."""
        risky = self.app.slots[n] if self.saving else self.app.can_save()
        if risky and self.armed != n:
            self.armed = n
            self.note = ("Pick it again to replace this save." if self.saving
                         else "Pick it again to load it and leave this night.")
            return False
        return True

    def draw_row(self, surface, rect, n, label, colour, scale):
        slot = self.app.slots[n]
        face, small = look.font("story", round(21 * scale)), look.font("quiet", round(17 * scale))
        x, y = rect.x + round(14 * scale), rect.y + round(8 * scale)
        number = look.font("art", round(16 * scale)).render(str(n + 1), True, look.LAMP)
        surface.blit(number, (x, y + round(17 * scale)))
        x += round(34 * scale)
        if slot is None:
            surface.blit(face.render("Empty", True, look.QUIET), (x, y + round(13 * scale)))
            return
        night = slot["night"]
        frame = pygame.Rect(x, y, round(112 * scale), rect.h - round(16 * scale))
        ink = look.PLACES.get(slot["place"], look.PLACES["title"])
        pygame.draw.rect(surface, ink[1], frame)
        if night.get("art") in self.app.game.story.art:
            picture = self.app.art.small(night["art"], (frame.w - 8, frame.h - 6), ink[2])
            surface.blit(picture, picture.get_rect(center=frame.center))
        x = frame.right + round(18 * scale)
        surface.blit(face.render(look.PLACE_NAMES.get(slot["place"], slot["place"]), True, colour), (x, y))
        when = time.strftime("%d %B %Y, %H:%M", time.localtime(slot["when"])).lstrip("0")
        surface.blit(small.render(when, True, look.QUIET), (x, y + round(31 * scale)))
        if n == self.armed:
            word = "Replace?" if self.saving else "Load?"
            words = face.render(word, True, look.LAMP)
            surface.blit(words, (rect.right - words.get_width() - round(16 * scale), y + round(13 * scale)))


class Documents(Popup):
    """Every paper in the game, in rows. Ones not found yet are empty outlines."""

    def __init__(self, now, colour, game, open_paper):
        super().__init__(now)
        self.colour, self.game = colour, game
        self.open_paper = open_paper        # makes a PaperPage for a document
        self.groups = {}
        for document in game.story.documents.values():
            self.groups.setdefault(document.group, []).append(document)
        self._small = {}

    def key(self, event):
        if event.key in (pygame.K_UP, pygame.K_DOWN) and self.buttons:
            here = self.buttons[min(self.chosen, len(self.buttons) - 1)][0]
            sign = 1 if event.key == pygame.K_DOWN else -1
            ways = [(sign * (box.y - here.y), abs(box.x - here.x), n)
                    for n, (box, _) in enumerate(self.buttons) if sign * (box.y - here.y) > 0]
            if ways:
                self.chosen = min(ways)[2]
            return None
        return super().key(event)

    def _thumbnail(self, document, size):
        key = (document.name, size)
        if key not in self._small:
            picture = self.open_paper(document).picture(.42)
            fit = min(size[0] / picture.get_width(), size[1] / picture.get_height())
            self._small[key] = pygame.transform.smoothscale(
                picture, (int(picture.get_width() * fit), int(picture.get_height() * fit)))
            return self._small[key], True
        return self._small[key], False

    def draw(self, screen, scale, now, mouse):
        w, h = round(1180 * scale), round(746 * scale)
        surface = panel((w, h), self.colour, scale)
        rest = surface.get_rect(center=screen.get_rect().center)
        found = self.game.state.found
        edge, y = round(34 * scale), round(20 * scale)
        title = look.font("quiet", round(27 * scale)).render(
            f"Documents: {len(found)} of {len(self.game.story.documents)}", True, look.LAMP)
        surface.blit(title, (edge, y))
        hint = look.font("quiet", round(17 * scale)).render("Esc to go back", True, look.QUIET)
        surface.blit(hint, (w - edge - hint.get_width(), y + round(9 * scale)))
        y += round(46 * scale)
        cell_w, cell_h = (w - 2 * edge) // 9, round(100 * scale)
        heading, label = look.font("quiet", round(19 * scale)), look.font("story", round(14 * scale))
        self.buttons, drawn = [], False
        for group, documents in self.groups.items():
            surface.blit(heading.render(group, True, look.QUIET), (edge, y))
            y += round(26 * scale)
            for n, document in enumerate(documents):
                space = pygame.Rect(edge + n * cell_w, y, cell_w - round(12 * scale), cell_h)
                if document.name not in found:
                    blank = pygame.Rect(0, 0, round(70 * scale), round(86 * scale))
                    blank.center = space.center
                    self._dashes(surface, blank, scale)
                    mark = look.font("quiet", round(30 * scale)).render("?", True, (74, 80, 76))
                    surface.blit(mark, mark.get_rect(center=blank.center))
                    continue
                on_screen = space.inflate(0, round(38 * scale)).move(0, round(18 * scale)).move(rest.topleft)
                self.buttons.append((on_screen, document.name))
                lit = on_screen.collidepoint(mouse) or len(self.buttons) - 1 == self.chosen
                if drawn and (document.name, (space.w, space.h - round(10 * scale))) not in self._small:
                    continue        # one new thumbnail each frame keeps things smooth
                picture, drawn_now = self._thumbnail(document, (space.w, space.h - round(10 * scale)))
                drawn = drawn or drawn_now
                place = picture.get_rect(center=space.center)
                if lit:
                    pygame.draw.rect(surface, look.LAMP, place.inflate(round(6 * scale), round(6 * scale)))
                surface.blit(picture, place)
                for line, words in enumerate(look.wrap(document.title, label, space.w + round(6 * scale))[:2]):
                    text = label.render(words, True, look.LAMP if lit else look.TEXT)
                    surface.blit(text, text.get_rect(
                        midtop=(space.centerx, space.bottom + round((3 + 16 * line) * scale))))
            y += cell_h + round(43 * scale)
        self.show(screen, surface, scale, now)

    @staticmethod
    def _dashes(surface, box, scale):
        step, colour = max(4, round(9 * scale)), (74, 80, 76)
        for x in range(box.left, box.right, step):
            for y in (box.top, box.bottom):
                pygame.draw.line(surface, colour, (x, y), (min(x + step // 2, box.right), y))
        for y in range(box.top, box.bottom, step):
            for x in (box.left, box.right):
                pygame.draw.line(surface, colour, (x, y), (x, min(y + step // 2, box.bottom)))


class Keypad(Popup):
    """A number lock. Click the buttons, or type."""
    KEYS = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "C", "0", "E"]
    LONGEST = 10
    ANSWER = .7         # how long the light stays green or red

    def __init__(self, now, prompt, codes):
        super().__init__(now)
        self.prompt, self.codes = prompt, codes
        self.typed = ""
        self.pressed = {}           # key: when it was last pushed
        self.entered = None         # when the code was sent
        self.time = now

    @property
    def correct(self):
        return self.typed in self.codes

    def push(self, key):
        if self.entered is not None:
            return
        self.pressed[key] = self.time
        if key == "C":
            self.typed = ""
        elif key == "E":
            self.entered = self.time
        elif len(self.typed) < self.LONGEST:
            self.typed += key

    def click(self, position):
        key = self.at(position)
        if key:
            self.push(key)

    def key(self, event):
        if event.key == pygame.K_ESCAPE:
            self.typed = ""
            self.push("E")
        elif event.key == pygame.K_BACKSPACE:
            if self.entered is None:
                self.typed = self.typed[:-1]
        elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            self.push("E")
        elif event.unicode and event.unicode in "0123456789":
            self.push(event.unicode)

    def done(self, now):
        return self.entered is not None and now - self.entered >= self.ANSWER

    def draw(self, screen, scale, now, mouse):
        self.time = now
        w, h = round(330 * scale), round(560 * scale)
        surface = pygame.Surface((w, h), pygame.SRCALPHA)
        body = surface.get_rect()
        pygame.draw.rect(surface, (74, 78, 82), body, border_radius=round(18 * scale))
        pygame.draw.rect(surface, (52, 56, 60), body.inflate(-round(10 * scale), -round(10 * scale)),
                         border_radius=round(14 * scale))
        for x in (22, 308):                                         # screws
            for y in (22, 538):
                middle = round(x * scale), round(y * scale)
                pygame.draw.circle(surface, (112, 116, 120), middle, round(6 * scale))
                pygame.draw.line(surface, (60, 62, 66), (middle[0] - 4 * scale, middle[1] - 3 * scale),
                                 (middle[0] + 4 * scale, middle[1] + 3 * scale), max(1, round(scale)))
        sent = self.entered is not None
        light = ((92, 226, 120) if self.correct else (240, 74, 62)) if sent else (232, 180, 84)
        glass = pygame.Rect(round(34 * scale), round(44 * scale), w - round(68 * scale), round(84 * scale))
        pygame.draw.rect(surface, [c // 9 + 4 for c in light], glass, border_radius=round(5 * scale))
        pygame.draw.rect(surface, (28, 30, 32), glass, max(1, round(3 * scale)), round(5 * scale))
        small = look.font("art", round(12 * scale)).render(self.prompt, True, light)
        surface.blit(small, small.get_rect(midtop=(glass.centerx, glass.y + round(11 * scale))))
        blink = "_" if not sent and int(now * 2) % 2 == 0 and len(self.typed) < self.LONGEST else ""
        digits = look.font("art", round(30 * scale)).render(self.typed + blink, True, light)
        start = look.font("art", round(30 * scale)).size("0" * max(1, len(self.typed)))[0]
        surface.blit(digits, (glass.centerx - start // 2, glass.y + round(34 * scale)))
        pygame.draw.circle(surface, light if sent else (70, 60, 40), (w // 2, round(149 * scale)),
                           round(6 * scale))

        shake = 0
        if sent and not self.correct:
            shake = round(9 * scale * (1 - min(1, (now - self.entered) / .4))
                          * (1 if int((now - self.entered) * 28) % 2 else -1))
        rest = surface.get_rect(center=screen.get_rect().center)
        self.buttons = []
        size, gap = round(74 * scale), round(14 * scale)
        left = (w - 3 * size - 2 * gap) // 2
        for n, key in enumerate(self.KEYS):
            spot = pygame.Rect(left + n % 3 * (size + gap), round(174 * scale) + n // 3 * (size + gap), size, size)
            self.buttons.append((spot.move(rest.topleft), key))
            down = now - self.pressed.get(key, -9) < .13
            lit = spot.move(rest.topleft).collidepoint(mouse)
            pygame.draw.rect(surface, (30, 32, 34), spot.move(0, round(4 * scale)), border_radius=round(9 * scale))
            face = spot.move(0, round(3 * scale)) if down else spot
            tone = {"C": (150, 74, 62), "E": (72, 128, 84)}.get(key, (176, 178, 176))
            tone = [min(255, c + 22) for c in tone] if lit else tone
            pygame.draw.rect(surface, tone, face, border_radius=round(9 * scale))
            words = {"C": "CLEAR", "E": "ENTER"}.get(key, key)
            text = look.font("art", round((14 if len(words) > 1 else 30) * scale)).render(
                words, True, (238, 236, 228) if len(words) > 1 else (34, 36, 38))
            surface.blit(text, text.get_rect(center=face.center))
        framed = pygame.Surface((w + 24, h), pygame.SRCALPHA)       # room to shake
        framed.blit(surface, (12 + shake, 0))
        self.show(screen, framed, scale, now)
