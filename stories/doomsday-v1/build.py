"""doomsday-v1: Avengers Doomsday release-day Reel (vertical, for Instagram + YouTube Shorts).

Captain America theme (navy / red / white / gold), graphics from gfx.py.
Story:  A hook (quote trend)  ->  B getting ready + ride (narration)  ->  C real theatre (crowd sound)  ->  D ride back verdict + poll.
Mirroring: selfie shots are mirrored -> hflip; split screens flip only the top (selfie) half.

python build.py [out.mp4] [--from S --to E]   (from/to: preview a time range of the output)
"""
import argparse, math, random, subprocess, sys, pathlib, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import gfx as G

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parents[1]
RAW = ROOT / "1_raw"
LIB = ROOT / "2_broll/library"
A_SRC = RAW / "VID_20261217_125452_043_bsl.mp4"      # quote hook
B_SRC = RAW / "VID_20261217_131005_707_bsl.mp4"      # main take
MUSIC = LIB / "music_cc/Five Armies.mp3"               # Kevin MacLeod, CC-BY
SFX = LIB / "sound_effects"
MH = SFX / "Sound Effects/Mister Horse Free SFX"
S = dict(
    whoosh=SFX / "Sound Effects/Whooshes/Cinem Wave Swoosh.wav",
    riser=SFX / "Sound Effects/Whooshes/Buildup Swoosh.mp3",           # peaks ~0.75 s in
    hit=SFX / "4 SFX/cinematic-hits-2025-02-19-18-27-16-utc/Cinematic Hit 2.mp3",
    boom=SFX / "4 SFX/cinematic-hits-2025-02-19-18-27-16-utc/Cinematic Hit 5.mp3",
    stamp=MH / "Boom/Medium/Medium Cinematic Boom 03.wav",
    pop=MH / "Pop/Hollow Pop 01.wav",
    pop2=MH / "Pop/Hollow Pop 03.wav",
    swish=MH / "Swoosh/Swoosh 01 - 02.wav",
    clink=MH / "Clink/Glittering Clink 01.wav",
    bells=MH / "Rewards/Bells 1 Upward 01.wav",
)
W, H, FPS = 1080, 1920, 30

# ------------------------------------------------------------------ timeline: (seg, src, a, b, flip)
PIECES = [
    ("A", "A", 0.00, 3.77, "all"),
    ("A", "A", 3.77, 5.88, "top"),
    ("B", "B", 0.00, 8.53, "all"),
    ("B", "B", 8.53, 11.93, "top"),
    ("C", "B", 11.93, 29.40, None),
    ("C", "B", 38.90, 44.70, None),
    ("C", "B", 46.40, 51.03, None),
    ("D", "B", 51.45, 60.70, "top"),
]
for p in list(PIECES):
    pass
NF = [int(round((b - a) * FPS)) for _, _, a, b, _ in PIECES]
STARTF = np.cumsum([0] + NF)
N = int(STARTF[-1])


def seg_start(seg):
    i = [k for k, p in enumerate(PIECES) if p[0] == seg][0]
    return STARTF[i] / FPS


T_A, T_B, T_C, T_D = (seg_start(s) for s in "ABCD")
T_END = N / FPS


def out_t(src_t, seg):
    """output time of a source time inside a segment"""
    for k, (sg, _, a, b, _) in enumerate(PIECES):
        if sg == seg and a - 1e-6 <= src_t <= b + 1e-6:
            return STARTF[k] / FPS + (src_t - a)
    raise ValueError((src_t, seg))


CUTS = [STARTF[k] / FPS for k in range(1, len(PIECES))]     # every join


def ease(x):
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3


def back(x):            # ease-out-back (overshoot)
    x = max(0.0, min(1.0, x)); c = 1.9
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


# ------------------------------------------------------------------ drawing helpers
def put(cv, im, cx, cy, sx=1.0, a=1.0, dx=0, dy=0, sy=None, rot=0):
    sy = sx if sy is None else sy
    if a <= 0.01 or im is None or sx <= 0.01: return
    if abs(sx - 1) > 0.004 or abs(sy - 1) > 0.004:
        im = im.resize((max(1, int(im.width * sx)), max(1, int(im.height * sy))), Image.BICUBIC)
    if rot: im = im.rotate(rot, Image.BICUBIC, expand=True)
    if a < 0.999:
        im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * a)))
    cv.alpha_composite(im, (int(round(cx - im.width / 2 + dx)), int(round(cy - im.height / 2 + dy))))


def shine(im, p):
    if not (0 < p < 1): return im
    w, h = im.size
    x0 = -0.3 * w + p * 1.6 * w
    xs = np.arange(w)[None, :] + np.arange(h)[:, None] * 0.35
    band = np.clip(1 - np.abs(xs - x0) / 60.0, 0, 1)
    a = np.array(im.split()[3], np.float32) / 255
    lay = np.zeros((h, w, 4), np.uint8); lay[..., :3] = 255
    lay[..., 3] = (band * a * 220).astype(np.uint8)
    out = im.copy(); out.alpha_composite(Image.fromarray(lay)); return out


def fitw(im, maxw):
    return im if im.width <= maxw else im.resize((maxw, int(im.height * maxw / im.width)), Image.LANCZOS)


class Slam:
    """kicker ribbon + big word. In: kicker stretches in, big word drops from 1.35x with shake. Out: quick shrink+fade."""
    def __init__(self, kick, big, size=230, maxw=1000, seed=0, strike_at=None):
        self.k = G.kicker(kick, 52) if kick else None
        self.b = fitw(G.slam(big, size), maxw)
        self.rnd = random.Random(seed)
        self.strike_at = strike_at
        self.raw_big = big; self.size = size; self.maxw = maxw

    def draw(self, cv, lt, cx, yk, yb, t_out=None, sh=16):
        if lt < 0: return
        a = 1.0; so = 1.0
        if t_out is not None and lt > t_out:
            e = ease((lt - t_out) / 0.16); a = 1 - e; so = 1 - 0.25 * e
            if a <= 0.01: return
        if self.k is not None:
            put(cv, self.k, cx, yk, so * (1.35 - 0.35 * ease(lt / 0.3)), a * ease(lt / 0.12), sy=so)
        lb = lt - 0.06
        if lb < 0: return
        big = self.b
        if self.strike_at is not None and lt > self.strike_at:
            big = G.strike(big, ease((lt - self.strike_at) / 0.18))
        else:
            big = shine(big, (lb - 0.25) / 0.55)
        s = so * (1.35 - 0.35 * ease(lb / 0.16))
        amp = sh * math.exp(-lb * 5)
        put(cv, big, cx, yb, s, a * ease(lb / 0.06), self.rnd.uniform(-amp, amp), self.rnd.uniform(-amp, amp))


def pop_in(cv, im, cx, cy, lt, dur_out=None, t_out=None, rot=0):
    """scale pop with overshoot"""
    if lt < 0: return
    a = ease(lt / 0.1); s = back(lt / 0.32)
    if t_out is not None and lt > t_out:
        e = ease((lt - t_out) / 0.2); a *= 1 - e; s *= 1 - 0.3 * e
    put(cv, im, cx, cy, s, a, rot=rot)


def slide_in(cv, im, cx, cy, lt, frm=(0, 80), t_out=None, to=(0, 80)):
    if lt < 0: return
    e = ease(lt / 0.35); a = ease(lt / 0.2)
    dx, dy = frm[0] * (1 - e), frm[1] * (1 - e)
    if t_out is not None and lt > t_out:
        e2 = ease((lt - t_out) / 0.25); a *= 1 - e2; dx += to[0] * e2; dy += to[1] * e2
    put(cv, im, cx, cy, 1.0, a, dx, dy)


class EQ:
    """mirrored bar visualiser from the mixed audio"""
    def __init__(self, wav_path, t0, n_frames, bands=24):
        with wave.open(str(wav_path)) as w:
            sr = w.getframerate(); ch = w.getnchannels()
            x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        x = x.reshape(-1, ch).mean(1)
        edges = np.geomspace(60, 12000, bands + 1)
        win = 2048; f = np.fft.rfftfreq(win, 1 / sr); hann = np.hanning(win)
        lo = np.searchsorted(f, edges[:-1]); hi = np.maximum(np.searchsorted(f, edges[1:]), lo + 1)
        vals = np.zeros((n_frames, bands), np.float32)
        for i in range(n_frames):
            c = int((t0 + i / FPS) * sr); s = x[max(0, c - win // 2): c + win // 2]
            if len(s) < win: s = np.pad(s, (0, win - len(s)))
            S_ = np.abs(np.fft.rfft(s * hann))
            for b in range(bands):
                vals[i, b] = 20 * np.log10(S_[lo[b]:hi[b]].mean() + 1e-6)
        top = np.percentile(vals, 99)
        v = np.clip((vals - (top - 40)) / 40, 0, 1)
        sm = np.zeros_like(v)
        for i in range(n_frames):
            prev = sm[i - 1] if i else v[i]
            sm[i] = np.where(v[i] > prev, v[i], prev * 0.8 + v[i] * 0.2)
        self.v = sm

    def draw(self, cv, i, x0, x1, cy, hmax, a=1.0):
        if not (0 <= i < len(self.v)): return
        d = ImageDraw.Draw(cv)
        n = self.v.shape[1]; bw = (x1 - x0) / (n * 2)
        order = list(range(n))[::-1] + list(range(n))
        for j, b in enumerate(order):
            v = self.v[i, b]; h = max(3, v ** 1.3 * hmax)
            xa = x0 + j * bw
            col = (G.RED if j % 6 == 0 else G.GOLD) + (int(235 * a),)
            d.rounded_rectangle([xa, cy - h, xa + bw * 0.6, cy + h], radius=3, fill=col)


# ------------------------------------------------------------------ camera
def camera(img, z=1.0, dx=0.0, dy=0.0, blur=0.0, smear=0.0, cy=None):
    if abs(z - 1) > 1e-4 or abs(dx) > 0.05 or abs(dy) > 0.05:
        z = max(z, 1.0)
        bw, bh = W / z, H / z
        ccy = (cy if cy is not None else H / 2)
        x0 = min(max((W - bw) / 2 - dx / z, 0), W - bw); y0 = min(max(ccy - bh / 2 - dy / z, 0), H - bh)
        img = img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + bw, y0 + bh))
    if blur > 0.3:
        img = img.resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(blur / 4)).resize((W, H), Image.BILINEAR)
    if smear > 1.5:      # horizontal motion blur (whip pan)
        img = img.resize((max(8, int(W / smear)), H // 2), Image.BILINEAR).resize((W, H), Image.BILINEAR)
    return img


# ------------------------------------------------------------------ ffmpeg plumbing
def video_filter():
    parts, labs = [], []
    for k, (seg, src, a, b, flip) in enumerate(PIECES):
        inp = "0:v" if src == "A" else "1:v"
        f = f"[{inp}]trim=start={a}:end={b + 0.2},setpts=PTS-STARTPTS,fps={FPS},trim=end_frame={NF[k]},scale={W}:{H},setsar=1"
        if flip == "all":
            f += f",hflip[v{k}];"
        elif flip == "top":
            f += (f",split[t{k}][u{k}];[t{k}]crop={W}:{H//2}:0:0,hflip[tt{k}];[u{k}]crop={W}:{H//2}:0:{H//2}[bb{k}];"
                  f"[tt{k}][bb{k}]vstack[v{k}];")
        else:
            f += f"[v{k}];"
        parts.append(f); labs.append(f"[v{k}]")
    return "".join(parts) + "".join(labs) + f"concat=n={len(PIECES)}:v=1:a=0,scale=in_color_matrix=bt709:in_range=tv,format=rgb24[bv]"


def reader(f0, nframes):
    fc = video_filter()
    cmd = ["ffmpeg", "-v", "error", "-i", str(A_SRC), "-i", str(B_SRC), "-filter_complex", fc, "-map", "[bv]",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    sz = W * H * 3
    i = 0
    while i < f0 + nframes:
        buf = p.stdout.read(sz)
        if len(buf) < sz: break
        if i >= f0:
            yield Image.frombuffer("RGB", (W, H), buf, "raw", "RGB", 0, 1)
        i += 1
    p.stdout.close(); p.kill(); p.wait()


SFX_EVENTS = []      # (time, key, volume)


def sfx(t, key, vol=0.45):
    SFX_EVENTS.append((t, key, vol))


def build_audio(dst):
    ins = ["-i", str(A_SRC), "-i", str(B_SRC), "-i", str(MUSIC)]
    keys = sorted(set(k for _, k, _ in SFX_EVENTS))
    for k in keys: ins += ["-i", str(S[k])]
    fc = []
    # dialogue / theatre per segment
    segs = {}
    for k, (seg, src, a, b, flip) in enumerate(PIECES):
        inp = "0:a" if src == "A" else "1:a"
        d = NF[k] / FPS
        fc.append(f"[{inp}]atrim={a}:{a + d},asetpts=PTS-STARTPTS,afade=t=in:d=0.04,afade=t=out:st={d - 0.08:.3f}:d=0.08[p{k}]")
        segs.setdefault(seg, []).append(f"[p{k}]")
    norm = dict(A="I=-15:TP=-2:LRA=9", B="I=-16:TP=-2:LRA=9", C="I=-14:TP=-2:LRA=12", D="I=-16:TP=-2:LRA=9")
    order = []
    for seg in "ABCD":
        L = segs[seg]
        fc.append("".join(L) + f"concat=n={len(L)}:v=0:a=1,loudnorm={norm[seg]},aresample=48000[s{seg}]")
        order.append(f"[s{seg}]")
    fc.append("".join(order) + "concat=n=4:v=0:a=1[dia]")
    # music: under B (from 10 s, builds) and D (last 9 s of the track so it ends on its own ending)
    dB = T_C - T_B; dD = T_END - T_D
    fc.append(f"[2:a]asplit[m1][m2]")
    fc.append(f"[m1]atrim=10:{10 + dB + 0.4},asetpts=PTS-STARTPTS,volume=0.16,afade=t=in:d=0.6,afade=t=out:st={dB - 0.9:.2f}:d=1.0,"
              f"aresample=48000,adelay={int(T_B * 1000)}|{int(T_B * 1000)}[mu1]")
    off2 = 150.0 - dD
    fc.append(f"[m2]atrim={off2:.2f}:150.3,asetpts=PTS-STARTPTS,volume=0.15,afade=t=in:d=0.8,"
              f"aresample=48000,adelay={int(T_D * 1000)}|{int(T_D * 1000)}[mu2]")
    mix = "[dia][mu1][mu2]"
    # sfx
    for ki, k in enumerate(keys):
        ev = [e for e in SFX_EVENTS if e[1] == k]
        idx = 3 + ki
        if len(ev) > 1:
            fc.append(f"[{idx}:a]aresample=48000,asplit={len(ev)}" + "".join(f"[x{ki}_{j}]" for j in range(len(ev))))
            srcs = [f"[x{ki}_{j}]" for j in range(len(ev))]
        else:
            fc.append(f"[{idx}:a]aresample=48000,anull[x{ki}_0]"); srcs = [f"[x{ki}_0]"]
        for j, (t, _, vol) in enumerate(ev):
            ms = max(0, int(t * 1000))
            fc.append(f"{srcs[j]}volume={vol},adelay={ms}|{ms}[e{ki}_{j}]"); mix += f"[e{ki}_{j}]"
    n_in = mix.count("[")
    fc.append(f"{mix}amix=inputs={n_in}:normalize=0:duration=first,loudnorm=I=-14:TP=-2:LRA=11,aresample=48000[aout]")
    cmd = ["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[aout]",
           "-t", f"{T_END:.3f}", "-ar", "48000", "-ac", "2", str(dst)]
    subprocess.run(cmd, check=True)


ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS),
       "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
       "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]


# ------------------------------------------------------------------ the edit
def plan():
    # ---- A: quote hook (word times from the waveform)
    tA = dict(watch=1.90, dress=3.00, car=4.20, strike=4.55, bike=4.72, life=5.10)
    sfx(tA["watch"], "hit", 0.5); sfx(tA["dress"], "boom", 0.55); sfx(tA["car"], "hit", 0.45)
    sfx(tA["strike"], "swish", 0.5); sfx(tA["bike"], "stamp", 0.6); sfx(tA["life"], "hit", 0.5)
    sfx(T_B - 0.35, "whoosh", 0.55)
    # ---- B: narration (source times == B-relative times for piece 0/1)
    tB = lambda s: out_t(s, "B")
    sfx(tB(0.25), "boom", 0.5); sfx(tB(0.9), "clink", 0.35)
    sfx(tB(3.45), "swish", 0.45)                         # light-leak cut
    sfx(tB(4.75), "pop", 0.45); sfx(tB(5.2), "pop2", 0.35)
    sfx(tB(8.53) - 0.3, "whoosh", 0.5)
    sfx(tB(8.75), "pop", 0.4); sfx(tB(9.35), "stamp", 0.55)
    sfx(T_C - 0.75, "riser", 0.6)
    # ---- C: theatre
    sfx(T_C, "boom", 0.45)
    for c in CUTS:
        if T_C < c < T_D - 0.1: sfx(c - 0.25, "whoosh", 0.35)
    sfx(T_D - 0.3, "whoosh", 0.5)
    # ---- D: verdict + poll
    tD = lambda s: out_t(s, "D")
    sfx(tD(52.85), "pop", 0.45); sfx(tD(53.15), "clink", 0.35)
    sfx(tD(54.30), "pop", 0.45); sfx(tD(54.6), "clink", 0.3)
    sfx(tD(56.55), "swish", 0.4); sfx(tD(56.75), "pop2", 0.45)
    sfx(tD(57.75), "pop", 0.4)
    sfx(tD(58.85), "swish", 0.4); sfx(tD(59.3), "bells", 0.3)
    return tA


# theatre titles: (source time, kicker, big lines)
TH_TITLES = [
    (12.25, "INSIDE THE HALL", ["FDFS MODE"]),
    (23.30, "MARVEL INTRO", ["THE HALL", "WENT CRAZY"]),
    (39.05, "THEATRE MOMENT", ["GOOSEBUMPS"]),
    (47.20, "WHISTLES. CLAPS. SCREAMS.", ["PURE MASS"]),
]
TH_BEATS = [23.45, 25.3, 26.6, 40.0, 47.5]          # crowd peaks -> punch-ins


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out", nargs="?", default=str(ROOT / "4_previews/doomsday-v1/doomsday_reel.mp4"))
    ap.add_argument("--from", dest="t0", type=float, default=0.0)
    ap.add_argument("--to", dest="t1", type=float, default=None)
    args = ap.parse_args()
    dst = pathlib.Path(args.out); dst.parent.mkdir(parents=True, exist_ok=True)
    tA = plan()
    wav = dst.with_suffix(".wav")
    print(f"timeline {T_END:.2f}s  A {T_A:.2f} B {T_B:.2f} C {T_C:.2f} D {T_D:.2f}  frames {N}")
    build_audio(wav)

    f0 = int(args.t0 * FPS); f1 = N if args.t1 is None else min(N, int(args.t1 * FPS)); n = f1 - f0
    eq = EQ(wav, T_C, int(round((T_D - T_C) * FPS)))

    # ---- graphics (built once)
    hook = dict(
        watch=Slam("SCRATCH YOUR", "WATCHES", 240, seed=1),
        dress=Slam("WEAR YOUR", "DRESS", 290, seed=2),
        car=Slam("DRIVE YOUR", "CAR", 230, seed=3, strike_at=tA["strike"] - tA["car"]),
        life=Slam("LIVE YOUR", "LIFE", 280, seed=4),
    )
    bike = G.stamp("BIKE", 150, rot=-9)
    band = G.stripe_band(600)
    title = Slam("AVENGERS", "DOOMSDAY", 220, seed=5)
    rel = G.plate([("RELEASE DAY", G.anton(64), G.WHITE, 8)])
    tee = G.callout("THALAIVAN'S TEE", "CAPTAIN AMERICA")
    traffic = G.stamp("TRAFFIC? CROSSED.", 88, bg=G.NAVY, rot=-5)
    th_titles = []
    for j, (st, k, lines) in enumerate(TH_TITLES):
        th_titles.append((out_t(st, "C"), G.kicker(k, 44), [fitw(G.slam(l, 180), 980) for l in lines], random.Random(20 + j)))
    th_tag = G.kicker("AVENGERS: DOOMSDAY  /  FDFS", 34)
    card1 = [G.rating_card("THEATRE EXPERIENCE", "VERA LEVEL", s) for s in range(6)]
    card2 = [G.rating_card("MOVIE", "PAKKA", s / 2) for s in range(10)]
    tD = lambda s: out_t(s, "D")
    tB = lambda s: out_t(s, "B")
    poll_q = "NEENGA PAATHEENGALA?"
    poll_plain = G.poll_card(poll_q, ["WATCHED IT", "NOT YET"])
    polls = [G.poll_card(poll_q, ["WATCHED IT", "NOT YET"], sel=0, sel_prog=p / 10) for p in range(11)]
    cta = G.plate([("COMMENT PANNUNGA", G.anton(72), G.WHITE, 4), ("FOLLOW @EXPERIENCE_DURAI", G.cinzel(30, 800), G.GOLD, 6)])
    th_beats = [out_t(b, "C") for b in TH_BEATS]

    def overlay(i):
        t = i / FPS
        cv = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        # ------------------------------ A hook
        if t < T_B:
            for key, t0, t1, cx, yk, yb in (("watch", tA["watch"], tA["dress"], 540, 1030, 1190),
                                             ("dress", tA["dress"], 3.74, 540, 1180, 1345),
                                             ("car", tA["car"], tA["life"], 300, 1080, 1255),
                                             ("life", tA["life"], 99, 540, 1120, 1290)):
                if t >= t0:
                    hook[key].draw(cv, t - t0, cx, yk, yb, t_out=(t1 - t0) if t1 < 99 else None)
            if tA["dress"] <= t < 3.74:
                slide_in(cv, band, 540, 1480, t - tA["dress"] - 0.15, frm=(-300, 0))
            if tA["bike"] <= t < tA["life"] + 0.2:
                pop_in(cv, bike, 770, 1240, t - tA["bike"], t_out=tA["life"] - tA["bike"])
            # flash on the back reveal
            if 0 <= t - tA["dress"] < 0.14:
                cv.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(200 * (1 - (t - tA["dress"]) / 0.14)))))
            if 0 <= t - tA["dress"] < 0.6:
                cv.alpha_composite(G.light_leak(W, H, (t - tA["dress"]) / 0.6))
        # ------------------------------ B narration
        elif t < T_C:
            lt = t - tB(0.25)
            if lt >= 0 and t < tB(4.55):
                out = tB(4.4) - tB(0.25)
                title.draw(cv, lt, 540, 1040, 1195, t_out=out)
                if lt < out + 0.2:
                    slide_in(cv, band, 540, 1318, lt - 0.3, frm=(300, 0), t_out=out, to=(0, 0))
                    pop_in(cv, rel, 540, 1430, lt - 0.55, t_out=out)
            if 0 <= t - tB(3.45) < 0.7:                       # light leak on the angle cut
                cv.alpha_composite(G.light_leak(W, H, (t - tB(3.45)) / 0.7))
            if tB(4.6) <= t < tB(8.4):
                p = (t - tB(4.6)) / 0.9
                lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                G.draw_callout(lay, (540, 1300), tee, (60, 1455), min(1, p), ring_r=150)
                fade = 1 - ease((t - tB(8.15)) / 0.25) if t > tB(8.15) else 1
                put(cv, lay, W / 2, H / 2, 1, fade)
            if t >= tB(8.53):
                lt = t - tB(8.53)
                prog = ease(lt / (T_C - tB(8.53) - 0.3))
                rm = G.route_map(prog)
                slide_in(cv, rm, 540, 1120, lt - 0.15, frm=(0, -60))
                if t >= tB(9.35):
                    pop_in(cv, traffic, 540, 1440, t - tB(9.35))
            if T_C - t < 0.3:                                  # dip to dark into the hall
                cv.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * ease(1 - (T_C - t) / 0.3)))))
        # ------------------------------ C theatre
        elif t < T_D:
            lt0 = t - T_C
            put(cv, th_tag, 540, 175, 1.0, ease(lt0 / 0.6) * (1 - ease((t - (T_D - 0.35)) / 0.3)))
            eq.draw(cv, i - int(round(T_C * FPS)), 120, 960, 1520, 82, ease(lt0 / 0.5))
            cur = [x for x in th_titles if t >= x[0]]
            if cur:
                t0, kk, bigs, rnd = cur[-1]
                lt = t - t0; t_out = 3.2
                if lt < t_out + 0.25:
                    a = 1 - ease((lt - t_out) / 0.2) if lt > t_out else 1
                    put(cv, kk, 540, 300, 1.35 - 0.35 * ease(lt / 0.3), a * ease(lt / 0.12), sy=1)
                    for j, bg in enumerate(bigs):
                        lb = lt - 0.08 - 0.12 * j
                        if lb < 0: continue
                        amp = 14 * math.exp(-lb * 5)
                        put(cv, shine(bg, (lb - 0.25) / 0.55), 540, 430 + j * 170, 1.35 - 0.35 * ease(lb / 0.16),
                            a * ease(lb / 0.06), rnd.uniform(-amp, amp), rnd.uniform(-amp, amp))
            for c in CUTS:                                    # flash on the cuts inside the hall
                if T_C < c < T_D and 0 <= t - c < 0.12:
                    cv.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(150 * (1 - (t - c) / 0.12)))))
            if T_D - t < 0.45:
                cv.alpha_composite(G.light_leak(W, H, 0.5 * (1 - (T_D - t) / 0.45)))
        # ------------------------------ D verdict + poll
        else:
            if t - T_D < 0.4:
                cv.alpha_composite(G.light_leak(W, H, 0.5 + 0.5 * (t - T_D) / 0.4))
            out1 = tD(56.55)
            if tD(52.85) <= t < out1 + 0.3:
                lt = t - tD(52.85)
                ns = min(5, int(max(0, lt - 0.25) / 0.09))
                slide_in(cv, card1[ns], 540, 1090, lt, frm=(-700, 0), t_out=out1 - tD(52.85), to=(-700, 0))
            if tD(54.30) <= t < out1 + 0.3:
                lt = t - tD(54.30)
                ns = min(9, int(max(0, lt - 0.25) / 0.06))
                slide_in(cv, card2[ns], 540, 1465, lt, frm=(700, 0), t_out=out1 - tD(54.30), to=(700, 0))
            if t >= tD(56.75):
                lt = t - tD(56.75)
                sp = (t - tD(57.75)) / 0.35
                img = poll_plain if sp <= 0 else polls[min(10, int(sp * 10))]
                pop_in(cv, img, 540, 1180, lt)
            if t >= tD(58.85):
                slide_in(cv, cta, 540, 1555, t - tD(58.85), frm=(0, 120))
        return cv

    def cam(i, img):
        t = i / FPS
        z, dx, dy, blur, smear, cy = 1.0, 0.0, 0.0, 0.0, 0.0, None
        if t < T_B:
            z = 1.0 + 0.05 * t / T_B
            for k in ("watch", "dress", "car", "life"):
                lt = t - tA[k]
                if 0 <= lt < 0.8:
                    env = math.exp(-lt * 6); z += 0.06 * env
                    dx += 10 * env * math.sin(lt * 60); dy += 8 * env * math.cos(lt * 47)
            if T_B - t < 0.17:                               # whip out
                e = ease(1 - (T_B - t) / 0.17); z += 0.1 * e; dx -= 110 * e; smear = 26 * e
        elif t < T_C:
            lt = t - T_B
            z = 1.0 + 0.04 * lt / (T_C - T_B)
            if lt < 0.17:                                    # whip in
                e = 1 - ease(lt / 0.17); z += 0.1 * e; dx += 110 * e; smear = 26 * e
            lt2 = t - tB(0.25)
            if 0 <= lt2 < 0.8:
                env = math.exp(-lt2 * 6); z += 0.05 * env; dx += 9 * env * math.sin(lt2 * 60)
            c = tB(8.53)
            if 0 <= t - c < 0.25:                             # zoom-blur into the ride
                e = 1 - ease((t - c) / 0.25); z += 0.16 * e; blur = 8 * e
            if 0 <= c - t < 0.15:
                e = ease(1 - (c - t) / 0.15); z += 0.1 * e; blur = max(blur, 6 * e)
            if T_C - t < 0.3:                                # rush into the hall
                e = ease(1 - (T_C - t) / 0.3); z += 0.25 * e; blur = max(blur, 10 * e)
        elif t < T_D:
            lt = t - T_C
            cy = 975
            z = 1.12 + 0.05 * lt / (T_D - T_C)
            if lt < 0.3:
                e = 1 - ease(lt / 0.3); z += 0.3 * e; blur = 10 * e
            for c in CUTS:
                if T_C < c < T_D and 0 <= t - c < 0.25:
                    e = 1 - ease((t - c) / 0.25); z += 0.12 * e; blur = max(blur, 6 * e)
            for bt in th_beats:
                lb = t - bt
                if 0 <= lb < 1.2:
                    env = math.exp(-lb * 5); z += 0.07 * env
                    dx += 12 * env * math.sin(lb * 57); dy += 9 * env * math.cos(lb * 43)
            if T_D - t < 0.17:
                e = ease(1 - (T_D - t) / 0.17); z += 0.1 * e; dx -= 100 * e; smear = 24 * e
        else:
            lt = t - T_D
            z = 1.0 + 0.04 * lt / (T_END - T_D)
            if lt < 0.17:
                e = 1 - ease(lt / 0.17); z += 0.1 * e; dx += 110 * e; smear = 26 * e
        return camera(img, z, dx, dy, blur, smear, cy)

    # ---- render
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-ss", f"{f0 / FPS:.3f}", "-i", str(wav), "-map", "0:v", "-map", "1:a",
           "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv",
           "-t", f"{n / FPS:.3f}", *ENC, str(dst)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    last = None; it = reader(f0, n)
    import time; t_start = time.time()
    for k in range(n):
        i = f0 + k
        try: img = next(it); last = img
        except StopIteration: img = last
        img = cam(i, img)
        ov = overlay(i)
        img.paste(ov, (0, 0), ov)
        p.stdin.write(img.tobytes())
        if k % 150 == 0: print(f"  frame {i}/{N}  {time.time() - t_start:.0f}s", flush=True)
    p.stdin.close(); p.wait()
    if p.returncode: sys.exit("encode failed")
    print("wrote", dst, f"{n} frames")


if __name__ == "__main__":
    main()
