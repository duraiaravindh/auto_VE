"""endgame-v1: Avengers Endgame encore throwback. User chose option B: real theatre picture + real sound.

python build.py reel      -> 1080x1920 Reel
python build.py youtube   -> 1920x1080 YouTube video
python build.py reel --only 3   (re-render one segment, then re-join)

Each segment is rendered to work/<fmt>/NN.mp4 (video + mixed audio), then joined and loudness-normalised.
Talking-head horizontal takes are front-camera mirrored (hflip); the vertical ones are not.
No subtitles on the talking head (user). Titles: styles.py 'credits' (Cinzel, ENDGAME-title feel).
"""
import argparse, json, math, random, subprocess, sys, pathlib
from PIL import Image
import styles

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parents[1]
RAW = ROOT / "1_raw"
TH = RAW / "Talking head-20261216T205920Z-1-001/Talking head"
LIB = ROOT / "2_broll/library"
MUSIC = LIB / "music_cc/Five Armies.mp3"
WHOOSH = LIB / "sound_effects/Sound Effects/Whooshes/Cinem Wave Swoosh.wav"
FPS = 30
STYLE = "credits"
cuts = json.loads((HERE / "cuts.json").read_text())

# ------------------------------------------------------------------ theatre moments
# vertical story saves (Reel) and their 1080p horizontal originals (YouTube) are the same recordings, same timing
MOMENTS = {
 1: dict(label=("MOMENT 01", "THE TITLE DROP"), line="m1_title",
         v="VID_20260925_120755_534.mp4", h=None, sticker=(509, 1432, 573, 1514),
         wins=[(39.5, 49.5)],
         beats=[(1.5, "THE WHOLE HALL", "ROARED"), (8.0, "HANDS UP", "EVERYWHERE")]),
 2: dict(label=("MOMENT 02", "THE TIME HEIST"), line="m2_timeheist",
         v="VID_20260925_121008_347.mp4", h="VID20260926000427.mp4", sticker=None,
         wins=[(13.0, 22.5)],
         beats=[(2.0, "YOU KNOW", "YOUR TEAMS"), (6.0, "THE TIME HEIST", "BEGINS")]),
 3: dict(label=("MOMENT 03", "VS THANOS"), line="m3_thanos",
         v="VID_20260925_212415_998.mp4", h=None, sticker=None,
         wins=[(15.5, 29.5)],
         beats=[(2.5, "MJOLNIR", "MOVED"), (11.3, "CAP IS", "WORTHY")]),
 4: dict(label=("MOMENT 04", "ON YOUR LEFT"), line="m4_portal",
         v="VID_20260925_212434_375.mp4", h="VID20260926013138.mp4", sticker=None,
         wins=[(41.5, 56.5)],
         beats=[(1.6, "ON YOUR", "LEFT"), (5.6, "THE PORTALS", "OPENED")]),
 5: dict(label=("MOMENT 05", "THE SIGNATURES"), line="m5_signatures",
         v="VID_20260925_212424_829.mp4", h="VID20260926020854.mp4", sticker=(500, 1515, 581, 1592),
         wins=[(37.0, 43.5), (49.5, 56.0)],
         beats=[(0.6, "FOR", "CAP"), (7.0, "FOR", "TONY"), (10.8, "LOVE YOU", "3000")]),
}

def plan(fmt):
    """ordered segment list"""
    segs = []
    if fmt == "reel":
        segs.append(dict(kind="th", role="intro_v", top=("BEFORE DOOMSDAY", "THROWBACK"), mus=0.0))
    else:
        segs.append(dict(kind="th", role="doomsday_line", top=None, mus=0.0))
        segs.append(dict(kind="th", role="intro_h", top=("BEFORE DOOMSDAY", "THROWBACK"), mus=3.0))
    mus = 14.0
    for k in sorted(MOMENTS):
        m = MOMENTS[k]
        segs.append(dict(kind="th", role=m["line"], top=m["label"], mus=mus)); mus += 12
        segs.append(dict(kind="theatre", moment=k))
    segs.append(dict(kind="th", role="end_v" if fmt == "reel" else "end_h", top=("SEE YOU AT", "DOOMSDAY"), mus=141.0, end=True))
    return segs

# ------------------------------------------------------------------ graphics helpers
def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3

def put(cv, im, cx, cy, sc=1.0, a=1.0, dx=0, dy=0):
    if a <= 0.01: return
    if abs(sc - 1) > 0.005: im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.LANCZOS)
    if a < 0.999:
        im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * a)))
    cv.alpha_composite(im, (int(cx - im.width / 2 + dx), int(cy - im.height / 2 + dy)))

def run_with_overlay(cmd, W, H, n, frame):
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        for i in range(n): p.stdin.write(frame(i).tobytes())
    except BrokenPipeError: pass
    p.stdin.close(); p.wait()
    if p.returncode: sys.exit(f"ffmpeg failed ({p.returncode})")

ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS),
       "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
       "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]

# ------------------------------------------------------------------ talking-head segment
def th_segment(seg, fmt, W, H, dst):
    role = seg["role"]; c = cuts[role]
    src = TH / f"{c['file']}.mp4"
    keep = c["keep"]; dur = sum(b - a for a, b in keep)
    vertical_take = role.endswith("_v")
    if fmt == "reel":
        if vertical_take:   # also front-camera mirrored (shirt reads backwards at full size)
            body = f"hflip,scale={W}:{H},setsar=1"
            box_h = H
        else:   # square crop of the (mirrored) horizontal take over a blurred copy
            body = (f"hflip,split[x][y];[x]scale=270:480:force_original_aspect_ratio=increase,crop=270:480,gblur=sigma=12,"
                    f"scale={W}:{H},eq=brightness=-0.04[bg];[y]crop=2160:2160:(iw-2160)/2+40:0,scale=1080:1080[fg];"
                    f"[bg][fg]overlay=(W-w)/2:(H-h)/2+60,setsar=1")
            box_h = 1080
    else:
        body = f"hflip,scale={W}:{H},setsar=1"; box_h = H
    parts, lab = [], []
    for k, (a, b) in enumerate(keep):
        d = b - a
        parts.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS,fps={FPS},{body}[v{k}];"
                     f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={d-0.04:.3f}:d=0.04[a{k}];")
        lab.append(f"[v{k}][a{k}]")
    fc = "".join(parts) + "".join(lab) + f"concat=n={len(keep)}:v=1:a=1[bv][va];"
    fc += "[2:v]format=rgba[g];[bv][g]overlay=0:0:format=auto,format=yuv420p[vout];"
    mvol = 0.09 if not seg.get("end") else 0.16
    fc += (f"[va]loudnorm=I=-16:TP=-2:LRA=9,aresample=48000[vo];"
           f"[1:a]atrim={seg['mus']}:{seg['mus']+dur},asetpts=PTS-STARTPTS,volume={mvol},"
           f"afade=t=in:d=0.4,afade=t=out:st={max(0, dur-0.5):.2f}:d=0.5,aresample=48000[mu];"
           f"[vo][mu]amix=inputs=2:normalize=0:duration=first[aout]")

    top = seg.get("top")
    s_img, b_img = styles.title(STYLE, *top) if top else (None, None)
    plate = None
    if s_img is not None and (vertical_take or fmt == "youtube"):
        # over the busy poster wall the titles need a solid dark plate (memory: caption contrast)
        from PIL import ImageDraw
        bw = int(max(s_img.width, b_img.width * (0.62 if fmt == "reel" else 0.5))) + 30
        plate = Image.new("RGBA", (bw, 210 if fmt == "reel" else 170), (0, 0, 0, 0))
        ImageDraw.Draw(plate).rounded_rectangle([0, 0, plate.width - 1, plate.height - 1], radius=22, fill=(8, 8, 12, 205))
    if fmt == "reel":
        ys, yb = (200, 315) if vertical_take else (250, 365)
        bsc = 0.62
    else:
        ys, yb = 90, 175; bsc = 0.5
    # 16:9: the face is centred, so labels go in the top-left corner (memory: captions off faces)
    cx = W / 2 if fmt == "reel" else 60 + (plate.width / 2 if plate is not None else 300)
    def frame(i):
        t = i / FPS
        cv = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        if s_img is not None:
            t0 = 0.8 if seg.get("end") else 0.0
            out = 1.0
            if fmt == "youtube" and not seg.get("end") and role != "intro_h":
                out = 1 - ease((t - 2.6) / 0.4)          # 16:9: label shows briefly
            a = ease((t - t0) / 0.45) * out
            if plate is not None:
                put(cv, plate, cx, (ys + yb) / 2 + 5, 1.0, a)
            put(cv, s_img, cx, ys, 1.0 if fmt == "reel" else 0.8, a)
            put(cv, b_img, cx, yb, bsc, ease((t - t0 - 0.12) / 0.45) * out)
        return cv
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", str(src), "-i", str(MUSIC),
           "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-filter_complex", fc, "-map", "[vout]", "-map", "[aout]", "-t", f"{dur:.3f}", *ENC, str(dst)]
    run_with_overlay(cmd, W, H, int(round(dur * FPS)), frame)
    return dur

# ------------------------------------------------------------------ theatre segment
def theatre_segment(seg, fmt, W, H, dst):
    m = MOMENTS[seg["moment"]]
    use_v = fmt == "reel" or m["h"] is None
    clip = RAW / (m["v"] if use_v else m["h"])
    if fmt == "reel":
        # story save scaled to 1080x1920, sticker patched with nearby dark, zoom 1.2 on screen + audience
        pre = f"scale={W}:{H},setsar=1"
        if m["sticker"]:
            x0, y0, x1, y1 = m["sticker"]; pw, ph = x1 - x0 + 60, y1 - y0 + 60
            pre += f",split[p0][p1];[p0]crop={pw}:{ph}:{x0-30-220}:{y0-30}[pt];[p1][pt]overlay={x0-30}:{y0-30}"
        pre += f",crop=900:1600:90:260,scale={W}:{H},setsar=1"
    else:
        if use_v:   # vertical-only moment in 16:9: crop the screen band of the story save
            pre = f"scale=1080:1920,crop=1080:608:0:690,scale={W}:{H},setsar=1"
        else:
            pre = f"scale={W}:{H},setsar=1"
    parts, lab, total = [], [], 0.0
    for k, (a, b) in enumerate(m["wins"]):
        d = b - a; total += d
        parts.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS,fps={FPS},{pre.replace('[p', f'[p{k}_').replace('[pt]', f'[pt{k}]')}[v{k}];"
                     f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.08,afade=t=out:st={d-0.25:.3f}:d=0.25[a{k}];")
        lab.append(f"[v{k}][a{k}]")
    fc = "".join(parts) + "".join(lab) + f"concat=n={len(m['wins'])}:v=1:a=1[bv][ta];"
    fc += "[2:v]format=rgba[g];[bv][g]overlay=0:0:format=auto,format=yuv420p[vout];"
    fc += (f"[ta]loudnorm=I=-15:TP=-2:LRA=12,aresample=48000[tn];"
           f"[1:a]volume=0.55,aresample=48000[wh];[tn][wh]amix=inputs=2:normalize=0:duration=first[aout]")

    beats = [(t, *styles.title(STYLE, s, b)) for t, s, b in m["beats"]]
    kicker, _ = styles.title(STYLE, "THROWBACK  ·  ENDGAME ENCORE", "X")
    rnd = random.Random(seg["moment"])
    if fmt == "reel":
        yk, ys, yb, bsc, maxw = 120, 330, 450, 1.0, 1000
    else:
        yk, ys, yb, bsc, maxw = 60, 150, 250, 0.8, 1400
    cut_t = m["wins"][0][1] - m["wins"][0][0] if len(m["wins"]) > 1 else None
    def frame(i):
        t = i / FPS
        cv = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for ft in [0.0] + ([cut_t] if cut_t else []):
            if 0 <= t - ft < 0.13:
                cv.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(180 * (1 - (t - ft) / 0.13)))))
        if fmt == "reel":
            put(cv, kicker, W / 2, yk, 0.8, ease(t / 0.5))
        cur = [b for b in beats if t >= b[0]]
        if cur:
            bt, sm, bg = cur[-1]
            lt = t - bt
            # 16:9: titles leave after 3 s so the screen stays clear
            a_out = 1 - ease((lt - 3.0) / 0.4) if fmt == "youtube" else 1.0
            shake = 18 * math.exp(-lt * 3.5)
            dx, dy = rnd.uniform(-shake, shake), rnd.uniform(-shake, shake)
            fit = min(1.0, maxw / (bg.width * bsc))
            put(cv, sm, W / 2, ys, 0.9 if fmt == "youtube" else 1.0, ease(lt / 0.15) * a_out)
            put(cv, bg, W / 2, yb, bsc * fit * (1.25 - 0.25 * ease(lt / 0.25)), ease(lt / 0.1) * a_out, dx, dy)
        return cv
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", str(clip), "-i", str(WHOOSH),
           "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-filter_complex", fc, "-map", "[vout]", "-map", "[aout]", "-t", f"{total:.3f}", *ENC, str(dst)]
    run_with_overlay(cmd, W, H, int(round(total * FPS)), frame)
    return total

# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("fmt", choices=["reel", "youtube"])
    ap.add_argument("--only", type=int, nargs="*"); ap.add_argument("--out", default=None)
    o = ap.parse_args()
    W, H = (1080, 1920) if o.fmt == "reel" else (1920, 1080)
    work = HERE / "work" / o.fmt; work.mkdir(parents=True, exist_ok=True)
    segs = plan(o.fmt)
    files = []
    for i, seg in enumerate(segs):
        dst = work / f"{i:02d}.mp4"; files.append(dst)
        if o.only is not None and i not in o.only and dst.exists(): continue
        d = (th_segment if seg["kind"] == "th" else theatre_segment)(seg, o.fmt, W, H, dst)
        print(f"  {i:02d} {seg['kind']:7s} {seg.get('role', seg.get('moment'))!s:14s} {d:5.1f}s", flush=True)
    lst = work / "list.txt"
    lst.write_text("".join(f"file '{f.as_posix()}'\n" for f in files))
    out = pathlib.Path(o.out) if o.out else ROOT / "4_previews/endgame-v1" / f"endgame_{o.fmt}_preview.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-2:LRA=11,aresample=48000",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)], check=True)
    print(out)

if __name__ == "__main__":
    main()
