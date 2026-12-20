"""ride-v1 'I'm flying' Reel, full end-to-end edit (2026-12-18).

  python fly.py [--to SECONDS] [--out file.mp4]

Built on clean.py's caption look (white lead on a black plate + gold Montserrat punch, top right of the road half).
Adds, as approved:
  - hook: full-screen road + a polaroid card of Mysskin (1_raw/Mysskin.webp) with the quote, from frame 1
  - "I'M FLYING": the road cut is B-roll from the unused opening, played at 2x with a two-frame blend, plus wind
  - "THAT'S WHERE WE FLY": a thin gold measuring line drawn on the real road (THE GAP), no cartoon
  - night grade: green streetlight cast pulled out, highlights rolled off, no darkening
  - whooshes on cuts into full-screen road, music lifts under the flying stretch
"""
import argparse, subprocess, sys, pathlib, time
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from build import clean_voice, camera, ENC, W, H, FPS, ROOT, RAW, LIB
from clean import block, pieces_for, plate_text, GOLD, WORK

SRC = RAW / "VID_20261218_012712_2.mp4"
PHOTO = RAW / "Mysskin.webp"
MUSIC = LIB / "music_cc/Inspired.mp3"
M_VOL, M_LIFT = 0.11, 0.07
WHOOSH = LIB / "sound_effects/Sound Effects/Whooshes/Main Swoosh.wav"
OUT = ROOT / "4_previews/ride-v1/ride_flying_reel_v4.mp4"
GRADE = ("colorbalance=gs=-0.01:rm=0.01:gm=-0.02:rh=0.0:gh=-0.03:bh=0.0,"
         "curves=all='0/0 0.25/0.27 0.6/0.62 0.9/0.86 1/0.94',eq=saturation=1.08")

KEEP = [(2.2, 57.0)]                                      # opens on "actually naan recenta Mysskin sir oru interview..."
ROAD = [(2.2, 7.55), (33.5, 38.6), (53.6, 57.0)]       # full-screen road, real time
FAST = (22.2, 24.4, 0.5)                                  # (start, end, B-roll source start) road at 2x
GAP = (33.5, 38.6)                                        # the measuring line
CARD = (2.2, 7.55)
BEATS = [
    (2.2, 7.55, "Recently, I watched an interview with", "MYSSKIN SIR", 3.05, {"center": True}),
    (7.55, 13.7, "In that interview, he said,", "Riding a bike is like flying.", 9.9, {"quote": True}),
    (13.7, 15.6, "And honestly,", "IT'S TRUE", 13.9, {}),
    (15.6, 24.4, "Right now, on this bike,", "I'M FLYING", 22.2, {}),
    (24.4, 27.6, "Feels good, right?", None, None, {}),
    (27.6, 41.0, "The gap between the road and our feet...", "THAT'S WHERE WE FLY", 33.5, {}),
    (41.0, 46.6, "That same feeling,", "I'M IN IT RIGHT NOW", 42.0, {}),
    (46.7, 53.6, "Everyone has a sentiment with their bike.", "THIS IS MINE", 51.1, {}),
]
CTA = (53.6, "What's your bike sentiment?", "COMMENT PANNUNGA")

ease = lambda x: 0.0 if x <= 0 else 1.0 if x >= 1 else 1 - (1 - x) ** 3
f_tag = ImageFont.truetype("C:/Windows/Fonts/seguisb.ttf", 40)
f_gap = ImageFont.truetype(str(ROOT / "fonts/Montserrat-ExtraBold.ttf"), 60)
f_name = ImageFont.truetype(str(ROOT / "fonts/PlayfairDisplay-Italic-Variable.ttf"), 50)
try: f_name.set_variation_by_axes([600])
except Exception: pass


def mode(t):
    if FAST[0] <= t < FAST[1]: return "fast"
    return "road" if any(a <= t < b for a, b in ROAD) else "split"


# ------------------------------------------------------------------ Mysskin polaroid card
def make_card():
    ph = Image.open(PHOTO).convert("RGB").crop((50, 0, 759, 886)).resize((480, 600), Image.LANCZOS)
    b, bot = 16, 92
    card = Image.new("RGBA", (480 + 2 * b, 600 + b + bot), (250, 248, 242, 255))
    card.paste(ph, (b, b))
    d = ImageDraw.Draw(card)
    tw = d.textlength("Mysskin", font=f_name)
    d.text(((card.width - tw) / 2, 600 + b + 14), "Mysskin", font=f_name, fill=(28, 28, 28))
    card = card.rotate(-2.5, Image.BICUBIC, expand=True)
    pad = 40
    out = Image.new("RGBA", (card.width + 2 * pad, card.height + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, 140), (pad + 8, pad + 16), card.split()[3])
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    out.alpha_composite(card, (pad, pad))
    return out


def card_layer(card, lt):
    p = ease(lt / 0.4)
    c = card if p >= 1 else Image.fromarray((np.asarray(card) * np.array([1, 1, 1, p])).astype(np.uint8))
    return c, ((W - card.width) // 2, int(170 + 60 * (1 - p)))


# ------------------------------------------------------------------ gold measuring line (THE GAP)
def gap_layer(lt):
    S = 2
    x, y0, y1 = 150, 1480, 1250                # bottom (road) -> top (our feet), frame px
    top, bot = 1190, 1530
    cv = Image.new("RGBA", (W * S, (bot - top) * S), (0, 0, 0, 0)); d = ImageDraw.Draw(cv)
    Y = lambda y: (y - top) * S
    g = ease(lt / 0.7); ycur = y0 + (y1 - y0) * g
    for col, wd in (((0, 0, 0, 200), 26), (GOLD + (255,), 14)):
        d.line((x * S, Y(y0), x * S, Y(ycur)), fill=col, width=wd)
        d.line(((x - 34) * S, Y(y0), (x + 34) * S, Y(y0)), fill=col, width=wd)
        if g >= 0.999:
            d.line(((x - 34) * S, Y(y1), (x + 34) * S, Y(y1)), fill=col, width=wd)
    cv = cv.resize((W, bot - top), Image.LANCZOS)
    a = ease((lt - 0.55) / 0.35)
    if a > 0:
        lab = Image.new("RGBA", cv.size, (0, 0, 0, 0))
        for txt, f, col, yy in (("OUR FEET", f_tag, (255, 255, 255, 255), y1),
                                ("THE GAP", f_gap, GOLD + (255,), (y0 + y1) / 2),
                                ("ROAD", f_tag, (255, 255, 255, 255), y0)):
            im = plate_text(txt, f, col, pad=(12, 2, 12, 6), radius=6)
            lab.alpha_composite(im, (x + 52, int(yy - top - im.height / 2)))
        if a < 1: lab = Image.fromarray((np.asarray(lab) * np.array([1, 1, 1, a])).astype(np.uint8))
        cv.alpha_composite(lab)
    return cv, (0, top)


# ------------------------------------------------------------------ reader: split / road / fast runs
def reader(runs, nfs, n):
    ins, parts, labs = [], [], []
    for k, (g, a, b) in enumerate(runs):
        span = (b - a) * (2 if g == "fast" else 1)
        ins += ["-ss", f"{a:.3f}", "-t", f"{span + 0.5:.3f}", "-i", str(SRC)]
        if g == "fast":
            head = f"[{k}:v]setpts=(PTS-STARTPTS)/2,tmix=frames=2,fps={FPS},trim=end_frame={nfs[k]},"
        else:
            head = f"[{k}:v]setpts=PTS-STARTPTS,fps={FPS},trim=end_frame={nfs[k]},"
        if g in ("road", "fast"):
            parts.append(head + f"crop=1080:1920:540:1920,setsar=1,{GRADE}[v{k}];")
        else:
            parts.append(head + f"scale={W}:{H},setsar=1,split[t{k}][u{k}];[t{k}]crop={W}:{H // 2}:0:0,hflip[tt{k}];"
                         f"[u{k}]crop={W}:{H // 2}:0:{H // 2}[bb{k}];[tt{k}][bb{k}]vstack,{GRADE}[v{k}];")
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
    ap.add_argument("--to", type=float, default=None)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    dst = pathlib.Path(args.out) if args.out else OUT
    dst.parent.mkdir(parents=True, exist_ok=True); WORK.mkdir(parents=True, exist_ok=True)
    clean48 = WORK / f"{SRC.stem}_clean.wav"
    clean_voice(SRC, clean48)
    P = [(a, b) for a, b, m in pieces_for(KEEP, clean48)]
    nf = [int(round((b - a) * FPS)) for a, b in P]; sf = np.cumsum([0] + nf); N = int(sf[-1]); T = N / FPS
    print(f"fly: {len(P)} pieces, {T:.2f}s, {N} frames")

    def out_t(ts):
        for k, (a, b) in enumerate(P):
            if ts < b + 1e-6: return sf[k] / FPS + max(0.0, ts - a)
        return T

    def src_t(i):
        k = min(int(np.searchsorted(sf, i, side="right") - 1), len(P) - 1)
        return P[k][0] + (i - sf[k]) / FPS, k

    # ---- video runs (frame exact)
    VP, VNF, FM, FR = [], [], [], []
    for k, (a, b) in enumerate(P):
        j0 = 0; m0 = mode(a)
        for j in range(1, nf[k] + 1):
            m = mode(a + j / FPS) if j < nf[k] else None
            if m != m0:
                sa, sb = a + j0 / FPS, a + j / FPS
                if m0 == "fast":
                    sa, sb = FAST[2] + 2 * (sa - FAST[0]), FAST[2] + 2 * (sb - FAST[0])
                    sb = sa + (sb - sa) / 2      # reader doubles the span
                VP.append((m0, sa, sb)); VNF.append(j - j0)
                FM += [m0] * (j - j0); FR += [len(VP) - 1] * (j - j0)
                j0, m0 = j, m
    vstart = np.cumsum([0] + VNF)
    print("video runs:", " ".join(f"{g}{c / FPS:.1f}" for (g, _, _), c in zip(VP, VNF)))
    cuts_in = [vstart[r] / FPS for r, (g, _, _) in enumerate(VP) if g in ("road", "fast") and vstart[r] / FPS > 1.0]
    fa, fb = out_t(FAST[0]), out_t(FAST[1])

    # ---- audio: voice + music bed (lifted under the flying stretch) + whooshes + wind
    wav = dst.with_suffix(".wav")
    fc = []
    for k, (a, b) in enumerate(P):
        d = nf[k] / FPS
        fc.append(f"[0:a]atrim={a}:{a + d},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={d - 0.04:.3f}:d=0.04[p{k}]")
    fc.append("".join(f"[p{k}]" for k in range(len(P))) + f"concat=n={len(P)}:v=0:a=1,loudnorm=I=-16:TP=-2:LRA=7,aresample=48000[vo]")
    lift = f"{M_VOL}+{M_LIFT}*min(1,max(0,min((t-{fa - 0.6:.2f})/0.6,({fb + 1.2:.2f}-t)/1.0)))"
    fc.append(f"[1:a]atrim=0:{T + 1},asetpts=PTS-STARTPTS,aresample=48000,volume='{lift}':eval=frame,"
              f"afade=t=in:d=1.5,afade=t=out:st={T - 2.0:.2f}:d=2.0[mu]")
    ins = ["-i", str(clean48), "-i", str(MUSIC)]
    mix = "[vo][mu]"
    for j, c in enumerate(cuts_in):
        ins += ["-i", str(WHOOSH)]
        fc.append(f"[{2 + j}:a]aresample=48000,volume=0.30,adelay={int(max(0, c - 0.30) * 1000)}:all=1[w{j}]"); mix += f"[w{j}]"
    wd = fb - fa + 0.8
    fc.append(f"anoisesrc=d={wd:.2f}:c=pink:a=0.6:r=48000,highpass=f=180,lowpass=f=1400,"
              f"volume=0.22,afade=t=in:d=0.35,afade=t=out:st={wd - 0.7:.2f}:d=0.7,adelay={int(max(0, fa - 0.1) * 1000)}:all=1,aformat=channel_layouts=mono[wind]")
    mix += "[wind]"
    nin = 3 + len(cuts_in)
    fc.append(f"{mix}amix=inputs={nin}:normalize=0:duration=first,loudnorm=I=-14:TP=-2:LRA=9,aresample=48000[aout]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc),
                    "-map", "[aout]", "-t", f"{T:.3f}", "-ar", "48000", "-ac", "2", str(wav)], check=True)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(wav), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    I = float([l for l in r.splitlines() if l.strip().startswith("I:")][-1].split()[1])
    tmp = wav.with_name(wav.stem + "_g.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-af", f"volume={-14.0 - I:.2f}dB,alimiter=limit=0.85:level=disabled", str(tmp)], check=True)
    tmp.replace(wav)
    print(f"audio: whooshes at {[round(c, 2) for c in cuts_in]}, flying {fa:.2f}-{fb:.2f}")

    # ---- captions
    cache = {}

    def caption(ts):
        if ts >= CTA[0]:
            if "cta" not in cache: cache["cta"] = block(CTA[1], CTA[2], y=1180, center=True)
            return cache["cta"]
        for j, (s, e, lead, punch, pat, o) in enumerate(BEATS):
            if s <= ts < e:
                show = punch is not None and ts >= pat
                if (j, show) not in cache:
                    cache[(j, show)] = block(lead, punch, o.get("quote", False), show, center=o.get("center", False))
                return cache[(j, show)]
        return None

    card = make_card()
    ca, cb = out_t(CARD[0]), out_t(CARD[1]); ga, gb = out_t(GAP[0]), out_t(GAP[1])

    n = N if args.to is None else min(N, int(args.to * FPS))
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", str(wav), "-map", "0:v", "-map", "1:a",
           "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv",
           "-t", f"{n / FPS:.3f}", *ENC, str(dst)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    it = reader(VP, VNF, n); last = None; t0 = time.time()
    for i in range(n):
        try: img = next(it); last = img
        except StopIteration: img = last
        ts, k = src_t(i); to = i / FPS
        v = FR[i]; pr = (i - vstart[v]) / max(1, VNF[v])
        if FM[i] == "fast": z = 1.02 + 0.06 * pr
        elif FM[i] == "road": z = 1.0 + 0.03 * pr
        else: z = (1.0 if v % 2 == 0 else 1.07) + 0.025 * pr
        img = camera(img, z).convert("RGBA")
        if ca <= to < cb:
            c, pos = card_layer(card, to - ca); img.alpha_composite(c, pos)
        if ga <= to < gb:
            g, pos = gap_layer(to - ga); img.alpha_composite(g, pos)
        cap = caption(ts)
        if cap is not None: img.alpha_composite(cap)
        img = img.convert("RGB")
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
