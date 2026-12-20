"""Original "mass" intro music + sound design for the Rajini birthday podcast intros.

Everything musical is synthesised here (thappu/parai-style drums, brass stabs, a heroic brass motif, drone,
fan whistles, reverse swells), so there is no copyright music. Impacts, booms, risers and whooshes come from
the user's Mister Horse / cinematic-hits kit in 2_broll/library/sound_effects.

Run from the AI Video Editor folder:  python stories/bday-v1/make_audio.py poster|arun
Writes stories/bday-v1/work/<name>.wav (48 kHz stereo). Timings match remotion/src/BdayIntro.tsx (30 fps).
"""
import os
import subprocess
import sys
import wave

import numpy as np

SR = 48000
LIB = "2_broll/library/sound_effects"
HIT = LIB + "/4 SFX/cinematic-hits-2025-02-19-18-27-16-utc/Cinematic Hit {}.mp3"
MH = LIB + "/Sound Effects/Mister Horse Free SFX/"
WH = LIB + "/Sound Effects/Whooshes/"
OUT = "stories/bday-v1/work"
rng = np.random.default_rng(12)


def F(frame):  # 30 fps frame -> seconds
    return frame / 30.0


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


class Mix:
    def __init__(self, seconds):
        self.buf = np.zeros((int(seconds * SR) + SR * 8, 2), np.float32)
        self.n = int(seconds * SR)

    def add(self, sig, t, gain=1.0, pan=0.0):
        if sig.ndim == 1:
            l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
            sig = np.stack([sig * l * 1.414, sig * r * 1.414], 1)
        i = int(round(t * SR))
        if i < 0:
            sig, i = sig[-i:], 0
        j = min(len(self.buf), i + len(sig))
        self.buf[i:j] += sig[: j - i] * gain

    def sample(self, path, t, gain=1.0, align="onset", db=None):
        s = load(path)
        if db is not None:
            gain *= 10 ** (db / 20)
        env = np.abs(s).max(1)
        if align == "onset":
            k = int(np.argmax(env > env.max() * 0.12))
        elif align == "peak":  # risers: the loudest point lands on t
            sm = np.convolve(env, np.ones(2400) / 2400, "same")
            k = int(np.argmax(sm))
        else:
            k = 0
        self.add(s, t - k / SR, gain)


def tt(d):
    return np.arange(int(d * SR)) / SR


def bandnoise(d, lo, hi):
    n = rng.standard_normal(int(d * SR))
    spec = np.fft.rfft(n)
    f = np.fft.rfftfreq(len(n), 1 / SR)
    spec[(f < lo) | (f > hi)] = 0
    out = np.fft.irfft(spec, len(n))
    return out / (np.abs(out).max() + 1e-9)


def tom(amp=1.0, f0=95, f1=48, d=0.7):
    t = tt(d)
    f = f1 + (f0 - f1) * np.exp(-t * 18)
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t * 5.5) + 0.25 * np.sin(2 * ph) * np.exp(-t * 9)
    click = bandnoise(d, 1500, 6000) * np.exp(-t * 180) * 0.35
    return np.tanh((body + click) * 1.8) * amp


def slap(amp=1.0, d=0.18):  # parai / thappu slap
    t = tt(d)
    n = bandnoise(d, 700, 4200) * np.exp(-t * 38)
    ring = np.sin(2 * np.pi * 235 * t) * np.exp(-t * 26) * 0.6
    return np.tanh((n + ring) * 1.6) * amp * 0.7


def sub_drop(d=1.6, f0=62, f1=28):
    t = tt(d)
    f = f1 + (f0 - f1) * np.exp(-t * 2.2)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.0)


MIDI = lambda m: 440 * 2 ** ((m - 69) / 12)


def brass(notes, d=0.45, bright=9.0, rel=0.08, vib=0.0):
    """Additive saw 'brass' with a closing filter; notes = MIDI numbers, played together."""
    t = tt(d + rel)
    env = np.minimum(1, t / 0.012) * np.where(t < d, 0.75 + 0.25 * np.exp(-t * 6), 0)
    rl = (t >= d) * np.exp(-(t - d) * 40) * (0.75 + 0.25 * np.exp(-d * 6))
    env = env + rl
    b = bright * np.exp(-t * 3.5) + 2.5
    out = np.zeros_like(t)
    for m in notes:
        for det in (-0.07, 0.0, 0.07):
            f = MIDI(m + det) * (1 + vib * 0.006 * np.sin(2 * np.pi * 5.5 * t))
            ph = 2 * np.pi * np.cumsum(f) / SR
            for h in range(1, 40):
                if MIDI(m) * h > 7000:
                    break
                out += np.sin(h * ph) / h * np.exp(-(h - 1) / b)
    out *= env / (len(notes) * 3)
    return np.tanh(out * 2.2) * 0.8


def drone(d, notes=(26, 33, 38), swell=1.0):
    t = tt(d)
    out = np.zeros_like(t)
    for m in notes:
        for det in (-0.1, 0.1):
            ph = 2 * np.pi * MIDI(m + det) * t
            for h in range(1, 14):
                out += np.sin(h * ph) / h * np.exp(-(h - 1) / (2 + 3 * swell * t / d))
    env = np.minimum(1, t / 0.8) * np.minimum(1, (d - t) / 0.3)
    return np.tanh(out / len(notes) * 0.9) * env


def whistle(d=0.9, base=2650):
    """Two-finger fan whistle: quick scoop up, steady tone with vibrato, small drop at the end."""
    t = tt(d)
    f = base * (0.72 + 0.28 * (1 - np.exp(-t * 22))) - 260 * np.clip((t - d + 0.18) / 0.18, 0, 1)
    f = f + 35 * np.sin(2 * np.pi * 6.5 * t)
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR)
    breath = bandnoise(d, 2000, 9000) * 0.08
    env = np.minimum(1, t / 0.03) * np.minimum(1, (d - t) / 0.06)
    return (tone + breath) * env * 0.5


def rev_swell(d=0.9):
    t = tt(d)
    n = bandnoise(d, 2500, 14000)
    return n * (t / d) ** 3 * 0.6


def crackle(d):
    """Fire crackle bed: soft rumble + random pops."""
    t = tt(d)
    bed = bandnoise(d, 80, 900) * 0.25
    pops = np.zeros_like(t)
    for _ in range(int(d * 9)):
        i = rng.integers(0, len(t) - 2000)
        k = np.arange(1200)
        pops[i:i + 1200] += bandnoise(0.025, 1500, 8000)[:1200] * np.exp(-k / 120) * rng.uniform(0.2, 0.7)
    return (bed + pops) * np.minimum(1, t / 0.5) * np.minimum(1, (d - t) / 0.5)


STEP = 0.125  # 120 BPM sixteenths


def groove(mx, t0, bars, amp=1.0, full=True):
    """Thappu-style 3-3-2 groove: DHUM . . DHUM . . DHUM . | DHUM . . DHUM . . DHUM ."""
    toms = {0: 1.0, 3: 0.75, 6: 0.85, 8: 1.0, 11: 0.75, 14: 0.85}
    slaps = {2: 0.5, 4: 0.8, 5: 0.45, 7: 0.6, 10: 0.5, 12: 0.8, 13: 0.45, 15: 0.6}
    for b in range(bars):
        for s in range(16):
            t = t0 + b * 2.0 + s * STEP
            if s in toms:
                mx.add(tom(toms[s] * amp), t, 0.9, pan=-0.1)
            if full and s in slaps:
                mx.add(slap(slaps[s] * amp), t, 0.55, pan=0.25 if s % 2 else -0.25)
            if s in (0, 8):
                mx.add(tom(amp, f0=70, f1=38, d=0.9), t, 0.55)


def roll(mx, t0, t1, amp=1.0):
    """Accelerating tom + slap roll ending at t1."""
    t, gap = t0, 0.25
    while t < t1 - 0.02:
        k = (t - t0) / (t1 - t0)
        mx.add(tom(0.6 + 0.5 * k, f0=110, f1=55, d=0.4), t, 0.8 * amp)
        mx.add(slap(0.5 + 0.5 * k), t + gap / 2, 0.5 * amp)
        t += gap
        gap = max(0.0625, gap * 0.86)


def impact(mx, t, hit=2, boom=1, big=True):
    mx.sample(HIT.format(hit), t, db=-1 if big else -5)
    mx.sample(MH + f"Boom/Medium/Medium Cinematic Boom 0{boom}.wav", t, db=-3 if big else -8)
    if big:
        mx.add(sub_drop(), t, 0.55)
        mx.add(brass([38, 45, 50, 53], d=0.9, bright=12), t, 0.55)


MOTIF = [(0, 62, 1), (1, 65, 1), (2, 67, 1), (3, 69, 3), (6, 69, 1), (7, 72, 1), (8, 74, 6)]  # (8th index, midi, len)


def motif(mx, t0, gain=0.42):
    for (k, m, ln) in MOTIF:
        mx.add(brass([m, m - 12], d=ln * 0.25 - 0.03, bright=10, vib=1.0 if ln > 2 else 0), t0 + k * 0.25, gain, pan=0.1)


def finish(mx, name, fade_from):
    a = mx.buf[: mx.n].copy()
    i = int(fade_from * SR)
    a[i:] *= np.linspace(1, 0, len(a) - i)[:, None] ** 1.5
    a /= max(1e-6, np.abs(a).max()) / 0.89  # peak -1 dBFS; loudness is set by ffmpeg loudnorm at mux
    os.makedirs(OUT, exist_ok=True)
    pcm = (np.clip(a, -1, 1) * 32767).astype("<i2")
    with wave.open(f"{OUT}/{name}.wav", "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print("wrote", f"{OUT}/{name}.wav", round(mx.n / SR, 2), "s")


def poster():
    mx = Mix(F(450))
    # 0-60 black, DECEMBER 12: rumble + drone, riser into the first cut
    mx.add(drone(F(300), swell=1.0), 0.0, 0.35)
    mx.sample(MH + "Approach/Rumbling Approach 01.wav", 0.15, db=-6, align="start")
    mx.add(tom(0.9, f0=60, f1=34, d=1.4), F(12), 0.7)
    mx.sample(MH + "Approach/Epic Approach 02.wav", F(60), db=-6, align="peak")
    # 60-240 montage: groove, a slam on each word, a fast whoosh on the off-word cuts
    impact(mx, F(60), hit=1, boom=2, big=True)
    groove(mx, F(60), 3)
    for k, f in enumerate((60, 120, 180)):
        mx.add(brass([50, 53, 57], d=0.35, bright=10), F(f), 0.5)
        if k:
            mx.sample(HIT.format(3 + k), F(f), db=-8)
    for c in range(1, 12):
        if c % 4:
            mx.sample(WH + f"fast woosh {1 + c % 5}.mp3", F(60 + 15 * c) - 0.08, db=-12)
    # 240-285 Thalapathi: hit, then an accelerating roll and riser into the blackout
    impact(mx, F(240), hit=5, boom=3, big=False)
    mx.add(brass([45, 52, 57], d=0.6, bright=8), F(240), 0.45)
    roll(mx, F(250), F(285))
    mx.sample(MH + "Approach/Dramatic Approach 01.wav", F(285), db=-5, align="peak")
    # 285-294 silence (cut every tail), then a reverse swell into the reveal
    a, b = int(F(285) * SR), int(F(294) * SR)
    mx.buf[a:b] *= np.concatenate([np.linspace(1, 0, 960), np.zeros(b - a - 960)])[:, None]
    mx.add(rev_swell(0.3), F(294) - 0.3, 0.7)
    # 294 THRONE reveal
    impact(mx, F(294), hit=2, boom=1, big=True)
    mx.add(crackle(F(156)), F(294), 0.35)
    mx.add(drone(F(156), notes=(26, 38, 45), swell=0.6), F(294), 0.3)
    mx.sample(WH + "Main Swoosh.wav", F(306), db=-12)
    # 330 RAJINIKANTH, 345 SIR: slams, then the groove + heroic motif to the end
    impact(mx, F(330), hit=7, boom=4, big=False)
    mx.add(brass([50, 57, 62], d=0.3, bright=12), F(330), 0.5)
    impact(mx, F(345), hit=6, boom=2, big=False)
    mx.add(brass([53, 57, 62], d=0.5, bright=12), F(345), 0.5)
    groove(mx, F(330), 2, amp=0.9)
    motif(mx, F(362))
    impact(mx, F(420), hit=8, boom=1, big=True)
    finish(mx, "poster", F(425))


def arun():
    mx = Mix(F(256))
    # 0-24 black, OUR FIRST GUEST: heartbeat
    for t in (0.05, 0.27):
        mx.add(tom(0.9, f0=58, f1=36, d=0.6), t, 0.75)
    mx.add(drone(F(256), notes=(26, 33, 38), swell=0.8), 0.0, 0.28)
    # 24-84 at work: light groove
    mx.add(tom(1.0, f0=70, f1=38, d=1.0), F(24), 0.8)
    groove(mx, F(24), 1, amp=0.7)
    # 84-138 slow motion: deep whoosh, heartbeat toms, riser + reverse swell into the eye contact
    mx.sample(WH + "Deep Woosh.wav", F(84), db=-6)
    for f in (96, 112, 124, 132):
        mx.add(tom(0.85, f0=62, f1=36, d=0.7), F(f), 0.7)
    mx.sample(MH + "Approach/Epic Approach 02.wav", F(138), db=-5, align="peak")
    mx.add(rev_swell(0.5), F(138) - 0.5, 0.7)
    # 138 IMPACT: name slam
    impact(mx, F(138), hit=2, boom=1, big=True)
    mx.add(crackle(F(118)), F(138), 0.3)
    groove(mx, F(150), 2, amp=0.9)
    motif(mx, F(166))
    impact(mx, F(243), hit=8, boom=4, big=False)
    finish(mx, "arun", F(240))


def save(mx, name, peak=0.89):
    a = mx.buf[: mx.n].copy()
    f = int(0.03 * SR)
    a[-f:] *= np.linspace(1, 0, f)[:, None]
    a /= max(1e-6, np.abs(a).max()) / peak
    os.makedirs(f"{OUT}/sfx", exist_ok=True)
    with wave.open(f"{OUT}/sfx/{name}.wav", "wb") as w:
        w.setnchannels(2), w.setsampwidth(2), w.setframerate(SR)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype("<i2").tobytes())
    print("wrote sfx", name, round(mx.n / SR, 2), "s")


def sfx():
    """Short stings for the main episode (work/sfx/*.wav). Each sting's hit is at the time noted, so a sound cue placed
    with "at" lands its hit there when the engine's anchor is shifted by that much."""
    # chapter card (2.3 s): roll into the hit at frame 7, brass chord, groove tail (no whistles: the user disliked the synth whistle)
    mx = Mix(2.4)
    roll(mx, 0.0, F(7), amp=0.7)
    impact(mx, F(7), hit=2, boom=1, big=True)
    mx.add(brass([50, 57, 62], d=0.5, bright=12), F(7), 0.5)
    groove(mx, F(22), 1, amp=0.6, full=True)
    save(mx, "chapter")
    # punch slam (hit at 0): small cinematic hit + brass stab
    mx = Mix(1.8)
    impact(mx, 0.0, hit=7, boom=4, big=False)
    mx.add(brass([50, 57, 62], d=0.32, bright=12), 0.0, 0.5)
    save(mx, "slam")
    # big slam (hit at 0) for the biggest lines
    mx = Mix(2.6)
    impact(mx, 0.0, hit=2, boom=1, big=True)
    mx.add(crackle(2.4), 0.0, 0.3)
    save(mx, "bigslam")
    # heartbeat (lub-dub twice)
    mx = Mix(1.8)
    for t in (0.0, 0.22, 0.9, 1.12):
        mx.add(tom(0.9 if t in (0.0, 0.9) else 0.6, f0=58, f1=36, d=0.6), t, 0.8)
    save(mx, "heartbeat")
    # brass stab (stamp)
    mx = Mix(0.9)
    mx.add(brass([45, 52, 57, 62], d=0.3, bright=12), 0.0, 0.6)
    mx.add(slap(1.0), 0.0, 0.6)
    save(mx, "stab")
    # silence-drop riser into a hit at 1.5 s (reverse swell)
    mx = Mix(1.6)
    mx.add(rev_swell(1.5), 0.0, 0.8)
    save(mx, "swell")
    # mass bed: 64 s of thappu groove with the heroic motif every 4 bars (rapid fire, hook, wishes)
    mx = Mix(64)
    mx.add(drone(64, notes=(26, 33, 38), swell=0.5), 0.0, 0.22)
    groove(mx, 0.0, 32, amp=0.8)
    for b in range(2, 32, 4):
        motif(mx, b * 2.0, gain=0.3)
    for b in range(0, 32, 2):
        mx.add(brass([50, 57, 62], d=0.3, bright=10), b * 2.0, 0.3)
    save(mx, "massbed", peak=0.7)


if __name__ == "__main__":
    {"poster": poster, "arun": arun, "sfx": sfx}[sys.argv[1]]()
