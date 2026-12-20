"""rewind8-v1: 2026 Rewind Ep 8, "Lessons in gold" (2026-12-19).

  python rewind8.py [--from S] [--to S] [--out f.mp4] [--hq] [--audio-only]      (from/to = output seconds)

Theme: kintsugi, the Japanese art of mending broken pottery with gold, for "some lessons only come when life
breaks you, and those are the ones you never forget". Charcoal plates with gold hairlines, Cormorant Garamond
headings with gold key words, Cinzel capitals for labels, a "LESSON 01..05" chapter pill, gold cracks that draw
across the frame on the breaks, a "left on seen" chat card, a "what people leave us" card, a kintsugi end card.
Footage is never recoloured (face light A only). Every line kept, only pauses trimmed.
Transcript: Gemini 3.8 Flash; timing: faster-whisper word anchors. B-roll: free stock (Pexels, Pikwizard) found
with Exa search, see 2_broll/CREDITS.txt. Music: "Touching Moments Two - Higher" -> "Inspired" (Kevin MacLeod, CC-BY 4.0).
"""
import argparse, math, random, subprocess, sys, pathlib, time, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parents[1]
SRC = ROOT / "1_raw/VID_20261218_133936_648_bsl.mp4"
BR = ROOT / "2_broll"
LIB = ROOT / "2_broll/library"
WORK = ROOT / "4_previews/rewind8-v1/work"
OUT = ROOT / "4_previews/rewind8-v1/rewind8_reel.mp4"
VSRC = WORK / "raw_1080_fl.mp4"          # stutters smoothed (deglitch_raw.py) + face light A
MUSIC_A = LIB / "music_cc/Touching Moments Two - Higher.mp3"
MUSIC_B = LIB / "music_cc/Inspired.mp3"
MH = LIB / "sound_effects/Sound Effects/Mister Horse Free SFX"
GH = ROOT / ".claude/skills/ghost-editor/library/sfx"
SOFTBOOM = MH / "Boom/Soft/Soft Cinematic Boom 04.wav"
WHOOSH = LIB / "sound_effects/Sound Effects/Whooshes/Main Swoosh.wav"
SFX_FILES = {"glass": (GH / "cc0-glass-break.wav", 0.45), "notify": (GH / "tech-notification-2.wav", 0.32),
             "glint": (MH / "Clink/Glittering Clink 03.wav", 0.30),
             "heart": (GH / "cinematic-heartbeat.wav", 0.55), "hit": (GH / "impact-2.wav", 0.16)}
W, H, FPS = 1080, 1920, 30
ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS),
       "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart"]
ENC_HQ = ["-c:v", "libx264", "-preset", "slow", "-crf", "14", "-profile:v", "high", "-level", "4.2", "-pix_fmt", "yuv420p",
          "-r", str(FPS), "-g", str(FPS * 2), "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart"]
FONTS = ROOT / "fonts"
WHITE = (255, 255, 255)
CHAR = (22, 19, 16)
PAL = dict(plate=(20, 17, 14, 226), rule=(212, 166, 76), text=(246, 238, 224), acc=(238, 186, 86), kick=(212, 166, 76))


def corm(size, wt=650):
    f = ImageFont.truetype(str(FONTS / "CormorantGaramond-Variable.ttf"), size)
    try: f.set_variation_by_axes([wt])
    except Exception: pass
    return f


def cinzel(size, wt=700):
    f = ImageFont.truetype(str(FONTS / "Cinzel-Variable.ttf"), size)
    try: f.set_variation_by_axes([wt])
    except Exception: pass
    return f


f_kick = cinzel(30, 700)
f_pill = cinzel(28, 700)
f_sub = ImageFont.truetype("C:/Windows/Fonts/seguisb.ttf", 44)
f_chat = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 40)
f_chat_s = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 26)
f_tile = cinzel(34, 700)

from timing import START, END, HEADS, SUBS, BROLL, CARDS, SERIES, MUSIC_SWITCH, ENDCARD_TEXT, LESSONS, CRACKS, SFX

ease = lambda x: 0.0 if x <= 0 else 1.0 if x >= 1 else 1 - (1 - x) ** 3
smooth = lambda x: 0.0 if x <= 0 else 1.0 if x >= 1 else x * x * (3 - 2 * x)


def lerp(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(len(a)))


def fade(im, a):
    if a >= 1: return im
    im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * max(0.0, a)))); return im


# ------------------------------------------------------------------ voice + pieces
def clean_voice():
    dst = WORK / "voice_clean.wav"
    if dst.exists(): return dst
    WORK.mkdir(parents=True, exist_ok=True)
    af = ("highpass=f=90,arnndn=m=engine/models/rnnoise/sh.rnnn,afftdn=nr=8:nf=-42,equalizer=f=200:t=q:w=1:g=-1.5,"
          "equalizer=f=3200:t=q:w=1.2:g=2,acompressor=threshold=-22dB:ratio=2.5:attack=8:release=150:makeup=2")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(SRC), "-af", af, "-ac", "1", "-ar", "48000", str(dst)], check=True, cwd=ROOT)
    return dst


def level_voice(voice, max_lift=8.0):
    """lift soft spoken stretches up to the take's normal speaking level; never turns anything down"""
    dst = WORK / "voice_level.wav"
    if dst.exists() and dst.stat().st_mtime > pathlib.Path(voice).stat().st_mtime: return dst
    w = wave.open(str(voice)); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768.0
    hop = int(0.05 * sr); n = len(x) // hop
    p = (x[:n * hop].reshape(n, hop) ** 2).mean(1) + 1e-12
    db = 10 * np.log10(p); m = (db > -40).astype(float)
    k = np.hanning(13); k /= k.sum()
    cov = np.convolve(m, k, "same")
    L = 10 * np.log10(np.convolve(p * m, k, "same") / np.maximum(cov, 1e-6) + 1e-12)
    T = np.median(L[m > 0]) - 1.0
    g = np.clip(T - L, 0, max_lift) * np.clip(cov * 2, 0, 1)
    k2 = np.hanning(7); k2 /= k2.sum(); g = np.convolve(g, k2, "same")
    gs = np.interp(np.arange(len(x)), np.arange(n) * hop + hop / 2, 10 ** (g / 20))
    y = np.clip(x * gs, -0.98, 0.98)
    o = wave.open(str(dst), "wb"); o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr)
    o.writeframes((y * 32767).astype(np.int16).tobytes()); o.close()
    print(f"voice levelled: target {T:.1f} dB, lifted {np.mean(g > 1) * 100:.0f}% of frames, max {g.max():.1f} dB")
    return dst


def pieces(voice, min_gap=0.45, edge=0.15):
    w = wave.open(str(voice)); sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768.0
    hop = int(0.02 * sr)
    e = np.array([20 * np.log10(np.sqrt((x[i:i + hop] ** 2).mean()) + 1e-9) for i in range(0, len(x) - hop, hop)])
    q = e[int(START / 0.02):int(END / 0.02)] < -36; out = []; cur = START; k = 0
    while k < len(q):
        if q[k]:
            j = k
            while j < len(q) and q[j]: j += 1
            qa, qb = START + k * 0.02, START + j * 0.02
            if qb - qa >= min_gap and qa > START + 0.3 and qb < END - 0.3:
                out.append((cur, qa + edge)); cur = qb - edge
            k = j
        else: k += 1
    out.append((cur, END))
    return [(round(a * FPS) / FPS, round(b * FPS) / FPS) for a, b in out if b - a > 0.2]


def snap_bounds(voice):
    """move caption / heading switches into the nearest pause so nothing changes mid-word"""
    global SUBS, HEADS
    w = wave.open(str(voice)); sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768.0
    hop = int(0.02 * sr)
    e = np.array([20 * np.log10(np.sqrt((x[i:i + hop] ** 2).mean()) + 1e-9) for i in range(0, len(x) - hop, hop)])
    es = np.convolve(e, np.ones(5) / 5, mode="same")
    memo = {}

    def snap(t, hi=None):
        if t <= START + 0.05 or t >= END - 0.05: return t
        if t in memo: return memo[t]
        a = int(max(START, t - 0.5) / 0.02); b = int(min(END, t + 0.5, hi if hi is not None else 1e9) / 0.02)
        idx = np.arange(a, b + 1); cost = es[idx] + 6.0 * np.abs(idx * 0.02 - t)
        memo[t] = round(float(idx[int(np.argmin(cost))] * 0.02), 2); return memo[t]
    # montage word stamps sit on the spoken word itself, so they are not snapped
    HEADS = [h if h[5].get("fast") else (snap(h[0], hi=min(h[4])), snap(h[1]), *h[2:]) for h in HEADS]
    SUBS = [(snap(a), snap(b), t) for a, b, t in SUBS]


# ------------------------------------------------------------------ text pieces
def text_img(text, font, fill, shadow=True, track=0):
    l, t, r, b = font.getbbox(text); pad = 24
    wdt = int(font.getlength(text) + track * max(0, len(text) - 1))
    im = Image.new("RGBA", (wdt + 2 * pad, b - t + 2 * pad), (0, 0, 0, 0))
    def draw(d, dy, col):
        if not track: d.text((pad - l, pad - t + dy), text, font=font, fill=col); return
        x = pad - l
        for ch in text: d.text((x, pad - t + dy), ch, font=font, fill=col); x += font.getlength(ch) + track
    if shadow:
        draw(ImageDraw.Draw(im), 3, (0, 0, 0, 120)); im = im.filter(ImageFilter.GaussianBlur(5))
    draw(ImageDraw.Draw(im), 0, fill + (255,))
    return im


def rich_line(text, size, wt=650, cz=False):
    """a heading line where *word* is set in gold"""
    mk = (lambda s: cinzel(s, 800)) if cz else (lambda s: corm(s, wt))
    f = mk(size)
    while f.getlength(text.replace("*", "")) > 940 and size > 44:
        size -= 4; f = mk(size)
    parts = text.split("*")
    width = int(sum(f.getlength(p) for p in parts)); l, t, r, b = f.getbbox("Agy")
    pad = 26
    im = Image.new("RGBA", (width + 2 * pad, b - t + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh); x = pad
    for p in parts: ds.text((x, pad - t + 3), p, font=f, fill=(0, 0, 0, 130)); x += f.getlength(p)
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
    d = ImageDraw.Draw(im); x = pad
    for i, p in enumerate(parts):
        d.text((x, pad - t), p, font=f, fill=(PAL["acc"] if i % 2 else PAL["text"]) + (255,)); x += f.getlength(p)
    return im


def plate_img(w, h, r=14):
    """charcoal plate, gold hairlines top and bottom, small gold corner ticks"""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), r, fill=PAL["plate"])
    g = PAL["rule"] + (220,)
    d.line((r + 30, 7, w - r - 30, 7), fill=g, width=2); d.line((r + 30, h - 8, w - r - 30, h - 8), fill=g, width=2)
    for cx, cy, sx, sy in ((10, 10, 1, 1), (w - 11, 10, -1, 1), (10, h - 11, 1, -1), (w - 11, h - 11, -1, -1)):
        d.line((cx, cy, cx + 22 * sx, cy), fill=g, width=3); d.line((cx, cy, cx, cy + 22 * sy), fill=g, width=3)
    return im


def heading_layer(hd, ts, cache):
    """kicker + lines; each line rises out of a soft blur at its time (montage stamps snap in fast)"""
    s, e, kick, lines, ats, o = hd
    size = o.get("size", 84); fast = o.get("fast", False)
    items = []
    if kick:
        if ("k", kick) not in cache: cache[("k", kick)] = text_img(kick, f_kick, PAL["kick"], shadow=False, track=3)
        items.append(("kick", cache[("k", kick)], s))
    for ln, at in zip(lines, ats):
        key = ("l", ln, size, o.get("cinzel", False))
        if key not in cache: cache[key] = rich_line(ln, size, o.get("wt", 650), o.get("cinzel", False))
        items.append(("line", cache[key], at))
    shown = [(k, im, at) for k, im, at in items if ts >= at - 1e-6]
    if not shown: return None
    out_a = 1.0 if fast else 1.0 - smooth((ts - (e - 0.25)) / 0.25)
    gap = -12
    total = sum(im.height - 30 for _, im, _ in shown) + gap * (len(shown) - 1)
    pw = min(1040, max(im.width for _, im, _ in shown) + 60)
    y_top = o.get("y", 168)
    cv = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    first = min(at for _, _, at in shown)
    pa = (1.0 if fast else ease((ts - first) / 0.35)) * out_a
    key = ("plate", pw, total + 44)
    if key not in cache: cache[key] = plate_img(pw, total + 44)
    cv.alpha_composite(fade(cache[key], pa), ((W - pw) // 2, y_top))
    y = y_top + 22 - 15
    for kind, im, at in shown:
        p = (ts - at) / (0.16 if fast else 0.55)
        a = ease(p) * out_a
        dy = int((10 if fast else 26) * (1 - ease(p)))
        it = im
        if p < 1 and not fast:
            blur = 7 * (1 - ease(p))
            if blur > 0.6: it = it.filter(ImageFilter.GaussianBlur(blur))
        if fast and p < 1:                                  # stamp: lands from 112% scale
            sc = 1.12 - 0.12 * ease(p); it = it.resize((int(it.width * sc), int(it.height * sc)), Image.BICUBIC)
            dy -= int((it.height - im.height) / 2)
        cv.alpha_composite(fade(it, a), ((W - it.width) // 2, y + dy))
        y += im.height - 30 + gap
    return cv


def subtitle_layer(text, cache, base=1255):
    if (text, base) in cache: return cache[(text, base)]
    words = text.split(); lines = [text]
    if f_sub.getlength(text) > 960:
        best = None
        for i in range(1, len(words)):
            a, b = " ".join(words[:i]), " ".join(words[i:])
            m = max(f_sub.getlength(a), f_sub.getlength(b))
            if best is None or m < best[0]: best = (m, [a, b])
        lines = best[1]
    cv = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(cv)
    lh = 58; y0 = base - (len(lines) - 1) * lh
    for i, ln in enumerate(lines):
        l, t, r, b = f_sub.getbbox(ln); w = r - l
        x = (W - w) // 2; y = y0 + i * lh
        d.rounded_rectangle((x - 16, y - 6, x + w + 16, y + 50), 8, fill=(0, 0, 0, 205))
        d.text((x - l, y - t + 6), ln, font=f_sub, fill=WHITE)
    cache[(text, base)] = cv
    return cv


# ------------------------------------------------------------------ chapter pill
def lesson_pill(ts, cache):
    cur = None
    for t0, num, word in LESSONS:
        if ts >= t0: cur = (t0, num, word)
    if cur is None: return None
    t0, num, word = cur
    key = ("pill", num)
    if key not in cache:
        a = text_img(f"LESSON {num}", f_pill, PAL["acc"], shadow=False, track=2)
        b = text_img(f"\u00b7  {word}", f_pill, PAL["text"], shadow=False, track=2)
        pw = a.width + b.width - 60 + 40; ph = 62
        im = Image.new("RGBA", (pw, ph), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, pw - 1, ph - 1), ph // 2, fill=PAL["plate"], outline=PAL["rule"] + (200,), width=2)
        im.alpha_composite(a, (20 - 24 + 6, (ph - a.height) // 2 + 2)); im.alpha_composite(b, (a.width - 24 - 10, (ph - b.height) // 2 + 2))
        cache[key] = im
    im = cache[key]; p = ease((ts - t0) / 0.4)
    cv = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cv.alpha_composite(fade(im, p), ((W - im.width) // 2, 80 - int(16 * (1 - p))))
    return cv


# ------------------------------------------------------------------ gold cracks
def crack_path(seed, y, x0=-30, x1=W + 30):
    rng = random.Random(seed); pts = [(x0, y)]; x = x0
    while x < x1:
        x += rng.uniform(36, 90); y += rng.uniform(-22, 22); pts.append((x, y))
    branches = []
    for _ in range(3):
        i = rng.randrange(2, len(pts) - 3); bx, by = pts[i]; b = [(bx, by)]
        for _ in range(rng.randint(2, 4)):
            bx += rng.uniform(25, 60); by += rng.choice((-1, 1)) * rng.uniform(15, 40); b.append((bx, by))
        branches.append((i, b))
    return pts, branches


def draw_crack(cv, pts, branches, reveal, alpha, core=4):
    """reveal 0..1 along the main line; branches grow once the main line passes them"""
    n = len(pts) - 1; upto = reveal * n
    glow = Image.new("RGBA", cv.size, (0, 0, 0, 0)); g = ImageDraw.Draw(glow)
    line = Image.new("RGBA", cv.size, (0, 0, 0, 0)); d = ImageDraw.Draw(line)
    def seg(drw, a, b, col, wdt): drw.line((a, b), fill=col, width=wdt)
    for i in range(int(math.ceil(upto))):
        a, b = pts[i], pts[i + 1]; f = min(1.0, upto - i)
        b = (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
        seg(g, a, b, (255, 190, 80, int(170 * alpha)), core * 4); seg(d, a, b, (255, 228, 150, int(255 * alpha)), core)
    for i, br in branches:
        if upto <= i: continue
        bf = min(1.0, (upto - i) / 2.0) * (len(br) - 1)
        for k in range(int(math.ceil(bf))):
            a, b = br[k], br[k + 1]; f = min(1.0, bf - k)
            b = (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
            seg(g, a, b, (255, 190, 80, int(120 * alpha)), core * 3); seg(d, a, b, (255, 220, 140, int(230 * alpha)), max(2, core - 2))
    cv.alpha_composite(glow.filter(ImageFilter.GaussianBlur(9)))
    cv.alpha_composite(line)


def cracks_layer(ts, cache):
    cv = None
    for j, (tc, y) in enumerate(CRACKS):
        dt = ts - tc
        if not (0 <= dt < 1.2): continue
        if ("crack", j) not in cache: cache[("crack", j)] = crack_path(100 + j, y)
        pts, br = cache[("crack", j)]
        reveal = ease(dt / 0.35); alpha = 1.0 - smooth((dt - 0.5) / 0.7)
        if cv is None: cv = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        draw_crack(cv, pts, br, reveal, alpha)
    return cv


# ------------------------------------------------------------------ designed panels (1080x560; content above y 380)
def card_chat(lt):
    """the advice we left on seen"""
    im = Image.new("RGBA", (1080, 560), CHAR + (255,)); d = ImageDraw.Draw(im)
    def bubble(text, x, y, right, p, fill, col):
        if p <= 0: return
        tw = f_chat.getlength(text); bw, bh = int(tw + 56), 86
        bx = x - bw if right else x; by = y + int(22 * (1 - p))
        b = Image.new("RGBA", (bw, bh), (0, 0, 0, 0)); bd = ImageDraw.Draw(b)
        bd.rounded_rectangle((0, 0, bw - 1, bh - 1), 30, fill=fill + (255,))
        bd.text((28, 16), text, font=f_chat, fill=col)
        im.alpha_composite(fade(b, p), (bx, by))
    bubble("Don't trust everyone da.", 70, 70, False, ease((lt - 0.35) / 0.35), (238, 232, 220), (30, 26, 22))
    p = ease((lt - 1.3) / 0.3)
    if p > 0: d.text((96, 172), "Seen 11:42 PM", font=f_chat_s, fill=lerp(CHAR, (150, 140, 125), p))
    bubble("Haha chill. Nothing will happen.", 1010, 232, True, ease((lt - 2.3) / 0.35), (212, 166, 76), (30, 22, 10))
    return im.convert("RGB")


def icon(d, kind, cx, cy, col):
    if kind == "sun":
        r = 26; d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=col, width=5)
        for k in range(8):
            a = k * math.pi / 4
            d.line((cx + math.cos(a) * 38, cy + math.sin(a) * 38, cx + math.cos(a) * 52, cy + math.sin(a) * 52), fill=col, width=5)
    elif kind == "photo":
        d.rounded_rectangle((cx - 50, cy - 38, cx + 50, cy + 38), 6, outline=col, width=5)
        d.polygon([(cx - 38, cy + 26), (cx - 8, cy - 8), (cx + 14, cy + 18), (cx + 24, cy + 6), (cx + 40, cy + 26)], fill=col)
        d.ellipse((cx + 14, cy - 26, cx + 30, cy - 10), fill=col)
    else:  # mended bowl: a bowl outline with a gold seam
        d.arc((cx - 56, cy - 70, cx + 56, cy + 40), 0, 180, fill=col, width=5); d.line((cx - 56, cy - 15, cx + 56, cy - 15), fill=col, width=5)
        d.line([(cx - 20, cy - 15), (cx - 8, cy + 4), (cx - 16, cy + 18), (cx + 2, cy + 36)], fill=(255, 226, 150), width=5)


def card_gifts(lt):
    """some people give happiness, some memories, some leave a lesson"""
    im = Image.new("RGBA", (1080, 560), CHAR + (255,))
    tiles = [("HAPPINESS", "sun", 0.6), ("MEMORIES", "photo", 2.4), ("A LESSON", "bowl", 5.1)]
    for k, (lab, kind, at) in enumerate(tiles):
        p = ease((lt - at) / 0.4)
        if p <= 0: continue
        tw, th = 304, 262; x = 44 + k * (tw + 24); y = 62 + int(24 * (1 - p))
        t = Image.new("RGBA", (tw, th), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
        last = k == 2
        d.rounded_rectangle((0, 0, tw - 1, th - 1), 18, fill=(48, 38, 24, 255) if last else (34, 30, 26, 255),
                            outline=PAL["rule"] + (255,), width=4 if last else 2)
        icon(d, kind, tw // 2, 100, PAL["acc"])
        lw = f_tile.getlength(lab); d.text(((tw - lw) / 2, 186), lab, font=f_tile, fill=PAL["acc"] if last else PAL["text"])
        im.alpha_composite(fade(t, p), (x, y))
    return im.convert("RGB")


def series_layer(ts):
    t0, t1 = SERIES
    if not (t0 <= ts < t1): return None
    p = ease((ts - t0) / 0.5); out = 1 - smooth((ts - (t1 - 0.3)) / 0.3); a = p * out
    cv = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(cv)
    pw, ph = 760, 236; x0 = (W - pw) // 2; y0 = 160
    cv.alpha_composite(fade(plate_img(pw, ph), a), (x0, y0))
    ic = PAL["acc"] + (int(255 * a),); cx, cy = x0 + 100, y0 + ph // 2 + 6
    for k in range(2):
        ox = cx - 26 + k * 38; d.polygon([(ox, cy), (ox + 36, cy - 32), (ox + 36, cy + 32)], fill=ic)
    k = text_img("2026 REWIND SERIES", f_kick, PAL["kick"], shadow=False, track=3)
    ep = rich_line("Episode *08*", 104, 700)
    cv.alpha_composite(fade(k, a), (x0 + 186, y0 + 26))
    cv.alpha_composite(fade(ep, a), (x0 + 170, y0 + 52 + int(18 * (1 - p))))
    return cv


def end_card(lt, dur, cache):
    """charcoal, a kintsugi seam of gold drawing across, the closing line"""
    if "end_bg" not in cache:
        g = Image.new("RGB", (1, 256))
        for y in range(256): g.putpixel((0, y), lerp((12, 10, 9), (34, 28, 22), abs(y / 255 - 0.5) * -2 + 1))
        cache["end_bg"] = g.resize((W, H), Image.BILINEAR).convert("RGBA")
        cache["end_cr"] = [crack_path(900, 520), crack_path(901, 1240)]
    bg = cache["end_bg"].copy()
    for j, (pts, br) in enumerate(cache["end_cr"]):
        draw_crack(bg, pts, br, ease((lt - 0.05 - 0.15 * j) / 0.8), 0.85, core=4)
    a = ease((lt - 0.35) / 0.6)
    l1 = rich_line(ENDCARD_TEXT[0], 96, 700); l2 = text_img(ENDCARD_TEXT[1], f_kick, PAL["kick"], shadow=False, track=3)
    bg.alpha_composite(fade(l1, a), ((W - l1.width) // 2, 760 + int(30 * (1 - a))))
    bg.alpha_composite(fade(l2, a), ((W - l2.width) // 2, 900))
    return bg.convert("RGB")


# ------------------------------------------------------------------ B-roll
def load_still(src, dur, fy, size=(1080, 560), fx=0.5, push=0.08):
    """sharp still as a clip: cover-crop to size from full resolution, slow push-in"""
    im = Image.open(src).convert("RGB")
    iw, ih = im.size; ow, oh = size
    n = int(round(dur * FPS)) + 2
    cw, ch = (iw, iw * oh / ow) if iw / ih < ow / oh else (ih * ow / oh, ih)
    cx, cy = cw / 2 + (iw - cw) * fx, ch / 2 + (ih - ch) * fy
    frs = []
    for i in range(n):
        u = i / max(n - 1, 1)
        z = 1.0 + push * (u * u * (3 - 2 * u))
        w2, h2 = cw / z / 2, ch / z / 2
        frs.append(im.resize(size, Image.LANCZOS, box=(cx - w2, cy - h2, cx + w2, cy + h2)))
    return frs


def load_clip(name, t0, dur, fy, size=(1080, 560), fx=0.5, ramp=None):
    """frames for one B-roll slot. ramp = [(local_t, clip_t), ...]: clip time follows the keypoints (speed ramp),
    fractional source positions are blended so slow motion stays smooth"""
    if (BR / f"{name}.jpg").exists():
        return load_still(BR / f"{name}.jpg", dur, fy, size, fx)
    src = BR / f"{name}.mp4"
    ow, oh = size
    n = int(round(dur * FPS)) + 2
    if ramp:
        lt = [k[0] for k in ramp]; ct = [k[1] for k in ramp]
        want = [float(np.interp(i / FPS, lt, ct)) for i in range(n)]
    else:
        want = [t0 + i / FPS for i in range(n)]
    c0 = min(want); span = max(want) - c0
    m = int(np.ceil(span * FPS)) + 3
    vf = (f"fps={FPS},scale={ow}:{oh}:force_original_aspect_ratio=increase:flags=lanczos,"
          f"crop={ow}:{oh}:(iw-{ow})*{fx}:(ih-{oh})*{fy},format=rgb24")
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{c0:.3f}", "-i", str(src), "-frames:v", str(m), "-vf", vf,
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True)
    sz = ow * oh * 3
    raw = [Image.frombuffer("RGB", (ow, oh), p.stdout[i * sz:(i + 1) * sz], "raw", "RGB", 0, 1) for i in range(len(p.stdout) // sz)]
    if not raw: sys.exit(f"no frames from {name}")
    frs = []
    for c in want:
        x = (c - c0) * FPS; k = min(int(x), len(raw) - 1); f = x - int(x)
        if f > 0.15 and k + 1 < len(raw): frs.append(Image.blend(raw[k], raw[k + 1], f))
        else: frs.append(raw[k])
    if len(raw) < m - 3: print(f"  note: {name} gives {len(raw)} of {m - 3} frames from {c0:.2f}s")
    return frs


def full_frame(fr, lt, dur):
    """B-roll over the whole frame, slow 4% push"""
    z = 1.0 + 0.04 * lt / max(dur, 0.1)
    if z <= 1.001: return fr.copy()
    bw, bh = W / z, H / z; x0, y0 = (W - bw) / 2, (H - bh) / 2
    return fr.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + bw, y0 + bh))


def flash_punch(pan, lt, opts):
    """punch: snap zoom 112% -> 100% in 0.25 s on the cut; flash: warm light that fades in 0.2 s"""
    if opts.get("punch") and lt < 0.25:
        u = lt / 0.25; z = 1.0 + 0.12 * (1 - u) ** 3
        pw, ph = pan.size; bw, bh = pw / z, ph / z
        pan = pan.resize((pw, ph), Image.BICUBIC, box=((pw - bw) / 2, (ph - bh) / 2, (pw + bw) / 2, (ph + bh) / 2))
    for ft in opts.get("flash", []):
        if ft <= lt < ft + 0.2:
            a = 0.55 * (1 - (lt - ft) / 0.2)
            pan = Image.blend(pan, Image.new("RGB", pan.size, (255, 238, 205)), a)
    return pan


def split_frame(pan, lt, dur, face, blur_top=True):
    """panel (1080x560) at y 470, the talking head below it; gold rules"""
    bg = Image.new("RGB", (W, H), CHAR)
    if blur_top:
        top = pan.resize((W // 8, 470 // 8), Image.BILINEAR).filter(ImageFilter.GaussianBlur(2)).resize((W, 470), Image.BILINEAR)
        bg.paste(Image.blend(Image.new("RGB", (W, 470), CHAR), top, 0.4), (0, 0))
    z = 1.0 + 0.04 * lt / max(dur, 0.1)
    pw, ph = pan.size
    pz = pan.resize((pw, ph), Image.BICUBIC, box=(pw * (1 - 1 / z) / 2, ph * (1 - 1 / z) / 2, pw - pw * (1 - 1 / z) / 2, ph - ph * (1 - 1 / z) / 2))
    y = 470
    bg.paste(pz, (0, y))
    fy0, fy1 = 470, 1585
    sc = (H - (y + ph)) / (fy1 - fy0); fw = int(W * sc)
    side = face.resize((W // 8, (fy1 - fy0) // 8), Image.BILINEAR, box=(0, fy0, W, fy1)).filter(ImageFilter.GaussianBlur(2)).resize((W, H - y - ph), Image.BILINEAR)
    bg.paste(Image.blend(Image.new("RGB", side.size, CHAR), side, 0.6), (0, y + ph))
    bg.paste(face.resize((fw, H - y - ph), Image.LANCZOS, box=(0, fy0, W, fy1)), ((W - fw) // 2, y + ph))
    d = ImageDraw.Draw(bg)
    d.line((0, y - 2, W, y - 2), fill=PAL["rule"], width=3); d.line((0, y + ph + 1, W, y + ph + 1), fill=PAL["rule"], width=3)
    return bg


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--from", dest="t_from", type=float, default=0.0)
    ap.add_argument("--to", type=float, default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--hq", action="store_true")
    ap.add_argument("--audio-only", action="store_true", help="rebuild the mix and swap it onto the existing render")
    args = ap.parse_args()
    dst = pathlib.Path(args.out) if args.out else OUT
    dst.parent.mkdir(parents=True, exist_ok=True)
    voice = clean_voice()
    snap_bounds(voice)
    P = pieces(voice)
    nf = [int(round((b - a) * FPS)) for a, b in P]; sf = np.cumsum([0] + nf); N = int(sf[-1]); T = N / FPS
    TAIL = 2.8; NT = N + int(round(TAIL * FPS)); TT = NT / FPS
    print(f"rewind8: {len(P)} pieces, {T:.2f}s + end card = {TT:.2f}s, {NT} frames")

    def out_t(ts):
        for k, (a, b) in enumerate(P):
            if ts < b + 1e-6: return sf[k] / FPS + max(0.0, ts - a)
        return T

    def src_t(i):
        k = min(int(np.searchsorted(sf, i, side="right") - 1), len(P) - 1)
        return P[k][0] + (i - sf[k]) / FPS

    # ---- audio: voice; reflective piano -> hopeful at "so next time"; glass, chime, gold glints, soft booms; ducked
    wav = dst.with_suffix(".wav"); fc = []
    for k, (a, b) in enumerate(P):
        d = nf[k] / FPS
        fc.append(f"[0:a]atrim={a}:{a + d},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={d - 0.04:.3f}:d=0.04[p{k}]")
    fc.append("".join(f"[p{k}]" for k in range(len(P))) + f"concat=n={len(P)}:v=0:a=1,loudnorm=I=-16:TP=-2:LRA=7,aresample=48000,apad=whole_dur={TT:.3f}[vo]")
    t_sw = out_t(MUSIC_SWITCH)
    fc.append(f"[1:a]atrim=0:{t_sw + 3:.2f},asetpts=PTS-STARTPTS,aresample=48000,volume=0.20,afade=t=in:d=1.0,afade=t=out:st={t_sw:.2f}:d=2.5[m1]")
    fc.append(f"[2:a]atrim=0:{TT - t_sw + 3:.2f},asetpts=PTS-STARTPTS,aresample=48000,volume=0.20,afade=t=in:d=2.0,"
              f"afade=t=out:st={TT - t_sw - 1.6:.2f}:d=1.6,adelay={int(t_sw * 1000)}:all=1[m2]")
    fc.append(f"[m1][m2]amix=inputs=2:normalize=0,apad=whole_dur={TT:.3f},atrim=0:{TT:.3f}[mu]")
    ins = ["-i", str(level_voice(voice)), "-i", str(MUSIC_A), "-i", str(MUSIC_B)]; n_in = 3; mix = ""
    hits = []
    for h in HEADS:
        if h[5].get("boom"):
            th = out_t(h[4][0]) if out_t(h[4][0]) >= 1.0 else out_t(h[4][-1])
            hits.append((th, SOFTBOOM, 0.30))
    for t, kind in SFX:
        f, v = SFX_FILES[kind]; hits.append((out_t(t), f, v))
    hits.append((T + 0.15, SFX_FILES["glint"][0], 0.32))
    hits.append((T + 0.3, SOFTBOOM, 0.36))
    last_wh = -9
    for s, e, clip, cin, fy, op in BROLL:
        tw = out_t(s) - 0.25
        if tw >= 1.0 and tw - last_wh > 2.0: hits.append((tw, WHOOSH, 0.12)); last_wh = tw
    for j, (t, f, v) in enumerate(hits):
        if t < 0.8: continue
        ins += ["-i", str(f)]
        fc.append(f"[{n_in}:a]atrim=0:1.6,asetpts=PTS-STARTPTS,aresample=48000,afade=t=out:st=1.2:d=0.4,volume={v},adelay={int(t * 1000)}:all=1[h{j}]")
        mix += f"[h{j}]"; n_in += 1
    n_mix = mix.count("[")
    fc.append(f"{mix}amix=inputs={n_mix}:normalize=0,apad=whole_dur={TT:.3f},atrim=0:{TT:.3f}[fx]")
    fc.append("[vo]asplit=3[v1][vk1][vk2]")
    fc.append("[fx][vk1]sidechaincompress=threshold=0.05:ratio=3:attack=4:release=200:makeup=1[fxd]")
    fc.append("[mu][vk2]sidechaincompress=threshold=0.05:ratio=2:attack=20:release=400:makeup=1[mud]")
    fc.append("[v1][mud][fxd]amix=inputs=3:normalize=0:duration=first,loudnorm=I=-14:TP=-2:LRA=9,aresample=48000[aout]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[aout]",
                    "-t", f"{TT:.3f}", "-ar", "48000", "-ac", "2", str(wav)], check=True)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(wav), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    I = float([l for l in r.splitlines() if l.strip().startswith("I:")][-1].split()[1])
    tmp = wav.with_name(wav.stem + "_g.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-af", f"volume={-14.0 - I:.2f}dB,alimiter=limit=0.85:level=disabled", str(tmp)], check=True)
    tmp.replace(wav)
    print("audio done")
    if args.audio_only:
        tmpv = dst.with_name(dst.stem + "_remux.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(dst), "-i", str(wav), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "320k" if args.hq else "192k", "-movflags", "+faststart", str(tmpv)], check=True)
        tmpv.replace(dst); wav.unlink(missing_ok=True); print("swapped audio onto", dst); return

    # ---- B-roll frames (output times)
    BR_OUT = []
    for s, e, clip, cin, fy, op in BROLL:
        oa, ob = out_t(s), out_t(e)
        size = (W, H) if op.get("full") else (1080, 560)
        BR_OUT.append((oa, ob, op, load_clip(clip, cin, ob - oa, fy, size, op.get("fx", 0.5), op.get("ramp"))))
    CARD_OUT = [(out_t(s), out_t(e), name) for s, e, name in CARDS]
    sub_out = [(out_t(a), out_t(b), t) for a, b, t in SUBS]

    i0 = int(args.t_from * FPS); i1 = NT if args.to is None else min(NT, int(args.to * FPS)); n = i1 - i0
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-ss", f"{i0 / FPS:.3f}", "-i", str(wav), "-map", "0:v", "-map", "1:a",
           "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv",
           "-t", f"{n / FPS:.3f}", *(ENC_HQ if args.hq else ENC), str(dst)]
    enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    k0 = int(np.searchsorted(sf, min(i0, N - 1), side="right") - 1)
    ins_v, parts = [], []
    for k in range(k0, len(P)):
        a, b = P[k]
        skip = max(0.0, (i0 - sf[k]) / FPS) if k == k0 else 0.0
        ins_v += ["-ss", f"{a + skip:.3f}", "-t", f"{b - a - skip + 0.3:.3f}", "-i", str(VSRC)]
        parts.append(f"[{k - k0}:v]setpts=PTS-STARTPTS,fps={FPS},trim=end_frame={nf[k] - int(round(skip * FPS))},scale={W}:{H}:flags=lanczos,setsar=1[v{k - k0}];")
    fcv = "".join(parts) + "".join(f"[v{j}]" for j in range(len(P) - k0)) + \
        f"concat=n={len(P) - k0}:v=1:a=0,scale=in_color_matrix=bt709:in_range=tv,format=rgb24[bv]"
    rd = subprocess.Popen(["ffmpeg", "-v", "error", *ins_v, "-filter_complex", fcv, "-map", "[bv]", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    cache = {}; sz = W * H * 3; last = None; t0w = time.time()
    for i in range(i0, i1):
        to = i / FPS
        if i < N:
            buf = rd.stdout.read(sz)
            img = Image.frombuffer("RGB", (W, H), buf, "raw", "RGB", 0, 1).copy() if len(buf) == sz else last
            last = img
            ts = src_t(i)
        else:
            img = end_card(to - T, TAIL, cache); ts = END + (to - T)
        split = False
        if i < N:
            for oa, ob, op, frs in BR_OUT:
                if oa <= to < ob:
                    fr = flash_punch(frs[min(len(frs) - 1, int((to - oa) * FPS))], to - oa, op)
                    if op.get("full"): img = full_frame(fr, to - oa, ob - oa)
                    else: img = split_frame(fr, to - oa, ob - oa, img); split = True
                    break
            else:
                for oa, ob, name in CARD_OUT:
                    if oa <= to < ob:
                        pan = (card_chat if name == "chat" else card_gifts)(to - oa)
                        img = split_frame(pan, to - oa, ob - oa, img, blur_top=False); split = True; break
                else:
                    si = next((j for j, (a, b, _) in enumerate(sub_out) if a <= to < b), 0)
                    z = 1.0 if si % 2 == 0 else 1.07
                    if z > 1.001:
                        bw, bh = W / z, H / z; x0 = (W - bw) / 2; y0 = (H - bh) * 0.38
                        img = img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + bw, y0 + bh))
        img = img.convert("RGBA")
        if i < N:
            lp = lesson_pill(ts, cache)
            if lp is not None: img.alpha_composite(lp)
            sl = series_layer(ts)
            if sl is not None: img.alpha_composite(sl)
            for hd in HEADS:
                if hd[0] <= ts < hd[1]:
                    lay = heading_layer(hd, ts, cache)
                    if lay is not None: img.alpha_composite(lay)
                    break
            cl = cracks_layer(ts, cache)
            if cl is not None: img.alpha_composite(cl)
            st = next((t for a, b, t in SUBS if a <= ts < b), None)
            if st: img.alpha_composite(subtitle_layer(st, cache, 925 if split else 1255))
        img = img.convert("RGB")
        fd = min(1.0, (NT - 1 - i) / 20)          # no fade-in: the hook text is readable on frame 0
        if fd < 1.0: img = Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), img, max(0.0, fd))
        enc.stdin.write(img.tobytes())
        if (i - i0) % 300 == 0: print(f"  frame {i - i0}/{n} {time.time() - t0w:.0f}s", flush=True)
    rd.stdout.close(); rd.kill()
    enc.stdin.close(); enc.wait()
    wav.unlink(missing_ok=True)
    if enc.returncode: sys.exit("encode failed")
    print("wrote", dst, n, "frames")


if __name__ == "__main__":
    main()
