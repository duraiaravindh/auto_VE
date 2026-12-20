"""Original sounds for "Talks with Yazhu" (no copyright): the show jingle, marimba notes (vowels, doodles), a
"boop" for small pops, and an applause for the crowd gag. All synthesised here; the user's pack covers the rest.

Run from the AI Video Editor folder:  python stories/yazhu-v1/make_sfx.py
Writes stories/yazhu-v1/work/sfx/*.wav (48 kHz stereo).
"""
import os
import wave

import numpy as np

SR = 48000
OUT = "stories/yazhu-v1/work/sfx"
rng = np.random.default_rng(6)


def note(name):
    k = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}[name[0]]
    if "#" in name:
        k += 1
    octave = int(name[-1])
    return 440.0 * 2 ** ((k - 9) / 12 + octave - 4)


def t_(sec):
    return np.arange(int(sec * SR)) / SR


def marimba(f, sec=0.9, vel=1.0):
    t = t_(sec)
    a = np.minimum(1, t / 0.002)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 4.5)
    s += 0.30 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 14)
    s += 0.08 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t * 40)
    return (s * a * vel * 0.5).astype(np.float32)


def glock(f, sec=1.6, vel=1.0):
    t = t_(sec)
    a = np.minimum(1, t / 0.001)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 2.2) + 0.35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 5) + 0.12 * np.sin(2 * np.pi * f * 5.40 * t) * np.exp(-t * 9)
    return (s * a * vel * 0.3).astype(np.float32)


def pluck(f, sec=0.8, vel=1.0):
    """Karplus-Strong string (a soft ukulele-like bass)."""
    n = int(SR / f)
    buf = rng.uniform(-1, 1, n).astype(np.float32)
    out = np.zeros(int(sec * SR), np.float32)
    for i in range(len(out)):
        out[i] = buf[i % n]
        buf[i % n] = 0.5 * (buf[i % n] + buf[(i + 1) % n]) * 0.994
    lp = np.convolve(out, np.ones(6) / 6, "same")
    return lp * vel * 0.45


def shaker(sec=0.05, vel=1.0):
    t = t_(sec)
    s = rng.standard_normal(len(t)).astype(np.float32)
    s = np.diff(np.concatenate([[0], s]))  # brighter
    return s * np.exp(-t * 70) * vel * 0.08


class Mix:
    def __init__(self, sec):
        self.b = np.zeros((int(sec * SR) + SR, 2), np.float32)
        self.n = int(sec * SR)

    def add(self, s, at, pan=0.0, gain=1.0):
        i = int(at * SR)
        l, r = np.cos((pan + 1) * np.pi / 4) * 1.414, np.sin((pan + 1) * np.pi / 4) * 1.414
        j = min(len(self.b), i + len(s))
        self.b[i:j, 0] += s[: j - i] * l * gain
        self.b[i:j, 1] += s[: j - i] * r * gain

    def write(self, name, peak=0.85, tail=0.3):
        x = self.b[: self.n + int(tail * SR)]
        # a little room: two short reflections
        for d, g in ((0.031, 0.18), (0.057, 0.12)):
            k = int(d * SR)
            x[k:, 0] += x[:-k, 1] * g
            x[k:, 1] += x[:-k, 0] * g
        x = x / (np.abs(x).max() + 1e-9) * peak
        f = int(0.01 * SR)
        x[-f:] *= np.linspace(1, 0, f)[:, None]
        save(name, x)


def save(name, x):
    os.makedirs(OUT, exist_ok=True)
    with wave.open(f"{OUT}/{name}.wav", "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


def jingle():
    """About 4.4 s at 132 bpm: marimba hook over a plucked bass and a shaker, ending on a bright chord roll."""
    b = 60 / 132
    m = Mix(4.4)
    mel = [("G4", 0), ("C5", 0.5), ("E5", 1), ("G5", 1.5), ("E5", 2.5), ("G5", 3), ("A5", 3.5), ("G5", 4),
           ("C6", 5), ("B5", 5.5), ("G5", 6), ("E5", 6.5), ("D5", 7)]
    for nm, beat in mel:
        m.add(marimba(note(nm), vel=0.9), beat * b, pan=0.15)
    for nm, beat in (("C3", 0), ("C3", 1.5), ("F3", 2), ("F3", 3.5), ("G3", 4), ("G3", 5.5), ("G3", 6)):
        m.add(pluck(note(nm), 0.7, 0.9), beat * b, pan=-0.2)
    for k in range(16):
        m.add(shaker(vel=1.0 if k % 2 == 0 else 0.6), k * b / 2, pan=0.4)
    end = 8 * b
    for i, nm in enumerate(("C5", "E5", "G5", "C6")):  # the roll
        m.add(marimba(note(nm), 1.4, 0.8), end + i * 0.045, pan=-0.3 + i * 0.2)
    m.add(pluck(note("C3"), 1.2, 1.0), end, pan=-0.2)
    m.add(glock(note("C7"), 1.6, 0.7), end + 0.18, pan=0.3)
    m.add(glock(note("G6"), 1.6, 0.5), end + 0.30, pan=-0.3)
    m.write("jingle")


def notes():
    for i, nm in enumerate(("C5", "D5", "E5", "G5", "C6")):  # vowels A E I O U, rising
        m = Mix(0.9)
        m.add(marimba(note(nm), 0.9), 0)
        m.write(f"mar{i + 1}", peak=0.7)
    m = Mix(0.5)  # "boop": quick downward marimba pair for a doodle landing
    m.add(marimba(note("G5"), 0.4), 0)
    m.add(marimba(note("C5"), 0.5), 0.07)
    m.write("boop", peak=0.6)
    m = Mix(1.2)  # "unlocked": a quick rising arpeggio with a glockenspiel top
    for i, nm in enumerate(("C5", "E5", "G5", "C6", "E6")):
        m.add(marimba(note(nm), 0.6, 0.8), i * 0.06)
    m.add(glock(note("G6"), 1.2, 0.6), 0.3)
    m.write("unlock", peak=0.65)
    m = Mix(1.0)  # "page": chapter page-turn chime
    for i, nm in enumerate(("G5", "C6")):
        m.add(glock(note(nm), 1.0, 0.8), i * 0.09)
    m.write("chime", peak=0.6)


def applause(sec=3.2, people=36):
    """Many clappers: each clap a short band-limited noise burst; clappers start together and tail off."""
    n = int(sec * SR)
    x = np.zeros((n + SR, 2), np.float32)
    clap_len = int(0.025 * SR)
    t = np.arange(clap_len) / SR
    for p in range(people):
        rate = rng.uniform(3.6, 5.2)
        stop = rng.uniform(sec * 0.6, sec)
        at = rng.uniform(0, 0.15)
        pan = rng.uniform(-0.8, 0.8)
        bright = rng.uniform(0.3, 0.8)
        while at < stop:
            s = rng.standard_normal(clap_len).astype(np.float32)
            s = s - bright * np.concatenate([[0], s[:-1]])  # tilt brighter
            s = np.convolve(s, np.ones(3) / 3, "same")
            s *= np.exp(-t * rng.uniform(120, 220)) * rng.uniform(0.5, 1.0)
            i = int(at * SR)
            x[i:i + clap_len, 0] += s * np.cos((pan + 1) * np.pi / 4)
            x[i:i + clap_len, 1] += s * np.sin((pan + 1) * np.pi / 4)
            at += 1 / rate * rng.uniform(0.85, 1.15)
    x = x[:n]
    # room: a short diffuse tail
    tail = rng.standard_normal(int(0.25 * SR)).astype(np.float32) * np.exp(-np.arange(int(0.25 * SR)) / SR * 14) * 0.02
    for c in range(2):
        x[:, c] += np.convolve(x[:, c], tail, "full")[:n]
    fade = np.ones(n, np.float32)
    fade[-int(0.8 * SR):] = np.linspace(1, 0, int(0.8 * SR))
    x *= fade[:, None]
    save("applause", x / np.abs(x).max() * 0.6)


if __name__ == "__main__":
    jingle()
    notes()
    applause()
    print("sfx written to", OUT)
