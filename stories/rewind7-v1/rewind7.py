"""rewind7-v1: 2026 Rewind Ep 7, "The nights nobody sees" (2026-12-19).

  python rewind7.py [--from S] [--to S] [--out f.mp4] [--hq]      (from/to = output seconds)

Look (approved): "Night & Day". Night = deep navy plates, moon-blue accents, Playfair Display italic headings
that drift up out of a soft blur, handwritten notes (Ink Free) on paper slips, a "2:47 AM" clock pill.
The alarm flips everything to morning: warm cream plates, amber accents, "7:00 AM" ringing. Back to night for
"only we know", dawn for "you are not alone". The footage itself is never recoloured (face light A only).
Every line kept, only pauses trimmed. Music: Gymnopedie No 1 (Kevin MacLeod, CC-BY 4.0) -> Miss You (Mixkit).
B-roll: cry001 (woman sobbing), cry003 (man crying at a video message), cry02 (morning routine montage).
"""
import argparse, math, random, subprocess, sys, pathlib, time, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parents[1]
SRC = ROOT / "1_raw/VID_20261219_012545_626_bsl.mp4"
BR = ROOT / "2_broll"
LIB = ROOT / "2_broll/library"
WORK = ROOT / "4_previews/rewind7-v1/work"
OUT = ROOT / "4_previews/rewind7-v1/rewind7_reel.mp4"
VSRC = WORK / "raw_1080_fl.mp4"          # stutters smoothed (deglitch_raw.py) + face light A
MUSIC_NIGHT = LIB / "music_cc/Gymnopedie No 1.mp3"
MUSIC_DAWN = ROOT / ".claude/skills/ghost-editor/library/music/miss-you.mp3"
MH = LIB / "sound_effects/Sound Effects/Mister Horse Free SFX"
SOFTBOOM = MH / "Boom/Soft/Soft Cinematic Boom 04.wav"
WHOOSH = LIB / "sound_effects/Sound Effects/Whooshes/Main Swoosh.wav"
W, H, FPS = 1080, 1920, 30
ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS),
       "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart"]
ENC_HQ = ["-c:v", "libx264", "-preset", "slow", "-crf", "14", "-profile:v", "high", "-level", "4.2", "-pix_fmt", "yuv420p",
          "-r", str(FPS), "-g", str(FPS * 2), "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart"]
FONTS = ROOT / "fonts"
WHITE = (255, 255, 255)

# ---- palettes: night / day / dawn  (plate rgba, rule, text, accent, kicker)
PAL = {
    "night": dict(plate=(9, 14, 34, 212), rule=(150, 185, 255), text=(236, 241, 255), acc=(150, 190, 255), kick=(150, 185, 255)),
    "day":   dict(plate=(255, 244, 226, 232), rule=(240, 150, 60), text=(62, 40, 28), acc=(226, 118, 34), kick=(214, 112, 30)),
    "dawn":  dict(plate=(40, 26, 44, 205), rule=(255, 170, 130), text=(255, 240, 230), acc=(255, 176, 128), kick=(255, 170, 130)),
}


def playfair(size, wt=700):
    f = ImageFont.truetype(str(FONTS / "PlayfairDisplay-Italic-Variable.ttf"), size)
    try: f.set_variation_by_axes([wt])
    except Exception: pass
    return f


f_kick = ImageFont.truetype(str(FONTS / "Montserrat-ExtraBold.ttf"), 30)
f_sub = ImageFont.truetype("C:/Windows/Fonts/seguisb.ttf", 44)
f_hand = ImageFont.truetype("C:/Windows/Fonts/Inkfree.ttf", 50)
f_hand_s = ImageFont.truetype("C:/Windows/Fonts/Inkfree.ttf", 38)
f_mono = ImageFont.truetype(str(ROOT / "remotion/public/fonts/IBMPlexMono-Medium.ttf"), 36)
f_mono_s = ImageFont.truetype(str(ROOT / "remotion/public/fonts/IBMPlexMono-Medium.ttf"), 30)

# ------------------------------------------------------------------ timing (SOURCE seconds of the raw take)
from timing import START, END, HEADS, SUBS, NOTES, BROLL, PHASES, CARDS, ALARM, SERIES, MUSIC_SWITCH, ENDCARD_TEXT

ease = lambda x: 0.0 if x <= 0 else 1.0 if x >= 1 else 1 - (1 - x) ** 3
smooth = lambda x: 0.0 if x <= 0 else 1.0 if x >= 1 else x * x * (3 - 2 * x)


def lerp(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(len(a)))


def palette(ts):
    """palette at source time ts, blended over each phase change"""
    cur = PHASES[0][1]
    for i, (t0, name, blend) in enumerate(PHASES):
        if ts >= t0:
            prev = PHASES[i - 1][1] if i else name
            k = smooth((ts - t0) / blend) if blend > 0 else 1.0
            cur = (prev, name, k)
    if isinstance(cur, str): return PAL[cur], cur
    a, b, k = cur
    if k >= 1: return PAL[b], b
    return {key: lerp(PAL[a][key], PAL[b][key], k) for key in PAL[a]}, (b if k > 0.5 else a)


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
    """lift soft spoken stretches (trailing sentence ends, the quiet 'we wake up') up to the take's normal
    speaking level; never turns anything down and leaves pauses alone. Same length, so timing is unchanged."""
    dst = WORK / "voice_level.wav"
    if dst.exists() and dst.stat().st_mtime > pathlib.Path(voice).stat().st_mtime: return dst
    w = wave.open(str(voice)); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768.0
    hop = int(0.05 * sr); n = len(x) // hop
    p = (x[:n * hop].reshape(n, hop) ** 2).mean(1) + 1e-12
    db = 10 * np.log10(p); m = (db > -40).astype(float)                    # speech frames
    k = np.hanning(13); k /= k.sum()                                        # ~0.6 s window
    cov = np.convolve(m, k, "same")
    L = 10 * np.log10(np.convolve(p * m, k, "same") / np.maximum(cov, 1e-6) + 1e-12)
    T = np.median(L[m > 0]) - 1.0
    g = np.clip(T - L, 0, max_lift) * np.clip(cov * 2, 0, 1)
    k2 = np.hanning(7); k2 /= k2.sum(); g = np.convolve(g, k2, "same")    # smooth the gain curve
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


# ------------------------------------------------------------------ text pieces
def text_img(text, font, fill, shadow=True):
    l, t, r, b = font.getbbox(text); pad = 24
    im = Image.new("RGBA", (r - l + 2 * pad, b - t + 2 * pad), (0, 0, 0, 0))
    if shadow:
        ImageDraw.Draw(im).text((pad - l, pad - t + 3), text, font=font, fill=(0, 0, 0, 110))
        im = im.filter(ImageFilter.GaussianBlur(5))
    ImageDraw.Draw(im).text((pad - l, pad - t), text, font=font, fill=fill + (255,))
    return im


def rich_line(text, size, pal, wt=700):
    """a heading line where *word* is set in the accent colour"""
    f = playfair(size, wt)
    while f.getlength(text.replace("*", "")) > 940 and size > 44:
        size -= 4; f = playfair(size, wt)
    parts = text.split("*")
    width = int(sum(f.getlength(p) for p in parts)); l, t, r, b = f.getbbox("Ag")
    pad = 26
    im = Image.new("RGBA", (width + 2 * pad, b - t + 2 * pad), (0, 0, 0, 0))
    x = pad
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    for i, p in enumerate(parts):
        ds.text((x, pad - t + 3), p, font=f, fill=(0, 0, 0, 120)); x += f.getlength(p)
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
    d = ImageDraw.Draw(im); x = pad
    for i, p in enumerate(parts):
        d.text((x, pad - t), p, font=f, fill=(pal["acc"] if i % 2 else pal["text"]) + (255,)); x += f.getlength(p)
    return im


def plate_img(w, h, pal, r=22):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), r, fill=pal["plate"])
    d.line((r + 6, 2, w - r - 6, 2), fill=pal["rule"] + (210,), width=3)
    return im


def heading_layer(hd, ts, pal, cache):
    """kicker + lines; each line drifts up out of a soft blur at its time"""
    s, e, kick, lines, ats, o = hd
    size = o.get("size", 84)
    items = []
    if kick:
        key = ("k", kick, pal["kick"])
        if key not in cache: cache[key] = text_img(kick, f_kick, pal["kick"], shadow=False)
        items.append(("kick", cache[key], s))
    for ln, at in zip(lines, ats):
        key = ("l", ln, size, pal["text"], pal["acc"])
        if key not in cache: cache[key] = rich_line(ln, size, pal, o.get("wt", 700))
        items.append(("line", cache[key], at))
    shown = [(k, im, at) for k, im, at in items if ts >= at - 1e-6]
    if not shown: return None
    # fade the whole heading out in its last 0.25 s
    out_a = 1.0 - smooth((ts - (e - 0.25)) / 0.25)
    gap = -10
    total = sum(im.height - 30 for _, im, _ in shown) + gap * (len(shown) - 1)
    pw = min(1040, max(im.width for _, im, _ in shown) + 30)
    y_top = o.get("y", 168)
    cv = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    first = min(at for _, _, at in shown)
    pa = ease((ts - first) / 0.35) * out_a
    pl = plate_img(pw, total + 40, pal)
    if pa < 1: pl.putalpha(pl.getchannel("A").point(lambda v: int(v * pa)))
    cv.alpha_composite(pl, ((W - pw) // 2, y_top))
    y = y_top + 20 - 15
    for kind, im, at in shown:
        p = (ts - at) / 0.55
        a = ease(p) * out_a
        dy = int(26 * (1 - ease(p)))
        it = im
        if p < 1:
            blur = 7 * (1 - ease(p))
            if blur > 0.6: it = it.filter(ImageFilter.GaussianBlur(blur))
        if a < 1:
            it = it.copy(); it.putalpha(it.getchannel("A").point(lambda v: int(v * a)))
        cv.alpha_composite(it, ((W - it.width) // 2, y + dy))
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


# ------------------------------------------------------------------ clock pill + alarm
def moon(d, cx, cy, r, col, bg):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col)
    d.ellipse((cx - r + r * 0.55, cy - r - r * 0.15, cx + r + r * 0.55, cy + r - r * 0.15), fill=bg)


def sun(d, cx, cy, r, col):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col)
    for k in range(8):
        a = k * math.pi / 4
        d.line((cx + math.cos(a) * r * 1.45, cy + math.sin(a) * r * 1.45, cx + math.cos(a) * r * 1.9, cy + math.sin(a) * r * 1.9), fill=col, width=4)


def clock_layer(ts, to, pal, mode):
    """small pill above the heading plate: 2:47 AM with a moon, or 7:00 AM with a sun (rings after the alarm)"""
    cv = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(cv)
    if mode == "day":
        txt = "7:00 AM"
    elif mode == "dawn":
        txt = "5:58 AM"
    else:
        mins = 47 + int(max(0.0, ts) // 20)                  # the night creeps on: 2:47, 2:48, 2:49...
        txt = f"2:{min(mins, 59):02d} AM" if ts < 40 else f"3:{min(14 + int((ts - 40) // 20), 59):02d} AM"
    colon_on = (int(to * 2) % 2) == 0
    shown = txt if colon_on else txt.replace(":", " ")
    tw = f_mono.getlength(txt); pw = int(tw + 110); ph = 64
    x0 = (W - pw) // 2; y0 = 78
    ring = 0.0
    if mode == "day" and 0 <= ts - ALARM < 1.4:              # alarm ring: little shake
        ring = math.sin((ts - ALARM) * 60) * 7 * (1 - (ts - ALARM) / 1.4)
    x0 += int(ring)
    d.rounded_rectangle((x0, y0, x0 + pw, y0 + ph), ph // 2, fill=pal["plate"])
    icx, icy = x0 + 40, y0 + ph // 2
    if mode == "day": sun(d, icx, icy, 11, pal["acc"])
    else: moon(d, icx, icy, 15, pal["acc"], pal["plate"][:3])
    d.text((x0 + 70, y0 + 11), shown, font=f_mono, fill=pal["text"] + (255,))
    return cv


def alarm_flash(dt):
    """sunrise wipe at the alarm: a warm gradient rising from the bottom, then fading"""
    if dt < 0 or dt > 1.1: return None
    a = 0.55 * (1 - smooth((dt - 0.35) / 0.75)) if dt > 0.35 else 0.55 * smooth(dt / 0.35)
    g = Image.new("RGBA", (1, 256))
    for y in range(256):
        f = y / 255
        c = lerp((255, 214, 150), (255, 150, 70), f)
        g.putpixel((0, y), c + (int(255 * a * (0.35 + 0.65 * f)),))
    return g.resize((W, H), Image.BILINEAR)


# ------------------------------------------------------------------ handwritten note slips (the loud thoughts)
def note_img(text, seed):
    rng = random.Random(seed)
    tw = f_hand.getlength(text); w = int(tw + 70); h = 104
    im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((24, 26, 24 + w, 26 + h), fill=(0, 0, 0, 120))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(im)
    d.rectangle((18, 18, 18 + w, 18 + h), fill=(236, 240, 252, 255))
    for k in range(3):                                       # faint ruled lines
        d.line((22, 18 + 34 + k * 30, 14 + w, 18 + 34 + k * 30), fill=(190, 205, 235, 255), width=2)
    d.text((18 + 35, 18 + 22), text, font=f_hand, fill=(28, 36, 70, 255))
    d.rectangle((18 + w // 2 - 50, 6, 18 + w // 2 + 50, 34), fill=(210, 220, 245, 200))     # tape
    return im.rotate(rng.uniform(-4.5, 4.5), resample=Image.BICUBIC, expand=True)


def notes_layer(ts, cache):
    cv = None
    for i, (t0, t1, text, x, y) in enumerate(NOTES):
        if not (t0 <= ts < t1): continue
        if ("n", text) not in cache: cache[("n", text)] = note_img(text, i + 3)
        im = cache[("n", text)]
        p = ease((ts - t0) / 0.4); out = 1 - smooth((ts - (t1 - 0.3)) / 0.3)
        a = p * out
        it = im.copy(); it.putalpha(it.getchannel("A").point(lambda v: int(v * a)))
        if cv is None: cv = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        cv.alpha_composite(it, (int(x - im.width / 2), int(y - im.height / 2 - 30 * (1 - p))))
    return cv


# ------------------------------------------------------------------ designed cards (panel-size 1080x560)
def card_seen(lt):
    """'what they see': a warm phone gallery of happy moments, text-only tiles"""
    im = Image.new("RGB", (1080, 560), (255, 243, 226)); d = ImageDraw.Draw(im)
    d.text((40, 26), "WHAT THEY SEE", font=f_kick, fill=(214, 112, 30))
    tiles = [("team lunch", (255, 196, 140)), ("haha", (255, 222, 150)), ("birthday", (250, 170, 150)),
             ("weekend trip", (180, 215, 190)), ("best day", (255, 205, 120)), ("selfie", (240, 190, 210))]
    tw, th = 316, 132
    for i, (lab, col) in enumerate(tiles):
        appear = 0.12 * i
        p = ease((lt - appear) / 0.35)
        if p <= 0: continue
        c, r = i % 3, i // 3
        x = 40 + c * (tw + 26); y = 78 + r * (th + 16) + int(20 * (1 - p))   # keep clear of the subtitle band (panel y > 380)
        tile = Image.new("RGBA", (tw, th), col + (255,)); td = ImageDraw.Draw(tile)
        sun(td, tw - 40, 36, 14, (255, 250, 235))
        td.text((22, th - 54), lab, font=f_hand_s, fill=(70, 44, 30))
        tile.putalpha(tile.getchannel("A").point(lambda v: int(v * p)))
        im.paste(tile, (x, y), tile)
    return im


def card_survived(lt):
    """'what we survived': a dark night log, one line at a time"""
    im = Image.new("RGB", (1080, 560), (9, 14, 34)); d = ImageDraw.Draw(im)
    d.text((40, 26), "WHAT WE SURVIVED", font=f_kick, fill=(150, 185, 255))
    rows = [("1:12 AM", "still awake"), ("2:47 AM", "cried again"), ("3:30 AM", "couldn't tell anyone"), ("6:00 AM", "wash face. smile.")]
    for i, (t, txt) in enumerate(rows):
        p = ease((lt - 0.35 * i) / 0.4)
        if p <= 0: continue
        y = 76 + i * 74          # four rows end by panel y 362, above the subtitle
        col = lerp((9, 14, 34), (150, 185, 255), p)
        d.text((60, y + 14), t, font=f_mono_s, fill=col)
        d.text((280, y + 2), txt, font=f_hand, fill=lerp((9, 14, 34), (236, 241, 255), p))
        d.line((60, y + 64, 1020, y + 64), fill=lerp((9, 14, 34), (40, 52, 90), p), width=2)
    return im


def series_layer(ts, pal):
    """'2026 REWIND SERIES / EPISODE 07' stamp in the heading slot"""
    t0, t1 = SERIES
    if not (t0 <= ts < t1): return None
    p = ease((ts - t0) / 0.5); out = 1 - smooth((ts - (t1 - 0.3)) / 0.3); a = p * out
    cv = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(cv)
    pw, ph = 720, 230; x0 = (W - pw) // 2; y0 = 168
    pl = plate_img(pw, ph, pal); pl.putalpha(pl.getchannel("A").point(lambda v: int(v * a)))
    cv.alpha_composite(pl, (x0, y0))
    # rewind icon: two left-pointing triangles
    ic = pal["acc"] + (int(255 * a),); cx, cy = x0 + 96, y0 + ph // 2 + 6
    for k in range(2):
        ox = cx - 24 + k * 36
        d.polygon([(ox, cy), (ox + 34, cy - 30), (ox + 34, cy + 30)], fill=ic)
    k = text_img("2026 REWIND SERIES", f_kick, pal["kick"], shadow=False)
    ep = rich_line("Episode *07*", 96, pal, 800)
    for im, (x, y) in [(k, (x0 + 190, y0 + 30)), (ep, (x0 + 176, y0 + 60 + int(18 * (1 - p))))]:
        im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * a))); cv.alpha_composite(im, (x, y))
    return cv


def end_card(lt, dur):
    """dawn: navy sky to peach, YOU ARE NOT ALONE, series tag"""
    g = Image.new("RGB", (1, 256))
    for y in range(256):
        f = y / 255
        c = lerp((14, 20, 48), (70, 50, 90), min(1, f * 1.6)) if f < 0.6 else lerp((70, 50, 90), (255, 176, 128), (f - 0.6) / 0.4)
        g.putpixel((0, y), c)
    bg = g.resize((W, H), Image.BILINEAR).convert("RGBA")
    d = ImageDraw.Draw(bg)
    sr = int(150 + 40 * ease(lt / dur)); sy = int(H - 260 - 120 * ease(lt / dur))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse((W // 2 - sr, sy - sr, W // 2 + sr, sy + sr), fill=(255, 214, 160, 150))
    bg.alpha_composite(glow.filter(ImageFilter.GaussianBlur(60)))
    pal = PAL["dawn"]
    a = ease((lt - 0.15) / 0.6)
    l1 = rich_line(ENDCARD_TEXT[0], 104, pal, 800); l2 = text_img(ENDCARD_TEXT[1], f_kick, (255, 220, 200), shadow=False)
    for im, y in [(l1, 700 + int(30 * (1 - a))), (l2, 860)]:
        im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * a))); bg.alpha_composite(im, ((W - im.width) // 2, y))
    return bg.convert("RGB")


# ------------------------------------------------------------------ B-roll
def load_clip(name, t0, dur, kind):
    src = BR / f"{name}.mp4"
    if name == "cry001":
        crop, w, h = "crop=1532:794:0:120", 1080, 560        # landscape: full width, face band
    elif name == "cry003":
        crop, w, h = "crop=578:300:142:490", 1080, 560       # the film strip inside the letterbox
    else:
        crop, w, h = "crop=1080:1440:0:240,scale=1440:1920:flags=lanczos,crop=1080:1920:180:0", 1080, 1920  # cry02: drop its 240px bars, fill the screen
    n = int(round(dur * FPS)) + 2
    vf = f"fps={FPS},{crop},scale={w}:{h}:flags=lanczos,format=rgb24"
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-i", str(src), "-frames:v", str(n), "-vf", vf,
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True)
    sz = w * h * 3
    return [Image.frombuffer("RGB", (w, h), p.stdout[i * sz:(i + 1) * sz], "raw", "RGB", 0, 1) for i in range(len(p.stdout) // sz)]


def split_frame(pan, lt, dur, face, pal):
    """panel (1080x560) at y 470, the talking head below it; soft rules in the palette colour"""
    bg = Image.new("RGB", (W, H), pal["plate"][:3])
    top = pan.resize((W // 8, 470 // 8), Image.BILINEAR).filter(ImageFilter.GaussianBlur(2)).resize((W, 470), Image.BILINEAR)
    bg.paste(Image.blend(Image.new("RGB", (W, 470), pal["plate"][:3]), top, 0.45), (0, 0))
    z = 1.0 + 0.04 * lt / max(dur, 0.1)
    pw, ph = pan.size
    pz = pan.resize((pw, ph), Image.BICUBIC, box=(pw * (1 - 1 / z) / 2, ph * (1 - 1 / z) / 2, pw - pw * (1 - 1 / z) / 2, ph - ph * (1 - 1 / z) / 2))
    y = 470
    bg.paste(pz, (0, y))
    fy0, fy1 = 470, 1585
    sc = (H - (y + ph)) / (fy1 - fy0); fw = int(W * sc)
    side = face.resize((W // 8, (fy1 - fy0) // 8), Image.BILINEAR, box=(0, fy0, W, fy1)).filter(ImageFilter.GaussianBlur(2)).resize((W, H - y - ph), Image.BILINEAR)
    bg.paste(Image.blend(Image.new("RGB", side.size, pal["plate"][:3]), side, 0.6), (0, y + ph))
    bg.paste(face.resize((fw, H - y - ph), Image.LANCZOS, box=(0, fy0, W, fy1)), ((W - fw) // 2, y + ph))
    d = ImageDraw.Draw(bg)
    d.line((0, y - 2, W, y - 2), fill=pal["rule"], width=3); d.line((0, y + ph + 1, W, y + ph + 1), fill=pal["rule"], width=3)
    return bg


def full_frame(fr, lt, dur):
    z = 1.0 + 0.05 * lt / max(dur, 0.1)
    return fr.resize((W, H), Image.BICUBIC, box=(W * (1 - 1 / z) / 2, H * (1 - 1 / z) / 2, W - W * (1 - 1 / z) / 2, H - H * (1 - 1 / z) / 2))


# ------------------------------------------------------------------ sounds made here
def make_alarm(path):
    """three soft two-tone phone-alarm chirps (sine, no harsh square)"""
    sr = 48000; out = np.zeros(int(sr * 1.5))
    for k in range(3):
        for j, f in enumerate((1320, 1760)):
            t0 = k * 0.42 + j * 0.11; n = int(sr * 0.1); t = np.arange(n) / sr
            tone = np.sin(2 * np.pi * f * t) * np.minimum(1, t / 0.005) * np.minimum(1, (0.1 - t) / 0.02)
            i = int(t0 * sr); out[i:i + n] += tone * 0.5
    st = np.stack([out, out], 1) * 0.7
    w = wave.open(str(path), "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((st * 32767).astype(np.int16).tobytes()); w.close()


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
    HEADS = [(snap(s, hi=min(ats)), snap(e), k, l, ats, o) for s, e, k, l, ats, o in HEADS]
    SUBS = [(snap(a), snap(b), t) for a, b, t in SUBS]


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
    print(f"rewind7: {len(P)} pieces, {T:.2f}s + end card = {TT:.2f}s, {NT} frames")

    def out_t(ts):
        for k, (a, b) in enumerate(P):
            if ts < b + 1e-6: return sf[k] / FPS + max(0.0, ts - a)
        return T

    def src_t(i):
        k = min(int(np.searchsorted(sf, i, side="right") - 1), len(P) - 1)
        return P[k][0] + (i - sf[k]) / FPS

    # ---- audio: voice, night piano -> dawn music, soft booms on key lines, alarm, whooshes; all ducked under the voice
    wav = dst.with_suffix(".wav"); fc = []
    for k, (a, b) in enumerate(P):
        d = nf[k] / FPS
        fc.append(f"[0:a]atrim={a}:{a + d},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={d - 0.04:.3f}:d=0.04[p{k}]")
    fc.append("".join(f"[p{k}]" for k in range(len(P))) + f"concat=n={len(P)}:v=0:a=1,loudnorm=I=-16:TP=-2:LRA=7,aresample=48000,apad=whole_dur={TT:.3f}[vo]")
    t_sw = out_t(MUSIC_SWITCH)
    fc.append(f"[1:a]atrim=0:{t_sw + 3:.2f},asetpts=PTS-STARTPTS,aresample=48000,volume=0.20,afade=t=in:d=1.2,afade=t=out:st={t_sw:.2f}:d=2.5[m1]")
    fc.append(f"[2:a]atrim=0:{TT - t_sw + 3:.2f},asetpts=PTS-STARTPTS,aresample=48000,volume=0.22,afade=t=in:d=2.5,"
              f"afade=t=out:st={TT - t_sw - 1.6:.2f}:d=1.6,adelay={int(t_sw * 1000)}:all=1[m2]")
    fc.append(f"[m1][m2]amix=inputs=2:normalize=0,apad=whole_dur={TT:.3f},atrim=0:{TT:.3f}[mu]")
    alarm_wav = WORK / "alarm.wav"; make_alarm(alarm_wav)
    ins = ["-i", str(level_voice(voice)), "-i", str(MUSIC_NIGHT), "-i", str(MUSIC_DAWN)]; n_in = 3; mix = ""
    hits = []
    for s, e, kick, lines, ats, o in HEADS:
        if o.get("boom"):
            th = out_t(ats[0]) if out_t(ats[0]) >= 1.0 else out_t(ats[-1])   # keep the first second clear of hits
            hits.append((th, SOFTBOOM, 0.32))
    hits.append((out_t(ALARM), alarm_wav, 0.55))
    hits.append((T + 0.25, SOFTBOOM, 0.4))
    for s, e, clip, cin, kind in BROLL:
        if out_t(s) - 0.25 >= 1.0: hits.append((out_t(s) - 0.25, WHOOSH, 0.12))
    for j, (t, f, v) in enumerate(hits):
        if t < 0.8: continue
        ins += ["-i", str(f)]
        fc.append(f"[{n_in}:a]aresample=48000,volume={v},adelay={int(t * 1000)}:all=1[h{j}]"); mix += f"[h{j}]"; n_in += 1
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
        tmpv.replace(dst); print("swapped audio onto", dst); return

    # ---- B-roll frames (output times)
    BR_OUT = []
    for s, e, clip, cin, kind in BROLL:
        oa, ob = out_t(s), out_t(e)
        BR_OUT.append((oa, ob, kind, load_clip(clip, cin, ob - oa, kind)))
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
            img = end_card(to - T, TAIL); ts = END + (to - T)
        pal, mode = palette(ts)
        split = False
        if i < N:
            for oa, ob, kind, frs in BR_OUT:
                if oa <= to < ob:
                    fr = frs[min(len(frs) - 1, int((to - oa) * FPS))]
                    img = full_frame(fr, to - oa, ob - oa) if kind == "full" else split_frame(fr, to - oa, ob - oa, img, pal)
                    split = kind != "full"; break
            else:
                for oa, ob, name in CARD_OUT:
                    if oa <= to < ob:
                        pan = (card_seen if name == "seen" else card_survived)(to - oa)
                        img = split_frame(pan, to - oa, ob - oa, img, pal); split = True; break
                else:
                    si = next((j for j, (a, b, _) in enumerate(sub_out) if a <= to < b), 0)
                    z = 1.0 if si % 2 == 0 else 1.07            # gentle wide/tight alternation, nothing punchy
                    if z > 1.001:
                        bw, bh = W / z, H / z; x0 = (W - bw) / 2; y0 = (H - bh) * 0.38
                        img = img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + bw, y0 + bh))
        img = img.convert("RGBA")
        if i < N:
            af = alarm_flash(ts - ALARM)
            if af is not None: img.alpha_composite(af)
            img.alpha_composite(clock_layer(ts, to, pal, mode))
            sl = series_layer(ts, pal)
            if sl is not None: img.alpha_composite(sl)
            for hd in HEADS:
                if hd[0] <= ts < hd[1]:
                    lay = heading_layer(hd, ts, pal, cache)
                    if lay is not None: img.alpha_composite(lay)
                    break
            nl = notes_layer(ts, cache)
            if nl is not None: img.alpha_composite(nl)
            st = next((t for a, b, t in SUBS if a <= ts < b), None)
            if st: img.alpha_composite(subtitle_layer(st, cache, 925 if split else 1255))
        img = img.convert("RGB")
        fade = min(1.0, (NT - 1 - i) / 20)          # no fade-in: the hook text is readable on frame 0
        if fade < 1.0: img = Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), img, max(0.0, fade))
        enc.stdin.write(img.tobytes())
        if (i - i0) % 300 == 0: print(f"  frame {i - i0}/{n} {time.time() - t0w:.0f}s", flush=True)
    rd.stdout.close(); rd.kill()
    enc.stdin.close(); enc.wait()
    if enc.returncode: sys.exit("encode failed")
    print("wrote", dst, n, "frames")


if __name__ == "__main__":
    main()
