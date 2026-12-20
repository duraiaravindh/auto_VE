"""ride-v1: two night-ride Reels in the Highway-night look (vertical, Instagram + YouTube Shorts).

  python build.py flying   -> Reel 1  RIDING = FLYING   (clip 012712)
  python build.py home     -> Reel 2  LAST ONE HOME     (clip 013302)
  options: --out file.mp4  --to SECONDS (preview the first N seconds)

Voice: RNNoise (speech model 'sh') + light FFT denoise + presence EQ + gentle compression, on the whole clip once.
Pauses longer than 0.55 s inside the kept lines are tightened to ~0.24 s.
Split screen: the top (selfie) half is mirrored in the raw clip, so only that half is flipped.
"""
import argparse, math, random, subprocess, sys, pathlib, wave, time
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import rgfx as R

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parents[1]
RAW = ROOT / "1_raw"
LIB = ROOT / "2_broll/library"
SFXD = LIB / "sound_effects"
MH = SFXD / "Sound Effects/Mister Horse Free SFX"
RNN = ROOT / "engine/models/rnnoise/sh.rnnn"
WORK = ROOT / "4_previews/ride-v1/work"
W, H, FPS = 1080, 1920, 30
S = dict(
    whoosh=SFXD / "Sound Effects/Whooshes/Cinem Wave Swoosh.wav",
    swish=MH / "Swoosh/Swoosh 01 - 02.wav",
    swish2=MH / "Swoosh/Swoosh 01 - 04.wav",
    pop=MH / "Pop/Hollow Pop 01.wav",
    pop2=MH / "Pop/Hollow Pop 03.wav",
    stamp=MH / "Boom/Medium/Medium Cinematic Boom 03.wav",
    clink=MH / "Clink/Glittering Clink 01.wav",
    bells=MH / "Rewards/Bells 1 Upward 01.wav",
    vroom=MH / "Approach/Bass Approach 01.wav",
    vroom2=MH / "Approach/Epic Approach 01.wav",
    click=MH / "Click/Camera Roll Click 01.wav",
    riser=SFXD / "Sound Effects/Whooshes/Buildup Swoosh.mp3",
)

# ------------------------------------------------------------------ the two reels
# groups: (name, a, b) in source seconds, in play order. Events reference (group, source time).
REELS = {
    "flying": dict(
        src=RAW / "VID_20261218_012712.mp4", clock0=(1, 27, 12),
        music=LIB / "music_cc/Inspired.mp3", m_off=0.0, m_vol=0.13,
        groups=[("hook", 92.0, 94.25), ("sky", 1.2, 8.6), ("look", 49.4, 60.0), ("quote", 66.6, 85.1),
                ("fly", 85.4, 94.3), ("gap", 97.4, 114.0), ("sent", 116.5, 125.2)],
        out="ride_flying_reel.mp4",
    ),
    "home": dict(
        src=RAW / "VID_20261218_013302.mp4", clock0=(1, 33, 2),
        music=LIB / "music_cc/Touching Moments Two - Higher.mp3", m_off=0.0, m_vol=0.13,
        groups=[("best", 0.0, 12.6), ("gang", 14.0, 25.3), ("last", 28.5, 37.6), ("alone", 38.0, 52.05),
                ("came", 52.1, 67.2), ("mine", 68.3, 75.3), ("pt", 89.6, 93.6),
                ("boss", 101.8, 104.5), ("ask", 75.6, 89.45)],
        out="ride_last_one_home_reel.mp4",
    ),
}


def ease(x):
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3


def back(x):
    x = max(0.0, min(1.0, x)); c = 1.7
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


# ------------------------------------------------------------------ audio prep
def clean_voice(src, dst48):
    if dst48.exists(): return
    dst48.parent.mkdir(parents=True, exist_ok=True)
    af = ("highpass=f=100,arnndn=m=engine/models/rnnoise/sh.rnnn,afftdn=nr=10:nf=-40,"
          "equalizer=f=200:t=q:w=1:g=-1.5,equalizer=f=3000:t=q:w=1.2:g=2.5,"
          "acompressor=threshold=-22dB:ratio=3:attack=8:release=150:makeup=2")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-af", af, "-ac", "1", "-ar", "48000", str(dst48)], check=True, cwd=ROOT)


def read_wav(p):
    with wave.open(str(p)) as w:
        sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    return x, sr


def tighten(groups, clean48, min_gap=0.5, keep_edge=0.14):
    """split each group at long pauses; returns pieces [(group, a, b)] snapped to frames"""
    x, sr = read_wav(clean48)
    hop = int(0.02 * sr)
    e = np.array([20 * np.log10(np.sqrt((x[i:i + hop] ** 2).mean()) + 1e-9) for i in range(0, len(x) - hop, hop)])
    thr = min(-33.0, np.percentile(e, 95) - 18)
    pieces = []
    for g, a, b in groups:
        ia, ib = int(a / 0.02), int(b / 0.02)
        quiet = e[ia:ib] < thr
        cur = a; k = 0; n = len(quiet)
        while k < n:
            if quiet[k]:
                j = k
                while j < n and quiet[j]: j += 1
                qa, qb = a + k * 0.02, a + j * 0.02
                if qb - qa >= min_gap and qa > a + 0.3 and qb < b - 0.3:
                    pieces.append((g, cur, qa + keep_edge)); cur = qb - keep_edge
                k = j
            else:
                k += 1
        pieces.append((g, cur, b))
    out = []
    for g, a, b in pieces:
        a = round(a * FPS) / FPS; b = round(b * FPS) / FPS
        if b - a >= 0.2: out.append((g, a, b))
    return out


# ------------------------------------------------------------------ drawing helpers
def put(cv, im, cx, cy, sx=1.0, a=1.0, dx=0, dy=0, sy=None):
    sy = sx if sy is None else sy
    if a <= 0.01 or im is None or sx <= 0.01: return
    if abs(sx - 1) > 0.004 or abs(sy - 1) > 0.004:
        im = im.resize((max(1, int(im.width * sx)), max(1, int(im.height * sy))), Image.BICUBIC)
    if a < 0.999:
        im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * a)))
    cv.alpha_composite(im, (int(round(cx - im.width / 2 + dx)), int(round(cy - im.height / 2 + dy))))


def sign_in(cv, im, cx, cy, lt, dur, drop=70):
    """road sign: drops in with a little swing + settles; slides up and out at the end"""
    if lt < 0 or lt > dur + 0.3: return
    e = back(lt / 0.42); a = ease(lt / 0.15)
    dy = -drop * (1 - ease(lt / 0.42))
    s = 0.85 + 0.15 * e
    if lt > dur:
        k = ease((lt - dur) / 0.28); a *= 1 - k; dy -= 60 * k
    put(cv, im, cx, cy, s, a, 0, dy)


def line_in(cv, im, cx, cy, lt, dur, frm=-120):
    """key-word plate: slides from the side with a wipe-reveal"""
    if lt < 0 or lt > dur + 0.25: return
    e = ease(lt / 0.32); a = ease(lt / 0.12)
    if lt > dur:
        k = ease((lt - dur) / 0.22); a *= 1 - k
    w = max(1, int(im.width * min(1.0, 0.15 + 0.85 * ease(lt / 0.3))))
    put(cv, im.crop((0, 0, w, im.height)), cx - (im.width - w) / 2, cy, 1.0, a, frm * (1 - e))


def pop_in(cv, im, cx, cy, lt, dur, rot=0):
    if lt < 0 or lt > dur + 0.25: return
    a = ease(lt / 0.1); s = back(lt / 0.3) if lt < 0.3 else 1.0
    if lt > dur:
        k = ease((lt - dur) / 0.2); a *= 1 - k; s *= 1 - 0.2 * k
    put(cv, im, cx, cy, s, a)


def slam_in(cv, im, cx, cy, lt, dur, seed=0):
    """stamp: from 1.6x down with shake"""
    if lt < 0 or lt > dur + 0.25: return
    rnd = random.Random(seed + int(lt * 30))
    s = 1.6 - 0.6 * ease(lt / 0.14); a = ease(lt / 0.06)
    amp = 12 * math.exp(-lt * 7)
    if lt > dur:
        k = ease((lt - dur) / 0.2); a *= 1 - k
    put(cv, im, cx, cy, s, a, rnd.uniform(-amp, amp), rnd.uniform(-amp, amp))


# ------------------------------------------------------------------ camera
def camera(img, z=1.0, dx=0.0, dy=0.0, blur=0.0, smear=0.0):
    if abs(z - 1) > 1e-4 or abs(dx) > 0.05 or abs(dy) > 0.05:
        z = max(z, 1.0); bw, bh = W / z, H / z
        x0 = min(max((W - bw) / 2 - dx / z, 0), W - bw); y0 = min(max((H - bh) / 2 - dy / z, 0), H - bh)
        img = img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + bw, y0 + bh))
    if blur > 0.3:
        img = img.resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(blur / 4)).resize((W, H), Image.BILINEAR)
    if smear > 1.5:
        img = img.resize((max(8, int(W / smear)), H // 2), Image.BILINEAR).resize((W, H), Image.BILINEAR)
    return img


# ------------------------------------------------------------------ ffmpeg plumbing
def reader(src, pieces, nf, f0, n):
    """one seeked input per piece (no buffering of out-of-order pieces)"""
    ins, parts, labs = [], [], []
    for k, (g, a, b) in enumerate(pieces):
        ins += ["-ss", f"{a:.3f}", "-t", f"{b - a + 0.3:.3f}", "-i", str(src)]
        parts.append(f"[{k}:v]setpts=PTS-STARTPTS,fps={FPS},trim=end_frame={nf[k]},scale={W}:{H},setsar=1,"
                     f"split[t{k}][u{k}];[t{k}]crop={W}:{H // 2}:0:0,hflip[tt{k}];[u{k}]crop={W}:{H // 2}:0:{H // 2}[bb{k}];"
                     f"[tt{k}][bb{k}]vstack[v{k}];")
        labs.append(f"[v{k}]")
    fc = "".join(parts) + "".join(labs) + f"concat=n={len(pieces)}:v=1:a=0,scale=in_color_matrix=bt709:in_range=tv,format=rgb24[bv]"
    cmd = ["ffmpeg", "-v", "error", *ins, "-filter_complex", fc, "-map", "[bv]", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    sz = W * H * 3; i = 0
    while i < f0 + n:
        buf = p.stdout.read(sz)
        if len(buf) < sz: break
        if i >= f0: yield Image.frombuffer("RGB", (W, H), buf, "raw", "RGB", 0, 1)
        i += 1
    p.stdout.close(); p.kill(); p.wait()


ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS),
       "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
       "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]


class Timeline:
    def __init__(self, pieces):
        self.p = pieces
        self.nf = [int(round((b - a) * FPS)) for _, a, b in pieces]
        self.sf = np.cumsum([0] + self.nf)
        self.N = int(self.sf[-1]); self.T = self.N / FPS

    def t(self, g, s):
        """output time of source time s inside group g (snaps forward into the next kept piece if s was in a cut pause)"""
        best = None
        for k, (gg, a, b) in enumerate(self.p):
            if gg != g: continue
            if a - 1e-6 <= s <= b + 1e-6: return self.sf[k] / FPS + (s - a)
            if s < a and best is None: best = self.sf[k] / FPS
        if best is not None: return best
        last = max(k for k, (gg, _, _) in enumerate(self.p) if gg == g)
        return self.sf[last + 1] / FPS - 0.05

    def gstart(self, g):
        return min(self.sf[k] for k, (gg, _, _) in enumerate(self.p) if gg == g) / FPS

    def gend(self, g):
        return max(self.sf[k + 1] for k, (gg, _, _) in enumerate(self.p) if gg == g) / FPS

    def src_time(self, i):
        k = int(np.searchsorted(self.sf, i, side="right") - 1); k = min(k, len(self.p) - 1)
        return self.p[k][1] + (i - self.sf[k]) / FPS

    def group_cuts(self):
        """output times where a new group starts AND the source jumps (story transitions)"""
        out = []
        for k in range(1, len(self.p)):
            if self.p[k][0] != self.p[k - 1][0] and (abs(self.p[k][1] - self.p[k - 1][2]) > 1.2 or k == 1 or self.p[k - 1][0] in ("best", "hook")):
                out.append(self.sf[k] / FPS)
        return out

    def jump_cuts(self):
        out = []
        for k in range(1, len(self.p)):
            if self.p[k][0] == self.p[k - 1][0]: out.append(self.sf[k] / FPS)
        return out


def build_audio(cfg, tl, clean48, sfx, dst, music_env):
    ins = ["-i", str(clean48), "-i", str(cfg["music"])]
    keys = sorted(set(k for _, k, _ in sfx))
    for k in keys: ins += ["-i", str(S[k])]
    fc = []
    labs = []
    for k, (g, a, b) in enumerate(tl.p):
        d = tl.nf[k] / FPS
        fc.append(f"[0:a]atrim={a}:{a + d},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={d - 0.03:.3f}:d=0.03[p{k}]")
        labs.append(f"[p{k}]")
    fc.append("".join(labs) + f"concat=n={len(labs)}:v=0:a=1,loudnorm=I=-16:TP=-2:LRA=7,aresample=48000[vo]")
    # music with a volume envelope: [(t, vol)] linear between points
    expr = f"{music_env[-1][1]}"
    for (t0, v0), (t1, v1) in reversed(list(zip(music_env[:-1], music_env[1:]))):
        expr = f"if(lt(t,{t1:.3f}),{v0}+({v1}-{v0})*(t-{t0:.3f})/{max(0.001, t1 - t0):.3f},{expr})"
    fc.append(f"[1:a]atrim={cfg['m_off']}:{cfg['m_off'] + tl.T + 1},asetpts=PTS-STARTPTS,aresample=48000,"
              f"volume='{expr}':eval=frame,afade=t=out:st={tl.T - 1.6:.2f}:d=1.6[mu]")
    mix = "[vo][mu]"
    for ki, k in enumerate(keys):
        ev = [e for e in sfx if e[1] == k]; idx = 2 + ki
        fc.append(f"[{idx}:a]aresample=48000,asplit={len(ev) + 1}" + "".join(f"[x{ki}_{j}]" for j in range(len(ev) + 1)))
        fc.append(f"[x{ki}_{len(ev)}]anullsink")
        for j, (t, _, vol) in enumerate(ev):
            ms = max(0, int(t * 1000))
            fc.append(f"[x{ki}_{j}]volume={vol},adelay={ms}|{ms}[e{ki}_{j}]"); mix += f"[e{ki}_{j}]"
    fc.append(f"{mix}amix=inputs={mix.count('[')}:normalize=0:duration=first,loudnorm=I=-14:TP=-2:LRA=9,aresample=48000[aout]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[aout]",
                    "-t", f"{tl.T:.3f}", "-ar", "48000", "-ac", "2", str(dst)], check=True)
    # dynamic loudnorm lands ~1-2 dB short on speech with pauses: measure and add the missing gain
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(dst), "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    I = float([l for l in r.splitlines() if l.strip().startswith("I:")][-1].split()[1])
    tmp = dst.with_name(dst.stem + "_g.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(dst), "-af", f"volume={-14.0 - I:.2f}dB,alimiter=limit=0.85:level=disabled",
                    "-ar", "48000", str(tmp)], check=True)
    tmp.replace(dst)


# ------------------------------------------------------------------ reel plans
def clock_at(cfg, src_t):
    h, m, s = cfg["clock0"]; tot = h * 3600 + m * 60 + s + src_t
    hh = int(tot // 3600) % 24; mm = int(tot % 3600 // 60)
    return f"{(hh % 12) or 12:02d}:{mm:02d} {'AM' if hh < 12 else 'PM'}"


def plan_flying(tl, cfg):
    T = tl.t
    ev = []          # (t0, dur, kind, payload, x, y)
    sfx = []
    hook_end = tl.gend("hook")
    ev += [(0.05, hook_end - 0.2, "speed", None, 0, 0),
           (0.15, hook_end - 0.35, "sign", R.road_sign([("I AM FLYING", 104, 900)], arrow="up"), 540, 1230)]
    sfx += [(0.0, "vroom", 0.35), (0.15, "swish", 0.45)]
    b0 = tl.gstart("sky")
    ev += [(b0 + 0.1, 3.0, "sign", R.road_sign([("RIDING", 96, 900), ("= FLYING", 96, 900)], arrow="up", tab="EXIT 01"), 540, 1240),
           (b0 + 0.2, 6.5, "hud", None, 290, 150),
           (T("sky", 4.6), 3.2, "line2", (R.lower_line("BEACH. NIGHT SKY.", size=60), R.lower_line("ROMBA NALLA IRUNDHUCHU", R.AMBER, size=56)), 540, 1200)]
    sfx += [(b0 + 0.1, "pop", 0.4), (T("sky", 4.6), "swish2", 0.3)]
    ev += [(T("look", 49.5), 3.6, "line2", (R.lower_line("ANNAANDHU VAANAM PAATHU", size=54), R.lower_line("ROMBA NAAL AACHU", R.AMBER, size=60)), 540, 1200),
           (T("look", 55.9), 3.6, "sign", R.road_sign([("LOOK UP", 104, 900)], arrow="up"), 540, 1170),
           (T("look", 57.0), 2.6, "line", R.lower_line("ROMBA SANDHOSHAM", R.AMBER, size=58), 540, 1420)]
    sfx += [(T("look", 49.5), "swish2", 0.3), (T("look", 55.9), "pop", 0.4)]
    ev += [(T("quote", 72.9), 4.6, "line", R.lower_line("MYSSKIN SIR  /  INTERVIEW", size=52), 540, 1080),
           (T("quote", 78.2), 6.3, "card", R.quote_card("RIDING A BIKE", "IS LIKE FLYING", "MYSSKIN SIR, IN AN INTERVIEW"), 540, 1290),
           (T("quote", 83.6), 1.5, "stamp", R.stamp("TRUE.", 96, R.AMBER, rot=-7), 820, 1560)]
    sfx += [(T("quote", 72.9), "swish2", 0.3), (T("quote", 78.2), "whoosh", 0.35), (T("quote", 83.6), "stamp", 0.45)]
    f0 = tl.gstart("fly")
    ev += [(f0 + 0.1, tl.gend("fly") - f0 - 0.3, "speed", None, 0, 0),
           (T("fly", 89.9), 2.0, "line", R.lower_line("PARANDHUTTU DHAAN IRUKKEN", size=52), 540, 1420),
           (T("fly", 92.0), 2.1, "sign", R.road_sign([("I AM FLYING", 104, 900)], arrow="up"), 540, 1230)]
    sfx += [(f0, "vroom2", 0.3), (T("fly", 92.0), "pop", 0.4)]
    ev += [(T("gap", 99.0), 10.8, "gap", None, 540, 1290),
           (T("gap", 110.8), 3.0, "line", R.lower_line("ANDHA PARAKKURA FEEL", R.AMBER, size=58), 540, 1240)]
    sfx += [(T("gap", 99.0), "whoosh", 0.3), (T("gap", 100.2), "clink", 0.3), (T("gap", 110.8), "swish2", 0.3)]
    ev += [(T("sent", 116.7), 3.8, "line2", (R.lower_line("EVERYONE HAS A", size=56), R.lower_line("BIKE SENTIMENT", R.AMBER, size=66)), 540, 1200),
           (T("sent", 121.4), 99, "sign", R.road_sign([("NEXT EXIT", 54, 800), ("PART 2", 100, 900), ("LAST ONE HOME", 64, 900)], arrow="right", tab="EXIT 02"), 540, 1250),
           (T("sent", 121.4), 99, "hud", None, 290, 150),
           (T("sent", 122.6), 99, "line", R.lower_line("FOLLOW @EXPERIENCE_DURAI", size=40), 540, 1560)]
    sfx += [(T("sent", 121.4), "pop", 0.45), (T("sent", 122.6), "bells", 0.25)]
    env = [(0, cfg["m_vol"] * 1.3), (hook_end, cfg["m_vol"]), (tl.T, cfg["m_vol"] * 1.4)]
    return ev, sfx, env


def plan_home(tl, cfg):
    T = tl.t
    ev, sfx = [], []
    ev += [(0.2, 6.0, "hud", None, 290, 150),
           (T("best", 4.4), 7.6, "sign", R.road_sign([("THE BEST THING", 84, 900), ("IN MY LIFE", 84, 900)], tab="MY BIKE"), 540, 1230)]
    sfx += [(0.0, "vroom", 0.3), (T("best", 4.4), "pop", 0.45)]
    g0 = tl.gstart("gang")
    ev += [(g0 + 0.1, 3.4, "sign", R.road_sign([("LAST ONE", 100, 900), ("HOME", 100, 900)], arrow="up", tab="EXIT 02"), 540, 1230),
           (T("gang", 18.3), 99, "route", (T("gang", 18.3), T("last", 36.0)), 540, 1240)]
    sfx += [(g0 + 0.1, "pop", 0.4), (T("gang", 18.3), "whoosh", 0.3)]
    for s_, lab in ((20.4, 1), (23.0, 2)):
        sfx.append((T("gang", s_), "click", 0.4))
    sfx += [(T("last", 33.3), "click", 0.4), (T("last", 35.6), "pop2", 0.45)]
    ev += [(T("last", 35.4), tl.gend("last") - T("last", 35.4), "km", R.km_marker("LAST", "STOP"), 880, 1560)]
    # alone: the route card leaves at the group start (handled by 'route' end), bubble + NO ONE
    a0 = tl.gstart("alone")
    ev += [(T("alone", 38.4), 3.6, "line", R.lower_line("NAMAKKU YAARUM ILLAYE", size=56), 540, 1110),
           (T("alone", 43.2), T("alone", 51.2) - T("alone", 43.2), "bubble", None, 330, 1300),
           (T("alone", 47.6), T("alone", 51.2) - T("alone", 47.6), "line", R.lower_line("'REACH AANADHUM SOLLU'", size=50), 540, 1110),
           (T("alone", 51.25), tl.gend("alone") - T("alone", 51.25) + 0.6, "stamp", R.stamp("NO ONE", 116), 600, 1430)]
    sfx += [(T("alone", 43.2), "click", 0.3), (T("alone", 51.25), "stamp", 0.45)]
    c0 = tl.gstart("came")
    ev += [(c0 + 0.15, 1.0, "flare", None, 0, 0),
           (T("came", 53.4), 4.2, "sign", R.road_sign([("EVER SINCE", 84, 900), ("HE CAME", 100, 900)], tab="MY BIKE"), 540, 1220),
           (T("came", 65.4), tl.gend("came") - T("came", 65.4) - 0.1, "sign", R.road_sign([("WITH ME", 96, 900), ("TILL THE END", 84, 900)], arrow="up"), 540, 1220)]
    sfx += [(c0 - 0.6, "riser", 0.35), (T("came", 53.4), "pop", 0.4), (T("came", 65.4), "pop", 0.4)]
    ev += [(T("mine", 68.6), 2.8, "line", R.lower_line("MY BIKE SENTIMENT", R.AMBER, size=62), 540, 1200),
           (T("mine", 71.6), 3.4, "line2", (R.lower_line("NOT JUST A BIKE.", size=58), R.lower_line("HE'S MY GUY.", R.AMBER, size=62)), 540, 1200)]
    sfx += [(T("mine", 68.6), "swish2", 0.3), (T("mine", 71.6), "swish2", 0.3)]
    p0 = tl.gstart("pt")
    ev += [(T("pt", 90.9), tl.gend("boss") - T("pt", 90.9) - 0.1, "tickets", T("pt", 91.7), 540, 1205),
           (T("pt", 91.7), tl.gend("pt") - T("pt", 91.7) + 0.2, "line", R.lower_line("PUBLIC TRANSPORT? MARANDHACHU", size=46), 540, 1500),
           (T("boss", 101.9), tl.gend("boss") - T("boss", 101.9) + 0.1, "stamp", R.stamp("THALAIVAN DHAAN ELLAAM", 66, R.AMBER, rot=-6), 540, 1500)]
    sfx += [(T("pt", 90.9), "pop", 0.4), (T("pt", 91.7), "swish", 0.4), (T("pt", 92.0), "swish", 0.35), (T("boss", 101.9), "stamp", 0.45)]
    k0 = tl.gstart("ask")
    ev += [(k0 + 0.1, 99, "sign", R.road_sign([("UNGA BIKE", 90, 900), ("SENTIMENT ENNA?", 80, 900)], arrow="right", tab="COMMENT"), 540, 1200),
           (T("ask", 84.0), 99, "line", R.lower_line("COMMENT PANNUNGA", R.AMBER, size=58), 540, 1470),
           (T("ask", 85.6), 99, "line", R.lower_line("FOLLOW @EXPERIENCE_DURAI", size=40), 540, 1590),
           (T("ask", 86.0), 99, "hud", None, 290, 150)]
    sfx += [(k0 + 0.1, "pop", 0.45), (T("ask", 84.0), "swish2", 0.3), (T("ask", 85.6), "bells", 0.25)]
    v = cfg["m_vol"]
    env = [(0, v), (a0, v), (a0 + 1.2, v * 0.35), (c0 - 0.2, v * 0.35), (c0 + 1.5, v * 1.45), (c0 + 6, v * 1.1), (tl.T, v * 1.4)]
    return ev, sfx, env


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("reel", choices=list(REELS))
    ap.add_argument("--out", default=None)
    ap.add_argument("--to", type=float, default=None)
    args = ap.parse_args()
    cfg = REELS[args.reel]
    dst = pathlib.Path(args.out) if args.out else ROOT / "4_previews/ride-v1" / cfg["out"]
    dst.parent.mkdir(parents=True, exist_ok=True); WORK.mkdir(parents=True, exist_ok=True)
    clean48 = WORK / f"{cfg['src'].stem}_clean.wav"
    clean_voice(cfg["src"], clean48)
    pieces = tighten(cfg["groups"], clean48)
    tl = Timeline(pieces)
    ev, sfx, env = (plan_flying if args.reel == "flying" else plan_home)(tl, cfg)
    gcuts = tl.group_cuts(); jcuts = tl.jump_cuts()
    for c in gcuts: sfx.append((c - 0.3, "whoosh", 0.4))
    print(f"{args.reel}: {len(pieces)} pieces, {tl.T:.2f}s ({tl.N} frames); story cuts {[round(c, 1) for c in gcuts]}")
    wav = dst.with_suffix(".wav")
    build_audio(cfg, tl, clean48, sfx, wav, env)

    bubble_t = R.bubble("x", typing=True)
    tick_cache = {}

    def overlay(i):
        t = i / FPS
        cv = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for t0, dur, kind, pay, x, y in ev:
            lt = t - t0
            if lt < 0 or lt > dur + 0.35: continue
            if kind == "sign": sign_in(cv, pay, x, y, lt, dur)
            elif kind == "line": line_in(cv, pay, x, y, lt, dur)
            elif kind == "line2":
                line_in(cv, pay[0], x, y, lt, dur); line_in(cv, pay[1], x, y + 150, lt - 0.35, dur - 0.35, frm=120)
            elif kind == "card": pop_in(cv, pay, x, y, lt, dur)
            elif kind == "km": pop_in(cv, pay, x, y, lt, dur)
            elif kind == "stamp": slam_in(cv, pay, x, y, lt, dur, seed=int(t0 * 10))
            elif kind == "hud":
                st = tl.src_time(i)
                pop_in(cv, R.hud(clock_at(cfg, st), 0.55 + 0.08 * math.sin(t * 1.3) + 0.04 * math.sin(t * 3.1)), x, y, lt, dur)
            elif kind == "speed":
                a = ease(lt / 0.3) * (1 - ease((lt - dur) / 0.3))
                sl = R.speed_lines(W, H, t * 0.9, seed=int(t0), n=46, region=(0, 0.5, 1, 1))
                if a < 0.99: sl.putalpha(sl.split()[3].point(lambda v: int(v * a)))
                cv.alpha_composite(sl)
            elif kind == "gap":
                pop_in(cv, R.gap_diagram(ease((lt - 0.5) / 1.0)), x, y, lt, dur)
            elif kind == "bubble":
                if lt < dur: pop_in(cv, bubble_t, x, y, lt, dur)
                if lt < dur:          # typing dots pulse
                    d = ImageDraw.Draw(cv)
            elif kind == "route":
                ta, tb = pay
                end_t = tl.gstart("alone") - t0
                if lt > end_t + 0.3: continue
                prog = 0.02 + 0.73 * ease((t - ta) / max(0.1, (tl.gend("gang") - ta))) if t < tl.gstart("last") else \
                    0.75 + 0.25 * ease((t - (tb - 2.4)) / 2.4)
                im = R.route_map(["START", "FRIEND 1", "FRIEND 2", "FRIEND 3", "MY HOME"], prog)
                a = 1 - ease((lt - end_t) / 0.3) if lt > end_t else 1
                if lt < 0.35: pop_in(cv, im, x, y, lt, 99)
                else: put(cv, im, x, y, 1.0, a)
            elif kind == "tickets":
                strike_t = pay
                key = min(10, max(0, int((t - strike_t) / 0.06)))
                if key not in tick_cache: tick_cache[key] = R.tickets(key / 10)
                pop_in(cv, tick_cache[key], x, y, lt, dur)
            elif kind == "flare":
                cv.alpha_composite(R.headlight(W, H, lt / dur, 0.5, 0.6))
        # story transitions: lane-line wipe across the cut
        for c in gcuts:
            if -0.22 <= t - c < 0.22:
                cv.alpha_composite(R.lane_wipe(W, H, (t - c + 0.22) / 0.44))
        if t < 0.25:
            cv.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (1 - ease(t / 0.25))))))
        return cv

    def cam(i, img):
        t = i / FPS
        z, dx, dy, blur, smear = 1.0, 0.0, 0.0, 0.0, 0.0
        # gentle push inside each group
        g = None
        for k in range(len(tl.p)):
            if tl.sf[k] <= i < tl.sf[k + 1]: g = tl.p[k][0]; break
        if g:
            g0, g1 = tl.gstart(g), tl.gend(g)
            z = 1.0 + 0.045 * (t - g0) / max(0.5, g1 - g0)
        for c in gcuts:                       # whip across story cuts (under the lane wipe)
            if 0 <= c - t < 0.2:
                e = ease(1 - (c - t) / 0.2); z += 0.08 * e; dx -= 90 * e; smear = 20 * e
            if 0 <= t - c < 0.2:
                e = 1 - ease((t - c) / 0.2); z += 0.08 * e; dx += 90 * e; smear = 20 * e
        for c in jcuts:                       # soft punch on pause-trims so they read as a beat
            if 0 <= t - c < 0.18:
                e = 1 - ease((t - c) / 0.18); z += 0.035 * e
        return camera(img, z, dx, dy, blur, smear)

    f0 = 0; n = tl.N if args.to is None else min(tl.N, int(args.to * FPS))
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", str(wav), "-map", "0:v", "-map", "1:a",
           "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv",
           "-t", f"{n / FPS:.3f}", *ENC, str(dst)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    last = None; it = reader(cfg["src"], tl.p, tl.nf, f0, n); t_start = time.time()
    for k in range(n):
        try: img = next(it); last = img
        except StopIteration: img = last
        img = cam(k, img)
        o = overlay(k); img.paste(o, (0, 0), o)
        p.stdin.write(img.tobytes())
        if k % 300 == 0: print(f"  frame {k}/{n}  {time.time() - t_start:.0f}s", flush=True)
    p.stdin.close(); p.wait()
    if p.returncode: sys.exit("encode failed")
    print("wrote", dst, n, "frames")


if __name__ == "__main__":
    main()
