"""thor-v1: "We are Thor" talking-head Reel, Thunder theme (2026-12-18).

  python thor.py [--from S] [--to S] [--out file.mp4]      (from/to = output seconds, for quick previews)

Look (approved): storm blue + gold. Cinzel headings with an electric glow at the top (over the poster wall, on a
dark plate), plain English subtitle on the chest, both off the face. Lightning bolts + a short flash + thunder
on the big words. Real Thor clips (user's choice) as short framed cutaways; family001 silhouette full screen.
Every line kept; only pauses trimmed. Music: Five Armies (Kevin MacLeod, CC-BY 4.0).
"""
import argparse, math, random, subprocess, sys, pathlib, time, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parents[1]
SRC = ROOT / "1_raw/VID_20261218_093126_599_bsl.mp4"
BR = ROOT / "2_broll"
LIB = ROOT / "2_broll/library"
WORK = ROOT / "4_previews/thor-v1/work"
OUT = ROOT / "4_previews/thor-v1/thor_reel.mp4"
VSRC = WORK / "raw_1080_fl.mp4"          # stutters smoothed (deglitch_raw.py) + approved face light A (engine/face_light.py)
MUSIC = LIB / "music_cc/Five Armies.mp3"
MH = LIB / "sound_effects/Sound Effects/Mister Horse Free SFX"
BOOM = MH / "Boom/Medium/Medium Cinematic Boom 03.wav"
HIT = next((LIB / "sound_effects/4 SFX").glob("cinematic-hits*/Cinematic Hit 5.mp3"))
WHOOSH = LIB / "sound_effects/Sound Effects/Whooshes/Main Swoosh.wav"
W, H, FPS = 1080, 1920, 30
ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS),
       "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart"]
ENC_HQ = ["-c:v", "libx264", "-preset", "slow", "-crf", "14", "-profile:v", "high", "-level", "4.2", "-pix_fmt", "yuv420p",
          "-r", str(FPS), "-g", str(FPS * 2), "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-movflags", "+faststart"]

GOLD = (246, 196, 64); GOLD_HI = (255, 232, 150); ELEC = (120, 205, 255); WHITE = (255, 255, 255)
PLATE = (6, 10, 22, 215)
FONTS = ROOT / "fonts"


def cinzel(size, wt=900):
    f = ImageFont.truetype(str(FONTS / "Cinzel-Variable.ttf"), size)
    try: f.set_variation_by_axes([wt])
    except Exception: pass
    return f


f_kick = ImageFont.truetype(str(FONTS / "Montserrat-ExtraBold.ttf"), 34)
f_sub = ImageFont.truetype("C:/Windows/Fonts/seguisb.ttf", 44)

# ------------------------------------------------------------------ timing (SOURCE seconds of the raw take)
START, END = 0.0, 78.36                 # last video frame; the voice runs on to 78.42 and gets a natural tail (make_voice_tail)
# timings: Whisper anchors (Odin 9.42, ilavarasan ~12.9, parents-a 24.42, ennada 32.44, aanaa 63.92) + speech-energy pauses
# headings: (src_start, src_end, kicker, [lines], [line_at], opts)   lines appear at line_at (one bolt + thunder each)
HEADS = [
    (0.0, 5.1, "", ["HAVE YOU", "NOTICED THIS?"], [0.0, 0.0], {}),
    (5.1, 8.5, "THE REASON", ["WE ALL CONNECT", "WITH THOR"], [5.7, 5.7], {"bolt": True}),
    (8.5, 18.4, "LIKE ODIN RAISED THOR", ["RAISED LIKE", "A PRINCE"], [12.9, 12.9], {}),
    (18.4, 23.4, "", ["THEN LIFE", "CHANGED"], [22.5, 22.5], {"bolt": True}),
    (23.4, 27.9, "", ["WE LOST", "PEOPLE WE LOVED"], [24.4, 24.4], {"quiet": True}),
    (31.2, 35.0, "", ["ENNADA", "LIFE IDHU?"], [32.4, 32.4], {"quiet": True}),
    (35.0, 40.3, "THOR'S LIFE", ["LOSSES", "DISAPPOINTMENTS", "BETRAYALS"], [37.2, 38.3, 39.6], {"stack": True}),
    (40.3, 47.4, "BUT EVERY TIME", ["HE FIGHTS", "AND SAVES THE WORLD"], [45.0, 46.1], {"bolt": True}),
    (47.4, 58.0, "SO DO WE", ["FOR OUR FAMILY"], [52.2], {}),
    (58.0, 60.6, "", ["WE DON'T KNOW", "OUR OWN POWER"], [58.9, 58.9], {"bolt": True}),
    (60.6, 64.0, "WE MAY NOT HAVE", ["MJOLNIR", "STORMBREAKER"], [61.8, 62.9], {"strike": True}),
    (64.0, 69.5, "BUT WE HAVE", ["RESPONSIBILITY", "LOVE", "NEVER GIVE UP"], [65.4, 66.9, 67.9], {"stack": True}),
    (69.5, 76.32, "NOT IN POWER, BUT AT HEART", ["WE ARE THOR"], [75.93], {"bolt": True, "big": True}),   # "Thor dhaan" 75.92-76.30
    (76.32, 78.5, "SO WE ARE", ["THE STRONGEST", "AVENGERS"], [77.12, 77.12], {"bolt": True}),            # strongest 77.12, Avengers 77.56, too 77.98
]
# English subtitles: (src_start, src_end, text)
SUBS = [
    (0.1, 1.55, "Have you noticed one thing?"),
    (1.55, 5.1, "We all like different Marvel characters,"),
    (5.1, 8.5, "but there's a strong reason we connect with Thor."),
    (8.5, 14.1, "Just like Odin raised Thor with care, like a prince,"),
    (14.1, 18.4, "our parents raised us with that same care."),
    (18.4, 23.4, "But at some stage, our lives changed too, just like Thor's."),
    (23.4, 25.5, "We may have lost our parents,"),
    (25.5, 27.9, "or the people we love may have left us."),
    (27.9, 31.2, "Many things we believed in slipped out of our hands."),
    (31.2, 35.0, "At times we even thought, \"What kind of life is this?\""),
    (35.0, 40.3, "Thor had so many losses, disappointments and betrayals."),
    (40.3, 43.5, "Yet every time the world is in trouble,"),
    (43.5, 47.4, "he gives his best, fights and saves the world."),
    (47.4, 48.6, "We are just like that."),
    (48.6, 51.0, "No matter our problems, no matter our struggles,"),
    (51.0, 54.2, "for our loved ones, our family, the people who believe in us,"),
    (54.2, 58.0, "we keep giving our best."),
    (58.0, 60.6, "Because we don't realise our own power."),
    (60.6, 64.0, "We may not have Mjolnir or Stormbreaker."),
    (64.0, 69.5, "But we have responsibility, love and a never-give-up mindset."),
    (69.5, 71.4, "We may not be Thor in power,"),
    (71.4, 76.32, "but in mind and at heart, we are always Thor."),
    (76.32, 78.5, "So, we are the strongest Avengers too."),
]
# B-roll: (src_start, src_end, clip, clip_in, kind)   kind: panel (16:9-ish framed), top/bot (thor002 halves), full
COLD = (73.12, 76.31)                           # cold open: "naama eppavume Thor dhaan" + WE ARE THOR, then the story
COLD_BROLL = ("thor001", 1.0, "panel", 0.88)    # 2.9 s shot, slowed a touch to fill the 3.2 s cold open          # classic Thor, same shot as the payoff
BROLL = [
    (5.7, 7.7, "thor001", 15.4, "panel"),           # Thor grinning, "we connect with Thor"
    (9.3, 11.6, "thor002", 0.3, "top"),             # Odin with young Thor and Loki
    (11.6, 12.5, "thor001", 0.0, "panel"),          # Asgard throne room, the prince
    (15.3, 17.15, "family002", 0.0, "panel"),       # sunset: father swings his daughter, "our parents raised us"
    (24.3, 27.6, "thor002", 0.3, "bot"),            # Odin's farewell, "we lost our parents"
    (27.6, 30.4, "family002", 25.1, "panel"),       # a father, worried, "things slipped out of our hands"
    (31.3, 33.4, "thor001", 11.0, "panel"),         # sad Thor, "ennada life idhu?"
    (36.6, 38.4, "thor001", 13.2, "panel"),         # Thor looking down, losses
    (38.4, 40.2, "thor002", 3.6, "bot"),            # Odin's last words, betrayals
    (44.9, 47.2, "thor001", 4.0, "panel"),          # battle helmet, fights
    (51.9, 55.0, "family001", 18.0, "full"),        # our family
    (60.7, 62.15, "thor001", 17.5, "panel"),        # Thor in armour, "we may not have Mjolnir"
    (66.6, 68.2, "family002", 36.15, "panel"),      # father holding his daughter tight, love
    (73.4, 76.3, "thor001", 1.0, "panel"),           # classic Thor on "naama eppavume Thor dhaan"
]
# music level by source time (dips under the sad stretch, lifts for the fight and the payoff)
MUSIC_PTS = [(0, 0.13), (17.5, 0.13), (19.5, 0.07), (34.5, 0.07), (36.5, 0.12), (43.5, 0.17), (48.0, 0.12),
             (69.0, 0.13), (73.5, 0.19), (78.4, 0.19)]

ease = lambda x: 0.0 if x <= 0 else 1.0 if x >= 1 else 1 - (1 - x) ** 3


def back(x):
    x = max(0.0, min(1.0, x)); c = 1.7
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


# ------------------------------------------------------------------ voice + pieces
def clean_voice():
    dst = WORK / "voice_clean.wav"
    if dst.exists(): return dst
    WORK.mkdir(parents=True, exist_ok=True)
    af = ("highpass=f=90,arnndn=m=engine/models/rnnoise/sh.rnnn,afftdn=nr=8:nf=-42,equalizer=f=200:t=q:w=1:g=-1.5,"
          "equalizer=f=3200:t=q:w=1.2:g=2,acompressor=threshold=-22dB:ratio=2.5:attack=8:release=150:makeup=2")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(SRC), "-af", af, "-ac", "1", "-ar", "48000", str(dst)], check=True, cwd=ROOT)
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


# ------------------------------------------------------------------ graphics
def glow_text(text, font, fill, glow=ELEC, glow_a=150, stroke=3):
    l, t, r, b = font.getbbox(text)
    pad = 30
    im = Image.new("RGBA", (r - l + 2 * pad, b - t + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((pad - l, pad - t), text, font=font, fill=glow + (glow_a,))
    im = im.filter(ImageFilter.GaussianBlur(10))
    d = ImageDraw.Draw(im)
    # gold gradient face
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).text((pad - l, pad - t), text, font=font, fill=255)
    grad = Image.new("RGBA", im.size)
    gh = b - t
    top_c, bot_c = (GOLD_HI, GOLD) if fill == GOLD else (fill, fill)
    for yy in range(im.height):
        f = min(1, max(0, (yy - pad) / max(1, gh)))
        c = tuple(int(top_c[i] + (bot_c[i] - top_c[i]) * f) for i in range(3))
        ImageDraw.Draw(grad).line((0, yy, im.width, yy), fill=c + (255,))
    d.text((pad - l, pad - t), text, font=font, fill=(0, 0, 0, 0), stroke_width=stroke, stroke_fill=(10, 14, 30, 255))
    im.paste(grad, (0, 0), mask)
    return im


def plate(w, h, r=14):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=PLATE)
    d = ImageDraw.Draw(im)
    d.line((r, 1, w - r, 1), fill=GOLD + (200,), width=3)            # thin gold rule on top
    return im


def fit_font(text, max_w, size, wt=900):
    f = cinzel(size, wt)
    while f.getlength(text) > max_w and size > 40:
        size -= 4; f = cinzel(size, wt)
    return f


def bolt_points(rng, x0, y0, x1, y1, disp, depth):
    if depth == 0: return [(x0, y0), (x1, y1)]
    mx = (x0 + x1) / 2 + rng.uniform(-disp, disp); my = (y0 + y1) / 2 + rng.uniform(-disp * 0.3, disp * 0.3)
    a = bolt_points(rng, x0, y0, mx, my, disp / 2, depth - 1)
    b = bolt_points(rng, mx, my, x1, y1, disp / 2, depth - 1)
    return a[:-1] + b


def bolt_layer(seed, x_end, y_end):
    rng = random.Random(seed)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x0 = x_end + rng.uniform(-260, 260)
    main = bolt_points(rng, x0, -20, x_end, y_end, 170, 7)
    branches = []
    for _ in range(3):
        i = rng.randrange(2, len(main) - 4); bx, by = main[i]
        branches.append(bolt_points(rng, bx, by, bx + rng.uniform(-220, 220), by + rng.uniform(80, 240), 60, 5))
    for pts, wd in [(main, 1.0)] + [(b, 0.5) for b in branches]:
        d.line(pts, fill=ELEC + (130,), width=int(40 * wd), joint="curve")
    im = im.filter(ImageFilter.GaussianBlur(14))
    d = ImageDraw.Draw(im)
    for pts, wd in [(main, 1.0)] + [(b, 0.5) for b in branches]:
        d.line(pts, fill=(190, 230, 255, 235), width=max(3, int(13 * wd)), joint="curve")
        d.line(pts, fill=(255, 255, 255, 255), width=max(2, int(5 * wd)), joint="curve")
    return im


def heading_layer(hd, ts, cache):
    """kicker + lines for one heading at source time ts (lines animate in at their line_at)"""
    s, e, kick, lines, ats, o = hd
    cv = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    big = o.get("big"); quiet = o.get("quiet")
    size = 120 if big else (70 if o.get("stack") else 92)
    items = []
    if kick:
        if ("k", kick) not in cache:
            k = glow_text(kick, f_kick, ELEC, glow=(0, 0, 0), glow_a=0, stroke=0)
            cache[("k", kick)] = k
        items.append(("kick", cache[("k", kick)], s))
    for ln, at in zip(lines, ats):
        key = ("l", ln, size, quiet)
        if key not in cache:
            f = fit_font(ln, 960, size, 700 if quiet else 900)
            cache[key] = glow_text(ln, f, WHITE if quiet else GOLD, glow=(150, 170, 210) if quiet else ELEC, glow_a=90 if quiet else 160)
        items.append(("line", cache[key], at))
    shown = [(kind, im, at) for kind, im, at in items if ts >= at - 1e-6]
    if not shown: return None, None
    gap = 4
    total = sum(im.height - 40 for _, im, _ in shown) + gap * (len(shown) - 1)
    pw = min(1040, max(im.width for _, im, _ in shown) + 10)
    y_top = 170
    pl = plate(pw, total + 36)
    cv.alpha_composite(pl, ((W - pw) // 2, y_top))
    y = y_top + 18 - 20
    centers = []
    for kind, im, at in shown:
        p = (ts - at) / 0.22
        sc = 1.0 if kind == "kick" else (1.0 + 0.22 * (1 - back(p)) if p < 1 else 1.0)
        a = ease((ts - at) / 0.12)
        it = im
        if sc != 1.0:
            it = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BICUBIC)
        if a < 1:
            it = it.copy(); it.putalpha(it.getchannel("A").point(lambda v: int(v * a)))
        cx = W // 2; cy = y + im.height // 2
        cv.alpha_composite(it, (int(cx - it.width / 2), int(cy - it.height / 2)))
        if o.get("strike") and kind == "line" and ts >= at + 0.45:
            g = ease((ts - at - 0.45) / 0.25)
            ww = (im.width - 60) * g
            ImageDraw.Draw(cv).line((cx - (im.width - 60) / 2, cy + 4, cx - (im.width - 60) / 2 + ww, cy + 4), fill=(235, 60, 50, 255), width=10)
        centers.append((kind, at, cy))
        y += im.height - 40 + gap
    return cv, centers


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


# ------------------------------------------------------------------ B-roll frames
def load_clip(name, t0, dur, kind, speed=1.0):
    src = BR / f"{name}.mp4"
    if name == "thor001":
        crop, w, h = "crop=720:360:0:370", 1080, 540
    elif name == "thor002":
        crop, w, h = ("crop=640:320:0:0" if kind == "top" else "crop=640:320:0:320"), 1080, 540
    elif name == "family002" and kind != "full":
        crop, w, h = "crop=1200:600:0:30", 1080, 540          # no burned-in subtitles, no corner mark
    else:
        crop, w, h = "null", 1080, 1920
    n = int(round(dur * FPS)) + 2
    vf = (f"setpts=PTS/{speed}," if speed != 1.0 else "") + f"fps={FPS},{crop},scale={w}:{h}:flags=lanczos,format=rgb24"
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-i", str(src), "-frames:v", str(n), "-vf", vf,
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True)
    sz = w * h * 3
    frames = [Image.frombuffer("RGB", (w, h), p.stdout[i * sz:(i + 1) * sz], "raw", "RGB", 0, 1)
              for i in range(len(p.stdout) // sz)]
    return frames


def broll_frame(fr, kind, lt, dur, face=None):
    if kind == "full":
        z = 1.0 + 0.05 * lt / max(dur, 0.1)
        return fr.resize((W, H), Image.BICUBIC, box=(W * (1 - 1 / z) / 2, H * (1 - 1 / z) / 2, W - W * (1 - 1 / z) / 2, H - H * (1 - 1 / z) / 2))
    if kind == "card":                             # end card: blurred fill + the clip in a gold-ruled panel
        z = 1.0 + 0.05 * lt / max(dur, 0.1)
        pw, ph = fr.size
        bg = fr.resize((W // 10, H // 10), Image.BILINEAR, box=(pw * 0.25, 0, pw * 0.75, ph)).filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BILINEAR)
        bg = Image.blend(Image.new("RGB", (W, H), (8, 12, 24)), bg, 0.55)
        pan = fr.resize((pw, ph), Image.BICUBIC, box=(pw * (1 - 1 / z) / 2, ph * (1 - 1 / z) / 2, pw - pw * (1 - 1 / z) / 2, ph - ph * (1 - 1 / z) / 2))
        y = 690
        bg.paste(pan, (0, y))
        d = ImageDraw.Draw(bg)
        d.line((0, y - 3, W, y - 3), fill=GOLD, width=4); d.line((0, y + ph + 1, W, y + ph + 1), fill=GOLD, width=4)
        return bg
    # Thor panel on top (y 470-1010), the talking head below it (face stays on screen)
    bg = Image.new("RGB", (W, H), (8, 12, 24))
    top = fr.resize((W // 8, 470 // 8), Image.BILINEAR, box=(0, 0, fr.width, fr.height)).filter(ImageFilter.GaussianBlur(2)).resize((W, 470), Image.BILINEAR)
    bg.paste(Image.blend(Image.new("RGB", (W, 470), (8, 12, 24)), top, 0.5), (0, 0))
    z = 1.0 + 0.04 * lt / max(dur, 0.1)
    pw, ph = fr.size
    pan = fr.resize((pw, ph), Image.BICUBIC, box=(pw * (1 - 1 / z) / 2, ph * (1 - 1 / z) / 2, pw - pw * (1 - 1 / z) / 2, ph - ph * (1 - 1 / z) / 2))
    y = 470
    bg.paste(pan, (0, y))
    if face is not None:
        fy0, fy1 = 470, 1585                       # window around head + shoulders in the 1080x1920 take
        sc = (H - (y + ph)) / (fy1 - fy0)
        fw = int(W * sc)
        side = face.resize((W // 8, (fy1 - fy0) // 8), Image.BILINEAR, box=(0, fy0, W, fy1)).filter(ImageFilter.GaussianBlur(2)).resize((W, H - y - ph), Image.BILINEAR)
        bg.paste(Image.blend(Image.new("RGB", side.size, (8, 12, 24)), side, 0.6), (0, y + ph))
        bg.paste(face.resize((fw, H - y - ph), Image.LANCZOS, box=(0, fy0, W, fy1)), ((W - fw) // 2, y + ph))
    d = ImageDraw.Draw(bg)
    d.line((0, y - 3, W, y - 3), fill=GOLD, width=4); d.line((0, y + ph + 1, W, y + ph + 1), fill=GOLD, width=4)
    return bg


# ------------------------------------------------------------------ electric strike sound (made here, no library file)
def make_strike(path, seed, big=False):
    """a short electric strike: sharp crack + crackling arc + falling zap + a deep thump.
    Short (under 0.9 s) so it never sits on the next word."""
    sr = 48000; rng = np.random.default_rng(seed)
    n = int(sr * (1.1 if big else 0.85)); t = np.arange(n) / sr
    # 1. the crack: bright noise burst
    crack = rng.standard_normal(n) * np.exp(-t / 0.035)
    crack = np.diff(crack, prepend=0.0)                                   # tilt to the highs
    # 2. the arc: sparse crackle pops that thin out
    arc = np.zeros(n)
    for _ in range(int(220 if big else 150)):
        k = int(min(n - 200, rng.exponential(0.16 if big else 0.12) * sr)); L = int(rng.integers(30, 160))
        arc[k:k + L] += rng.standard_normal(L) * np.exp(-np.arange(L) / (L / 3)) * rng.uniform(0.3, 1.0)
    arc = np.diff(arc, prepend=0.0) * 0.8
    # 3. the zap: falling buzzy tone
    f = 1900 * np.exp(-t / 0.07) + 140
    ph = 2 * np.pi * np.cumsum(f) / sr
    zap = np.tanh(3 * np.sin(ph)) * np.exp(-t / 0.12) * 0.35
    buzz = np.sign(np.sin(2 * np.pi * 100 * t)) * np.exp(-t / 0.18) * 0.12   # mains-like hum of electricity
    # 4. the thump: low sine dropping 75 -> 38 Hz
    fl = 38 + 37 * np.exp(-t / 0.08)
    thump = np.sin(2 * np.pi * np.cumsum(fl) / sr) * np.exp(-t / (0.32 if big else 0.22)) * (1.0 if big else 0.8)
    att = np.minimum(1.0, t / 0.002)
    mono = (crack * 0.9 + arc + zap + buzz) * att
    L = mono + thump; R = np.roll(mono, int(sr * 0.0007)) * 0.9 + thump      # a little width on the highs
    st = np.stack([L, R], 1)
    tail = np.minimum(1.0, (t[-1] - t) / 0.08)[:, None]                     # no click at the end
    st = st * tail / np.abs(st).max() * 0.7
    w = wave.open(str(path), "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((st * 32767).astype(np.int16).tobytes()); w.close()


# ------------------------------------------------------------------ last word: the phone stopped mid-"too"
def make_voice_tail(voice, t_from, path, tail=0.30):
    """the recorded voice from t_from to its end, then the final vowel held and faded out naturally
    (overlapping grains taken from its last 90 ms), so "Avengers too" finishes instead of chopping"""
    w = wave.open(str(voice)); sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768.0
    real = x[int(t_from * sr):]
    src = x[-int(0.09 * sr):]
    gl = int(0.03 * sr); hop = gl // 4; n = int(tail * sr); rng = np.random.default_rng(7)
    out = np.zeros(n + gl); win = np.hanning(gl)
    for i in range(0, n, hop):
        k = int(rng.integers(0, len(src) - gl)); out[i:i + gl] += src[k:k + gl] * win
    out = out[:n]
    ref = np.sqrt((x[-int(0.04 * sr):] ** 2).mean()); out *= ref / (np.sqrt((out[:int(0.05 * sr)] ** 2).mean()) + 1e-9)
    tt = np.arange(n) / sr
    out *= np.exp(-tt / 0.09) * np.minimum(1.0, (tt[-1] - tt) / 0.03)
    xf = int(0.012 * sr)                                   # 12 ms crossfade from the real end into the held vowel
    ramp = np.linspace(0, 1, xf)
    real = real.copy(); real[-xf:] = real[-xf:] * (1 - ramp) + out[:xf] * ramp
    y = np.concatenate([real, out[xf:]])
    o = wave.open(str(path), "wb"); o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr)
    o.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes()); o.close()
    return len(y) / sr


# ------------------------------------------------------------------ word-safe boundaries
TAIL = 2.6                                     # end card after the last word
TAIL_CLIP = ("family002", 32.65)               # father and daughter hug by the car
TAIL_HEAD = (1000.0, 1000.0 + TAIL, "ALWAYS", ["WE ARE THOR"], [1000.45], {"bolt": True, "big": True})


def snap_bounds(voice):
    """move every subtitle / heading switch to the quietest point within 0.6 s, so captions,
    headings and the zoom jump cuts never change in the middle of a word"""
    global SUBS, HEADS
    w = wave.open(str(voice)); sr = w.getframerate(); ch = w.getnchannels()
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768.0
    if ch > 1: x = x.reshape(-1, ch).mean(1)
    hop = int(0.02 * sr)
    e = np.array([20 * np.log10(np.sqrt((x[i:i + hop] ** 2).mean()) + 1e-9) for i in range(0, len(x) - hop, hop)])
    es = np.convolve(e, np.ones(5) / 5, mode="same")            # 100 ms smoothing

    memo = {}
    def snap(t, lo=None, hi=None):
        if t <= START + 0.05 or t >= END - 0.05 or t in (76.32,): return t   # word-timed by hand
        if t in memo: return memo[t]
        a = int(max(START, t - 0.6, lo if lo is not None else -1) / 0.02)
        b = int(min(END, t + 0.6, hi if hi is not None else 1e9) / 0.02)
        idx = np.arange(a, b + 1)
        cost = es[idx] + 6.0 * np.abs(idx * 0.02 - t)
        memo[t] = round(float(idx[int(np.argmin(cost))] * 0.02), 2)
        return memo[t]

    new_heads = []
    for hs, he, kick, lines, ats, o in HEADS:
        new_heads.append((snap(hs, hi=min(ats)), snap(he), kick, lines, ats, o))
    snapped = {hs: nh[0] for (hs, *_), nh in zip(HEADS, new_heads)} | {he: nh[1] for (_, he, *_), nh in zip(HEADS, new_heads)}
    HEADS = new_heads
    subs = []
    for a, b, t in SUBS:
        subs.append((snapped.get(a, snap(a)), snapped.get(b, snap(b)), t))
    for (a0, b0, t), (a1, b1, _) in zip(SUBS, subs):
        if abs(a1 - a0) > 0.01: print(f"  sub start {a0:5.2f} -> {a1:5.2f}  {t[:40]}")
    SUBS = subs


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--from", dest="t_from", type=float, default=0.0)
    ap.add_argument("--to", type=float, default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--hq", action="store_true", help="export quality: crf 14, slow preset, 320k audio")
    args = ap.parse_args()
    dst = pathlib.Path(args.out) if args.out else OUT
    dst.parent.mkdir(parents=True, exist_ok=True)
    voice = clean_voice()
    snap_bounds(voice)
    P = [COLD] + pieces(voice)                 # piece 0 = cold open
    nf = [int(round((b - a) * FPS)) for a, b in P]; sf = np.cumsum([0] + nf); N = int(sf[-1]); T = N / FPS
    NT = N + int(round(TAIL * FPS)); TT = NT / FPS     # with the end card
    print(f"thor: {len(P)} pieces {[(round(a, 2), round(b, 2)) for a, b in P]}, {T:.2f}s, {N} frames")

    def out_t(ts):
        for k, (a, b) in enumerate(P):
            if k == 0: continue
            if ts < b + 1e-6: return sf[k] / FPS + max(0.0, ts - a)
        return T
    T_COLD = nf[0] / FPS

    def src_t(i):
        k = min(int(np.searchsorted(sf, i, side="right") - 1), len(P) - 1)
        return P[k][0] + (i - sf[k]) / FPS, k

    # ---- hit events (output seconds): each heading line with bolt / big words
    HITS = []
    for hd in HEADS:
        s, e, kick, lines, ats, o = hd
        for j, at in enumerate(sorted(set(ats))):
            strong = o.get("bolt") or o.get("big")
            if o.get("quiet"): continue
            HITS.append((out_t(at), "thunder" if strong else "boom", hash((at, j)) & 0xffff))
    HITS.append((75.93 - COLD[0], "bolt", 4242))             # WE ARE THOR inside the cold open: picture only, voice stays clear
    HITS.append((T_COLD, "flash", 0))                       # cut from the cold open into the story: the big strike
    HITS.append((T + 0.45, "thunder", 777))                  # end card: WE ARE THOR
    # ---- audio
    wav = dst.with_suffix(".wav")
    fc = []
    for k, (a, b) in enumerate(P):
        d = nf[k] / FPS
        last = k == len(P) - 1                             # the last piece runs straight on into the voice tail
        fc.append(f"[0:a]atrim={a}:{a + d},asetpts=PTS-STARTPTS,afade=t=in:d=0.02" + ("" if last else f",afade=t=out:st={d - 0.03:.3f}:d=0.03") + f"[p{k}]")
    vtail = WORK / "voice_tail.wav"
    make_voice_tail(voice, P[-1][0] + nf[-1] / FPS, vtail)
    fc.append("[2:a]aresample=48000[ptail]")
    fc.append("".join(f"[p{k}]" for k in range(len(P))) + f"[ptail]concat=n={len(P) + 1}:v=0:a=1,loudnorm=I=-16:TP=-2:LRA=7,aresample=48000,apad=whole_dur={TT:.3f}[vo]")
    pts = [(0.0, 0.15)] + [(out_t(s), v) for s, v in MUSIC_PTS] + [(T + 0.3, 0.24), (TT, 0.24)]
    expr = str(pts[-1][1])
    for (t0, v0), (t1, v1) in reversed(list(zip(pts, pts[1:]))):
        expr = f"if(lt(t,{t1:.2f}),{v0}+({v1}-{v0})*(t-{t0:.2f})/{max(0.01, t1 - t0):.2f},{expr})"
    fc.append(f"[1:a]atrim=0:{TT + 1},asetpts=PTS-STARTPTS,aresample=48000,volume='{expr}':eval=frame,"
              f"afade=t=in:d=1.0,afade=t=out:st={TT - 1.4:.2f}:d=1.4[mu]")
    strikes = []
    for v in range(4):
        sp = WORK / f"strike_{v}.wav"; make_strike(sp, 900 + v, big=(v == 3)); strikes.append(sp)
    ins = ["-i", str(voice), "-i", str(MUSIC), "-i", str(vtail)]; mix = ""; n_in = 3
    for j, (t, kind, seed) in enumerate(HITS):
        if t < 1.0 or kind == "bolt": continue
        if kind == "flash":                                   # cold-open cut: big strike + whoosh after the word
            ins += ["-i", str(strikes[3]), "-i", str(WHOOSH)]
            fc.append(f"[{n_in}:a]aresample=48000,volume=0.9,adelay={int(t * 1000)}:all=1[b{j}]")
            fc.append(f"[{n_in + 1}:a]aresample=48000,volume=0.25,adelay={int(t * 1000)}:all=1[c{j}]")
            mix += f"[b{j}][c{j}]"; n_in += 2
            continue
        if kind == "thunder":
            ins += ["-i", str(strikes[3] if t >= T else strikes[seed % 3])]
            vol = 0.9 if t >= T else 0.75
        else:
            ins += ["-i", str(BOOM)]; vol = 0.3
        fc.append(f"[{n_in}:a]aresample=48000,volume={vol},adelay={int(max(0, t - 0.02) * 1000)}:all=1[b{j}]"); mix += f"[b{j}]"; n_in += 1
    for j, (s, e, clip, cin, kind) in enumerate(BROLL):
        t = out_t(s)
        if t < 1.0: continue
        ins += ["-i", str(WHOOSH)]
        fc.append(f"[{n_in}:a]aresample=48000,volume=0.18,adelay={int(max(0, t - 0.25) * 1000)}:all=1[w{j}]"); mix += f"[w{j}]"; n_in += 1
    n_mix = mix.count("[")
    # effects and music dip whenever the voice speaks, so no word is ever covered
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
    print(f"audio done, {len(HITS)} hits")

    # ---- B-roll frames
    BR_OUT = [(0.0, T_COLD, COLD_BROLL[2], load_clip(COLD_BROLL[0], COLD_BROLL[1], T_COLD, COLD_BROLL[2], COLD_BROLL[3]))]
    for s, e, clip, cin, kind in BROLL:
        oa, ob = out_t(s), out_t(e)
        BR_OUT.append((oa, ob, kind, load_clip(clip, cin, ob - oa, kind)))
    BR_OUT.append((T, TT + 1, "card", load_clip(TAIL_CLIP[0], TAIL_CLIP[1], TAIL, "card")))

    # ---- zoom: jump cuts at subtitle boundaries (alternate 1.0 / 1.10), punch 1.16 on hits, never above 1.2
    sub_out = [(out_t(a), out_t(b), t) for a, b, t in SUBS]
    split_kind = None

    i0 = int(args.t_from * FPS); i1 = NT if args.to is None else min(NT, int(args.to * FPS)); n = i1 - i0
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-ss", f"{i0 / FPS:.3f}", "-i", str(wav), "-map", "0:v", "-map", "1:a",
           "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv",
           "-t", f"{n / FPS:.3f}", *(ENC_HQ if args.hq else ENC), str(dst)]
    enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    # reader: one seeked input per piece, from the piece containing i0
    k0 = int(np.searchsorted(sf, i0, side="right") - 1)
    ins_v, parts = [], []
    for k in range(k0, len(P)):
        a, b = P[k]
        skip = (i0 - sf[k]) / FPS if k == k0 else 0.0
        ins_v += ["-ss", f"{a + skip:.3f}", "-t", f"{b - a - skip + 0.3:.3f}", "-i", str(VSRC)]
        parts.append(f"[{k - k0}:v]setpts=PTS-STARTPTS,fps={FPS},trim=end_frame={nf[k] - int(round(skip * FPS))},scale={W}:{H}:flags=lanczos,setsar=1[v{k - k0}];")
    fcv = "".join(parts) + "".join(f"[v{j}]" for j in range(len(P) - k0)) + \
        f"concat=n={len(P) - k0}:v=1:a=0,scale=in_color_matrix=bt709:in_range=tv,format=rgb24[bv]"
    rd = subprocess.Popen(["ffmpeg", "-v", "error", *ins_v, "-filter_complex", fcv, "-map", "[bv]", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    cache, bolts = {}, {}
    sz = W * H * 3; last = None; t0 = time.time()
    for i in range(i0, i1):
        buf = rd.stdout.read(sz)
        img = Image.frombuffer("RGB", (W, H), buf, "raw", "RGB", 0, 1).copy() if len(buf) == sz else last
        last = img
        to = i / FPS; ts, k = src_t(i)
        if k == 0: ts = min(ts, HEADS[-2][1] - 0.01)          # cold open keeps WE ARE THOR to its last frame
        # B-roll?
        br = None
        for oa, ob, kind, frs in BR_OUT:
            if oa <= to < ob:
                j = min(len(frs) - 1, int((to - oa) * FPS)); br = broll_frame(frs[j], kind, to - oa, min(ob, TT) - oa, img); split_kind = kind; break
        else:
            split_kind = None
        if br is not None:
            img = br
        else:
            si = next((j for j, (a, b, _) in enumerate(sub_out) if a <= to < b), 0)
            z = 1.0 if si % 2 == 0 else 1.10
            for t_hit, kind, seed in HITS:
                if 0 <= to - t_hit < 1.2 and kind in ("thunder", "bolt"): z = max(z, 1.16)
            z = min(z, 1.2)
            if z > 1.001:
                bw, bh = W / z, H / z; x0 = (W - bw) / 2; y0 = (H - bh) * 0.38
                img = img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + bw, y0 + bh))
        img = img.convert("RGBA")
        # lightning + flash
        for t_hit, kind, seed in HITS:
            dt = to - t_hit
            if kind == "flash" and 0 <= dt < 0.12:
                img = Image.blend(img, Image.new("RGBA", (W, H), (215, 235, 255, 255)), 0.45 if dt < 0.04 else 0.18)
            if kind in ("thunder", "bolt") and 0 <= dt < 0.30:
                if seed not in bolts: bolts[seed] = bolt_layer(seed, W // 2 + random.Random(seed).uniform(-200, 200), 300)
                bl = bolts[seed]
                a = 1.0 if dt < 0.07 else (0.35 if dt < 0.14 else max(0.0, 0.8 - dt * 3))
                if a > 0:
                    b2 = bl.copy(); b2.putalpha(bl.getchannel("A").point(lambda v: int(v * a))); img.alpha_composite(b2)
                fl = 0.30 if dt < 0.04 else (0.12 if dt < 0.1 else 0)
                if fl: img = Image.blend(img, Image.new("RGBA", (W, H), (215, 235, 255, 255)), fl)
        # heading
        if i >= N:
            lay, _ = heading_layer(TAIL_HEAD, 1000.0 + (to - T), cache)
            if lay is not None: img.alpha_composite(lay)
        for hd in (HEADS if i < N else []):
            if hd[0] <= ts < hd[1]:
                lay, _ = heading_layer(hd, ts, cache)
                if lay is not None: img.alpha_composite(lay)
                break
        # subtitle
        st = next((t for a, b, t in SUBS if a <= ts < b), None) if i < N else None
        if st: img.alpha_composite(subtitle_layer(st, cache, 925 if split_kind in ("panel", "top", "bot") else 1255))
        img = img.convert("RGB")
        fade = min(1.0, i / 6, (NT - 1 - i) / 18)
        if fade < 1.0: img = Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), img, max(0.0, fade))
        enc.stdin.write(img.tobytes())
        if (i - i0) % 300 == 0: print(f"  frame {i - i0}/{n} {time.time() - t0:.0f}s", flush=True)
    rd.stdout.close(); rd.kill()
    enc.stdin.close(); enc.wait()
    if enc.returncode: sys.exit("encode failed")
    print("wrote", dst, n, "frames")


if __name__ == "__main__":
    main()
