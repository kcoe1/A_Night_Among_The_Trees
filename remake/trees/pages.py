"""Papers the player reads, held up in front of everything else."""

import random

import pygame

from . import look

SHEETS = {      # width and height of one sheet at the design size
    "notebook": (560, 640), "office": (640, 690), "newsprint": (760, 640)}
TORN_NOTEBOOK = (640, 640)
DRAWING = (1000, 480)       # a notebook page turned sideways


class PaperPage:
    """An open notebook (two pages at a time), or one loose sheet."""
    RISE = 0.3

    def __init__(self, style, torn, now):
        self.paper, self.hand = look.PAGES[style]
        self.torn = torn
        self.bound = self.paper == "notebook" and not torn
        self.opened = now
        self.lines = []         # text, or ("art", drawing)
        self.prompt = ""
        self.turned = 0         # which page, or pair of pages, is showing
        self.spreads = 1
        self._cache = (None, None)

    def write(self, text):
        self.lines.append(text)

    def draw_on(self, drawing):
        self.lines.append(("art", drawing))

    def turn(self, step):
        """Turns the page. Returns False when there is no page that way."""
        if 0 <= self.turned + step < self.spreads:
            self.turned += step
            return True
        return False

    # --- writing ---

    def _face(self, scale):
        file, size, _, _ = look.HANDS[self.hand]
        return look.font(file, round(23 * size * scale))

    def _letters(self, line, face):
        """(letter, x) for shaky writing, plus the width. Shaky writers leave wide gaps."""
        shaky = look.HANDS[self.hand][3]
        placed, x = [], 0
        for letter in line:
            placed.append((letter, x))
            x += face.size(letter)[0] * (1 + shaky * .7 if letter == " " else 1)
        return placed, x

    def size(self, line):
        """Used by look.wrap, which asks how wide a line would be."""
        if look.HANDS[self.hand][3]:
            return self._letters(line, self._measuring)[1], 0
        return self._measuring.size(line)

    def _write_line(self, paper, line, x, base, scale):
        _, _, ink, shaky = look.HANDS[self.hand]
        face = self._measuring
        top = base - face.get_ascent() - round(2 * scale)
        if not shaky:
            paper.blit(face.render(line, True, ink), (x, top))
            return
        chance = random.Random(line)
        for letter, offset in self._letters(line, face)[0]:
            if letter != " ":
                mark = pygame.transform.rotozoom(
                    face.render(letter, True, ink), chance.uniform(-16, 16) * shaky,
                    1 + chance.uniform(-.15, .25) * shaky)
                paper.blit(mark, (x + offset, top + chance.uniform(-5, 4) * shaky * scale))

    def _drawing(self, drawing, width, largest):
        """An ASCII drawing in ink, no wider than `width`."""
        rows = drawing.split("\n")
        while rows and not rows[0].strip():
            rows.pop(0)
        while rows and not rows[-1].strip():
            rows.pop()
        indent = min(len(r) - len(r.lstrip()) for r in rows if r.strip())
        rows = [row[indent:].rstrip() for row in rows]
        size = max(6, largest)
        while size > 6 and look.font("art", size).size("M")[0] * max(map(len, rows)) > width:
            size -= 1
        face = look.font("art", size)
        picture = pygame.Surface((face.size("M")[0] * max(map(len, rows)),
                                  face.get_linesize() * len(rows)), pygame.SRCALPHA)
        ink = look.HANDS["typed" if self.paper == "office" else self.hand][2]
        for n, row in enumerate(rows):
            if row:
                picture.blit(face.render(row, True, ink), (0, n * face.get_linesize()))
        return picture

    # --- paper ---

    def _blank(self, size, scale):
        paper = pygame.Surface(size, pygame.SRCALPHA)
        w, h = size
        colour = look.PAPER[self.paper]
        if self.torn:
            chance, step = random.Random(7), max(4, round(9 * scale))
            rip = [(x, chance.uniform(0, 8 * scale)) for x in range(0, w + step, step)]
            if self.paper == "office":      # an excerpt: ripped along the bottom too
                low = [(x, h - chance.uniform(0, 16 * scale)) for x in range(w, -step, -step)]
            else:
                low = [(w, h), (0, h)]
            pygame.draw.polygon(paper, colour, rip + low)
        else:
            paper.fill(colour)
        if self.paper == "notebook":
            for y in range(round(62 * scale), h - round(20 * scale), self._pitch(scale)):
                pygame.draw.line(paper, look.RULE, (0, y), (w, y))
            x = round(48 * scale)
            pygame.draw.line(paper, look.MARGIN, (x, round(8 * scale)), (x, h))
            for part in (.12, .5, .88):
                pygame.draw.circle(paper, (0, 0, 0, 0), (round(22 * scale), round(h * part)),
                                   round(8 * scale))
        return paper

    def _pitch(self, scale):
        spacing = {"notebook": 28, "office": 25, "newsprint": 23}[self.paper]
        return max(10, round(spacing * scale))

    # --- putting them together ---

    def _picture(self, scale):
        if self.paper == "newsprint":
            return self._newspaper(scale)
        drawing = self.paper == "notebook" and any(isinstance(n, tuple) for n in self.lines)
        size = DRAWING if drawing else SHEETS[self.paper]
        if self.paper == "notebook" and self.torn:
            size = TORN_NOTEBOOK
        w, h = (round(n * scale) for n in size)
        if drawing:
            sheet = self._blank((w, h), scale)
            picture = self._drawing(self.lines[0][1], w - round(110 * scale), round(40 * scale))
            sheet.blit(picture, picture.get_rect(center=(w // 2 + round(20 * scale), h // 2)))
            return sheet

        self._measuring = self._face(scale)
        across = 2 if self.bound else 1
        left = round((58 if self.paper == "notebook" else 64) * scale)
        width = w - left - round((20 if self.paper == "notebook" else 60) * scale)
        first, last = round(62 * scale), h - round(28 * scale)
        pitch = self._pitch(scale)
        sheets, y = [self._blank((w, h), scale)], first
        for line in self.lines:
            if isinstance(line, tuple):     # a letterhead, or type above handwriting
                picture = self._drawing(line[1], width, round(12 * scale))
                top = round(34 * scale)
                sheets[-1].blit(picture, picture.get_rect(midtop=(w // 2, top)))
                below = top + picture.get_height() + round(12 * scale)
                pygame.draw.line(sheets[-1], look.HANDS["typed"][2], (left, below),
                                 (left + width, below), max(1, round(scale)))
                y = below + round(1.4 * pitch)
                continue
            for part in look.wrap(line, self, width):
                if y > last:
                    sheets.append(self._blank((w, h), scale))
                    y = first
                if part:
                    self._write_line(sheets[-1], part, left, y, scale)
                if part or y > first:       # no blank line at the top of a page
                    y += pitch
        self.spreads = -(-len(sheets) // across)
        self.turned = min(self.turned, self.spreads - 1)
        shown = sheets[self.turned * across:][:across]
        if across == 1:
            tilt = 1.6 if self.torn else 0
            return pygame.transform.rotozoom(shown[0], tilt, 1) if tilt else shown[0]
        picture = pygame.Surface((w * 2, h), pygame.SRCALPHA)
        picture.blit(shown[0], (0, 0))
        picture.blit(shown[1] if len(shown) > 1 else self._blank((w, h), scale), (w, 0))
        fold = round(26 * scale)
        for d in range(fold):
            shade = pygame.Surface((1, h), pygame.SRCALPHA)
            shade.fill((70, 56, 40, round(64 * (1 - d / fold) ** 2)))
            picture.blit(shade, (w - 1 - d, 0))
            picture.blit(shade, (w + d, 0))
        return picture

    def _newspaper(self, scale):
        """The first line is the headline; the rest is set in two columns."""
        w, h = (round(n * scale) for n in SHEETS["newsprint"])
        sheet = self._blank((w, h), scale)
        ink, edge = look.HANDS[self.hand][2], round(40 * scale)
        headline = look.font("Spectral-Medium.ttf", round(38 * scale))
        y = round(34 * scale)
        for part in look.wrap(self.lines[0], headline, w - 2 * edge):
            words = headline.render(part, True, ink)
            sheet.blit(words, words.get_rect(midtop=(w // 2, y)))
            y += round(44 * scale)
        y += round(14 * scale)
        pygame.draw.line(sheet, ink, (edge, y), (w - edge, y), max(1, round(2 * scale)))
        y += round(16 * scale)
        self._measuring = self._face(scale)
        gap, pitch = round(30 * scale), self._pitch(scale)
        column = (w - 2 * edge - gap) // 2
        rows = []
        for line in self.lines[1:]:
            if line:
                rows += look.wrap("    " + line, self, column)
        half = -(-len(rows) // 2)
        for n, row in enumerate(rows):
            x = edge + (n // half) * (column + gap)
            sheet.blit(self._measuring.render(row, True, ink), (x, y + (n % half) * pitch))
        middle = w // 2
        pygame.draw.line(sheet, (150, 146, 134), (middle, y), (middle, y + half * pitch))
        return sheet

    def draw(self, screen, scale, now):
        key = (scale, self.turned, len(self.lines))
        if self._cache[0] != key:
            self._cache = (key, self._picture(scale))
        picture = self._cache[1]
        rise = min(1, (now - self.opened) / self.RISE)
        dark = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        dark.fill((0, 0, 0, round(170 * rise)))
        screen.blit(dark, (0, 0))
        box = picture.get_rect(center=screen.get_rect().center)
        box.y += round((1 - rise) ** 2 * 120 * scale) - round(20 * scale)
        shadow = pygame.mask.from_surface(picture).to_surface(
            setcolor=(0, 0, 0, 90), unsetcolor=(0, 0, 0, 0))
        screen.blit(shadow, box.move(round(8 * scale), round(10 * scale)))
        screen.blit(picture, box)
        note = self.prompt
        if self.turned < self.spreads - 1:
            note = "Press space to turn the page."
        words = look.font("quiet", round(18 * scale)).render(note, True, look.TEXT)
        screen.blit(words, words.get_rect(midbottom=(screen.get_width() // 2,
                                                     screen.get_height() - round(14 * scale))))
