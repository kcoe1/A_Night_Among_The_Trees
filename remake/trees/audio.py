"""One track at a time, as in the original game."""

import pygame

from .paths import RESOURCES


class Audio:
    def __init__(self, muted=False):
        self.level = 1.0
        self.muted = muted
        try:
            pygame.mixer.init()
            self.works = True
        except pygame.error:    # no sound card: play on in silence
            self.works = False

    def _apply_level(self):
        pygame.mixer.music.set_volume(0 if self.muted else self.level)

    def play(self, name, loop, level=None):
        if not self.works:
            return
        if level is not None:
            self.level = level
        pygame.mixer.music.load(str(RESOURCES / "assets" / "audio" / f"{name}.ogg"))
        self._apply_level()
        pygame.mixer.music.play(-1 if loop else 0)

    def replay(self):
        if self.works:
            pygame.mixer.music.play()

    def set_level(self, level):
        self.level = level
        if self.works:
            self._apply_level()

    def fade_out(self, seconds):
        if self.works:
            pygame.mixer.music.fadeout(int(seconds * 1000))

    def stop(self):
        if self.works:
            pygame.mixer.music.stop()

    def toggle_mute(self):
        self.muted = not self.muted
        if self.works:
            self._apply_level()
