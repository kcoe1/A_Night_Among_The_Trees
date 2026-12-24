"""Papers the player reads, held up in front of everything else."""

import random
from functools import lru_cache

import pygame

from . import look
from .paths import RESOURCES

SHEETS = {      # width and height of one sheet at the design size
    "notebook": (560, 640), "office": (640, 690), "newsprint": (860, 720)}
TORN_NOTEBOOK = (640, 640)
DRAWING = (1000, 480)       # a notebook page turned sideways


NEWSPAPER = "Mountain Gazette"     # as it calls itself at the end of the article
INK_DETAIL = 2      # the newspaper is set at twice its size, then reduced


@lru_cache(maxsize=None)
def texture(name):
    return pygame.image.load(str(RESOURCES / "assets" / "paper" / name))


def spread(picture, size):
    """Repeats a texture until it covers `size`."""
    sheet = pygame.Surface(size, 0, 24)
    for x in range(0, size[0], picture.get_width()):
        for y in range(0, size[1], picture.get_height()):
            sheet.blit(picture, (x, y))
    return sheet


class PaperPage:
    """An open notebook (two pages at a time), or one loose sheet."""
    RISE = 0.3

    def __init__(self, style, torn, now):
        self.paper, self.hand = look.PAGES[style]
        self.torn = torn
        self.bound = self.paper == "notebook" and not torn
        self.opened = now
        self.lines = []         # text, or ("art", drawing)
        self.headings = set()   # which lines are underlined
        self.prompt = ""
        self.turned = 0         # which page, or pair of pages, is showing
        self.spreads = 1
        self._cache = (None, None)

    def write(self, text, heading=False):
        if heading:
            self.headings.add(len(self.lines))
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
        if self.paper == "office":
            grain = pygame.transform.smoothscale(texture("office.jpg").convert(24), size)
            if self.torn:
                paper.fill((255, 255, 255, 0), special_flags=pygame.BLEND_RGBA_MAX)
            else:
                paper.fill((255, 255, 255))
            paper.blit(grain, (0, 0), special_flags=pygame.BLEND_RGB_MULT)
            if not self.torn:
                self._staple(paper, scale)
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
        for number, line in enumerate(self.lines):
            if isinstance(line, tuple):     # a letterhead, or type above handwriting
                picture = self._drawing(line[1], width, round(12 * scale))
                top = round(34 * scale)
                sheets[-1].blit(picture, picture.get_rect(midtop=(w // 2, top)))
                below = top + picture.get_height() + round(12 * scale)
                pygame.draw.line(sheets[-1], look.HANDS["typed"][2], (left, below),
                                 (left + width, below), max(1, round(scale)))
                y = below + round(1.4 * pitch)
                continue
            parts = look.wrap(line, self, width)
            if number in self.headings and y + pitch * len(parts) > last:
                sheets.append(self._blank((w, h), scale))   # a title stays with its text
                y = first
            for part in parts:
                if y > last:
                    sheets.append(self._blank((w, h), scale))
                    y = first
                if part:
                    self._write_line(sheets[-1], part, left, y, scale)
                    if number in self.headings:
                        pygame.draw.line(sheets[-1], look.HANDS[self.hand][2], (left, y + 1 * scale),
                                         (left + self.size(part)[0], y + 1 * scale),
                                         max(1, round(1.5 * scale)))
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

    @staticmethod
    def _staple(paper, scale):
        big = pygame.Surface((160, 120), pygame.SRCALPHA)       # drawn large, then smoothed
        for colour, move, thick in (((60, 60, 56, 70), 9, 13), ((122, 125, 130), 0, 11),
                                    ((214, 217, 222), -3, 4)):
            pygame.draw.polygon(big, colour, [(20, 84 + move), (128, 22 + move),
                                              (128, 22 + move + thick), (20, 84 + move + thick)])
        size = round(30 * scale), round(22 * scale)
        paper.blit(pygame.transform.smoothscale(big, size), (round(16 * scale), round(20 * scale)))

    def _newspaper(self, scale):
        """A front page: the first line is the headline, the rest is set in columns."""
        s = scale * INK_DETAIL
        w, h = (round(n * s) for n in SHEETS["newsprint"])
        black, edge = (30, 28, 28), round(38 * s)
        inside = w - 2 * edge
        ink = pygame.Surface((w, h), pygame.SRCALPHA)
        ink.fill((*black, 0))

        def rule(y, thick, x=edge, wide=inside):
            pygame.draw.rect(ink, black, (x, y, wide, max(1, round(thick * s))))

        # the paper's name
        name = look.font("UnifrakturCook-Bold.ttf", round(50 * s)).render(NEWSPAPER, True, black)
        ink.blit(name, name.get_rect(midtop=(w // 2, round(10 * s))))
        y = round(76 * s)
        rule(y, 2.4)
        rule(y + round(4.5 * s), .7)
        y += round(14 * s)

        # the headline, as large as two full lines allow, narrowed like metal type
        words, squeeze = self.lines[0], .86
        for size in range(66, 20, -1):
            face = look.font("Tinos-Bold.ttf", round(size * s))
            parts = look.wrap(words, face, inside / squeeze)
            if len(parts) <= 2:
                break
        for part in parts:
            line = face.render(part, True, black)
            line = pygame.transform.smoothscale(line, (round(line.get_width() * squeeze), line.get_height()))
            ink.blit(line, line.get_rect(midtop=(w // 2, y)))
            y += round(size * .98 * s)
        y += round(12 * s)
        rule(y, .7)
        top = y + round(11 * s)

        # three columns, with a photo across the last two
        gap = round(20 * s)
        column = (inside - 2 * gap) // 3
        photo = texture("festival.png").convert(24)
        photo_w = column * 2 + gap
        photo_h = round(photo_w * photo.get_height() / photo.get_width() * .84)
        below = top + photo_h + round(16 * s)
        floor = h - round(34 * s)
        rooms = [(edge + n * (column + gap), below if n else top) for n in range(3)]
        for size in range(48, 20, -1):      # the largest type that fits, in half points
            body, pitch = look.font("Tinos-Regular.ttf", round(size / 2 * s)), round(size * .55 * s)
            rows = self._justify(body, column, round(13 * s))
            spaces = [(floor - start) // pitch for _, start in rooms]
            if len(rows) <= sum(spaces):
                break
        for n in range(sum(spaces) - len(rows)):            # level the last lines
            spaces[2 - n % 3] -= 1
        placed = 0
        for (x, start), space in zip(rooms, spaces):
            for n in range(space):
                if placed < len(rows):
                    for word, offset in rows[placed]:
                        ink.blit(body.render(word, True, black), (x + offset, start + n * pitch))
                    placed += 1
        for n in (1, 2):
            x = edge + n * (column + gap) - gap // 2
            start = top if n == 1 else below
            pygame.draw.rect(ink, black, (x, start, max(1, round(.6 * s)), floor - start))

        paper = pygame.transform.smoothscale(texture("newsprint.jpg").convert(24), (w, h))
        # the other side of the sheet, showing faintly through
        back = pygame.transform.flip(ink.subsurface((0, top, w, h - top)), True, False)
        back.set_alpha(12)
        paper.blit(back, (round(9 * s), top - round(8 * s)))
        paper.blit(back, (round(9 * s), top - h // 2))
        # the photo soaks into the paper; its blacks are only dark grey
        photo = pygame.transform.smoothscale(photo, (photo_w, round(photo_w * photo.get_height()
                                                                  / photo.get_width())))
        photo = photo.subsurface((0, (photo.get_height() - photo_h) // 2, photo_w, photo_h)).copy()
        lift = pygame.Surface(photo.get_size(), 0, 24)
        lift.fill((46, 43, 42))
        photo.blit(lift, (0, 0), special_flags=pygame.BLEND_RGB_MAX)
        where = (edge + column + gap, top)
        paper.blit(photo, where, special_flags=pygame.BLEND_RGB_MULT)
        pygame.draw.rect(paper, (70, 66, 62), (*where, photo_w, photo_h), max(1, round(.7 * s)))

        # letters print unevenly
        worn = spread(texture("ink.png").convert(24), (w, h))
        printed = paper.copy()
        printed.blit(ink, (0, 0))
        soak = pygame.Surface((w, h), 0, 24)
        soak.fill((255, 255, 255))
        soak.blit(worn, (0, 0), special_flags=pygame.BLEND_RGB_SUB)
        soak.blit(paper, (0, 0), special_flags=pygame.BLEND_RGB_MULT)
        printed.blit(soak, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
        printed.blit(paper, (0, 0), special_flags=pygame.BLEND_RGB_MIN)

        sheet = printed.convert_alpha()
        cut = pygame.transform.smoothscale(texture("newsprint_edge.png").convert(24), (w, h))
        outline = pygame.mask.from_threshold(cut, (255, 255, 255), (128, 128, 128))
        shape = outline.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0))
        sheet.blit(shape, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        size = tuple(round(n * scale) for n in SHEETS["newsprint"])
        return pygame.transform.rotozoom(pygame.transform.smoothscale(sheet, size), -1.1, 1)

    def _justify(self, face, width, indent):
        """Sets the article in full-width lines: [[(word, x), ...], ...]."""
        rows, space = [], face.size(" ")[0]
        for paragraph in self.lines[1:]:
            words = paragraph.split()
            if not words:
                continue
            sizes = [face.size(word)[0] for word in words]
            # best[n]: the most even way to set the words from n on (unevenness, where to break)
            best = [(0, 0)] * (len(words) + 1)
            for first in range(len(words) - 1, -1, -1):
                room, used, options = width - (0 if first else indent), 0, []
                for end in range(first + 1, len(words) + 1):
                    used += sizes[end - 1]
                    free = room - used - space * (end - first - 1)
                    if free < 0 and end > first + 1:
                        break
                    stretch = max(0, free) / max(1, end - first - 1) / space
                    uneven = 0 if end == len(words) else stretch ** 3
                    options.append((uneven + best[end][0], end))
                best[first] = min(options)
            first = 0
            while first < len(words):
                end, x = best[first][1], 0 if first else indent
                gap = space
                if end < len(words):
                    gap = (width - x - sum(sizes[first:end])) / max(1, end - first - 1)
                row = []
                for n in range(first, end):
                    row.append((words[n], round(x)))
                    x += sizes[n] + gap
                rows.append(row)
                first = end
        return rows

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
