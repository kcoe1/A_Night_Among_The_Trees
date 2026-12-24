"""Papers the player reads, held up in front of everything else."""

import random
from functools import lru_cache

import pygame

from . import look
from .paths import RESOURCES
from .popups import Popup

SHEETS = {      # width and height of one sheet at the design size
    "notebook": (550, 640), "office": (640, 690), "newsprint": (860, 720),
    "card": (600, 690), "floor": (760, 700)}
TORN_NOTEBOOK = (620, 640)
SPACING = {"notebook": 28, "office": 25, "newsprint": 23, "card": 42, "floor": 24}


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


class PaperPage(Popup):
    """An open notebook (two pages at a time), or one loose sheet."""
    def __init__(self, style, torn, now):
        super().__init__(now)
        self.paper, self.hand = look.PAGES[style]
        self.torn = torn
        self.bound = self.paper == "notebook" and not torn
        self.lines = []         # text, or ("art", drawing)
        self.headings = set()   # which lines are underlined
        self.prompt = ""
        self.turned = 0         # which page, or pair of pages, is showing
        self.spreads = 1
        self._cache = (None, None, None)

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
            if self.paper == "office":      # an excerpt: ripped along the top and bottom
                top = [(x, chance.uniform(0, 8 * scale)) for x in range(0, w + step, step)]
                low = [(x, h - chance.uniform(0, 16 * scale)) for x in range(w, -step, -step)]
                pygame.draw.polygon(paper, colour, top + low)
            else:                           # pulled out of the notebook, away from its spine
                left = [(chance.uniform(0, 11 * scale), y) for y in range(h, -step, -step)]
                pygame.draw.polygon(paper, [min(255, c + 12) for c in colour], left + [(w, 0), (w, h)])
                pygame.draw.polygon(paper, colour, [(x + chance.uniform(2, 5) * scale, y) for x, y in left]
                                    + [(w, 0), (w, h)])
        else:
            paper.fill(colour)
        if self.paper == "office":
            grain = pygame.transform.smoothscale(texture("office.jpg").convert(24), size)
            paper.fill((255, 255, 255, 0), special_flags=pygame.BLEND_RGBA_MAX)
            paper.blit(grain, (0, 0), special_flags=pygame.BLEND_RGB_MULT)
            if not self.torn and self.hand != "pencil":
                self._staple(paper, scale)
        elif self.paper == "notebook":
            for y in range(round(62 * scale), h - round(20 * scale), self._pitch(scale)):
                pygame.draw.line(paper, look.RULE, (round(12 * scale) if self.torn else 0, y), (w, y))
            x = round(48 * scale)
            pygame.draw.line(paper, look.MARGIN, (x, 0), (x, h))
        elif self.paper == "card":
            ink = look.HANDS[self.hand][2]
            for inset, thick in ((16, 2), (23, 1)):
                pygame.draw.rect(paper, ink, paper.get_rect().inflate(-2 * inset * scale, -2 * inset * scale),
                                 max(1, round(thick * scale)))
            pygame.draw.circle(paper, (70, 58, 40), (w // 2 + 2, round(33 * scale) + 2), round(7 * scale))
            pygame.draw.circle(paper, (176, 142, 74), (w // 2, round(33 * scale)), round(7 * scale))
            pygame.draw.circle(paper, (226, 200, 140), (w // 2 - 2, round(31 * scale)), round(2.4 * scale))
        elif self.paper == "floor":
            tile = round(95 * scale)        # white floor tiles under a strange, dark light
            for x in range(0, w + 1, tile):
                pygame.draw.line(paper, (32, 25, 50), (x, 0), (x, h))
            for y in range(0, h + 1, tile):
                pygame.draw.line(paper, (32, 25, 50), (0, y), (w, y))
        return paper

    def _pitch(self, scale):
        return max(10, round(SPACING[self.paper] * scale))

    # --- putting them together ---

    def picture(self, scale):
        """The whole paper as one image."""
        if self.paper == "newsprint":
            return self._newspaper(scale)
        size = TORN_NOTEBOOK if self.paper == "notebook" and self.torn else SHEETS[self.paper]
        w, h = (round(n * scale) for n in size)
        if len(self.lines) == 1 and isinstance(self.lines[0], tuple):
            return self._page_of_drawing((w, h), scale)

        self._measuring = self._face(scale)
        across = 2 if self.bound else 1
        left = round({"notebook": 58, "card": 46, "floor": 70}.get(self.paper, 64) * scale)
        width = w - left - round({"notebook": 20, "card": 40}.get(self.paper, 60) * scale)
        first, last = round((92 if self.paper == "card" else 62) * scale), h - round(28 * scale)
        pitch = self._pitch(scale)
        sheets, y = [self._blank((w, h), scale)], first
        for number, line in enumerate(self.lines):
            if self.paper == "card" and number == 0:        # the sign's printed title
                size = 30
                while look.font("Tinos-Bold.ttf", round(size * scale)).size(line)[0] > width:
                    size -= 1
                title = look.font("Tinos-Bold.ttf", round(size * scale)).render(
                    line, True, look.HANDS[self.hand][2])
                sheets[-1].blit(title, title.get_rect(midbottom=(w // 2, y)))
                y += pitch
                continue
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
        return self._bind(shown[0], shown[1] if len(shown) > 1 else self._blank((w, h), scale), scale)

    def _page_of_drawing(self, size, scale):
        """A drawing on its own: across the open notebook, or on one loose sheet."""
        sheet = self._blank(size, scale)
        if self.bound:
            sheet = self._bind(sheet, self._blank(size, scale), scale)
        w, h = sheet.get_size()
        if self.hand == "girl":         # the first page of a notebook is on the right
            picture = self._drawing(self.lines[0][1], w // 2 - round(110 * scale), round(30 * scale))
            sheet.blit(picture, picture.get_rect(center=(w * 3 // 4 + round(14 * scale), h // 2)))
            return sheet
        picture = self._drawing(self.lines[0][1], w - round(110 * scale), round(30 * scale))
        sheet.blit(picture, picture.get_rect(center=(w // 2, h // 2)))
        return sheet

    def _bind(self, left, right, scale):
        """Two pages of the open notebook, lying on its dark blue cover."""
        w, h = left.get_size()
        edge, leaf = round(13 * scale), max(1, round(2 * scale))
        book = pygame.Surface((w * 2 + 2 * edge, h + 2 * edge), pygame.SRCALPHA)
        pygame.draw.rect(book, look.COVER, book.get_rect(), border_radius=round(9 * scale))
        for n in range(3, 0, -1):           # the pages underneath
            tone = [c - 14 * n for c in look.PAPER["notebook"]]
            pygame.draw.rect(book, tone, (edge - n * leaf, edge, w * 2 + 2 * n * leaf, h + n * leaf))
        book.blit(left, (edge, edge))
        book.blit(right, (edge + w, edge))
        fold = round(30 * scale)
        for d in range(fold):
            shade = pygame.Surface((1, h), pygame.SRCALPHA)
            shade.fill((70, 56, 40, round(72 * (1 - d / fold) ** 2)))
            book.blit(shade, (edge + w - 1 - d, edge))
            book.blit(shade, (edge + w + d, edge))
        chance = random.Random(5)           # what is left of the pages that were ripped out
        stub = [(edge + w, edge + y) for y in (0, h)][::-1]
        ragged = [(edge + w + chance.uniform(3, 9) * scale, edge + y) for y in range(0, h, max(4, round(9 * scale)))]
        pygame.draw.polygon(book, [c - 22 for c in look.PAPER["notebook"]], stub + ragged)
        pygame.draw.line(book, (150, 138, 112), (edge + w, edge), (edge + w, edge + h))
        for y in range(round(40 * scale), h, round(92 * scale)):        # stitches
            pygame.draw.line(book, (120, 108, 88), (edge + w, edge + y), (edge + w, edge + y + round(20 * scale)),
                             max(1, round(2 * scale)))
        return book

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

    def draw(self, screen, scale, now, mouse=None):
        key = (scale, self.turned, len(self.lines))
        if self._cache[0] != key:
            picture = self.picture(scale)
            shadow = pygame.mask.from_surface(picture).to_surface(
                setcolor=(0, 0, 0, 90), unsetcolor=(0, 0, 0, 0))
            self._cache = (key, picture, shadow)
        _, picture, shadow = self._cache
        self.show(screen, picture, scale, now, shadow, lift=16)
        note = self.prompt
        if self.turned < self.spreads - 1:
            note = "Press space to turn the page."
        words = look.font("quiet", round(18 * scale)).render(note, True, look.TEXT)
        words.set_alpha(round(255 * self.amount(now)))
        screen.blit(words, words.get_rect(midbottom=(screen.get_width() // 2,
                                                     screen.get_height() - round(10 * scale))))
