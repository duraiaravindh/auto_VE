"""endgame-v1, version 2: motion-graphics pass (user: "use motion graphics wherever needed, make it more engaging, 9/10").

Adds over build.py:
  - 3 s cold open on the loudest roar (Cap catches Mjolnir) with a smash title
  - "5 MOMENTS" framing + a 0X/05 progress tracker during the moments
  - moving camera: slow push-in everywhere, punch-in + shake on each crowd beat
  - zoom-blur transitions into/out of every theatre moment, riser into each moment, hit on each beat
  - live audio visualiser driven by the real theatre sound (fills the Reel's black band)
  - animated titles: letters settle in, light sweep across the big word
  - end card: FOLLOW / SUBSCRIBE for the Doomsday reaction
Every frame goes through Python (PIL) so the camera moves are sub-pixel smooth.

python build2.py reel|youtube [--only i j ...]
"""
import argparse, math, random, subprocess, sys, pathlib, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import styles
from build import MOMENTS, cuts, TH, RAW, LIB, MUSIC, ease

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parents[1]
FPS = 30
STYLE = "credits"
SFX = LIB / "sound_effects"
WHOOSH = SFX / "Sound Effects/Whooshes/Cinem Wave Swoosh.wav"
RISER = SFX / "Sound Effects/Whooshes/Buildup Swoosh.mp3"          # peaks ~0.75 s in
HIT = SFX / "4 SFX/cinematic-hits-2025-02-19-18-27-16-utc/Cinematic Hit 2.mp3"
BOOM = SFX / "4 SFX/cinematic-hits-2025-02-19-18-27-16-utc/Cinematic Hit 5.mp3"
COLD = dict(v="VID_20260925_212415_998.mp4", win=(25.6, 28.8), beat=0.95)   # Cap catches Mjolnir

# ------------------------------------------------------------------ plan
def plan(fmt):
    segs = [dict(kind="cold")]
    if fmt == "reel":
        segs.append(dict(kind="th", role="intro_v", intro=True, mus=0.0))
    else:
        segs.append(dict(kind="th", role="doomsday_line", mus=0.0, notext=True))
        segs.append(dict(kind="th", role="intro_h", intro=True, mus=3.0))
    mus = 14.0
    for k in sorted(MOMENTS):
        segs.append(dict(kind="th", role=MOMENTS[k]["line"], moment=k, mus=mus)); mus += 12
        segs.append(dict(kind="theatre", moment=k))
    segs.append(dict(kind="th", role="end_v" if fmt == "reel" else "end_h", end=True, mus=141.0))
    return segs

def th_dur(role): return sum(b - a for a, b in cuts[role]["keep"])
def th_frames(role): return int(round(th_dur(role) * FPS))
def mom_dur(k): return sum(b - a for a, b in MOMENTS[k]["wins"])

# ------------------------------------------------------------------ drawing helpers
def put(cv, im, cx, cy, sx=1.0, a=1.0, dx=0, dy=0, sy=None):
    sy = sx if sy is None else sy
    if a <= 0.01 or im is None: return
    if abs(sx - 1) > 0.004 or abs(sy - 1) > 0.004:
        im = im.resize((max(1, int(im.width * sx)), max(1, int(im.height * sy))), Image.BICUBIC)
    if a < 0.999:
        im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * a)))
    cv.alpha_composite(im, (int(round(cx - im.width / 2 + dx)), int(round(cy - im.height / 2 + dy))))

def plate_for(imgs_scales, pad_x=60, h=None):
    w = int(max(im.width * s for im, s in imgs_scales)) + pad_x
    h = h or int(sum(im.height * s for im, s in imgs_scales) * 0.72)
    p = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(p).rounded_rectangle([0, 0, w - 1, h - 1], radius=22, fill=(8, 8, 12, 205))
    return p

def shine(im, p):
    """light sweep across the text (p 0..1)"""
    if not (0 < p < 1): return im
    w, h = im.size
    band = np.zeros((h, w), np.float32)
    x0 = -0.3 * w + p * 1.6 * w
    xs = np.arange(w)[None, :] + np.arange(h)[:, None] * 0.35        # skewed band
    band = np.clip(1 - np.abs(xs - x0) / 55.0, 0, 1)
    a = np.array(im.split()[3], np.float32) / 255
    lay = np.zeros((h, w, 4), np.uint8)
    lay[..., :3] = 255
    lay[..., 3] = (band * a * 230).astype(np.uint8)
    out = im.copy(); out.alpha_composite(Image.fromarray(lay)); return out

class Title:
    """small line + big word, animated in at t0: small letters settle (x-stretch), big word slams + shakes + light sweep"""
    def __init__(self, small, big, seed=0):
        self.s, self.b = styles.title(STYLE, small, big)
        self.rnd = random.Random(seed)
    def draw(self, cv, lt, cx, ys, yb, bscale=1.0, maxw=1000, a_out=1.0, shake_amp=18):
        if lt < 0: return
        a = a_out
        sfit = min(1.0, maxw / self.s.width)
        put(cv, self.s, cx, ys, sfit * (1.3 - 0.3 * ease(lt / 0.45)), ease(lt / 0.2) * a, sy=sfit)
        fit = min(1.0, maxw / (self.b.width * bscale))
        sh = shake_amp * math.exp(-lt * 4.0)
        dx, dy = self.rnd.uniform(-sh, sh), self.rnd.uniform(-sh, sh)
        big = shine(self.b, (lt - 0.22) / 0.6)
        put(cv, big, cx, yb, bscale * fit * (1.3 - 0.3 * ease(lt / 0.22)), ease(lt / 0.08) * a, dx, dy)

def hud(cv, fmt, k, prog, label=True):
    """progress tracker: 0k/05 + five segments"""
    if fmt == "reel":
        x0, y, segw, gap, hgt, tx, ty = 330, 168, 76, 12, 7, 540, 132
    else:
        x0, y, segw, gap, hgt, tx, ty = 1540, 62, 56, 9, 6, 1700, 34
    d = ImageDraw.Draw(cv)
    for i in range(5):
        xa = x0 + i * (segw + gap)
        d.rounded_rectangle([xa, y, xa + segw, y + hgt], radius=3, fill=(255, 255, 255, 70))
        f = 1.0 if i < k - 1 else (prog if i == k - 1 else 0)
        if f > 0:
            d.rounded_rectangle([xa, y, xa + max(hgt, int(segw * f)), y + hgt], radius=3, fill=(232, 196, 120, 255))
    if not label: return
    lab = HUD_LABELS[k]
    put(cv, lab, tx, ty, 0.62 if fmt == "reel" else 0.5)

HUD_LABELS = {}
def init_hud():
    for k in range(1, 6):
        s, _ = styles.title(STYLE, f"MOMENT  0{k}  /  05", "X")
        HUD_LABELS[k] = s

class EQ:
    """mirrored bar visualiser from the real theatre audio"""
    def __init__(self, wav_path, n_frames, bands=26):
        with wave.open(str(wav_path)) as w:
            sr = w.getframerate(); ch = w.getnchannels()
            x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        x = x.reshape(-1, ch).mean(1)
        edges = np.geomspace(60, 12000, bands + 1)
        win = 2048; f = np.fft.rfftfreq(win, 1 / sr); hann = np.hanning(win)
        lo = np.searchsorted(f, edges[:-1]); hi = np.maximum(np.searchsorted(f, edges[1:]), lo + 1)
        vals = np.zeros((n_frames, bands), np.float32)
        for i in range(n_frames):
            c = int(i / FPS * sr); s = x[max(0, c - win // 2): c + win // 2]
            if len(s) < win: s = np.pad(s, (0, win - len(s)))
            S = np.abs(np.fft.rfft(s * hann))
            for b in range(bands):
                vals[i, b] = 20 * np.log10(S[lo[b]:hi[b]].mean() + 1e-6)
        top = np.percentile(vals, 99)
        v = np.clip((vals - (top - 42)) / 42, 0, 1)
        sm = np.zeros_like(v)                                   # fast attack, slow release
        for i in range(n_frames):
            prev = sm[i - 1] if i else v[i]
            sm[i] = np.where(v[i] > prev, v[i], prev * 0.82 + v[i] * 0.18)
        self.v = sm
    def draw(self, cv, i, x0, x1, cy, hmax, a=1.0):
        if i >= len(self.v): return
        d = ImageDraw.Draw(cv)
        n = self.v.shape[1]; bw = (x1 - x0) / (n * 2 - 1)
        order = list(range(n))[::-1] + list(range(n))              # mirrored: lows in the middle
        for j, b in enumerate(order):
            h = max(3, self.v[i, b] ** 1.4 * hmax)
            xa = x0 + j * bw * 1.0
            col = (int(232 + 23 * self.v[i, b]), int(196 + 59 * self.v[i, b]), int(120 + 135 * self.v[i, b]), int(235 * a))
            d.rounded_rectangle([xa, cy - h, xa + bw * 0.62, cy + h], radius=2, fill=col)

# ------------------------------------------------------------------ ffmpeg plumbing
def reader(fc, inputs, W, H, n):
    cmd = ["ffmpeg", "-v", "error", *inputs, "-filter_complex", fc, "-map", "[bv]",
           "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    sz = W * H * 3
    for _ in range(n):
        buf = p.stdout.read(sz)
        if len(buf) < sz: break
        yield Image.frombuffer("RGB", (W, H), buf, "raw", "RGB", 0, 1)
    p.stdout.close(); p.wait()

def audio(fc, inputs, dst, dur, extra_map=None):
    cmd = ["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", fc,
           "-map", "[aout]", "-t", f"{dur:.3f}", "-ar", "48000", "-ac", "2", str(dst)]
    if extra_map: cmd += ["-map", f"[{extra_map[0]}]", "-t", f"{dur:.3f}", "-ar", "48000", "-ac", "1", str(extra_map[1])]
    subprocess.run(cmd, check=True)

ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS),
       "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
       "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]

def camera(img, W, H, z=1.0, dx=0.0, dy=0.0, blur=0.0):
    """zoom about the centre + offset, via a float crop box (sub-pixel, ~5x faster than an affine transform)"""
    if abs(z - 1) > 1e-4 or abs(dx) > 0.05 or abs(dy) > 0.05:
        z = max(z, 1.0)
        bw, bh = W / z, H / z
        x0 = min(max((W - bw) / 2 - dx / z, 0), W - bw); y0 = min(max((H - bh) / 2 - dy / z, 0), H - bh)
        img = img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + bw, y0 + bh))
    if blur > 0.3:   # cheap blur: down, blur, up
        img = img.resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(blur / 4)).resize((W, H), Image.BILINEAR)
    return img

def write(frames_iter, n, W, H, wav, dst, cam_fn, ov_fn):
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", str(wav), "-map", "0:v", "-map", "1:a", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv", "-t", f"{n / FPS:.3f}", *ENC, str(dst)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    last = None
    for i in range(n):
        try: img = next(frames_iter); last = img
        except StopIteration: img = last                     # never short: repeat the last frame (rare rounding)
        img = camera(img, W, H, *cam_fn(i))
        ov = ov_fn(i)
        if ov is not None: img.paste(ov, (0, 0), ov)
        p.stdin.write(img.tobytes())
    p.stdin.close(); p.wait()
    if p.returncode: sys.exit("encode failed")

# ------------------------------------------------------------------ segment: talking head
def seg_th(seg, fmt, W, H, ctx, dst, wav):
    role = seg["role"]; c = cuts[role]; keep = c["keep"]
    dur = th_dur(role); n = th_frames(role)
    vtake = role.endswith("_v")
    if fmt == "reel" and not vtake:
        body = (f"hflip,split[x][y];[x]scale=270:480:force_original_aspect_ratio=increase,crop=270:480,gblur=sigma=12,"
                f"scale={W}:{H},eq=brightness=-0.04[bg];[y]crop=2160:2160:(iw-2160)/2+40:0,scale=1080:1080[fg];"
                f"[bg][fg]overlay=(W-w)/2:(H-h)/2+60,setsar=1")
    else:
        body = f"hflip,scale={W}:{H},setsar=1"
    parts, lab = [], []
    for k, (a, b) in enumerate(keep):
        parts.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS,fps={FPS},{body.replace('[x]', f'[x{k}]').replace('[y]', f'[y{k}]').replace('[bg]', f'[bg{k}]').replace('[fg]', f'[fg{k}]')}[v{k}];")
        lab.append(f"[v{k}]")
    fc = "".join(parts) + "".join(lab) + f"concat=n={len(keep)}:v=1:a=0,scale=in_color_matrix=bt709:in_range=tv,format=rgb24[bv]"
    src = TH / f"{c['file']}.mp4"

    # audio: voice + music bed (+ riser into the moment)
    ap, al = [], []
    for k, (a, b) in enumerate(keep):
        d = b - a
        ap.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={d-0.04:.3f}:d=0.04[a{k}];"); al.append(f"[a{k}]")
    mvol = 0.16 if seg.get("end") else 0.09
    afc = ("".join(ap) + "".join(al) + f"concat=n={len(keep)}:v=0:a=1,loudnorm=I=-16:TP=-2:LRA=9,aresample=48000[vo];"
           f"[1:a]atrim={seg['mus']}:{seg['mus']+dur},asetpts=PTS-STARTPTS,volume={mvol},afade=t=in:d=0.4,"
           f"afade=t=out:st={max(0, dur-0.5):.2f}:d=0.5,aresample=48000[mu];")
    mix, ins = "[vo][mu]", ["-i", str(src), "-i", str(MUSIC)]
    if seg.get("moment"):
        st = max(0, dur - 0.75)
        afc += f"[2:a]volume=0.55,adelay={int(st*1000)}|{int(st*1000)},aresample=48000[ri];"; mix += "[ri]"; ins += ["-i", str(RISER)]
    afc += f"{mix}amix=inputs={mix.count('[')}:normalize=0:duration=first[aout]"
    audio(afc, ins, wav, dur)

    # overlays
    k = seg.get("moment")
    titles = []
    if seg.get("intro"):
        titles = [(0.0, 3.4, Title("BEFORE DOOMSDAY", "THROWBACK", 1)), (3.4, 99, Title("5 MOMENTS THAT", "SHOOK THE HALL", 2))]
    elif k:
        titles = [(0.0, 99 if fmt == "reel" else 2.8, Title(*MOMENTS[k]["label"], 10 + k))]
    elif seg.get("end"):
        titles = [(0.5, 99, Title("SEE YOU AT", "DOOMSDAY", 9))]
    cta = Title("FOLLOW FOR OUR" if fmt == "reel" else "SUBSCRIBE FOR OUR", "DOOMSDAY REACTION", 99) if seg.get("end") else None
    if fmt == "reel":
        (ys, yb), bs = ((250, 362) if vtake else (262, 378)), 0.62
        cx = W / 2
    else:
        ys, yb, bs = 92, 172, 0.5
        cx = None
    plates = {}
    def plate(tt):
        if id(tt) not in plates:
            plates[id(tt)] = plate_for([(tt.s, 1.0 if fmt == "reel" else 0.8), (tt.b, bs)], h=215 if fmt == "reel" else 165)
        return plates[id(tt)]
    line_total = dur + (mom_dur(k) if k else 0)

    def ov(i):
        t = i / FPS
        cv = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for t0, t1, tt in titles:
            if t0 <= t < t1 + 0.35:
                lt = t - t0
                out = 1 - ease((t - t1) / 0.3) if t >= t1 else 1.0
                pl = plate(tt) if (vtake or fmt == "youtube") else None
                x = cx if cx else 60 + plate(tt).width / 2
                if pl is not None:
                    put(cv, pl, x, (ys + yb) / 2 + 4, 0.3 + 0.7 * ease(lt / 0.25), ease(lt / 0.15) * out, sy=1.0)
                tt.draw(cv, lt - 0.08, x, ys, yb, bs, maxw=(960 if fmt == "reel" else 700), a_out=out, shake_amp=8)
        if cta is not None and t > dur - 3.4:
            lt = t - (dur - 3.4)
            if fmt == "reel":
                x, y0 = W / 2, 1420
            else:
                x, y0 = W - 60 - 340, 950
            rise = 60 * (1 - ease(lt / 0.35))
            pc = plate(cta); pw = min(pc.width, 860 if fmt == "reel" else 680)
            put(cv, pc, x, y0 + 4 + rise, pw / pc.width, ease(lt / 0.2), sy=1.0)
            cta.draw(cv, lt - 0.1, x, y0 - 40 + rise, y0 + 42 + rise, bs, maxw=(780 if fmt == "reel" else 600), shake_amp=6)
        if k:
            hud(cv, fmt, k, (t / line_total), label=False)
        return cv
    def cam(i):
        t = i / FPS
        z = 1.0 + 0.045 * (t / max(dur, 0.1))             # slow push-in
        if i < 5: z += 0.05 * (1 - i / 5)                  # small settle on entry
        return (z, 0, 0, 0)
    inputs = ["-i", str(src)]
    write(reader(fc, inputs, W, H, n), n, W, H, wav, dst, cam, ov)
    return dur

# ------------------------------------------------------------------ segment: theatre (and the cold open)
def theatre_filter(fmt, m_v, m_h, sticker, wins, W, H):
    use_v = fmt == "reel" or m_h is None
    clip = RAW / (m_v if use_v else m_h)
    if fmt == "reel":
        pre = f"scale={W}:{H},setsar=1"
        if sticker:
            x0, y0, x1, y1 = sticker; pw, ph = x1 - x0 + 60, y1 - y0 + 60
            pre += f",split[p0][p1];[p0]crop={pw}:{ph}:{x0-30-220}:{y0-30}[pt];[p1][pt]overlay={x0-30}:{y0-30}"
        pre += f",crop=900:1600:90:250,scale={W}:{H},setsar=1"
    else:
        pre = (f"scale=1080:1920,crop=1080:608:0:690,scale={W}:{H},setsar=1" if use_v else f"scale={W}:{H},setsar=1")
    parts, lab = [], []
    for k, (a, b) in enumerate(wins):
        pk = pre.replace("[p0]", f"[p0_{k}]").replace("[p1]", f"[p1_{k}]").replace("[pt]", f"[pt_{k}]")
        parts.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS,fps={FPS},{pk}[v{k}];"); lab.append(f"[v{k}]")
    fc = "".join(parts) + "".join(lab) + f"concat=n={len(wins)}:v=1:a=0,scale=in_color_matrix=bt709:in_range=tv,format=rgb24[bv]"
    return clip, fc

def seg_theatre(seg, fmt, W, H, ctx, dst, wav):
    cold = seg["kind"] == "cold"
    if cold:
        m = dict(v=COLD["v"], h=None, sticker=None, wins=[COLD["win"]],
                 beats=[(COLD["beat"], "THE NIGHT THE WHOLE THEATRE", "LOST IT")])
        k = None
    else:
        k = seg["moment"]; m = MOMENTS[k]
    wins = m["wins"]; dur = sum(b - a for a, b in wins); n = int(round(dur * FPS))
    clip, fc = theatre_filter(fmt, m["v"], m["h"], m["sticker"], wins, W, H)

    # audio: real theatre sound (+ whoosh in, hit per beat); a mono copy feeds the visualiser
    ap, al = [], []
    for j, (a, b) in enumerate(wins):
        d = b - a
        ap.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.06,afade=t=out:st={d-0.2:.3f}:d=0.2[a{j}];"); al.append(f"[a{j}]")
    nb = len(m["beats"])
    afc = ("".join(ap) + "".join(al) + f"concat=n={len(wins)}:v=0:a=1,loudnorm=I=-15:TP=-2:LRA=12,aresample=48000,asplit[tn][eqa];"
           f"[1:a]volume=0.5,aresample=48000[wh];[2:a]aresample=48000,asplit={nb}" + "".join(f"[hs{j}]" for j in range(nb)) + ";")
    mix = "[tn][wh]"
    for j, (bt, *_rest) in enumerate(m["beats"]):
        afc += f"[hs{j}]volume=0.42,adelay={int(bt*1000)}|{int(bt*1000)}[h{j}];"
        mix += f"[h{j}]"
    ins = ["-i", str(clip), "-i", str(WHOOSH if not cold else BOOM), "-i", str(HIT)]
    afc += f"{mix}amix=inputs={mix.count('[')}:normalize=0:duration=first[aout]"
    eqwav = dst.with_suffix(".eq.wav")
    audio(afc, ins, wav, dur, extra_map=("eqa", eqwav))
    eq = EQ(eqwav, n)

    titles = [(bt, Title(s, b, 100 + j + (k or 0) * 10)) for j, (bt, s, b) in enumerate(m["beats"])]
    kicker, _ = styles.title(STYLE, "THROWBACK  ·  ENDGAME ENCORE", "X")
    cut_t = (wins[0][1] - wins[0][0]) if len(wins) > 1 else None
    if fmt == "reel":
        yk, ys, yb, bs, maxw = 222, 382, 500, 1.0, 960
    else:
        yk, ys, yb, bs, maxw = 0, 140, 236, 0.78, 1300
    mline = (th_dur(MOMENTS[k]["line"]) if k else 0)
    total = mline + dur

    def ov(i):
        t = i / FPS
        cv = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for ft in [0.0] + ([cut_t] if cut_t else []):          # flash on the cut
            if 0 <= t - ft < 0.12:
                cv.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(170 * (1 - (t - ft) / 0.12)))))
        if fmt == "reel" and not cold:
            put(cv, kicker, W / 2, yk, 0.78, ease(t / 0.5))
        cur = [x for x in titles if t >= x[0]]
        if cur:
            bt, tt = cur[-1]
            lt = t - bt
            a_out = 1 - ease((lt - 3.0) / 0.4) if (fmt == "youtube" and not cold) else 1.0
            tt.draw(cv, lt, W / 2, ys if not cold or fmt == "reel" else H * 0.70, yb if not cold or fmt == "reel" else H * 0.70 + 96,
                    bs * (1.05 if cold else 1.0), maxw, a_out)
        # live visualiser
        if fmt == "reel":
            a = ease(t / 0.4)
            eq.draw(cv, i, 110, 970, 1470, 78, a)
        else:
            eq.draw(cv, i, 60, 420, 1010, 34, 0.85 * ease(t / 0.4))
        if k:
            hud(cv, fmt, k, (mline + t) / total)
        return cv

    beat_ts = [bt for bt, _ in titles]
    def cam(i):
        t = i / FPS
        z = 1.0 + 0.04 * t / dur
        dx = dy = 0.0; blur = 0.0
        if i < 8:                                        # zoom-blur in
            e = 1 - ease(i / 8); z += 0.22 * e; blur = 9 * e
        if i > n - 6:                                    # zoom-blur out
            e = ease((i - (n - 6)) / 6); z += 0.12 * e; blur = max(blur, 7 * e)
        if cut_t is not None and 0 <= t - cut_t < 0.25:
            e = 1 - ease((t - cut_t) / 0.25); z += 0.12 * e; blur = max(blur, 6 * e)
        for bt in beat_ts:                               # punch + shake on each crowd beat
            lt = t - bt
            if 0 <= lt < 1.2:
                env = math.exp(-lt * 5)
                z += 0.07 * env
                dx += 14 * env * math.sin(lt * 57); dy += 10 * env * math.cos(lt * 43)
        return (z, dx, dy, blur)
    write(reader(fc, ["-i", str(clip)], W, H, n), n, W, H, wav, dst, cam, ov)
    return dur

# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("fmt", choices=["reel", "youtube"])
    ap.add_argument("--only", type=int, nargs="*")
    o = ap.parse_args()
    W, H = (1080, 1920) if o.fmt == "reel" else (1920, 1080)
    init_hud()
    work = HERE / "work" / f"{o.fmt}2"; work.mkdir(parents=True, exist_ok=True)
    segs = plan(o.fmt); files = []
    for i, seg in enumerate(segs):
        dst = work / f"{i:02d}.mp4"; files.append(dst)
        if o.only is not None and i not in o.only and dst.exists(): continue
        wav = work / f"{i:02d}.wav"
        fn = seg_th if seg["kind"] == "th" else seg_theatre
        d = fn(seg, o.fmt, W, H, None, dst, wav)
        print(f"  {i:02d} {seg['kind']:7s} {seg.get('role', seg.get('moment', 'cold'))!s:14s} {d:5.1f}s", flush=True)
    lst = work / "list.txt"
    lst.write_text("".join(f"file '{f.as_posix()}'\n" for f in files))
    out = ROOT / "4_previews/endgame-v1" / f"endgame_{o.fmt}_v2.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-2:LRA=11,aresample=48000",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)], check=True)
    print(out)

if __name__ == "__main__":
    main()
