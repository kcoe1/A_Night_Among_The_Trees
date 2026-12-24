"""Draws the world small, then plays it through an old television."""

import json
import math

import moderngl
import numpy as np
import pygame

from . import shaders
from .paths import ASSETS

LOW = (640, 360)            # the picture on the tape
SMALL = (256, 184)          # the picture on the handheld
KEEP = 72                   # remembered frames, for rewinding
KEEP_SIZE = (320, 180)


def perspective(fov, aspect, near, far):
    f = 1 / math.tan(math.radians(fov) / 2)
    return np.array([[f / aspect, 0, 0, 0], [0, f, 0, 0],
                     [0, 0, (far + near) / (near - far), 2 * far * near / (near - far)], [0, 0, -1, 0]], "f4")


def looking(eye, yaw, pitch, tilt=0.0):
    """Yaw 0 faces -z (north). Returns the view matrix and the direction."""
    d = np.array([math.sin(yaw) * math.cos(pitch), math.sin(pitch), -math.cos(yaw) * math.cos(pitch)])
    side = np.array([math.cos(yaw), 0, math.sin(yaw)])
    up = np.cross(side, d)
    side, up = side * math.cos(tilt) + up * math.sin(tilt), up * math.cos(tilt) - side * math.sin(tilt)
    m = np.eye(4)
    m[0, :3], m[1, :3], m[2, :3] = side, up, -d
    m[:3, 3] = -m[:3, :3] @ np.array(eye)
    return m.astype("f4"), d


class Renderer:
    def __init__(self, world):
        self.gl = gl = moderngl.create_context()
        s = shaders
        self.sky = gl.program(s.SKY_V, s.SKY_F)
        self.ground = gl.program(s.GROUND_V, s.GROUND_F)
        self.box = gl.program(s.BOX_V, s.BOX_F)
        self.sprite = gl.program(s.SPRITE_V, s.SPRITE_F)
        self.copy = gl.program(s.FLAT_V, s.COPY_F)
        self.blur = gl.program(s.FLAT_V, s.BLUR_F)
        self.tube = gl.program(s.FLAT_V, s.TUBE_F)

        full = gl.buffer(np.array([-1, -1, 1, -1, -1, 1, 1, 1], "f4").tobytes())
        self.full = {p: gl.vertex_array(p, [(full, "2f", "at")]) for p in (self.sky, self.copy, self.blur, self.tube)}
        q = 160.0
        self.floor = gl.vertex_array(self.ground, [(gl.buffer(np.array([-q, -q, q, -q, -q, q, q, q], "f4").tobytes()), "2f", "at")])

        self.sheet = self._picture(ASSETS / "sprites.webp")
        self.sheet.build_mipmaps(max_level=3)
        self.sheet.filter = moderngl.LINEAR_MIPMAP_LINEAR, moderngl.NEAREST
        self.patches = json.loads((ASSETS / "sprites.json").read_text())
        self.screen_picture = gl.texture((320, 180), 3, alignment=1)
        self.screen_picture.filter = moderngl.LINEAR, moderngl.LINEAR

        self.corners = gl.buffer(np.array([-.5, 0, .5, 0, -.5, 1, .5, 1], "f4").tobytes())
        self.moving = gl.buffer(reserve=13 * 4 * 512, dynamic=True)
        self.moving_vao = self._sprite_vao(self.moving)

        self.low = self._target(LOW)
        self.small = self._target(SMALL)
        self.bright = [self._target((160, 90), False) for _ in range(2)]
        self.words = gl.texture(LOW, 4)
        self.words.filter = moderngl.NEAREST, moderngl.NEAREST
        self.memory = gl.texture_array((*KEEP_SIZE, KEEP), 3)
        self.memory.filter = moderngl.LINEAR, moderngl.LINEAR
        self.keeper = self._target(KEEP_SIZE, False)
        self.kept = 0
        self.load(world)

    def load(self, world):
        """Hands a whole side of the tape to the graphics card."""
        self.plan = self.gl.texture(world.plan.shape[1::-1], 3, world.plan.tobytes(), alignment=1)
        self.plan.filter = moderngl.LINEAR, moderngl.LINEAR
        self.boxes = self._boxes(world.build.data())
        self.bus = self._boxes(world.bus.data())
        self.door = self._boxes(world.leaf.data())
        self.trees, self.tree_count = self._sprites(world.sprites)

    # --- setting up ---

    def _picture(self, path):
        image = pygame.image.load(str(path)).convert_alpha()
        return self.gl.texture(image.get_size(), 4, pygame.image.tobytes(image, "RGBA"))

    def _target(self, size, depth=True):
        colour = self.gl.texture(size, 3, dtype="f2")
        colour.filter = moderngl.LINEAR, moderngl.LINEAR
        colour.repeat_x = colour.repeat_y = False
        return self.gl.framebuffer(colour, self.gl.depth_renderbuffer(size) if depth else None)

    def _boxes(self, data):
        return self.gl.vertex_array(self.box, [(self.gl.buffer(data.tobytes()), "3f 3f 3f 2f 2f", "at", "facing", "tint", "on", "kind")])

    def _sprite_vao(self, buffer):
        return self.gl.vertex_array(self.sprite, [(self.corners, "2f", "corner"),
                                                  (buffer, "3f 2f 4f 4f/i", "at", "size", "patch", "nature")])

    def _rows(self, sprites):
        """[(name, x, y, z, scale, glow, layer, sway, seed)] as numbers for the graphics card."""
        out = np.empty((len(sprites), 13), "f4")
        for i, (name, x, y, z, scale, glow, layer, sway, seed) in enumerate(sprites):
            p = self.patches[name]
            out[i] = (x, y, z, p["size"][0] * scale, p["size"][1] * scale, *p["uv"], glow, layer, sway, seed)
        return out

    def _sprites(self, sprites):
        rows = self._rows(sprites)
        return self._sprite_vao(self.gl.buffer(rows.tobytes())), len(rows)

    # --- every frame ---

    def show_on_screens(self, surface):
        """Puts a 320x180 picture on every television in the world."""
        self.screen_picture.write(pygame.image.tobytes(surface, "RGB"))

    def scene(self, target, view, sprites):
        """Draws the world into `target` as seen by `view`."""
        gl = self.gl
        target.use()
        gl.viewport = (0, 0, *target.size)
        gl.clear(0, 0, 0, 1)
        matrix, look = looking(view.eye, view.yaw, view.pitch, view.tilt)
        proj = perspective(view.fov, target.width / target.height, .06, 400)
        vp = proj @ matrix
        ex, _, ez = view.eye
        lamps = sorted(view.lamps, key=lambda l: math.hypot(l[0] - ex, l[2] - ez) - l[3])[:16]
        at = np.zeros((16, 4), "f4")
        colour = np.zeros((16, 3), "f4")
        for i, (x, y, z, reach, c) in enumerate(lamps):
            at[i], colour[i] = (x, y, z, reach), c
        moon = np.array(view.moon) / np.linalg.norm(view.moon)
        for p in (self.sky, self.ground, self.box, self.sprite):
            values = dict(view_proj=vp.T.tobytes(), eye=tuple(view.eye), look=tuple(look), time=view.time,
                          fog_colour=tuple(view.fog), ambient=tuple(view.ambient), fog_density=view.density,
                          moon_dir=tuple(moon), flash=view.flash, channel=view.channel, lamp_count=len(lamps),
                          lamp_at=at.tobytes(), lamp_colour=colour.tobytes())
            for name, value in values.items():
                if name in p:
                    if isinstance(value, bytes):
                        p[name].write(value)
                    else:
                        p[name].value = value
        gl.disable(moderngl.BLEND | moderngl.CULL_FACE)
        gl.disable(moderngl.DEPTH_TEST)
        if not view.indoors:
            self.sky["unproject"].write(np.linalg.inv(vp).T.astype("f4").tobytes())
            self.full[self.sky].render(moderngl.TRIANGLE_STRIP)
        gl.enable(moderngl.DEPTH_TEST)
        self.sheet.use(0)
        self.plan.use(1)
        self.screen_picture.use(2)
        self.sprite["sheet"].value = 0
        self.ground["plan"].value = 1
        self.box["screen_picture"].value = 2
        self.box["ride"].value = view.ride
        self.box["power"].value = view.power
        self.box["move"].value, self.box["turn"].value = (0, 0, 0), 0
        self.boxes.render()
        for x, z, turn in view.doors:
            self.box["move"].value, self.box["turn"].value = (x, 0, z), turn
            self.door.render()
        if view.bus:
            self.box["move"].value, self.box["turn"].value = view.bus[:3], view.bus[3]
            self.bus.render()
        if not view.indoors:
            self.floor.render(moderngl.TRIANGLE_STRIP)
            self.trees.render(moderngl.TRIANGLE_STRIP, instances=self.tree_count)
        solid = [s for s in sprites if s[5] <= 1.5][:300]
        light = [s for s in sprites if s[5] > 1.5][:200]
        for group, adding in ((solid, False), (light, True)):
            if group:
                self.moving.orphan()
                self.moving.write(self._rows(group).tobytes())
                if adding:
                    gl.enable(moderngl.BLEND)
                    gl.blend_func = moderngl.ONE, moderngl.ONE
                    target.depth_mask = False
                self.moving_vao.render(moderngl.TRIANGLE_STRIP, instances=len(group))
        target.depth_mask = True
        gl.disable(moderngl.BLEND)

    def read_small(self):
        """The handheld's picture, as a surface to put in its frame."""
        raw = np.frombuffer(self.small.read(components=3, dtype="f1"), "u1").reshape(SMALL[1], SMALL[0], 3)
        return pygame.image.frombuffer(np.ascontiguousarray(raw[::-1]).tobytes(), SMALL, "RGB")

    def remember(self):
        """Keeps this frame, so it can be rewound."""
        self.keeper.use()
        self.gl.viewport = (0, 0, *KEEP_SIZE)
        self.gl.disable(moderngl.DEPTH_TEST | moderngl.BLEND)
        self.low.color_attachments[0].use(0)
        self.copy["picture"].value = 0
        self.full[self.copy].render(moderngl.TRIANGLE_STRIP)
        self.memory.write(self.keeper.read(components=3, dtype="f1", alignment=1), (0, 0, self.kept % KEEP, *KEEP_SIZE, 1), alignment=1)
        self.kept += 1

    def tube_out(self, window, words, now, static=0.0, rewind=-1.0, roll=0.0, strength=1.0, dark=0.0, wash=(1, 1, 1)):
        """The finished picture, on the glass."""
        gl = self.gl
        gl.disable(moderngl.DEPTH_TEST | moderngl.BLEND)
        source = self.low.color_attachments[0]
        for i, step in enumerate(((1 / 160, 0), (0, 1 / 90), (2.2 / 160, 0), (0, 2.2 / 90))):
            target = self.bright[i % 2]
            target.use()
            gl.viewport = (0, 0, 160, 90)
            source.use(0)
            self.blur["picture"].value = 0
            self.blur["step_by"].value = step
            self.blur["floor_at"].value = .42 if i == 0 else 0
            self.full[self.blur].render(moderngl.TRIANGLE_STRIP)
            source = target.color_attachments[0]
        gl.screen.use()
        gl.screen.clear(0, 0, 0, 1)
        w, h = window
        scale = min(w / 16, h / 9)
        vw, vh = int(16 * scale), int(9 * scale)
        gl.viewport = ((w - vw) // 2, (h - vh) // 2, vw, vh)
        self.words.write(pygame.image.tobytes(words, "RGBA"))
        for unit, texture in enumerate((self.low.color_attachments[0], source, self.words, self.memory)):
            texture.use(unit)
        t = self.tube
        for name, value in dict(picture=0, bloom=1, words=2, memory=3, lines=LOW, time=now % 1000, static_level=static,
                                rewind=rewind, roll=roll, strength=strength, dark=dark, wash=wash).items():
            if name in t:
                t[name].value = value
        self.full[t].render(moderngl.TRIANGLE_STRIP)
