"""ride-v1 v2: three night-ride Reels in the clean story look (after appa-v1 CleanStory / references/nithin.mp4).

  python clean.py sky | fly | home   [--to SECONDS] [--out file.mp4]

Look: one right-aligned caption block (thin white Segoe UI lead on a tight black plate, then a heavy gold
Montserrat punch line a beat later). No text motion, no signs, no transitions beyond hard cuts and a fade
in/out; music bed only. The block sits at the top right of the road half so it never covers the helmet.
Pace: full lines kept; only silences longer than 0.9 s are shortened (to ~0.4 s).
Voice: RNNoise speech model + light FFT denoise + presence EQ + gentle compression (shared with build.py).
"""
import argparse, subprocess, sys, pathlib, time
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import toons
from build import clean_voice, read_wav, camera, ENC, W, H, FPS, ROOT, RAW, LIB

FONTS = ROOT / "fonts"
GOLD = (246, 201, 21)
PLATE = (0, 0, 0, 219)            # 0.86 black, covers only the text
f_lead = ImageFont.truetype("C:/Windows/Fonts/seguisb.ttf", 50)
f_quote = ImageFont.truetype(str(FONTS / "PlayfairDisplay-Italic-Variable.ttf"), 54)
try: f_quote.set_variation_by_axes([600])
except Exception: pass
MONT = str(FONTS / "Montserrat-ExtraBold.ttf")
PLAY = str(FONTS / "PlayfairDisplay-Italic-Variable.ttf")
WORK = ROOT / "4_previews/ride-v1/work"
SWOOSH = LIB / "sound_effects/Sound Effects/Mister Horse Free SFX/Swoosh/Swoosh 01 - 03.wav"
SLIDE = 0.25

# beats: (start, end, lead, punch, punch_at, opts) in SOURCE seconds of that clip.
REELS = {
    "sky": dict(
        src=RAW / "VID_20261218_012712_1.mp4", music=LIB / "music_cc/Dreamer.mp3", m_vol=0.11,
        # cold open on the core line, then the story; the old ending cut the last word, the tail is muted footage
        keep=[(50.0, 53.2), (1.0, 46.6), (56.2, 62.3), (62.3, 64.3, {"mute": True})],
        road=[(17.0, 21.8), (44.0, 46.6), (56.2, 64.3)],
        beats=[
            (50.0, 53.2, "Annaandhu vaanam paathu", "ROMBA NAAL AACHU", 50.0, {}),
            (1.2, 8.7, "Went to the beach tonight.", "LOOKED AT THE SKY", 4.9, {}),
            (11.6, 27.0, "Sleeping on the terrace, staring up...", "THOSE DAYS ARE GONE", 17.0, {}),
            (28.6, 40.0, "Is it just me,", "OR IS IT EVERYONE?", 31.0, {}),
            (40.6, 46.6, "Feels like it's been so long since I", "LOOKED AT THE SKY", 44.0, {}),
            (56.2, 64.4, "Looking up again", "FELT SO GOOD", 58.4, {}),
        ],
        cta=(60.9, "When did you last look up at the sky?", "COMMENT PANNUNGA"),
        scenes=[(4.6, 8.6, "beach", 4.9), (12.4, 19.6, "terrace", 17.0), (30.6, 35.0, "phones", 31.0),
                (50.6, 54.2, "calendar", 50.8), (54.6, 58.3, "ride_up", 56.6)],
        out="ride_sky_reel.mp4",
    ),
    "fly": dict(
        src=RAW / "VID_20261218_012712_2.mp4", music=LIB / "music_cc/Inspired.mp3", m_vol=0.11,
        # open straight on the quote sentence (the "recently he gave an interview" setup is dropped)
        keep=[(10.05, 57.0)],
        road=[(22.2, 24.4), (33.5, 38.6), (53.6, 57.0)],
        beats=[
            (10.0, 13.7, "Mysskin sir said in an interview,", "Riding a bike is like flying.", 10.3, {"quote": True}),
            (13.7, 15.6, "And honestly,", "IT'S TRUE", 13.9, {}),
            (15.6, 24.4, "Right now, on this bike,", "I'M FLYING", 22.2, {}),
            (24.4, 27.6, "Feels good, right?", None, None, {}),
            (27.6, 41.0, "The gap between the road and our feet...", "THAT'S WHERE WE FLY", 33.5, {}),
            (41.0, 46.6, "That same feeling,", "I'M IN IT RIGHT NOW", 42.0, {}),
            (46.7, 53.6, "Everyone has a sentiment with their bike.", "THIS IS MINE", 51.1, {}),
        ],
        cta=(53.6, "What's your bike sentiment?", "COMMENT PANNUNGA"),
        scenes=[(8.4, 13.4, "fly_clouds", 8.5), (21.6, 24.4, "takeoff", 22.2), (29.0, 37.0, "gap", 33.5),
                (50.6, 53.5, "heart", 51.1)],
        out="ride_flying_reel.mp4",
    ),
    "home": dict(
        src=RAW / "VID_20261218_013302.mp4", music=LIB / "music_cc/Touching Moments Two - Higher.mp3", m_vol=0.11,
        # ~70 s: repeated "responsible guy" line, the question and the bus/train detour dropped; ends on THALAIVAN
        keep=[(0.0, 25.2), (29.2, 75.3), (102.0, 107.4)],
        road=[(21.5, 25.2), (49.0, 52.0), (63.3, 68.2), (102.0, 107.4)],
        beats=[
            (0.0, 12.8, "Honestly, my bike is", "THE BEST THING IN MY LIFE", 4.6, {}),
            (14.0, 25.8, "Every gang has that one guy who drops everyone", "AND GOES HOME LAST", 21.5, {}),
            (29.0, 35.3, "When we go out as a gang,", "I'M ALWAYS THE LAST ONE", 32.8, {}),
            (35.3, 38.0, "Because my house is", "THE FARTHEST", 35.9, {}),
            (38.0, 43.1, "After dropping everyone, I'd think", "NO ONE FOR ME?", 40.9, {}),
            (43.1, 52.0, "Someone to say 'go safe, text me when you reach'?", "NO ONE", 51.2, {}),
            (52.1, 68.2, "But ever since he came into my life,", "HE RIDES WITH ME TILL THE END", 63.3, {}),
            (68.3, 75.4, "This is my bike sentiment.", "NOT JUST A BIKE", 71.7, {}),
            (101.9, 104.6, "For me,", "THALAIVAN IS EVERYTHING", 102.3, {}),
        ],
        cta=(104.6, "What's your bike sentiment?", "COMMENT PANNUNGA"),
        scenes=[(4.3, 9.0, "best", 4.6), (17.0, 25.6, "route", 21.5), (35.4, 38.0, "far", 35.9),
                (39.0, 43.0, "lonely", 40.9), (45.6, 52.0, "phone_empty", 51.2), (59.0, 68.0, "rides_with", 63.3),
                (70.0, 75.4, "heart_eyes", 71.7), (90.6, 94.2, "bus_x", 91.7), (95.2, 101.6, "train_trip", 97.0),
                (102.0, 104.5, "king", 102.5)],
        out="ride_last_one_home_reel.mp4",
    ),
}


# ------------------------------------------------------------------ caption block (static, like CleanStory)
def plate_text(text, font, fill, pad=(18, 4, 18, 9), radius=8):
    l, t, r, b = font.getbbox(text)
    w, h = r - l, b - t
    im = Image.new("RGBA", (w + pad[0] + pad[2], h + pad[1] + pad[3] + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius, fill=PLATE)
    d.text((pad[0] - l, pad[1] - t + 4), text, font=font, fill=fill)
    return im


def punch_font(text, quote, max_size=104, width=920):
    path = PLAY if quote else MONT
    f = ImageFont.truetype(path, 100)
    if quote:
        try: f.set_variation_by_axes([800])
        except Exception: pass
    size = min(max_size, int(width / max(1, f.getlength(text)) * 100))
    f = ImageFont.truetype(path, size)
    if quote:
        try: f.set_variation_by_axes([800])
        except Exception: pass
    return f, size


def block(lead, punch, quote=False, show_punch=True, y=1000, right=48, center=False):
    """the caption block as a full-frame RGBA layer"""
    cv = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lf = f_quote if False else f_lead
    li = plate_text(lead, lf, (255, 255, 255, 255))
    if li.width > 984:
        li = li.resize((984, int(li.height * 984 / li.width)), Image.LANCZOS)
    x = (W - li.width) // 2 if center else W - right - li.width
    cv.alpha_composite(li, (x, y))
    if punch and show_punch:
        f, size = punch_font(punch, quote)
        pi = plate_text(punch, f, GOLD + (255,), pad=(int(size * 0.18), int(size * 0.04), int(size * 0.18), int(size * 0.08)), radius=10)
        x = (W - pi.width) // 2 if center else W - right - pi.width
        cv.alpha_composite(pi, (x, y + li.height + 8))
    return cv


# ------------------------------------------------------------------ timeline: keep ranges -> pieces (long silences shortened)
def pieces_for(keep, clean48, min_gap=0.9, keep_edge=0.2):
    x, sr = read_wav(clean48); hop = int(0.02 * sr)
    e = np.array([20 * np.log10(np.sqrt((x[i:i + hop] ** 2).mean()) + 1e-9) for i in range(0, len(x) - hop, hop)])
    thr = -33.0
    out = []
    for kr in keep:
        a, b = kr[0], kr[1]
        if len(kr) > 2 and kr[2].get("mute"):
            out.append((a, b, True)); continue
        q = e[int(a / 0.02):int(b / 0.02)] < thr; cur = a; k = 0
        while k < len(q):
            if q[k]:
                j = k
                while j < len(q) and q[j]: j += 1
                qa, qb = a + k * 0.02, a + j * 0.02
                if qb - qa >= min_gap and qa > a + 0.3 and qb < b - 0.3:
                    out.append((cur, qa + keep_edge, False)); cur = qb - keep_edge
                k = j
            else: k += 1
        out.append((cur, b, False))
    return [(round(a * FPS) / FPS, round(b * FPS) / FPS, m) for a, b, m in out if b - a > 0.25]


def reader2(src, runs, nfs, n):
    """one seeked input per run; 'split' = flipped selfie over road, 'road' = full-screen road (native 4K crop)"""
    ins, parts, labs = [], [], []
    for k, (g, a, b) in enumerate(runs):
        ins += ["-ss", f"{a:.3f}", "-t", f"{b - a + 0.3:.3f}", "-i", str(src)]
        head = f"[{k}:v]setpts=PTS-STARTPTS,fps={FPS},trim=end_frame={nfs[k]},"
        if g == "road":
            parts.append(head + f"crop=1080:1920:540:1920,setsar=1[v{k}];")
        else:
            parts.append(head + f"scale={W}:{H},setsar=1,split[t{k}][u{k}];[t{k}]crop={W}:{H // 2}:0:0,hflip[tt{k}];"
                         f"[u{k}]crop={W}:{H // 2}:0:{H // 2}[bb{k}];[tt{k}][bb{k}]vstack[v{k}];")
        labs.append(f"[v{k}]")
    fc = "".join(parts) + "".join(labs) + f"concat=n={len(runs)}:v=1:a=0,scale=in_color_matrix=bt709:in_range=tv,format=rgb24[bv]"
    p = subprocess.Popen(["ffmpeg", "-v", "error", *ins, "-filter_complex", fc, "-map", "[bv]", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         stdout=subprocess.PIPE)
    sz = W * H * 3
    for i in range(n):
        buf = p.stdout.read(sz)
        if len(buf) < sz: break
        yield Image.frombuffer("RGB", (W, H), buf, "raw", "RGB", 0, 1)
    p.stdout.close(); p.kill(); p.wait()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("reel", choices=list(REELS))
    ap.add_argument("--to", type=float, default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--toons", action="store_true")   # cartoon panels (rejected 2026-12-18), off by default
    args = ap.parse_args()
    cfg = REELS[args.reel]
    dst = pathlib.Path(args.out) if args.out else ROOT / "4_previews/ride-v1" / cfg["out"]
    dst.parent.mkdir(parents=True, exist_ok=True); WORK.mkdir(parents=True, exist_ok=True)
    clean48 = WORK / f"{cfg['src'].stem}_clean.wav"
    clean_voice(cfg["src"], clean48)
    PM = pieces_for(cfg["keep"], clean48)
    P = [(a, b) for a, b, m in PM]; MUTE = [m for a, b, m in PM]
    nf = [int(round((b - a) * FPS)) for a, b in P]; sf = np.cumsum([0] + nf); N = int(sf[-1]); T = N / FPS
    print(f"{args.reel}: {len(P)} pieces, {T:.2f}s, {N} frames")

    def out_t(ts):
        for k, (a, b) in enumerate(P):
            if ts < b + 1e-6: return sf[k] / FPS + max(0.0, ts - a)
        return T

    SC = [(out_t(a), out_t(b), name, out_t(p) - out_t(a)) for a, b, name, p in cfg.get("scenes", [])] if args.toons else []

    def src_t(i):
        k = min(int(np.searchsorted(sf, i, side="right") - 1), len(P) - 1)
        return P[k][0] + (i - sf[k]) / FPS, k

    # ---- audio: voice pieces + music bed, fade in/out, loudness to -14
    wav = dst.with_suffix(".wav")
    fc = []
    for k, (a, b) in enumerate(P):
        d = nf[k] / FPS
        fc.append(f"[0:a]atrim={a}:{a + d},asetpts=PTS-STARTPTS,volume={0 if MUTE[k] else 1},afade=t=in:d=0.03,afade=t=out:st={d - 0.04:.3f}:d=0.04[p{k}]")
    fc.append("".join(f"[p{k}]" for k in range(len(P))) + f"concat=n={len(P)}:v=0:a=1,loudnorm=I=-16:TP=-2:LRA=7,aresample=48000[vo]")
    fc.append(f"[1:a]atrim=0:{T + 1},asetpts=PTS-STARTPTS,aresample=48000,volume={cfg['m_vol']},afade=t=in:d=1.5,afade=t=out:st={T - 2.0:.2f}:d=2.0[mu]")
    sfx_in = []
    for j, (oa, ob, name, opt) in enumerate(SC):
        sfx_in += ["-i", str(SWOOSH)]
        fc.append(f"[{2 + j}:a]aresample=48000,volume=0.32,adelay={int(max(0, oa - 0.12) * 1000)}:all=1[s{j}]")
    mix = "[vo][mu]" + "".join(f"[s{j}]" for j in range(len(SC)))
    fc.append(f"{mix}amix=inputs={2 + len(SC)}:normalize=0:duration=first,loudnorm=I=-14:TP=-2:LRA=9,aresample=48000[aout]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(clean48), "-i", str(cfg["music"]), *sfx_in, "-filter_complex", ";".join(fc),
                    "-map", "[aout]", "-t", f"{T:.3f}", "-ar", "48000", "-ac", "2", str(wav)], check=True)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(wav), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    I = float([l for l in r.splitlines() if l.strip().startswith("I:")][-1].split()[1])
    tmp = wav.with_name(wav.stem + "_g.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-af", f"volume={-14.0 - I:.2f}dB,alimiter=limit=0.85:level=disabled", str(tmp)], check=True)
    tmp.replace(wav)

    # ---- captions: pre-render each beat's two states
    cache = {}

    def caption(t_src, t_out):
        if cfg.get("cta") and t_src >= cfg["cta"][0]:
            key = ("cta",)
            if key not in cache: cache[key] = block(cfg["cta"][1], cfg["cta"][2], y=1180, center=True)
            return cache[key]
        for j, (s, e, lead, punch, pat, o) in enumerate(cfg["beats"]):
            if s <= t_src < e:
                show = punch is not None and t_src >= pat
                key = (j, show)
                if key not in cache: cache[key] = block(lead, punch, o.get("quote", False), show)
                return cache[key]
        return None

    # ---- video
    ROADS = cfg.get("road", [])
    is_road = lambda t: any(ra <= t < rb for ra, rb in ROADS)
    VP, VNF, FMODE, FPIECE = [], [], [], []
    for k, (a, b) in enumerate(P):
        j0 = 0; m0 = is_road(a)
        for j in range(1, nf[k] + 1):
            m = is_road(a + j / FPS) if j < nf[k] else None
            if m != m0:
                VP.append(("road" if m0 else "split", a + j0 / FPS, a + j / FPS)); VNF.append(j - j0)
                FMODE += [m0] * (j - j0); FPIECE += [len(VP) - 1] * (j - j0)
                j0, m0 = j, m
    vstart = np.cumsum([0] + VNF)
    print("video runs:", " ".join(f"{g[0]}{c / FPS:.1f}" for g, c in zip(VP, VNF)))
    n = N if args.to is None else min(N, int(args.to * FPS))
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", str(wav), "-map", "0:v", "-map", "1:a",
           "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv",
           "-t", f"{n / FPS:.3f}", *ENC, str(dst)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    it = reader2(cfg["src"], VP, VNF, n); last = None; t0 = time.time()
    for i in range(n):
        try: img = next(it); last = img
        except StopIteration: img = last
        ts, k = src_t(i)
        # wide / tight alternate on each cut (hard), slow push inside a piece
        if FMODE[i]:
            v = FPIECE[i]; z = 1.0 + 0.03 * (i - vstart[v]) / max(1, VNF[v])
        else:
            base = 1.0 if k % 2 == 0 else 1.07
            z = base + 0.025 * (i - sf[k]) / max(1, nf[k])
        img = camera(img, z)
        to = i / FPS
        for oa, ob, name, opt in SC:
            if oa <= to < ob:
                lt, D = to - oa, ob - oa
                pan = toons.SCENES[name](lt, D, opt).convert("RGB")
                xo = int(round(W * (1 - toons.ease(lt / SLIDE)))) - int(round(W * toons.ease((lt - (D - SLIDE)) / SLIDE)))
                img.paste(pan, (xo, H // 2))
                ImageDraw.Draw(img).rectangle((0, H // 2 - 3, W, H // 2 + 3), fill=(16, 20, 34))
                break
        cap = caption(ts, i / FPS)
        if cap is not None: img.paste(cap, (0, 0), cap)
        fade = min(1.0, i / 8, (N - 1 - i) / 15)
        if fade < 1.0:
            img = Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), img, max(0.0, fade))
        p.stdin.write(img.tobytes())
        if i % 300 == 0: print(f"  frame {i}/{n} {time.time() - t0:.0f}s", flush=True)
    p.stdin.close(); p.wait()
    if p.returncode: sys.exit("encode failed")
    print("wrote", dst, n, "frames")


if __name__ == "__main__":
    main()
