"""endgame-v1 style samples (9:16): talking-head line with Avengers-style captions -> blurred-screen moment.

  opt1  title line ("listen to that") -> music + hit, shaking punch text, crowd meter (no theatre audio)
  opt2  time-heist line ("just watch") -> visual payoff only; shows how re-worded lines play
  opt3  same as opt1 but a 4 s burst of the REAL theatre roar under the title (copyright risk)

Graphics are drawn per frame with PIL and piped into ffmpeg as an RGBA overlay.
Talking-head takes are front-camera mirrored -> hflip.
"""
import json, math, random, subprocess, sys, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parents[1]
RAW = ROOT / "1_raw"
TH = RAW / "Talking head-20261216T205920Z-1-001/Talking head"
FONTS = ROOT / "fonts"
LIB = ROOT / "2_broll/library"
OUT = ROOT / "4_previews/endgame-v1"; OUT.mkdir(parents=True, exist_ok=True)
W, H, FPS = 1080, 1920, 30
PANEL_Y = 860          # centre of the blurred "screen" panel
cuts = json.loads((HERE / "cuts.json").read_text())

F_CAP = str(FONTS / "Syncopate-Bold.ttf")      # wide Avengers-style caps
F_KICK = str(FONTS / "Cinzel-Variable.ttf")     # end-credits serif
F_TECH = str(FONTS / "Michroma-Regular.ttf")    # meter label

MUSIC = LIB / "music_cc/Five Armies.mp3"
HIT = LIB / "sound_effects/4 SFX/cinematic-hits-2025-02-19-18-27-16-utc/Cinematic Hit 2.mp3"
WHOOSH = LIB / "sound_effects/Sound Effects/Whooshes/Cinem Wave Swoosh.wav"

# talking-head crop (after hflip): face centre ~x 1880 of 3840
TH_CROP = "hflip,crop=1215:2160:1273:0,scale=1080:1920,setsar=1"

SAMPLES = {
 "opt1": dict(role="m1_title",
              caps=[("WHEN THE *AVENGERS* TITLE CAME UP", 0), ("THE WHOLE THEATRE", 1), ("*ROARED*", 2), ("*LISTEN* TO THAT", 3)],
              clip="VID_20260925_120755_534.mp4", vertical=True, ss=40.5, dur=8.0,
              punch=[("THE WHOLE HALL", "ROARED", 0.25), ("ENDGAME", "MODE: ON", 4.6)],
              meter=True, real_audio=False),
 "opt2": dict(role="m2_timeheist",
              caps=[("THE SCENE WHERE THE TEAM", (0, 0.0, 1.5)), ("GETS READY FOR *TIME TRAVEL*", (0, 1.5, 3.1)), ("JUST *WATCH*", 1)],
              clip="VID20260926000427.mp4", vertical=False, ss=0.0, dur=7.0,
              punch=[("GOOSEBUMPS", "EVERY SEAT", 0.25), ("WE KNEW OUR", "TEAMS", 4.0)],
              meter=False, real_audio=False),
 "opt3": dict(role="m1_title",
              caps=[("WHEN THE *AVENGERS* TITLE CAME UP", 0), ("THE WHOLE THEATRE", 1), ("*ROARED*", 2), ("*LISTEN* TO THAT", 3)],
              clip="VID_20260925_120755_534.mp4", vertical=True, ss=40.5, dur=8.0,
              punch=[("THE WHOLE HALL", "ROARED", 0.25), ("ENDGAME", "MODE: ON", 4.6)],
              meter=True, real_audio=True, real_win=(0.3, 5.0)),
}

# ---------------------------------------------------------------- text rendering
_fc = {}
def font(path, size):
    k = (path, size)
    if k not in _fc:
        f = ImageFont.truetype(path, size)
        if "Cinzel" in path:
            try: f.set_variation_by_axes([800])
            except Exception: pass
        _fc[k] = f
    return _fc[k]

def gradient(h, stops):
    """vertical gradient array (h,4) from [(pos, (r,g,b)), ...]"""
    ys = np.linspace(0, 1, h)
    out = np.zeros((h, 3))
    for c in range(3):
        out[:, c] = np.interp(ys, [p for p, _ in stops], [col[c] for _, col in stops])
    return out

CHROME = [(0, (255, 255, 255)), (0.45, (214, 222, 232)), (0.52, (120, 130, 146)), (0.70, (196, 204, 214)), (1, (250, 252, 255))]
RED = [(0, (255, 120, 110)), (0.48, (226, 38, 44)), (0.55, (140, 12, 20)), (1, (230, 60, 60))]
GOLD = [(0, (255, 236, 170)), (0.5, (226, 176, 70)), (0.56, (150, 100, 30)), (1, (240, 200, 110))]

def metal_word(text, size, stops, fpath=F_CAP, track=0, stroke=3):
    f = font(fpath, size)
    # measure with tracking
    widths = [f.getbbox(ch)[2] - f.getbbox(ch)[0] if ch != " " else size * 0.45 for ch in text]
    asc, desc = f.getmetrics()
    w = int(sum(f.getlength(ch) for ch in text) + track * (len(text) - 1)) + stroke * 4 + 4
    h = asc + desc + stroke * 4
    mask = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(mask)
    x = stroke * 2
    for ch in text:
        d.text((x, stroke * 2), ch, font=f, fill=255)
        x += f.getlength(ch) + track
    # stroke = dilated mask
    edge = mask.filter(ImageFilter.MaxFilter(stroke * 2 + 1))
    g = gradient(h, stops)
    fill = np.zeros((h, w, 4), np.uint8)
    fill[..., :3] = g[:, None, :]
    fill[..., 3] = np.array(mask)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dark = Image.new("RGBA", (w, h), (12, 10, 14, 255)); dark.putalpha(edge)
    img.alpha_composite(dark)
    img.alpha_composite(Image.fromarray(fill))
    return img

def caption_block(spec, size=56, maxw=930):
    """spec like 'WHEN THE *AVENGERS* TITLE' -> RGBA block on black plate; *word* = red keyword"""
    words = spec.split()
    tiles = []
    for wd in words:
        key = wd.startswith("*")
        t = wd.strip("*")
        tiles.append(metal_word(t, size, RED if key else CHROME, track=2))
    space = int(size * 0.42)
    lines, cur, cw = [], [], 0
    for t in tiles:
        if cur and cw + space + t.width > maxw:
            lines.append(cur); cur, cw = [], 0
        cw += (space if cur else 0) + t.width; cur.append(t)
    lines.append(cur)
    lh = max(t.height for t in tiles)
    lw = [sum(t.width for t in l) + space * (len(l) - 1) for l in lines]
    padx, pady, gap = 34, 20, 6
    bw, bh = max(lw) + padx * 2, len(lines) * lh + (len(lines) - 1) * gap + pady * 2
    img = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    ImageDraw.Draw(img).rounded_rectangle([0, 0, bw - 1, bh - 1], radius=18, fill=(6, 6, 10, 225))
    # thin red rule on the left edge: Avengers accent
    ImageDraw.Draw(img).rounded_rectangle([0, 10, 6, bh - 10], radius=3, fill=(226, 38, 44, 255))
    y = pady
    for l, w_ in zip(lines, lw):
        x = (bw - w_) // 2
        for t in l:
            img.alpha_composite(t, (x, y)); x += t.width + space
        y += lh + gap
    return img

def paste_scaled(canvas, img, cx, cy, scale=1.0, alpha=1.0, dx=0, dy=0):
    if alpha <= 0.01: return
    im = img
    if abs(scale - 1) > 0.005:
        im = img.resize((max(1, int(img.width * scale)), max(1, int(img.height * scale))), Image.LANCZOS)
    if alpha < 0.999:
        a = np.array(im); a[..., 3] = (a[..., 3] * alpha).astype(np.uint8); im = Image.fromarray(a)
    canvas.alpha_composite(im, (int(cx - im.width / 2 + dx), int(cy - im.height / 2 + dy)))

def ease_out(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3

# ---------------------------------------------------------------- per-sample build
def th_timeline(role):
    """keep ranges -> list of (src_a, src_b, out_start)"""
    t, segs = 0.0, []
    for a, b in cuts[role]["keep"]:
        segs.append((a, b, t)); t += b - a
    return segs, t

def build(name, cfg):
    role = cfg["role"]
    segs, th_dur = th_timeline(role)
    md = cfg["dur"]
    total = th_dur + md
    nfr = int(round(total * FPS))
    src = TH / f"{cuts[role]['file']}.mp4"
    clip = RAW / cfg["clip"]

    # caption schedule (output time)
    sched = []
    for i, (txt, ref) in enumerate(cfg["caps"]):
        if isinstance(ref, tuple):
            k, ra, rb = ref; st = segs[k][2] + ra; en = segs[k][2] + rb
        else:
            st = segs[ref][2]; en = segs[ref][2] + (segs[ref][1] - segs[ref][0])
        sched.append([st, en, caption_block(txt)])
    for i in range(len(sched) - 1): sched[i][1] = sched[i + 1][0]   # hold until next
    sched[-1][1] = th_dur

    kicker = metal_word("THROWBACK  ·  ENCORE", 40, GOLD, F_KICK, track=6, stroke=2)
    _k = Image.new("RGBA", (kicker.width + 56, kicker.height + 22), (0, 0, 0, 0))
    ImageDraw.Draw(_k).rounded_rectangle([0, 0, _k.width - 1, _k.height - 1], radius=14, fill=(6, 6, 10, 215))
    _k.alpha_composite(kicker, (28, 11)); kicker = _k
    punches = [(metal_word(a, 66, CHROME, track=3), metal_word(b, 150 if len(b) < 8 else 104, RED, track=4, stroke=4), t0)
               for a, b, t0 in cfg["punch"]]
    meter_lbl = metal_word("CROWD METER", 30, CHROME, F_TECH, track=4, stroke=2)
    maxlbl = metal_word("MAX", 46, RED, F_CAP, track=3, stroke=3)
    rnd = random.Random(7)

    def frame(i):
        t = i / FPS
        cv = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        if t < th_dur:
            for st, en, blk in sched:
                if st <= t < en:
                    p = ease_out((t - st) / 0.16)
                    paste_scaled(cv, blk, W / 2, 1360, 1.12 - 0.12 * p, min(1, (t - st) / 0.08))
        else:
            mt = t - th_dur
            # white flash on the cut
            if mt < 0.12:
                a = int(200 * (1 - mt / 0.12)); cv.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, a)))
            paste_scaled(cv, kicker, W / 2, 380, 1.0, min(1, mt / 0.4))
            # punch text: the latest one that has started
            cur = [p for p in punches if mt >= p[2]]
            if cur:
                top, big, t0 = cur[-1]
                lt = mt - t0
                shake = 26 * math.exp(-lt * 3.2)
                dx, dy = rnd.uniform(-shake, shake), rnd.uniform(-shake, shake)
                sc = 1.35 - 0.35 * ease_out(lt / 0.22)
                paste_scaled(cv, top, W / 2, PANEL_Y - 70, 1.0, min(1, lt / 0.1), dx * 0.5, dy * 0.5)
                paste_scaled(cv, big, W / 2, PANEL_Y + 70, sc, min(1, lt / 0.08), dx, dy)
            if cfg["meter"]:
                fill = ease_out((mt - 0.2) / 2.6)
                bx, by, bw, bh, n = 140, 1420, 800, 50, 20
                paste_scaled(cv, meter_lbl, W / 2, by - 50, 1.0, min(1, mt / 0.3))
                d = ImageDraw.Draw(cv)
                d.rounded_rectangle([bx - 8, by - 8, bx + bw + 8, by + bh + 8], radius=10, fill=(6, 6, 10, 220), outline=(200, 206, 216, 255), width=2)
                seg_w = bw / n
                for s in range(int(n * fill + 0.999)):
                    k = s / (n - 1)
                    col = (int(120 + 135 * k), int(200 - 170 * k), int(220 - 190 * k), 255)
                    d.rectangle([bx + s * seg_w + 2, by, bx + (s + 1) * seg_w - 3, by + bh], fill=col)
                if fill >= 0.999 and int(mt * 5) % 2 == 0:
                    paste_scaled(cv, maxlbl, W / 2, by + bh + 60)
        return cv

    # ---- base video + audio via ffmpeg
    th_parts, th_labels = [], []
    for k, (a, b, _) in enumerate(segs):
        d = b - a
        th_parts.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS,fps={FPS},{TH_CROP}[tv{k}];"
                        f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={d-0.04:.3f}:d=0.04[ta{k}];")
        th_labels.append(f"[tv{k}][ta{k}]")
    n = len(segs)
    if cfg["vertical"]:   # 1280x2276 story save: screen sits at y~800-1500, emoji sticker below -> crop it out
        scr = "crop=1280:700:0:800"
    else:
        scr = "crop=1920:840:0:120"
    ss, md_ = cfg["ss"], md
    mom = (f"[1:v]trim={ss}:{ss+md_},setpts=PTS-STARTPTS,fps={FPS},{scr},split[s1][s2];"
           f"[s1]scale=-2:{H},crop={W}:{H},gblur=sigma=70,eq=brightness=0.02:saturation=1.4:gamma=1.25[bg];"
           f"[s2]scale={W}:-2,gblur=sigma=30,eq=saturation=1.5:contrast=1.15:gamma=1.45:brightness=0.05,"
           f"format=rgba,geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='255*min(1,min(Y,H-1-Y)/90)*min(1,min(X,W-1-X)/40)'[pn];"
           f"[bg][pn]overlay=0:{PANEL_Y}-h/2,setsar=1[mv];")
    vchain = "".join(th_parts) + mom + "".join(th_labels) + f"concat=n={n}:v=1:a=1[thv][tha];"
    vchain += "[thv][mv]concat=n=2:v=1:a=0[base];"
    # graphics overlay from stdin (input 2)
    vchain += "[2:v]format=rgba[g];[base][g]overlay=0:0:format=auto,format=yuv420p[vout];"

    # audio: voice + silence, music (Five Armies from 9 s so the swell lands on the cut), whoosh, hit
    mus_off = 14.0 - th_dur
    T = th_dur
    a = (f"[tha]apad=whole_dur={total:.3f},volume=1.0[voice];"
         f"[3:a]atrim={mus_off}:{mus_off+total},asetpts=PTS-STARTPTS,"
         f"volume='if(lt(t,{T-0.3:.2f}),0.10,0.55)':eval=frame,afade=t=in:d=0.6,afade=t=out:st={total-0.8:.2f}:d=0.8[mus];"
         f"[4:a]adelay={int((T-0.45)*1000)}|{int((T-0.45)*1000)},volume=0.7[wh];"
         f"[5:a]adelay={int(T*1000)}|{int(T*1000)},volume=0.9[hit];")
    mix = "[voice][mus][wh][hit]"
    nmix = 4
    if cfg["real_audio"]:
        ra, rb = cfg["real_win"]
        a += (f"[1:a]atrim={ss+ra}:{ss+rb},asetpts=PTS-STARTPTS,afade=t=in:d=0.25,afade=t=out:st={rb-ra-0.6:.2f}:d=0.6,"
              f"volume=0.9,adelay={int((T+ra)*1000)}|{int((T+ra)*1000)}[real];")
        mix += "[real]"; nmix += 1
        # duck music under the real roar
        a = a.replace(f"volume='if(lt(t,{T-0.3:.2f}),0.10,0.55)'",
                      f"volume='if(lt(t,{T-0.3:.2f}),0.10,if(lt(t,{T+rb-0.3:.2f}),0.22,0.55))'")
    a += f"{mix}amix=inputs={nmix}:normalize=0:duration=first,alimiter=limit=0.79[aout]"

    dst = OUT / f"sample_{name}.mp4"
    cmd = ["ffmpeg", "-v", "error", "-y",
           "-i", str(src), "-i", str(clip),
           "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", str(MUSIC), "-i", str(WHOOSH), "-i", str(HIT),
           "-filter_complex", vchain + a, "-map", "[vout]", "-map", "[aout]", "-t", f"{total:.3f}",
           "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-r", str(FPS),
           "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
           "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(dst)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(nfr):
        p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait()
    if p.returncode: sys.exit(f"ffmpeg failed for {name}")
    print(f"{dst}  {total:.1f}s")

if __name__ == "__main__":
    for nm in (sys.argv[1:] or SAMPLES):
        build(nm, SAMPLES[nm])
