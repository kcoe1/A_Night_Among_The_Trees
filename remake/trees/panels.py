"""The four parts of the window: art, story, choices and the side panel."""

import pygame

from . import look


class ArtPanel:
    FADE = 0.7          # one drawing melts into the next

    def __init__(self, art):
        self.art = art
        self.name = None
        self.before = None
        self.shown_at = 0
        self.frame = None       # a video frame, while a tape is playing
        self._cache = {}

    def show(self, name, now):
        if name != self.name:
            self.before, self.name, self.shown_at = self.name, name, now

    def _render(self, name, size):
        """The drawing in white, as large as fits. The light colours it later."""
        key = (name, size)
        if key in self._cache:
            return self._cache[key]
        lines = self.art[name].split("\n")
        columns = max(map(len, lines))
        for points in range(40, 7, -1):
            face = look.font("art", points)
            if (face.size("M")[0] * columns <= size[0]
                    and face.get_linesize() * len(lines) <= size[1]
                    and points <= size[1] // 14):
                break
        width, height = face.size("M")[0], face.get_linesize()
        picture = pygame.Surface((width * columns, height * len(lines)), pygame.SRCALPHA)
        for row, line in enumerate(lines):
            if line.strip():
                picture.blit(face.render(line, True, (255, 255, 255)), (0, row * height))
        if len(self._cache) > 40:
            self._cache.clear()
        self._cache[key] = picture
        return picture

    def small(self, name, size, colour):
        """A thumbnail in one colour."""
        picture = self._render(name, (size[0] * 4, size[1] * 4))
        fit = min(size[0] / picture.get_width(), size[1] / picture.get_height())
        picture = pygame.transform.smoothscale(
            picture, (int(picture.get_width() * fit), int(picture.get_height() * fit)))
        picture.fill((*[min(255, c + 40) for c in colour], 255), special_flags=pygame.BLEND_RGBA_MULT)
        return picture

    def draw(self, screen, box, ink, now):
        if self.frame:
            picture = self.frame
            scale = min(box.w / picture.get_width(), box.h / picture.get_height())
            picture = pygame.transform.smoothscale(
                picture, (int(picture.get_width() * scale), int(picture.get_height() * scale)))
            screen.blit(picture, picture.get_rect(center=box.center))
            return
        part = min(1, (now - self.shown_at) / self.FADE)
        for name, strength in ((self.before, 1 - part), (self.name, part)):
            if name and strength > 0:
                picture = self._render(name, box.size).copy()
                place = picture.get_rect(center=box.center)
                picture.blit(ink, (0, 0), place, pygame.BLEND_RGB_MULT)
                picture.set_alpha(round(255 * strength))
                screen.blit(picture, place)


class StoryPanel:
    """The running text. New lines arrive at the bottom; the wheel scrolls back."""
    LIMIT = 300

    def __init__(self):
        self.entries = []       # [text, kind] where kind is "say", "gap" or "chosen"
        self.fresh_from = 0     # entries before this are dimmed
        self.scroll = 0
        self._reach = 0

    def _add(self, text, kind):
        self.entries.append((text, kind))
        extra = len(self.entries) - self.LIMIT
        if extra > 0:
            del self.entries[:extra]
            self.fresh_from = max(0, self.fresh_from - extra)
        self.scroll = 0

    def say(self, text):
        self._add(text, "say")

    def gap(self):
        if self.entries and self.entries[-1][1] != "gap":
            self._add("", "gap")

    def chose(self, text):
        self.gap()
        self.fresh_from = len(self.entries)
        self._add(text, "chosen")
        self.gap()

    def clear(self):
        self.entries, self.fresh_from, self.scroll = [], 0, 0

    def scroll_by(self, amount):
        self.scroll = max(0, min(self._reach, self.scroll + amount))

    def draw(self, screen, box, scale):
        size = round(21 * scale)
        rows = []
        for i, (text, kind) in enumerate(self.entries):
            if kind == "gap":
                rows.append((None, None, round(size * .55)))
                continue
            face = look.font("quiet" if kind == "chosen" else "story", size)
            colour = look.LAMP if kind == "chosen" else look.TEXT
            if i < self.fresh_from:
                colour = look.OLD_TEXT
            for line in look.wrap(text, face, box.w):
                rows.append((line, (face, colour), round(size * 1.36)))
        total = sum(height for _, _, height in rows)
        self._reach = max(0, total - box.h)
        self.scroll = min(self.scroll, self._reach)
        y = box.y if total <= box.h else box.bottom - total + self.scroll
        before = screen.get_clip()
        screen.set_clip(box)
        for line, style, height in rows:
            if line and box.y - height < y < box.bottom:
                screen.blit(style[0].render(line, True, style[1]), (box.x, y))
            y += height
        screen.set_clip(before)


class ChoicePanel:
    """Buttons for a menu. Also works with number keys, and arrows plus Enter."""

    def __init__(self, prompt, options, seconds, grid, now):
        self.prompt, self.options = prompt, options
        self.seconds, self.grid = seconds, grid
        self.appeared = now
        self._last_columns = 1
        self.chosen_by_keys = None
        self.boxes = []

    def _columns(self, width, scale):
        if self.grid:
            return 10
        face = look.font("story", round(19 * scale))
        longest = max(face.size(option)[0] for option in self.options) + 64 * scale
        return 2 if len(self.options) > 4 and longest < width / 2 else 1

    def _layout(self, width, scale):
        """Returns [(rect, lines)] placed from (0, 0), and the total height."""
        face = look.font("story", round(19 * scale))
        gap, line_height = round(6 * scale), round(25 * scale)
        columns = self._columns(width, scale)
        cell = (width - gap * (columns - 1)) // columns
        placed, y, x, tallest = [], 0, 0, 0
        for option in self.options:
            full_width = self.grid and not option.isdigit()
            if full_width:
                if x:
                    y, x = y + tallest + gap, 0
                w = min(width, face.size(option)[0] + round(36 * scale))
            else:
                w = cell
            room = w - round((16 if self.grid else 56) * scale)
            lines = look.wrap(option, face, room)
            h = line_height * len(lines) + round(9 * scale)
            placed.append((pygame.Rect(x, y, w, h), lines))
            tallest = max(tallest, h)
            x += w + gap
            if x + w > width + gap or full_width:
                y, x, tallest = y + tallest + gap, 0, 0
        return placed, y + (tallest + gap if x else 0)

    def height(self, width, scale):
        return self._layout(width, scale)[1] + round((30 + (12 if self.seconds else 0)) * scale)

    def time_left(self, now):
        """The clock only starts once there has been time to read (see App.on_choose)."""
        return self.seconds - max(0, now - self.appeared)

    def move(self, dx, dy):
        if self.chosen_by_keys is None:
            self.chosen_by_keys = 0
            return
        columns = 10 if self.grid else self._last_columns
        step = dx + dy * columns
        self.chosen_by_keys = max(0, min(len(self.options) - 1, self.chosen_by_keys + step))

    def at(self, position):
        for i, box in enumerate(self.boxes):
            if box.collidepoint(position):
                return i

    def draw(self, screen, box, scale, now, mouse, found=()):
        self._last_columns = self._columns(box.w, scale)
        small = look.font("quiet", round(17 * scale))
        accent = look.DANGER if self.seconds else look.LAMP
        y = box.y
        if self.seconds:
            left = max(0, self.time_left(now) / self.seconds)
            pygame.draw.rect(screen, (60, 30, 26), (box.x, y, box.w, round(5 * scale)))
            pygame.draw.rect(screen, accent, (box.x, y, round(box.w * left), round(5 * scale)))
            y += round(12 * scale)
        screen.blit(small.render(self.prompt, True, look.QUIET), (box.x, y))
        y += round(30 * scale)
        face, keys = look.font("story", round(19 * scale)), look.font("art", round(14 * scale))
        self.boxes = []
        for i, (cell, lines) in enumerate(self._layout(box.w, scale)[0]):
            cell = cell.move(box.x, y)
            self.boxes.append(cell)
            lit = cell.collidepoint(mouse) or i == self.chosen_by_keys
            shade = pygame.Surface(cell.size, pygame.SRCALPHA)
            shade.fill((*accent, 46 if lit else 14))
            screen.blit(shade, cell)
            if lit:
                pygame.draw.rect(screen, accent, (cell.x, cell.y, max(2, round(3 * scale)), cell.h))
            x = cell.x + round(14 * scale)
            if not self.grid:
                if i < 9:
                    screen.blit(keys.render(str(i + 1), True, accent),
                                (x, cell.y + round(9 * scale)))
                x += round(28 * scale)
            known = self.grid and lines[0].isdigit() and int(lines[0]) in found
            for n, line in enumerate(lines):
                screen.blit(face.render(line, True, look.LAMP if known else look.TEXT),
                            (x, cell.y + round((3 + 25 * n) * scale)))


class SidePanel:
    """What you carry, which endings you have found, and the controls."""

    def __init__(self, endings):
        self.endings = endings
        self.controls = {}

    def draw(self, screen, box, scale, mouse, state, rows, items_shown):
        heading = look.font("quiet", round(19 * scale))
        body = look.font("story", round(18 * scale))
        small = look.font("story", round(16 * scale))
        y = box.y
        if items_shown:
            screen.blit(heading.render("You are carrying", True, look.QUIET), (box.x, y))
            y += round(32 * scale)

        # the endings grid is anchored to the bottom; items get the space above it
        gap = round(5 * scale)
        cell = (box.w - gap * 4) // 5
        cell_h = round(cell * .72)
        controls_y = box.bottom - round(25 * len(rows) * scale)
        note_y = controls_y - round(88 * scale)
        grid_y = note_y - (cell_h + gap) * 4 - round(4 * scale)
        title_y = grid_y - round(32 * scale)

        items = list(dict.fromkeys(state.items)) if items_shown else []
        line = round(25 * scale)
        room = max(1, (title_y - y - line // 2) // line)
        for i, item in enumerate(items):
            if i == room - 1 and len(items) > room:
                screen.blit(body.render(f"and {len(items) - i} more", True, look.QUIET), (box.x, y))
                break
            count = state.items.count(item)
            label = item if count == 1 else f"{item} x{count}"
            screen.blit(body.render(label, True, look.TEXT), (box.x, y))
            y += line
        if items_shown and not items:
            screen.blit(body.render("nothing yet", True, look.QUIET), (box.x, y))

        found = set(state.endings)
        screen.blit(heading.render(f"Endings found: {len(found)} of {len(self.endings)}",
                                   True, look.QUIET), (box.x, title_y))
        digits, note = look.font("art", round(13 * scale)), None
        for i, ending in enumerate(self.endings.values()):
            place = pygame.Rect(box.x + (i % 5) * (cell + gap),
                                grid_y + (i // 5) * (cell_h + gap), cell, cell_h)
            known = ending.number in found
            if known:
                pygame.draw.rect(screen, look.LAMP, place)
            else:
                pygame.draw.rect(screen, (62, 68, 64), place, 1)
            number = digits.render(str(ending.number), True, (24, 20, 12) if known else look.QUIET)
            screen.blit(number, number.get_rect(center=place.center))
            if place.collidepoint(mouse):
                note = ending.title if known else ""
        for n, text in enumerate(look.wrap(note or "", small, box.w)[:4]):
            screen.blit(small.render(text, True, look.TEXT), (box.x, note_y + n * round(21 * scale)))

        self.controls = draw_controls(
            screen, [pygame.Rect(box.x, controls_y + n * round(25 * scale), box.w, round(25 * scale))
                     for n in range(len(rows))], rows, scale, mouse)


def draw_controls(screen, places, rows, scale, mouse):
    """Key names with what they do. Returns {name: rect} for clicking."""
    digits, small = look.font("art", round(13 * scale)), look.font("story", round(16 * scale))
    for place, (_, key, label) in zip(places, rows):
        colour = look.TEXT if place.collidepoint(mouse) else look.QUIET
        screen.blit(digits.render(key, True, look.LAMP), (place.x, place.y + round(5 * scale)))
        screen.blit(small.render(label, True, colour), (place.x + round(38 * scale), place.y))
    return {name: place for place, (name, _, _) in zip(places, rows)}
