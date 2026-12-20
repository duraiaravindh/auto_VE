"""endgame-v1 samples, round 2 (user: face too zoomed, no talking-head subtitles, nicer font, more theatre).

Talking head: whole frame (or square), no captions, over a blurred copy of itself.
Theatre: full vertical theatre view; only the screen is blurred, audience heads/hands/phones stay sharp.
Titles: flat treatments from styles.py.

python samples2.py [--frame full|square] [--style credits|poster|hero] [--audio music|real] [--name x]
"""
import argparse, math, random, subprocess, sys, json, pathlib
from PIL import Image, ImageDraw
import styles

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parents[1]
RAW = ROOT / "1_raw"
TH = RAW / "Talking head-20261216T205920Z-1-001/Talking head"
LIB = ROOT / "2_broll/library"
WORK = HERE / "work"; WORK.mkdir(exist_ok=True)
OUT = ROOT / "4_previews/endgame-v1"
W, H, FPS = 1080, 1920, 30
cuts = json.loads((HERE / "cuts.json").read_text())

MUSIC = LIB / "music_cc/Five Armies.mp3"
HIT = LIB / "sound_effects/4 SFX/cinematic-hits-2025-02-19-18-27-16-utc/Cinematic Hit 2.mp3"
WHOOSH = LIB / "sound_effects/Sound Effects/Whooshes/Cinem Wave Swoosh.wav"

CLIP = RAW / "VID_20260925_120755_534.mp4"      # vertical story save: Cap -> AVENGERS -> ENDGAME -> hands up
SS, DUR = 37.5, 11.5
EMOJI_FIX = "[e0]crop=150:160:290:1395[patch];[e1][patch]overlay=465:1395"   # cover burned-in sticker with nearby dark
# beats inside the theatre window (seconds from SS)
BEATS = [  # (t, small, big, hit)
    (3.55, "THE WHOLE HALL", "ROARED", True),     # AVENGERS appears at ~41.0
    (7.55, "THEN CAME", "ENDGAME", True),         # ENDGAME at ~45.0
    (10.2, "HANDS UP", "EVERYWHERE", False),      # hands raised ~47.8
]
REAL_WIN = (3.2, 9.2)

def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3

def alpha_mul(im, a):
    if a >= 0.999: return im
    im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * a))); return im

def put(cv, im, cx, cy, sc=1.0, a=1.0, dx=0, dy=0):
    if a <= 0.01: return
    if abs(sc - 1) > 0.005: im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.LANCZOS)
    im = alpha_mul(im, a)
    cv.alpha_composite(im, (int(cx - im.width / 2 + dx), int(cy - im.height / 2 + dy)))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frame", default="full"); ap.add_argument("--style", default="credits")
    ap.add_argument("--audio", default="music"); ap.add_argument("--name", default=None)
    o = ap.parse_args()
    name = o.name or f"r2_{o.frame}_{o.style}_{o.audio}"

    mask = WORK / "title2"
    if not (WORK / "title2_region.png").exists():
        subprocess.run([sys.executable, str(HERE / "screen_mask.py"), str(CLIP), str(SS), str(DUR), str(mask)], check=True)

    role = "m1_title"
    keep = cuts[role]["keep"]
    th_dur = sum(b - a for a, b in keep)
    total = th_dur + DUR
    T = th_dur

    # --- talking head: whole frame or square, over blurred self; no captions
    if o.frame == "full":
        fg = "scale=1080:-2"
    else:
        fg = "crop=2160:2160:(iw-2160)/2+40:0,scale=1080:1080"
    th_parts, labels = [], []
    for k, (a, b) in enumerate(keep):
        d = b - a
        th_parts.append(
            f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS,fps={FPS},hflip,split[t{k}a][t{k}b];"
            f"[t{k}a]scale=270:480:force_original_aspect_ratio=increase,crop=270:480,gblur=sigma=12,scale={W}:{H},eq=brightness=-0.04[t{k}bg];"
            f"[t{k}b]{fg}[t{k}fg];[t{k}bg][t{k}fg]overlay=(W-w)/2:(H-h)/2-40,setsar=1[tv{k}];"
            f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={d-0.04:.3f}:d=0.04[ta{k}];")
        labels.append(f"[tv{k}][ta{k}]")
    v = "".join(th_parts) + "".join(labels) + f"concat=n={len(keep)}:v=1:a=1[thv][tha];"

    # --- theatre: screen blurred, silhouettes kept
    v += (f"[1:v]trim={SS}:{SS+DUR},setpts=PTS-STARTPTS,fps={FPS},scale={W}:{H},setsar=1,split[e0][e1];{EMOJI_FIX},"
          f"format=gbrp,split=3[ma][mb][mc];[mb]gblur=sigma=60[mbl];"
          f"[mc]format=gray,lut=y='if(lt(val,22),255,0)',erosion,erosion,dilation,dilation[sil];"
          f"[3:v]format=gray[lo];[sil][lo]blend=all_expr='A*B/255':shortest=1[silL];"
          f"[2:v]format=gray[rg];[rg][silL]blend=all_expr='A*(255-B)/255':shortest=1,gblur=sigma=3,format=gbrp[mk];"
          f"[ma][mbl][mk]maskedmerge,eq=gamma=1.25,crop=800:1422:140:200,scale={W}:{H},setsar=1,format=yuv420p[mv];")
    v += "[thv]format=yuv420p[thv2];[thv2][mv]concat=n=2:v=1:a=0[base];"
    v += "[4:v]format=rgba[g];[base][g]overlay=0:0:format=auto,format=yuv420p[vout];"

    # --- audio
    mus_off = 14.0 - T
    hits = [T] + [T + t for t, _, _, h in BEATS if h]
    a = (f"[tha]apad=whole_dur={total:.3f}[voice];"
         f"[5:a]atrim={mus_off}:{mus_off+total},asetpts=PTS-STARTPTS,"
         f"volume='{{V}}':eval=frame,afade=t=in:d=0.6,afade=t=out:st={total-1.0:.2f}:d=1.0[mus];"
         f"[6:a]adelay={int((T-0.45)*1000)}|{int((T-0.45)*1000)},volume=0.6[wh];")
    hl = []
    for i, ht in enumerate(hits[1:]):
        a += f"[7:a]adelay={int(ht*1000)}|{int(ht*1000)},volume=0.8[h{i}];"; hl.append(f"[h{i}]")
    mix = "[voice][mus][wh]" + "".join(hl)
    vol = f"if(lt(t,{T-0.3:.2f}),0.10,0.55)"
    if o.audio == "real":
        ra, rb = REAL_WIN
        a += (f"[1:a]atrim={SS+ra}:{SS+rb},asetpts=PTS-STARTPTS,afade=t=in:d=0.3,afade=t=out:st={rb-ra-0.8:.2f}:d=0.8,"
              f"volume=1.0,adelay={int((T+ra)*1000)}|{int((T+ra)*1000)}[real];")
        mix += "[real]"
        vol = f"if(lt(t,{T-0.3:.2f}),0.10,if(between(t,{T+ra:.2f},{T+rb-0.4:.2f}),0.18,0.55))"
    a = a.replace("{V}", vol)
    n = mix.count("[")
    a += f"{mix}amix=inputs={n}:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[aout]"

    # --- graphics
    kicker_s, _ = styles.title(o.style, "THROWBACK  ·  ENDGAME ENCORE", "X")
    beats = [(t, *styles.title(o.style, s, b), h) for t, s, b, h in BEATS]
    rnd = random.Random(3)
    th_label_s, th_label_b = styles.title(o.style, "BEFORE DOOMSDAY", "THROWBACK")

    def frame(i):
        t = i / FPS
        cv = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        if t < T:
            # small title above the talking head (no subtitles)
            y0 = (H - (608 if o.frame == "full" else 1080)) / 2 - 40
            put(cv, th_label_s, W / 2, y0 - 150, 1.0, ease(t / 0.5))
            put(cv, th_label_b, W / 2, y0 - 70, 0.62, ease((t - 0.15) / 0.5))
        else:
            mt = t - T
            if mt < 0.12:
                cv.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(190 * (1 - mt / 0.12)))))
            put(cv, kicker_s, W / 2, 200, 0.8, ease(mt / 0.5))
            cur = [b for b in beats if mt >= b[0]]
            if cur:
                bt, sm, bg, h = cur[-1]
                lt = mt - bt
                shake = (20 if h else 6) * math.exp(-lt * 3.5)
                dx, dy = rnd.uniform(-shake, shake), rnd.uniform(-shake, shake)
                put(cv, sm, W / 2, 360, 1.0, ease(lt / 0.15))
                fit = min(1.0, 1000 / bg.width)          # long words shrink to stay inside the frame
                put(cv, bg, W / 2, 480, fit * (1.25 - 0.25 * ease(lt / 0.25)), ease(lt / 0.1), dx, dy)
        return cv

    dst = OUT / f"{name}.mp4"
    cmd = ["ffmpeg", "-v", "error", "-y",
           "-i", str(TH / f"{cuts[role]['file']}.mp4"), "-i", str(CLIP),
           "-loop", "1", "-framerate", str(FPS), "-i", str(WORK / "title2_region.png"),
           "-loop", "1", "-framerate", str(FPS), "-i", str(WORK / "title2_lower.png"),
           "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", str(MUSIC), "-i", str(WHOOSH), "-i", str(HIT),
           "-filter_complex", v + a, "-map", "[vout]", "-map", "[aout]", "-t", f"{total:.3f}",
           "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-r", str(FPS),
           "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
           "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", str(dst)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        for i in range(int(round(total * FPS))):
            p.stdin.write(frame(i).tobytes())
    except BrokenPipeError:
        pass
    p.stdin.close(); p.wait()
    if p.returncode: sys.exit(f"ffmpeg failed ({p.returncode})")
    print(f"{dst}  {total:.1f}s")

if __name__ == "__main__":
    main()
