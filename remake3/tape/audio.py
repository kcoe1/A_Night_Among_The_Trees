"""Sounds that loop, sounds that happen, and one piece of music at a time."""

import pygame

from .paths import ASSETS


class Audio:
    LOOPS = ("forest", "static", "hum", "buzz", "engine", "generator", "crowd")

    def __init__(self):
        self.on, self.volume = False, 1.0
        self.sounds, self.loops, self.levels = {}, {}, {}
        try:
            pygame.mixer.init(44100, -16, 2, 1024)
            pygame.mixer.set_num_channels(24)
            self.on = True
        except pygame.error:            # no sound card: play on in silence
            return
        for i, name in enumerate(self.LOOPS):
            channel = pygame.mixer.Channel(i)
            channel.play(self._get(name), -1)
            channel.set_volume(0)
            self.loops[name], self.levels[name] = channel, 0.0

    def _get(self, name):
        if name not in self.sounds:
            self.sounds[name] = pygame.mixer.Sound(str(ASSETS / "audio" / f"{name}.ogg"))
        return self.sounds[name]

    def hold(self, dt, **levels):
        """Eases each loop towards the loudness it should have now."""
        for name, channel in self.loops.items():
            want = levels.get(name, 0.0)
            self.levels[name] += (want - self.levels[name]) * min(1, dt * 3.5)
            channel.set_volume(self.levels[name] * self.volume)

    def play(self, name, level=1.0, side=0.0):
        if self.on and level > .01:
            channel = pygame.mixer.find_channel()
            if channel:
                channel.play(self._get(name))
                level *= self.volume
                channel.set_volume(level * min(1, 1 - side), level * min(1, 1 + side))

    def music(self, name, level=.6, times=-1):
        if self.on:
            pygame.mixer.music.load(str(ASSETS / "audio" / f"{name}.ogg"))
            pygame.mixer.music.set_volume(level * self.volume)
            pygame.mixer.music.play(times, fade_ms=900)

    def hush(self, seconds=1.0):
        if self.on:
            pygame.mixer.music.fadeout(int(seconds * 1000))
