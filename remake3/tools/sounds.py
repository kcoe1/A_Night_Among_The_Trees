"""Makes the sounds that no recording had. Run: python sounds.py  (needs numpy and ffmpeg)"""

import subprocess
import wave
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent.parent / "assets" / "audio"
RATE = 44100
R = np.random.default_rng(44)


def t(seconds):
    return np.arange(int(seconds * RATE)) / RATE


def low(x, cut):
    """A gentle low-pass, run forwards and back."""
    f = np.fft.rfft(x)
    hz = np.fft.rfftfreq(len(x), 1 / RATE)
    return np.fft.irfft(f / (1 + (hz / cut) ** 4), len(x))


def band(x, a, b):
    return low(x, b) - low(x, a)


def loop(x, seconds=.5):
    """Folds the end over the start so it repeats without a seam."""
    n = int(seconds * RATE)
    k = np.linspace(0, 1, n)
    head = x[:n] * np.sqrt(k) + x[-n:] * np.sqrt(1 - k)
    return np.concatenate([head, x[n:-n]])


def save(name, x, level=.8):
    x = x / (np.abs(x).max() + 1e-9) * level
    path = OUT / f"{name}.wav"
    with wave.open(str(path), "w") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(RATE)
        w.writeframes((x * 32767).astype("<i2").tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(path), "-c:a", "libvorbis", "-q:a", "4", str(OUT / f"{name}.ogg")], check=True)
    path.unlink()


def noise(seconds):
    return R.normal(0, 1, int(seconds * RATE))


x = t(5)
save("static", loop(band(noise(5), 900, 9000) * (1 + .5 * low(noise(5), 9) * 6)), .6)
hum = sum(np.sin(2 * np.pi * f * x + p) * a for f, p, a in ((44.3, 0, 1), (88.9, 1, .7), (133.1, 2, .35), (177.6, .5, .3), (221, 1, .12)))
save("hum", loop(hum * (1 + .35 * np.sin(2 * np.pi * .4 * x)) + band(noise(5), 60, 240) * .8), .8)
save("buzz", loop(np.sign(np.sin(2 * np.pi * 60 * x)) * .2 + np.sin(2 * np.pi * 120 * x) * .6 + band(noise(5), 2000, 5000) * .3 * (np.sin(2 * np.pi * 120 * x) > .7)), .5)
save("engine", loop(sum(np.sin(2 * np.pi * f * x * (1 + .002 * np.sin(x * 3))) / k for k, f in enumerate((31, 62, 93, 124), 1)) + band(noise(5), 30, 300) * 1.6), .8)
chug = np.zeros(len(x))
for k in range(int(5 * 9)):
    i = int(k / 9 * RATE)
    n = min(3600, len(x) - i)
    chug[i:i + n] += np.exp(-np.arange(n) / 700) * np.sin(2 * np.pi * 72 * np.arange(n) / RATE) + R.normal(0, .3, n) * np.exp(-np.arange(n) / 300)
save("generator", loop(chug), .8)
y = t(2.6)
save("whirr", band(noise(2.6), 300, 5000) * .5 + np.sin(2 * np.pi * np.cumsum(420 + 900 * np.minimum(y / .7, 1) + 40 * np.sin(y * 40)) / RATE) * .5 + np.sin(2 * np.pi * 24 * y) * .3, .5)
y = t(.5)
click = band(noise(.5), 500, 7000) * np.exp(-y * 90)
save("click", click, .7)
clunk = np.sin(2 * np.pi * 95 * y) * np.exp(-y * 18) + band(noise(.5), 200, 3000) * np.exp(-y * 45) + np.roll(click, 6000) * .8
save("clunk", clunk, .9)
for k in range(4):
    y = t(.32)
    save(f"step{k}", band(noise(.32), 90, 900 + 260 * k) * np.exp(-y * 20) * (1 - np.exp(-y * 160)) + band(noise(.32), 1500, 6000) * np.exp(-((y - .06) * 40) ** 2) * .25, .5)
y = t(1.6)
save("thump", np.sin(2 * np.pi * np.cumsum(58 - 22 * np.minimum(y * 3, 1)) / RATE) * np.exp(-y * 4.5) + band(noise(1.6), 30, 260) * np.exp(-y * 6) * 1.4, .95)
y = t(3.4)
box = np.zeros(len(y))
for at, f in ((0, 987.8), (.34, 1174.7), (.68, 1318.5), (1.02, 1174.7), (1.5, 880)):       # five notes, a child's game
    i = int(at * RATE)
    n = len(y) - i
    q = np.arange(n) / RATE
    box[i:] += (np.sin(2 * np.pi * f * q * (1 + .003 * np.sin(q * 31))) + .4 * np.sin(2 * np.pi * f * 3.01 * q)) * np.exp(-q * 3.4)
save("five_notes", box, .55)
y = t(1.4)
save("found", np.flip(np.sin(2 * np.pi * 523 * y) * np.exp(-y * 5) + np.sin(2 * np.pi * 784 * y) * np.exp(-y * 4)) + 0, .5)
y = t(6)
voices = sum(band(noise(6), f, f * 1.25) * (.5 + .5 * np.sin(2 * np.pi * r * y + p)) for f, r, p in ((260, 2.1, 0), (420, 2.9, 1), (610, 1.7, 2), (900, 3.6, 3)))
save("crowd", loop(voices), .5)
print("done")
