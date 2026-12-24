"""Everyone (and everything) that walks into a scene."""

import math
import random

import numpy as np
import skia

from brush import *


def hooded(layer, x, base, tall, dark="#0a0b12", rim="#7f93c8", eyes="#f3e6b4", staff=True, glow=None, seed=4, side=1):
    """The stranger: a long coat, a furred hood, a staff. Two points of light where a face should be."""
    s = tall / 400
    P = lambda a, b: (x + a * s, base - b * s)
    if staff:
        layer.line(curve([P(-92, -6), P(-86, 150), P(-94, 300), P(-88, 412)]), mix(dark, "#3a2c20", .4), 9 * s)
        layer.line(curve([P(-88, 408), P(-112, 430), P(-104, 452), P(-82, 440)]), mix(dark, "#3a2c20", .4), 8 * s)
        layer.line(curve([P(-88, -6), P(-82, 150), P(-90, 300), P(-84, 410)]), rim, 1.6 * s, 110)
    coat = curve([P(0, 392), P(40, 372), P(58, 330), P(84, 286), P(98, 200), P(104, 90), P(122, -4), P(60, 6), P(8, -6),
                  P(-50, 8), P(-116, -4), P(-100, 96), P(-94, 200), P(-80, 288), P(-56, 330), P(-40, 372)], True)
    layer.c.drawPath(coat, paint(shader=linear((P(0, 392), P(0, 0)), [mix(dark, "#2a2436", .55), dark, mix(dark, "#000000", .5)])))
    for a in (-62, -30, 6, 38, 70):
        layer.line(curve([P(a * .6, 270), P(a * .9, 150), P(a * 1.25, 4)]), "#000000", 5 * s, 110, blur=2 * s)
        layer.line(curve([P(a * .6 + 7, 262), P(a * .9 + 8, 150), P(a * 1.25 + 9, 8)]), rim, 1.5 * s, 36)
    arm = curve([P(-58, 292), P(-96, 250), P(-104, 206), P(-88, 192), P(-70, 214), P(-44, 246)], True)
    layer.fill(arm, mix(dark, "#2a2436", .35))
    layer.oval(*P(-92, 200), 12 * s, 14 * s, mix(dark, "#6d5a4c", .5))
    r = random.Random(seed)                          # fur around the hood
    for k in range(74):
        a = -math.pi * .16 + math.pi * 1.32 * k / 73
        cx, cy = P(0, 336)
        px, py = cx - math.cos(a) * 45 * s, cy - math.sin(a) * 52 * s
        n = r.uniform(11, 21) * s
        lit = side * -math.cos(a) > .1
        layer.line([(px, py), (px - math.cos(a + r.uniform(-.5, .5)) * n, py - math.sin(a + r.uniform(-.5, .5)) * n)],
                   mix(dark, rim, .52 if lit else .2), 2.6 * s, 230)
    layer.oval(*P(0, 332), 38 * s, 47 * s, "#020203")
    layer.oval(*P(0, 330), 32 * s, 41 * s, "#000000", blur=4 * s)
    for ex in (-13, 13):
        layer.oval(*P(ex, 338), 4.6 * s, 5.4 * s, eyes)
        if glow:
            glow.light(*P(ex, 338), 30 * s, eyes, .8)
    edge = [P(40, 372), P(58, 330), P(84, 286), P(98, 200), P(104, 90), P(120, 2)] if side > 0 else \
           [P(-40, 372), P(-56, 330), P(-80, 288), P(-94, 200), P(-100, 96), P(-114, 2)]
    layer.line(curve(edge), rim, 2.6 * s, 190)
    layer.line(curve(edge), rim, 9 * s, 46, blur=5 * s)


def eyes_pair(layer, glow, x, y, size, colour="#ffd766", tilt=.12, slit=True):
    for way in (-1, 1):
        cx = x + way * size * 1.45
        layer.c.save()
        layer.c.translate(cx, y)
        layer.c.rotate(way * -math.degrees(tilt))
        layer.fill(curve([(-size, 0), (0, -size * .52), (size, 0), (0, size * .44)], True), colour)
        if slit:
            layer.oval(0, 0, size * .16, size * .4, "#120c02")
        layer.c.restore()
        glow.light(cx, y, size * 6, colour, .5)


def wolf(layer, glow, x, base, size, dark="#07090d", rim="#54688c", seed=1, flip=False):
    s = size / 200 * (-1 if flip else 1)
    k = size / 200
    P = lambda a, b: (x + a * s, base - b * k)
    body = curve([P(-150, 92), P(-120, 128), P(-40, 122), P(30, 128), P(70, 150), P(92, 184), P(84, 210), P(104, 196),
                  P(112, 214), P(122, 190), P(150, 172), P(186, 150), P(184, 140), P(150, 134), P(126, 120), P(110, 84),
                  P(100, 40), P(104, 2), P(84, 0), P(78, 44), P(56, 66), P(48, 4), P(28, 2), P(32, 62), P(-40, 64),
                  P(-78, 58), P(-74, 4), P(-96, 2), P(-106, 50), P(-122, 4), P(-140, 4), P(-136, 60)], True)
    layer.fill(body, dark)
    r = random.Random(seed)
    for _ in range(90):
        t = r.random()
        a, b = -140 + 230 * t, 118 + 18 * math.sin(t * 5) + (max(0, t - .75) * 200)
        layer.line([P(a, b), P(a - 10, b + r.uniform(4, 16))], mix(dark, rim, r.uniform(.2, .8)), 2 * k, 170)
    layer.line(curve([P(-150, 92), P(-190, 84), P(-216, 58)]), dark, 16 * k)
    ex, ey = P(142, 166)
    layer.oval(ex, ey, 4.4 * k, 3.4 * k, "#ffd25e")
    glow.light(ex, ey, 34 * k, "#ffc94e", .75)


def girl(layer, glow, x, base, s, light="#b78cff"):
    """The passenger: a pale red hoodie, dark hair, looking away."""
    P = lambda a, b: (x + a * s, base - b * s)
    hood = "#9c4a55"
    body = curve([P(-150, 0), P(-138, 120), P(-104, 196), P(-46, 226), P(40, 226), P(104, 196), P(142, 118), P(156, 0)], True)
    layer.c.drawPath(body, paint(shader=linear((P(-150, 200), P(150, 0)), ["#d0707c", hood, "#4a2130"])))
    layer.fill(curve([P(-74, 210), P(-88, 280), P(-60, 330), P(40, 334), P(84, 282), P(78, 206), P(0, 176)], True), "#6d2f3e")
    hair = curve([P(-66, 226), P(-84, 300), P(-70, 380), P(-14, 412), P(52, 396), P(78, 330), P(70, 250), P(60, 196),
                  P(20, 214), P(-30, 206)], True)
    layer.c.drawPath(hair, paint(shader=linear((P(-80, 400), P(80, 200)), ["#4b3350", "#1c1424", "#120c18"])))
    face = curve([P(-56, 336), P(-60, 300), P(-68, 288), P(-58, 280), P(-56, 262), P(-40, 244), P(-10, 246), P(14, 270),
                  P(18, 330), P(-10, 360), P(-40, 362)], True)
    layer.c.drawPath(face, paint(shader=linear((P(-66, 300), P(20, 290)), ["#f1d3c8", "#c79aa0", "#6d4a60"])))
    for k, (a, b) in enumerate(((-36, 356), (-14, 368), (8, 362), (22, 340), (30, 312), (30, 280))):
        layer.line(curve([P(a + 16, b + 34), P(a, b), P(a - 4 + k * 4, b - 40 - k * 9)]), "#1c1424", 17 * s)
        layer.line(curve([P(a + 12, b + 30), P(a - 3, b), P(a - 7 + k * 4, b - 34 - k * 9)]), "#7a5a8c", 1.8 * s, 120)
    layer.line(curve([P(-52, 312), P(-42, 306), P(-30, 311)]), "#2a1722", 3.4 * s)            # lowered lashes
    layer.line(curve([P(-54, 326), P(-42, 331), P(-30, 327)]), "#5a3a48", 2.2 * s, 170)
    layer.line(curve([P(-57, 270), P(-49, 268), P(-41, 270)]), "#9d5560", 2.6 * s)
    layer.line(curve([P(-44, 303), P(-47, 290), P(-45, 278)]), "#ffffff", 2 * s, 150)         # a tear
    layer.fill(curve([P(-90, 226), P(-60, 190), P(0, 168), P(70, 184), P(96, 232), P(60, 206), P(0, 194), P(-56, 208)], True), hood)
    layer.line(curve([P(-90, 226), P(-60, 192), P(0, 170), P(70, 186)]), "#eb97a0", 3 * s, 150)
    layer.line(curve([P(-150, 4), P(-138, 120), P(-104, 194), P(-88, 224)]), light, 4 * s, 170)
    layer.line(curve([P(-84, 300), P(-70, 378), P(-14, 410)]), light, 3 * s, 170)
    glow.light(*P(-100, 300), 260 * s, light, .20)


def ravenlock(layer, glow, x, base, s, eyes=False, smile=True, warm="#ffb45e", glasses=True):
    """Ms. Ravenlock, lit by a candle from below."""
    P = lambda a, b: (x + a * s, base - b * s)
    robe = curve([P(-190, 0), P(-168, 130), P(-122, 216), P(-52, 250), P(52, 250), P(122, 216), P(168, 130), P(190, 0)], True)
    layer.c.drawPath(robe, paint(shader=linear((P(-190, 200), P(190, 0)), ["#2a1c22", "#120b10", "#060406"])))
    for a in (-96, -44, 40, 96):
        layer.line(curve([P(a * .5, 236), P(a, 120), P(a * 1.35, 0)]), "#3d2830", 3 * s, 130)
    r = random.Random(8)
    for k in range(230):                                # short tight curls
        a, d = r.uniform(0, math.tau), r.random() ** .5
        px, py = math.cos(a) * 104 * d, 372 + math.sin(a) * 92 * d
        if abs(px) < 52 and py < 384:
            continue
        cx, cy = P(px, py)
        q = r.uniform(11, 20) * s
        layer.oval(cx, cy, q, q, mix("#0c080c", "#2c1d24", r.random()))
        layer.line(curve([(cx - q * .6, cy), (cx, cy - q * .6), (cx + q * .6, cy)]), "#6b4a4c", 1.4 * s, r.randint(20, 110))
    face = curve([P(-62, 400), P(-70, 346), P(-60, 292), P(-34, 256), P(0, 246), P(34, 256), P(60, 292), P(70, 346), P(62, 400),
                  P(0, 420)], True)
    layer.c.drawPath(face, paint(shader=radial(P(-14, 270), 170 * s, ["#f0c79a", "#c48f72", "#6d4644", "#2c1a20"], [0, .35, .72, 1])))
    for a, b, c, d in ((-44, 306, -24, 290), (44, 306, 24, 290), (-30, 272, -16, 262), (30, 272, 16, 262), (-24, 388, 24, 390)):
        layer.line(curve([P(a, b), P((a + c) / 2 + 3, (b + d) / 2 - 3), P(c, d)]), "#5b342f", 2.2 * s, 120)
    layer.line(curve([P(-3, 344), P(-9, 312), P(4, 306)]), "#5b342f", 2.6 * s, 170)
    for way in (-1, 1):
        cx, cy = P(way * 34, 346)
        if eyes or not glasses:
            layer.oval(cx, cy, 17 * s, 11 * s, "#e9e6dc")
            layer.oval(cx, cy, 9 * s, 9 * s, "#c3cbd0")
            layer.oval(cx, cy, 4 * s, 4 * s, "#9aa6ae")
            layer.line(curve([P(way * 34 - 18, 348), P(way * 34, 360), P(way * 34 + 18, 348)]), "#2c1a20", 3.4 * s)
            glow.light(cx, cy, 36 * s, "#dfeaf0", .35)
        if glasses:
            layer.oval(cx, cy, 33 * s, 29 * s, "#cfc4a8", 205)
            layer.c.drawOval(skia.Rect.MakeLTRB(cx - 33 * s, cy - 29 * s, cx + 33 * s, cy + 29 * s),
                             paint(shader=linear((P(way * 34, 376), P(way * 34, 316)), ["#8d8a80", "#e6d7ae", "#ffd59a"]), alpha=235))
            layer.line(curve([P(way * 34 - 20, 332), P(way * 34 - 4, 328), P(way * 34 + 16, 334)]), "#fff3d0", 4 * s, 200, blur=1.5)
            layer.oval(cx, cy, 33 * s, 29 * s, "#1a1210", width=3 * s)
            glow.light(cx, cy + 6 * s, 52 * s, warm, .32)
    if glasses:
        layer.line(curve([P(-3, 350), P(0, 354), P(3, 350)]), "#1a1210", 3 * s)
    lips = curve([P(-26, 283 if smile else 276), P(0, 274), P(26, 283 if smile else 276)])
    layer.line(lips, "#3e1820", 3.6 * s)
    layer.line(curve([P(-122, 214), P(-52, 248), P(0, 236), P(52, 248)]), warm, 3 * s, 80)
    layer.line(curve([P(-60, 294), P(-34, 258), P(0, 248), P(34, 258)]), warm, 3.4 * s, 170)


def driver(layer, glow, x, base, s, light="#c08bff"):
    """The bus driver, from behind and to one side. He never quite turns round."""
    P = lambda a, b: (x + a * s, base - b * s)
    body = curve([P(-176, 0), P(-166, 150), P(-118, 226), P(-40, 256), P(44, 254), P(112, 222), P(150, 140), P(160, 0)], True)
    layer.c.drawPath(body, paint(shader=linear((P(-170, 220), P(150, 0)), ["#5b3a86", "#2b1a48", "#0f0920"])))
    layer.line(curve([P(-6, 250), P(6, 130), P(0, 0)]), "#150c28", 5 * s, 170)
    layer.fill(curve([P(-44, 246), P(-40, 296), P(36, 296), P(42, 244), P(0, 226)], True), "#8f6a62")
    layer.fill([P(-60, 254), P(-6, 226), P(56, 250), P(50, 268), P(-54, 272)], "#cfc4dd", 220)
    head = curve([P(-62, 330), P(-60, 388), P(-30, 420), P(28, 418), P(58, 384), P(64, 340), P(76, 326), P(66, 314), P(58, 286),
                  P(20, 270), P(-34, 276)], True)
    layer.c.drawPath(head, paint(shader=linear((P(-62, 340), P(76, 330)), ["#3a2838", "#8d6660", "#d7a894"])))
    layer.fill(curve([P(-66, 360), P(-60, 300), P(-34, 282), P(-10, 320), P(10, 372), P(0, 400)], True), "#17101f")
    layer.oval(*P(-6, 334), 10 * s, 17 * s, "#a87a70")
    cap = curve([P(-72, 384), P(-74, 432), P(-20, 460), P(52, 446), P(76, 404), P(70, 382)], True)
    layer.c.drawPath(cap, paint(shader=linear((P(-70, 450), P(70, 380)), ["#3d2a63", "#160e29"])))
    layer.fill(curve([P(8, 392), P(72, 396), P(118, 374), P(74, 372)], True), "#0b0716")
    layer.line(curve([P(-72, 388), P(0, 396), P(74, 384)]), "#c9a9ff", 3 * s, 130)
    layer.line(curve([P(66, 340), P(76, 326), P(66, 314), P(58, 288)]), light, 3 * s, 200)
    layer.line(curve([P(76, 404), P(52, 446), P(-20, 459)]), light, 3 * s, 190)
    layer.line(curve([P(44, 253), P(112, 221), P(150, 140), P(160, 4)]), light, 4 * s, 190)


def margaret(layer, glow, x, base, s, light="#9fc4ff", warm="#ffcf96"):
    """The hood comes down."""
    P = lambda a, b: (x + a * s, base - b * s)
    coat = curve([P(-190, 0), P(-170, 130), P(-120, 214), P(-46, 240), P(46, 240), P(120, 214), P(170, 130), P(190, 0)], True)
    layer.c.drawPath(coat, paint(shader=linear((P(-180, 220), P(180, 0)), ["#4c4337", "#241e1a", "#0d0b0b"])))
    r = random.Random(3)
    for k in range(150):                                # the furred hood, fallen back
        a = math.pi * k / 149
        px, py = P(-math.cos(a) * 128, 226 + math.sin(a) * 34)
        n = r.uniform(14, 34) * s
        layer.line([(px, py), (px + r.uniform(-.6, .6) * n, py - n * r.uniform(.2, 1))], mix("#2b241e", "#a08c74", r.random() * .7), 3 * s, 220)
    back = curve([P(-104, 226), P(-122, 320), P(-96, 412), P(-20, 452), P(62, 440), P(112, 380), P(118, 290), P(98, 222), P(0, 200)], True)
    layer.c.drawPath(back, paint(shader=linear((P(-100, 440), P(100, 220)), ["#6d4a34", "#38241c", "#1b110f"])))
    face = curve([P(-64, 392), P(-70, 336), P(-56, 282), P(-22, 246), P(8, 244), P(40, 262), P(62, 308), P(66, 372), P(40, 416), P(-30, 420)], True)
    layer.c.drawPath(face, paint(shader=linear((P(-70, 330), P(70, 320)), ["#f3cdb0", "#d9a386", "#7f5650"])))
    for way, ex in ((-1, -32), (1, 28)):
        cx, cy = P(ex, 338)
        layer.fill(curve([(cx - 17 * s, cy + 2 * s), (cx, cy - 11 * s), (cx + 17 * s, cy + 1 * s), (cx, cy + 9 * s)], True), "#f4eee6")
        layer.oval(cx + 1 * s, cy - 1 * s, 8.4 * s, 9.4 * s, "#4f6b52")
        layer.oval(cx + 1 * s, cy - 1 * s, 4 * s, 4.6 * s, "#10140f")
        layer.oval(cx - 2 * s, cy - 4 * s, 2.6 * s, 2.6 * s, "#ffffff")
        layer.line(curve([(cx - 18 * s, cy + 1 * s), (cx, cy - 12 * s), (cx + 18 * s, cy)]), "#2b1712", 3.6 * s)
        layer.line(curve([P(ex - 20, 360), P(ex, 368), P(ex + 18, 362)]), "#4a2c20", 4 * s, 220)
        layer.line(curve([P(ex - 14, 318), P(ex, 313), P(ex + 14, 318)]), "#7d4b46", 2.4 * s, 130)
    layer.line(curve([P(-6, 334), P(-12, 304), P(2, 300)]), "#8a5348", 2.8 * s, 170)
    layer.line(curve([P(-22, 276), P(-2, 271), P(20, 278)]), "#8c4742", 3.4 * s)
    for a, b, c in ((-58, 350, 20), (44, 300, 26), (20, 262, 16)):
        layer.line([P(a, b), P(a + c * .5, b - c)], "#5a3a30", 3 * s, 100, blur=2)
    for k in range(34):                                 # hair that hasn't met a comb in a year
        t = k / 33
        a0 = P(-86 + 172 * t, 430 - 70 * abs(t - .45))
        end = P(-124 + 250 * t + r.uniform(-16, 16), 262 + r.uniform(-44, 60) + (110 if .3 < t < .72 else 0))
        midp = P(-108 + 214 * t + r.uniform(-16, 16), 372 + r.uniform(-14, 22) + (48 if .3 < t < .72 else 0))
        layer.line(curve([a0, midp, end]), mix("#24150f", "#8a5c3c", r.random() * .75), r.uniform(3, 9) * s, 235)
    layer.line(curve([P(-122, 320), P(-96, 412), P(-20, 451), P(60, 440)]), light, 3 * s, 180)
    layer.line(curve([P(-190, 4), P(-170, 130), P(-120, 213)]), light, 4 * s, 150)
    layer.line(curve([P(64, 312), P(66, 372), P(42, 414)]), warm, 3 * s, 130)


def dog(layer, glow, x, base, s, key=False):
    P = lambda a, b: (x + a * s, base - b * s)
    coat, dark, light = "#c08a52", "#5a371f", "#f0d2a2"
    layer.c.drawPath(curve([P(-150, 0), P(-140, 120), P(-86, 210), P(0, 236), P(86, 210), P(140, 120), P(150, 0)], True),
                     paint(shader=linear((P(-140, 200), P(140, 0)), [coat, "#8a5a34", dark])))
    layer.fill(curve([P(-56, 0), P(-64, 110), P(-30, 190), P(30, 190), P(64, 110), P(56, 0)], True), light, 235)
    for way in (-1, 1):
        ear = curve([P(way * 62, 398), P(way * 118, 436), P(way * 142, 380), P(way * 126, 306), P(way * 98, 300)], True)
        layer.c.drawPath(ear, paint(shader=linear((P(way * 60, 430), P(way * 130, 300)), ["#8a5a34", dark])))
    layer.c.drawPath(curve([P(-98, 330), P(-92, 396), P(-44, 432), P(44, 432), P(92, 396), P(98, 330), P(70, 256), P(0, 222), P(-70, 256)], True),
                     paint(shader=radial(P(-10, 350), 170 * s, [light, coat, "#8a5a34"], [0, .5, 1])))
    layer.fill(curve([P(-18, 430), P(-12, 350), P(-46, 300), P(-40, 244), P(0, 224), P(40, 244), P(46, 300), P(12, 350), P(18, 430)], True), light)
    for way in (-1, 1):
        cx, cy = P(way * 44, 346)
        layer.oval(cx, cy, 15 * s, 17 * s, "#1c100a")
        layer.oval(cx - 4 * s, cy - 6 * s, 5.4 * s, 5.4 * s, "#ffffff")
        layer.oval(cx + 5 * s, cy + 7 * s, 2.6 * s, 2.6 * s, "#d9b98a", 200)
    layer.fill(curve([P(-24, 306), P(0, 316), P(24, 306), P(12, 286), P(0, 280), P(-12, 286)], True), "#22140e")
    layer.oval(*P(-7, 305), 5 * s, 3 * s, "#8d7468")
    layer.line(curve([P(-38, 266), P(-18, 258), P(0, 274), P(18, 258), P(38, 266)]), "#4a2c1c", 4 * s)
    layer.fill(curve([P(-16, 260), P(16, 260), P(17, 222), P(0, 208), P(-17, 222)], True), "#e07a7e")
    r = random.Random(5)
    for _ in range(240):
        a, b = r.uniform(-130, 130), r.uniform(0, 210)
        if abs(a) > 60 or b > 150:
            layer.line([P(a, b), P(a + r.uniform(-8, 8), b - r.uniform(14, 30))], mix(coat, r.choice([light, dark]), r.random()), 2 * s, 130)
    if key:
        layer.oval(*P(0, 214), 12 * s, 12 * s, "#e6d28c", width=6 * s)
        layer.line([P(0, 202), P(0, 160)], "#e6d28c", 7 * s)
        layer.line([P(0, 170), P(14, 170)], "#e6d28c", 6 * s)
        glow.light(*P(0, 190), 90 * s, "#ffe9a0", .5)


def bear(layer, glow, x, base, s):
    P = lambda a, b: (x + a * s, base - b * s)
    r = random.Random(2)
    layer.fill(curve([P(-330, 0), P(-310, 210), P(-210, 350), P(-120, 400), P(120, 400), P(210, 350), P(310, 210), P(330, 0)], True), "#0b0807")
    for way in (-1, 1):
        layer.oval(*P(way * 132, 408), 48 * s, 46 * s, "#1c120d")
        layer.oval(*P(way * 130, 404), 27 * s, 26 * s, "#0a0605")
    layer.c.drawPath(curve([P(-168, 300), P(-150, 400), P(-60, 446), P(60, 446), P(150, 400), P(168, 300), P(118, 180), P(0, 130), P(-118, 180)], True),
                     paint(shader=radial(P(0, 300), 240 * s, ["#4b3022", "#2a1911", "#0d0806"], [0, .55, 1])))
    for _ in range(900):
        a, d = r.uniform(0, math.tau), r.random() ** .5
        px, py = math.cos(a) * 170 * d, 300 + math.sin(a) * 146 * d
        n = r.uniform(12, 30)
        layer.line([P(px, py), P(px + math.cos(a) * n * .5, py + math.sin(a) * n - 6)], mix("#120a07", "#8c5e3e", r.random() ** 2), 2.2 * s, 150)
    layer.fill(curve([P(-66, 262), P(0, 292), P(66, 262), P(74, 196), P(0, 160), P(-74, 196)], True), "#6d4a35")
    layer.fill(curve([P(-34, 280), P(0, 290), P(34, 280), P(16, 250), P(0, 244), P(-16, 250)], True), "#070404")
    mouth = curve([P(-70, 216), P(0, 238), P(70, 216), P(60, 128), P(0, 96), P(-60, 128)], True)
    layer.c.drawPath(mouth, paint(shader=radial(P(0, 170), 84 * s, ["#7d1f1c", "#360a0a", "#0a0202"])))
    for k in range(7):
        a = -54 + 18 * k
        long = 34 if k in (0, 1, 5, 6) else 17
        layer.fill([P(a - 8, 222 - abs(a) * .06), P(a + 8, 222 - abs(a) * .06), P(a, 222 - long)], "#efe3c4")
        layer.fill([P(a * .9 - 7, 116 + abs(a) * .3), P(a * .9 + 7, 116 + abs(a) * .3), P(a * .9, 116 + long * .8)], "#e6d8b4")
    for way in (-1, 1):
        cx, cy = P(way * 66, 330)
        layer.oval(cx, cy, 11 * s, 10 * s, "#ffb13d")
        layer.oval(cx, cy, 4 * s, 7 * s, "#130700")
        glow.light(cx, cy, 90 * s, "#ff9a30", .6)
        layer.line(curve([P(way * 36, 336), P(way * 60, 352), P(way * 96, 350)]), "#060302", 11 * s)


def walking_tree(layer, glow, x, base, tall, seed=6, bark="#15100f", rim="#6b84b8", heart="#ff5a3c", faces=True):
    """What the Project made. Seven hollows in the bark, faintly lit."""
    r = random.Random(seed)
    s = tall / 800
    P = lambda a, b: (x + a * s, base - b * s)

    def limb(points, w0, w1, colour=bark):
        n = 26
        path = curve(points)
        measure = skia.PathMeasure(path, False)
        length = measure.getLength()
        left, right = [], []
        for i in range(n + 1):
            pos, tan = measure.getPosTan(length * i / n)
            w = (w0 + (w1 - w0) * (i / n) ** .8) * s * r.uniform(.86, 1.14)
            left.append((pos.x() - tan.y() * w, pos.y() + tan.x() * w))
            right.append((pos.x() + tan.y() * w, pos.y() - tan.x() * w))
        layer.fill(curve(left + right[::-1], True), colour)
        for _ in range(int(w0 * .5)):
            f = r.uniform(-.8, .8)
            line = [((a[0] * (1 + f) + b[0] * (1 - f)) / 2, (a[1] * (1 + f) + b[1] * (1 - f)) / 2) for a, b in zip(left, right)]
            start = r.randint(0, n // 2)
            layer.line(curve(line[start:start + r.randint(6, 14)]), mix(bark, "#5a4238", r.random()), r.uniform(1, 3) * s, 130)
        layer.line(curve(right), rim, 3 * s, 130)
        layer.line(curve(right), rim, 12 * s, 40, blur=6 * s)

    for points, a, b in (([P(-30, 330), P(-80, 210), P(-150, 120), P(-128, 0)], 58, 34), ([P(40, 330), P(120, 230), P(128, 110), P(176, 0)], 56, 36),
                         ([P(-60, 560), P(-200, 540), P(-280, 400), P(-330, 250)], 42, 14), ([P(60, 570), P(210, 600), P(300, 480), P(296, 330)], 40, 14)):
        limb(points, a, b)
    for fx in (-128, 176):                              # roots for feet
        for k in range(7):
            a = -.2 + 3.4 * k / 6
            layer.line(curve([P(fx, 8), P(fx + math.cos(a) * 60, 10 - 6), P(fx + math.cos(a) * r.uniform(90, 140), -14 + r.uniform(-8, 8))]), bark, r.uniform(9, 20) * s)
    for hx, hy in ((-330, 250), (296, 330)):            # branches for hands
        for k in range(6):
            a = -2.6 + 2.0 * k / 5
            pts = [P(hx, hy), P(hx + math.cos(a) * 50, hy + math.sin(a) * 70), P(hx + math.cos(a + .2) * 90, hy + math.sin(a) * 150)]
            layer.line(curve(pts), bark, r.uniform(5, 9) * s)
            layer.line(curve(pts), rim, 1.4 * s, 80)
    limb([P(10, 250), P(-24, 420), P(26, 600), P(-6, 760)], 116, 62)
    for k in range(9):
        a = -2.95 + 2.75 * k / 8
        cx, cy = P(0, 740)
        bare_branch(layer, cx + math.cos(a) * 20 * s, cy, a, r.uniform(110, 190) * s, r.uniform(13, 24) * s, bark, rim, r, 5)
    if faces:                                           # seven of them, asleep in the wood
        for k, (a, b, q, t) in enumerate(((-26, 640, 1.1, -.1), (34, 566, .95, .16), (-44, 510, .9, -.2), (24, 452, 1.05, .1),
                                          (-30, 384, .9, -.08), (48, 372, .66, .22), (2, 306, .62, 0))):
            cx, cy = P(a, b)
            layer.c.save()
            layer.c.translate(cx, cy)
            layer.c.rotate(math.degrees(t))
            u = q * s
            layer.oval(0, 0, 27 * u, 35 * u, "#060303", blur=3 * u)
            for w in (-1, 1):
                layer.oval(w * 10 * u, -9 * u, 6.4 * u, 8 * u, heart, 235, blur=1.6 * u)
            layer.oval(0, 13 * u, 6 * u, 11 * u, heart, 190, blur=2 * u)
            layer.c.restore()
            glow.light(cx, cy, 78 * u, heart, .34)


def bare_branch(layer, px, py, angle, length, thick, colour, rim, r, left):
    if not left or length < 5:
        return
    ex, ey = px + math.cos(angle) * length, py + math.sin(angle) * length
    b = r.uniform(-.2, .2)
    pts = [(px, py), ((px + ex) / 2 + math.sin(angle) * length * b, (py + ey) / 2 - math.cos(angle) * length * b), (ex, ey)]
    layer.line(curve(pts), colour, thick)
    layer.line(curve([(a + thick * .35, c) for a, c in pts]), rim, max(.8, thick * .13), 90)
    for _ in range(2 if r.random() < .7 else 3):
        bare_branch(layer, ex, ey, angle + r.uniform(-.75, .75), length * r.uniform(.55, .8), thick * .62, colour, rim, r, left - 1)
