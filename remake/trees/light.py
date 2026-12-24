"""The colour of the window, which drifts as a gradient from one moment to the next."""

import pygame

ROWS = 48           # how many bands the gradient is worked out in, before smoothing
SECONDS = 2.8       # how long a change of light takes
SPREAD = .45        # how far the bottom of the window lags behind the top


def ease(part):
    part = max(0, min(1, part))
    return part * part * (3 - 2 * part)


class Light:
    def __init__(self, colours):
        self.target = colours                   # (background, panel, ink)
        self.start = [colours] * ROWS
        self.began = -SECONDS
        self._layers = (None, None)

    def _rows(self, now):
        """The colours of each band at this moment."""
        done = (now - self.began) / SECONDS
        if done >= 1:
            return [self.target] * ROWS
        rows = []
        for n, start in enumerate(self.start):
            part = ease(done * (1 + SPREAD) - SPREAD * n / (ROWS - 1))
            rows.append(tuple(tuple(a + (b - a) * part for a, b in zip(old, new))
                              for old, new in zip(start, self.target)))
        return rows

    def shift(self, colours, now):
        """Heads for new colours, from wherever the light is now."""
        if colours != self.target:
            self.start = self._rows(now)
            self.target, self.began = colours, now

    def layers(self, size, now):
        """Three pictures the size of the window: background, panels and drawing ink."""
        settled = now - self.began >= SECONDS
        key = (size, self.target)
        if settled and self._layers[0] == key:
            return self._layers[1]
        rows = self._rows(now)
        layers = []
        for n in range(3):
            strip = pygame.Surface((2, ROWS), 0, 24)
            for y, row in enumerate(rows):
                strip.fill([round(c) for c in row[n]], (0, y, 2, 1))
            layers.append(pygame.transform.smoothscale(strip, size))
        self._layers = (key if settled else None, layers)
        return layers
