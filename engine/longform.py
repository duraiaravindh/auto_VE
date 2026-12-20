"""Long-form (16:9 YouTube) editor: cuts straight from the source files with FFmpeg, no per-frame images.

Run from the AI Video Editor folder:
  python engine/longform.py <edit.json> [steps...] [--draft SECONDS]
Steps (default all): video audio gfx final. --draft renders only the first SECONDS at 960x540 for a quick look.

edit.json
  name, work, out, fps (30)
  sources: {key: file}
  size:    output [w, h] (default 1920x1080; 1080x1920 for vertical Reels)
  angles:  {key: {cam: [x, y, w]}}  crops in source pixels with the output's shape (h = w * H/W); "wide" = [0, 0, 1920].
           [x, y, w, h] gives the height explicitly. A cam named "a+b" stacks angle a over angle b (each fills half
           the output height; give both with an explicit h of w * H/2/W), e.g. two people in a vertical Reel.
  grade:   ffmpeg filter string applied to every shot (light, never darkening)
  clips:   play order. Each is one of
           {"id", "src", "in", "out", "cams": [[src_time, cam] or [src_time, cam, "push", to_cam]...]}   a normal stretch
           {"id", "src", "in", "out", "cam", "speed": 0.5}    slow-motion replay (motion-interpolated, voice pitched down)
           {"id", "src", "in", "out", "cam", "speed": 6}      time-lapse (muted)
           {"id", "src", "at", "freeze": secs, "cam", "to": cam2}   held frame with a slow push from cam to cam2
           {"id", "card": secs}                               black card under a full-screen graphic
           any normal clip may add "j": secs (J-cut: its sound starts that long before its picture, over the previous
           shot) or "mute": true (picture only, e.g. a montage under music)
  gfx:     [{"kind", "at": anchor, "dur", "p": {...}}]          rendered by remotion/src/LunchGfx.tsx
  sfx:     [{"file", "at": anchor, "db"}]
  sub_style: optional full ASS "Style: Sub,..." line (e.g. bigger text on black plates for Instagram)
  music:   [{"file", "from", "start": anchor, "end": anchor, "rel"}]   rel = dB against the speech level
  duck:    how far music dips under speech (0..1); a music cue may set its own "duck"
  boost:   [{"start": anchor, "dur" or "end", "db"}] stretches of the room sound lifted a few dB (big laughs)
  bleep:   [{"start": anchor, "end": anchor, "hz", "db"}] private words: the voice is muted there and a tone plays
           instead (default 1000 Hz, set against the speech level)
  anchor:  ["src", source_seconds] (first normal clip holding that moment) or {"clip": id, "t": seconds into it}
  subs:    [{"src", "s", "e", "who", "text"}] subtitle lines in source time; each shows wherever its stretch is kept
           (step "subs" writes <out>.srt for YouTube and an .ass that "final" burns in at the bottom)
"""
import hashlib
import json
import os
import subprocess
import sys
import wave

import numpy as np

sys.path.insert(0, "engine")
from analyze_references import FF

SR = 48000
args = [a for a in sys.argv[1:] if a != "--reuse"]
DRAFT = SAMPLE = None  # --draft N: first N seconds at half size; --sample N: first N seconds at full quality
for flag in ("--draft", "--sample"):
    if flag in args:
        i = args.index(flag)
        if flag == "--draft":
            DRAFT = float(args[i + 1])
        else:
            SAMPLE = float(args[i + 1])
        del args[i:i + 2]
LIMIT = DRAFT or SAMPLE
TAG = "_draft" if DRAFT else "_sample" if SAMPLE else ""
E = json.load(open(args[0], encoding="utf-8"))
STEPS = args[1:] or ["video", "audio", "gfx", "subs", "final"]
FPS = E.get("fps", 30)
W, H = tuple(E.get("size", (1920, 1080)))  # output size (e.g. 2560x1440 for YouTube, 1080x1920 for a Reel)
if DRAFT:
    W, H = W // 2 // 2 * 2, H // 2 // 2 * 2
WORK = E["work"]
TMP = f"{WORK}/{E['name']}{TAG}"
os.makedirs(TMP, exist_ok=True)


def fr(t):
    return int(round(t * FPS))


# ---------- timeline ----------
def clip_frames(c):
    if "insert" in c:
        return fr(c["dur"])
    if "card" in c:
        return fr(c["card"])
    if "freeze" in c:
        return fr(c["freeze"])
    n = fr(c["out"]) - fr(c["in"])
    return int(round(n / c.get("speed", 1)))


CLIPS = E["clips"]
STARTS = np.cumsum([0] + [clip_frames(c) for c in CLIPS]).tolist()
TOTAL = STARTS[-1]
if LIMIT:
    TOTAL = min(TOTAL, fr(LIMIT))
BY_ID = {c["id"]: i for i, c in enumerate(CLIPS)}
if len(BY_ID) != len(CLIPS):  # an anchor on a repeated id lands on the last clip with it (graphics/sounds in the wrong chapter)
    _seen = [c["id"] for c in CLIPS]
    raise SystemExit(f"repeated clip ids: {sorted({x for x in _seen if _seen.count(x) > 1})}")


def at(anchor):
    """Output seconds for an anchor."""
    if isinstance(anchor, dict):
        i = BY_ID[anchor["clip"]]
        return STARTS[i] / FPS + anchor.get("t", 0)
    src, t = anchor
    for c, s in zip(CLIPS, STARTS):
        if c.get("src") == src and "in" in c and c.get("speed", 1) == 1 and c["in"] - 0.02 <= t <= c["out"] + 0.02:
            return s / FPS + (fr(t) - fr(c["in"])) / FPS
    # a moment inside a pause that tightening removed: the next kept moment of the same source within 3 s
    near = [(c["in"], s) for c, s in zip(CLIPS, STARTS) if c.get("src") == src and "in" in c and c.get("speed", 1) == 1 and 0 < c["in"] - t <= 3.0]
    if near:
        return min(near)[1] / FPS
    raise SystemExit(f"anchor {anchor} is not inside any kept clip")


def crop_for(src, cam):
    box = E["angles"][src][cam] if cam in E["angles"][src] else E["angles"]["*"][cam]
    x, y, w = box[:3]
    h = round((box[3] if len(box) > 3 else w * H / W) / 2) * 2
    w = round(w / 2) * 2
    return int(x), int(y), int(w), int(h)


_SW = {}


def src_width(src):
    """Pixel width of a source (angles are given in that source's own pixels)."""
    if src not in _SW:
        r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width", "-of", "csv=p=0", E["sources"][src]],
                           capture_output=True, text=True).stdout.strip().split(",")[0]
        _SW[src] = int(r.split(",")[0] or 1920)  # a .mov with side data prints "1920,"
    return _SW[src]


def vf_crop(src, cam):
    if "+" in cam:  # stacked: top angle over bottom angle, each W x H/2
        top, bot = cam.split("+", 1)
        h2 = H // 2
        (x0, y0, w0, hh0), (x1, y1, w1, hh1) = crop_for(src, top), crop_for(src, bot)
        return (f"split[sa][sb];[sa]crop={w0}:{hh0}:{x0}:{y0},scale={W}:{h2}:flags=lanczos[st];"
                f"[sb]crop={w1}:{hh1}:{x1}:{y1},scale={W}:{H - h2}:flags=lanczos[sbt];[st][sbt]vstack")
    x, y, w, h = crop_for(src, cam)
    sharpen = ",unsharp=5:5:0.55:5:5:0" if w < W * 0.8 else ""  # only crops that get upscaled need a touch more detail
    return f"crop={w}:{h}:{x}:{y},scale={W}:{H}:flags=lanczos{sharpen}"


def vf_push(src, cam, cam2, n):
    """Smooth eased move from one crop to another over n frames. The source is upscaled 2x first so zoompan's
    whole-pixel positions stay fine enough not to judder."""
    x0, y0, w0, h0 = crop_for(src, cam)
    x1, y1, w1, h1 = crop_for(src, cam2)
    k = f"(on/{max(n - 1, 1)})"
    e = f"(3*{k}*{k}-2*{k}*{k}*{k})"  # ease in-out
    w = f"({w0}+({w1}-{w0})*{e})"
    m = 3840 / src_width(src)  # work on a 3840-wide picture: 1080p sources are upscaled 2x, 4K sources stay as they are
    sharpen = ",unsharp=5:5:0.55:5:5:0" if min(w0, w1) * m / 2 < W * 0.8 else ""
    return (f"scale=3840:2160:flags=bicubic,zoompan=z='3840/({m}*{w})':x='{m}*({x0}+({x1}-{x0})*{e})':y='{m}*({y0}+({y1}-{y0})*{e})'"
            f":d=1:s={W}x{H}:fps={FPS}{sharpen}")


GRADE = E.get("grade", "")
REUSE = "--reuse" in sys.argv  # keep segments already rendered at the right length
LEAN = bool(os.environ.get("LEAN"))  # low disk space: see video() and final()


def _frames(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0",
                        path], capture_output=True, text=True).stdout.strip().split(",")[0]
    return int(r) if r.isdigit() else -1


FIXTS = set(E.get("fix_ts", []))  # sources whose decode timestamps are broken (phone recordings with bunched DTS)


def enc(out, extra_in, vf, n, audio=False, grade=True, key=None):
    """One segment of exactly n frames. tpad clones the last frame a little, so a source with a tiny timing gap can
    never leave the segment short (which would shift every later shot against the sound).
    For a fix_ts source the decode times are ignored, frames pass through in their real order and are renumbered to
    an exact frame rate; forcing a constant rate on its bunched timestamps freezes most frames."""
    # --reuse keeps a segment only when it was made by the same command (a .sig file beside it); a segment from before
    # .sig files existed is kept when its frame count matches
    sig = hashlib.sha1(json.dumps([extra_in, vf, n, grade, key, GRADE]).encode()).hexdigest()
    if REUSE and os.path.exists(out) and _frames(out) == n:
        old = open(out + ".sig").read().strip() if os.path.exists(out + ".sig") else sig
        if old == sig:
            return
    rate = ["-r", str(FPS)]
    if key in FIXTS:
        extra_in = ["-fflags", "+igndts"] + extra_in
        vf = f"setpts=N/{FPS}/TB,{vf}"
        rate = ["-fps_mode", "passthrough"]
    if LEAN:  # little free memory: fewer decode/filter/encode threads and a short x264 lookahead
        extra_in = ["-threads", "3", "-filter_threads", "2"] + extra_in
    cmd = [FF, "-v", "error", "-y"] + extra_in + ["-vf", f"{vf}{',' + GRADE if GRADE and grade else ''},tpad=stop_mode=clone:stop=6,format=yuv420p,setsar=1", "-frames:v", str(n)] + rate + [
                                                   "-an", "-c:v", "libx264"] + (["-threads", "4", "-x264-params", "rc-lookahead=12"] if LEAN else []) + ["-crf", os.environ.get("CRF", "13") if not DRAFT else "23", "-preset", "medium" if not DRAFT else "ultrafast",
                                                   "-g", str(FPS * 2), "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", out]
    subprocess.run(cmd, check=True)
    with open(out + ".sig", "w") as f:
        f.write(sig)


def video():
    segs, done = [], 0
    for ci, (c, s) in enumerate(zip(CLIPS, STARTS)):
        if s >= TOTAL:
            break
        n_clip = min(clip_frames(c), TOTAL - s)
        base = f"{TMP}/v{ci:03d}"
        if "insert" in c:  # a finished clip (e.g. the series intro): fitted to the frame, not graded, keeps its own sound
            out = f"{base}.mp4"
            # converted to HD (bt709) colour like the footage: a clip tagged differently (an SD/sRGB-tagged intro) makes
            # the final assembly rebuild its filters mid-stream, which restarts the frame counter and drops frames
            enc(out, ["-i", c["insert"]], f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=decrease:flags=lanczos:out_color_matrix=bt709:out_range=tv,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2",
                n_clip, grade=False)
            segs.append(out)
            continue
        if "card" in c:
            out = f"{base}.mp4"
            subprocess.run([FF, "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=0x101010:s={W}x{H}:r={FPS}", "-frames:v", str(n_clip), "-pix_fmt", "yuv420p",
                            "-c:v", "libx264", "-crf", "15", "-preset", "veryfast", out], check=True)
            segs.append(out)
            continue
        src = E["sources"][c["src"]]
        if "freeze" in c:
            out = f"{base}.mp4"
            vf = vf_push(c["src"], c["cam"], c.get("to", c["cam"]), n_clip) if c.get("to") else vf_crop(c["src"], c["cam"])
            enc(out, ["-ss", f"{c['at']:.3f}", "-i", src], f"select='eq(n\\,0)',loop=loop={n_clip}:size=1:start=0,setpts=N/{FPS}/TB,{vf}", n_clip)
            segs.append(out)
            continue
        sp = c.get("speed", 1)
        if sp != 1:
            out = f"{base}.mp4"
            if sp < 1:
                vf = f"{vf_crop(c['src'], c['cam'])},setpts=PTS/{sp},minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none"
            else:
                vf = f"{vf_crop(c['src'], c['cam'])},setpts=PTS/{sp},fps={FPS}"
            enc(out, ["-ss", f"{c['in']:.3f}", "-t", f"{c['out'] - c['in'] + 0.2:.3f}", "-i", src], vf, n_clip, key=c["src"])
            segs.append(out)
            continue
        cams = c.get("cams") or [[c["in"], c.get("cam", "wide")]]
        f0 = fr(c["in"])
        for k, cam in enumerate(cams):
            a = 0 if k == 0 else max(fr(cam[0]), f0) - f0  # the first shot always starts on the clip's first frame
            b = (fr(cams[k + 1][0]) - f0) if k + 1 < len(cams) else fr(c["out"]) - f0
            b = min(b, n_clip)
            if b <= a:
                continue
            out = f"{base}_{k:02d}.mp4"
            # "cam@t" is a cutaway: that framing from source second t, while the clip's own sound carries on
            name, _, alt = cam[1].partition("@")
            # "other:cam@t" is a cutaway to another source (e.g. B-roll of a poster wall) while this clip's sound
            # carries on; a push may follow it to "other:cam2"
            ksrc, kfile = c["src"], src
            if ":" in name:
                ksrc, name = name.split(":", 1)
                kfile = E["sources"][ksrc]
            name2 = cam[3].partition("@")[0].split(":")[-1] if len(cam) > 3 else None
            vf = vf_push(ksrc, name, name2, b - a) if name2 and cam[2] == "push" else vf_crop(ksrc, name)
            if c.get("vf"):  # a per-clip filter, e.g. lifting a dark stretch: "eq=gamma=1.5"
                vf += "," + c["vf"]
            enc(out, ["-ss", f"{float(alt) if alt else (f0 + a) / FPS:.3f}", "-i", kfile], vf, b - a, key=ksrc)
            segs.append(out)
        done += 1
    with open(f"{TMP}/list.txt", "w") as f:
        for s in segs:
            f.write(f"file '{os.path.basename(s)}'\n")
    if LEAN:  # low disk: no joined copy; "final" reads the segments themselves and deletes each one once it is used
        print("video", sum(_frames(s) for s in segs), "frames in", len(segs), "segments (want", TOTAL, ")")
        return
    subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{TMP}/list.txt", "-c", "copy", f"{TMP}/video.mp4"], check=True)
    n = int(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0",
                            f"{TMP}/video.mp4"], capture_output=True, text=True).stdout.strip().split(",")[0])
    print("video", n, "frames (want", TOTAL, ")")


# ---------- audio ----------
def src_wav(key):
    # "audio": {key: file} replaces a source's own sound, e.g. a voice-cleaned copy (engine/clean_voice.py) of the same length
    alt = E.get("audio", {}).get(key)
    p = f"{WORK}/audio_{key}{'_alt' if alt else ''}.wav"
    if not os.path.exists(p) or (alt and os.path.getmtime(p) < os.path.getmtime(alt)):
        subprocess.run([FF, "-v", "error", "-y", "-i", alt or E["sources"][key], "-vn", "-ac", "2", "-ar", str(SR), p], check=True)
    with wave.open(p) as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32) / 32768


def load(path, start=0.0, dur=None, mono=False):
    cmd = [FF, "-v", "error", "-ss", str(start), "-i", path] + (["-t", str(dur)] if dur else []) + ["-ac", "1" if mono else "2", "-ar", str(SR), "-f", "f32le", "-"]
    x = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32)
    return x if mono else x.reshape(-1, 2)


def db(x):
    return 10 ** (x / 20)


def bleeps(n, vrms):
    """(o0, o1, gain curve, tone) for each "bleep": the voice gain over the word (0 with 8 ms ramps) and the tone."""
    out = []
    for b in E.get("bleep", []):
        s0, s1 = at(b["start"]), at(b["end"])
        o0, o1 = max(0, int(s0 * SR)), min(n, int(s1 * SR))
        if o1 - o0 < int(0.05 * SR):
            continue
        L, r = o1 - o0, int(0.008 * SR)
        g = np.zeros(L, np.float32)
        g[:r], g[-r:] = np.linspace(1, 0, r), np.linspace(0, 1, r)
        t = np.arange(L) / SR
        tone = np.sin(2 * np.pi * b.get("hz", 1000) * t).astype(np.float32) * vrms * 1.41 * db(b.get("db", -3))
        tone[:r] *= np.linspace(0, 1, r)
        tone[-r:] *= np.linspace(1, 0, r)
        out.append((o0, o1, g, tone))
    return out


def audio():
    if LEAN:
        return audio_lean()
    n = int(TOTAL / FPS * SR)
    voice = np.zeros((n, 2), np.float32)
    cache = {}
    for c, s in zip(CLIPS, STARTS):
        if s >= TOTAL or "card" in c or "freeze" in c or "insert" in c:
            continue
        sp = c.get("speed", 1)
        if sp > 1 or c.get("mute"):
            continue  # time-lapses and montage shots play under music only (their source may have no sound at all)
        if c["src"] not in cache:
            cache[c["src"]] = src_wav(c["src"])
        a = cache[c["src"]]
        o = int(s / FPS * SR)
        j = c.get("j", 0) if sp == 1 else 0
        lead = min(int(j * SR), o, int(fr(c["in"]) / FPS * SR))  # J-cut: this clip's sound starts early
        seg = a[int(fr(c["in"]) / FPS * SR) - lead:int(fr(c["out"]) / FPS * SR)].copy()
        if sp < 1:  # replay: stretched by resampling, so the voice drops in pitch (the classic slow-mo sound)
            m = int(len(seg) / sp)
            idx = np.linspace(0, len(seg) - 1, m)
            seg = np.stack([np.interp(idx, np.arange(len(seg)), seg[:, ch]) for ch in (0, 1)], 1).astype(np.float32)
        if sp < 1:
            lead = 0
        o -= lead if sp == 1 else 0
        L = min(len(seg), n - o, int(clip_frames(c) / FPS * SR) + (lead if sp == 1 else 0))
        seg = seg[:L]
        f = max(min(int(0.012 * SR), L // 2), min(lead, L // 2))  # a J-cut fades in over its lead
        seg[:f] *= np.linspace(0, 1, f)[:, None]
        if lead:  # ...while the outgoing shot's sound fades out under it
            voice[o:o + lead] *= np.linspace(1, 0, lead)[:, None]
        g = min(int(c.get("afade_out", 0.012) * SR), L // 2)  # a clip that ends inside laughter fades it out gently
        seg[L - g:] *= np.linspace(1, 0, g)[:, None]
        if c.get("afade_in"):
            h = min(int(c["afade_in"] * SR), L // 2)
            seg[:h] *= np.linspace(0, 1, h)[:, None]
        voice[o:o + L] += seg
    raw = f"{TMP}/voice_raw.wav"
    with wave.open(raw, "wb") as w:
        w.setnchannels(2), w.setsampwidth(2), w.setframerate(SR)
        w.writeframes((np.clip(voice, -1, 1) * 32767).astype(np.int16).tobytes())
    # gentle levelling: far voices come up at most 2x (+6 dB) and slowly, a light 2:1 compressor rounds off the
    # loudest moments, and a limiter only catches stray peaks. Laughter keeps its natural rise and fall.
    lev = f"{TMP}/voice.wav"
    subprocess.run([FF, "-v", "error", "-y", "-i", raw, "-af", E.get("voice_fx", "highpass=f=70,speechnorm=e=2:c=2:r=0.00003:l=1,"
                    "acompressor=threshold=-18dB:ratio=2:attack=15:release=250:makeup=1,alimiter=limit=0.94:attack=2:release=50"),
                    "-ar", str(SR), lev], check=True)
    with wave.open(lev) as w:
        v = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32) / 32768
    v = np.pad(v, ((0, max(0, n - len(v))), (0, 0)))[:n]
    speech = v[np.abs(v).max(1) > 0.02]
    vrms = np.sqrt(np.mean(speech ** 2)) if len(speech) else 0.1
    env = np.convolve(np.abs(v[:, 0]), np.ones(4800) / 4800, mode="same")
    under = np.clip(env / (vrms * 0.6), 0, 1)  # 1 while someone talks, 0 in the gaps
    # "boost": stretches lifted by a few dB (a big laugh, a quiet line), with 0.3 s ramps
    for b in E.get("boost", []):
        s0 = at(b["start"])
        s1 = at(b["end"]) if "end" in b else s0 + b["dur"]
        o0, o1 = int(s0 * SR), min(n, int(s1 * SR))
        if o1 <= o0:
            continue
        gcurve = np.full(o1 - o0, db(b.get("db", 3)), np.float32)
        r = min(int(0.3 * SR), (o1 - o0) // 2)
        gcurve[:r] = np.linspace(1, gcurve[r], r)
        gcurve[-r:] = np.linspace(gcurve[-r - 1], 1, r)
        v[o0:o1] *= gcurve[:, None]
    bed = np.zeros((n, 2), np.float32)
    for o0, o1, g, tone in bleeps(n, vrms):  # private words: voice out, tone in
        v[o0:o1] *= g[:, None]
        bed[o0:o1] += tone[:, None]
    for m in E.get("music", []):
        s0, s1 = at(m["start"]), at(m["end"])
        if s0 * FPS >= TOTAL:
            continue
        s1 = min(s1, TOTAL / FPS)
        trk = load(m["file"], m.get("from", 0), s1 - s0 + 0.1)
        L = min(len(trk), int((s1 - s0) * SR), n - int(s0 * SR))
        trk = trk[:L].copy()
        r = np.sqrt(np.mean(trk ** 2)) + 1e-9
        trk *= vrms / r * db(m.get("rel", -16))
        fi, fo = min(int(m.get("fade_in", 0.8) * SR), L // 2), min(int(m.get("fade_out", 1.2) * SR), L // 2)
        trk[:fi] *= np.linspace(0, 1, fi)[:, None]
        trk[L - fo:] *= np.linspace(1, 0, fo)[:, None]
        o = int(s0 * SR)
        # each cue dips under speech by its own "duck" (default: the edit's), so a comic stretch can keep its music up
        trk *= (1 - m.get("duck", E.get("duck", 0.55)) * under[o:o + L])[:, None]
        bed[o:o + L] += trk
    for c, s0 in zip(CLIPS, STARTS):  # inserted clips bring their own sound (music), not ducked, set against the speech level
        if "insert" in c and s0 < TOTAL:
            snd = load(c["insert"], 0, c["dur"])
            r = np.sqrt(np.mean(snd ** 2)) + 1e-9
            snd = snd * (vrms / r * db(c.get("rel", -3)))
            o = int(s0 / FPS * SR)
            L = min(len(snd), n - o, int(c["dur"] * SR))
            f = min(int(0.02 * SR), L // 2)
            snd = snd[:L].copy()
            snd[L - f:] *= np.linspace(1, 0, f)[:, None]
            bed[o:o + L] += snd
    for x in E.get("sfx", []):
        t = at(x["at"])
        if t * FPS >= TOTAL:
            continue
        snd = load(x["file"], x.get("from", 0), x.get("dur"))
        pk = np.abs(snd).max() + 1e-9
        snd = snd / pk * db(x.get("db", -18))
        o = int(t * SR)
        L = min(len(snd), n - o)
        bed[o:o + L] += snd[:L]
    mix = np.clip(v + bed, -1, 1)
    tmp = f"{TMP}/mix.wav"
    with wave.open(tmp, "wb") as w:
        w.setnchannels(2), w.setsampwidth(2), w.setframerate(SR)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())
    # reach about -14 LUFS with ONE overall volume change (two-pass loudnorm in linear mode), never by squashing the
    # dynamics; if the peaks don't allow it, the mix simply stays a little quieter
    probe = subprocess.run([FF, "-hide_banner", "-i", tmp, "-af", "loudnorm=I=-14:TP=-1.5:LRA=20:print_format=json", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
    m = json.loads(probe[probe.rindex("{"):probe.rindex("}") + 1])
    lin = (f"loudnorm=I=-14:TP=-1.5:LRA=20:linear=true:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
           f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}")
    subprocess.run([FF, "-v", "error", "-y", "-i", tmp, "-af", lin, "-ar", str(SR), "-c:a", "aac", "-b:a", "256k", f"{TMP}/audio.m4a"], check=True)
    print("audio", round(n / SR, 2), "s, speech level", round(20 * np.log10(vrms), 1), "dB")


def _wav_mm(p):
    """A 16-bit stereo WAV mapped from disk (no copy in memory): int16 array of shape (frames, 2)."""
    with open(p, "rb") as f:
        head = f.read(4096)
    i = head.index(b"data") + 8
    return np.memmap(p, np.int16, "r", offset=i, shape=((os.path.getsize(p) - i) // 4, 2))


def _wav_write(p, blocks, nframes):
    with wave.open(p, "wb") as w:
        w.setnchannels(2), w.setsampwidth(2), w.setframerate(SR)
        for b in blocks:
            w.writeframes(b.tobytes())


def audio_lean():
    """The same mix as audio(), for long timelines on a machine short of memory: sources are read from disk maps,
    the voice track is built in 16-bit, the music/sfx bed is the only full float buffer, and the mix is written in
    one-minute blocks. Clips must not overlap (no J-cuts)."""
    n = int(TOTAL / FPS * SR)
    voice = np.zeros((n, 2), np.int16)
    maps = {}
    for c, s in zip(CLIPS, STARTS):
        if s >= TOTAL or "card" in c or "freeze" in c or "insert" in c or c.get("speed", 1) != 1 or c.get("mute"):
            continue
        if c["src"] not in maps:
            src_wav_path = f"{WORK}/audio_{c['src']}.wav"
            if not os.path.exists(src_wav_path):
                subprocess.run([FF, "-v", "error", "-y", "-i", E["sources"][c["src"]], "-vn", "-ac", "2", "-ar", str(SR), src_wav_path], check=True)
            maps[c["src"]] = _wav_mm(src_wav_path)
        a = maps[c["src"]]
        o = int(s / FPS * SR)
        seg = a[int(fr(c["in"]) / FPS * SR):int(fr(c["out"]) / FPS * SR)].astype(np.float32)
        L = min(len(seg), n - o, int(clip_frames(c) / FPS * SR))
        seg = seg[:L]
        f = min(int(c.get("afade_in", 0.012) * SR), L // 2)
        seg[:f] *= np.linspace(0, 1, f)[:, None]
        g = min(int(c.get("afade_out", 0.012) * SR), L // 2)
        seg[L - g:] *= np.linspace(1, 0, g)[:, None]
        voice[o:o + L] = np.clip(seg, -32768, 32767).astype(np.int16)
    del maps
    raw = f"{TMP}/voice_raw.wav"
    _wav_write(raw, [voice], n)
    del voice
    lev = f"{TMP}/voice.wav"
    subprocess.run([FF, "-v", "error", "-y", "-i", raw, "-af", E.get("voice_fx", "highpass=f=70,speechnorm=e=2:c=2:r=0.00003:l=1,"
                    "acompressor=threshold=-18dB:ratio=2:attack=15:release=250:makeup=1,alimiter=limit=0.94:attack=2:release=50"),
                    "-ar", str(SR), "-c:a", "pcm_s16le", lev], check=True)
    os.remove(raw)
    v = _wav_mm(lev)
    nv = min(n, len(v))
    # speech level and a 1 kHz loudness envelope, from a decimated copy
    dec = np.abs(v[:nv:48, 0].astype(np.float32)) / 32768
    loud = dec[dec > 0.02]
    vrms = float(np.sqrt(np.mean(loud ** 2))) if len(loud) else 0.1
    cs = np.concatenate([[0], np.cumsum(dec)])
    k = 100  # 0.1 s window at 1 kHz
    env = (cs[np.minimum(np.arange(len(dec)) + k // 2, len(dec))] - cs[np.maximum(np.arange(len(dec)) - k // 2, 0)]) / k

    def under(o, L):  # 1 while someone talks, 0 in the gaps, at full sample rate for [o, o+L)
        idx = np.minimum((np.arange(o, o + L) // 48), len(env) - 1)
        return np.clip(env[idx] / (vrms * 0.6), 0, 1).astype(np.float32)

    gain = np.ones(n, np.float32)
    for b in E.get("boost", []):
        s0 = at(b["start"])
        s1 = at(b["end"]) if "end" in b else s0 + b["dur"]
        o0, o1 = int(s0 * SR), min(n, int(s1 * SR))
        if o1 <= o0:
            continue
        gc = np.full(o1 - o0, db(b.get("db", 3)), np.float32)
        r = min(int(0.3 * SR), (o1 - o0) // 2)
        gc[:r] = np.linspace(1, gc[r], r)
        gc[-r:] = np.linspace(gc[-r - 1], 1, r)
        gain[o0:o1] = gc
    bed = np.zeros((n, 2), np.float32)
    for o0, o1, g, tone in bleeps(n, vrms):  # private words: voice out, tone in
        gain[o0:o1] *= g
        bed[o0:o1] += tone[:, None]
    for m in E.get("music", []):
        s0, s1 = at(m["start"]), at(m["end"])
        if s0 * FPS >= TOTAL:
            continue
        s1 = min(s1, TOTAL / FPS)
        trk = load(m["file"], m.get("from", 0), s1 - s0 + 0.1)
        L = min(len(trk), int((s1 - s0) * SR), n - int(s0 * SR))
        trk = trk[:L].copy()
        r = np.sqrt(np.mean(trk ** 2)) + 1e-9
        trk *= vrms / r * db(m.get("rel", -16))
        fi, fo = min(int(m.get("fade_in", 0.8) * SR), L // 2), min(int(m.get("fade_out", 1.2) * SR), L // 2)
        trk[:fi] *= np.linspace(0, 1, fi)[:, None]
        trk[L - fo:] *= np.linspace(1, 0, fo)[:, None]
        o = int(s0 * SR)
        trk *= (1 - m.get("duck", E.get("duck", 0.55)) * under(o, L))[:, None]
        bed[o:o + L] += trk
        del trk
    for c, s0 in zip(CLIPS, STARTS):
        if "insert" in c and s0 < TOTAL:
            snd = load(c["insert"], 0, c["dur"])
            r = np.sqrt(np.mean(snd ** 2)) + 1e-9
            snd = snd * (vrms / r * db(c.get("rel", -3)))
            o = int(s0 / FPS * SR)
            L = min(len(snd), n - o, int(c["dur"] * SR))
            f = min(int(0.02 * SR), L // 2)
            snd = snd[:L].copy()
            snd[L - f:] *= np.linspace(1, 0, f)[:, None]
            bed[o:o + L] += snd
    for x in E.get("sfx", []):
        t = at(x["at"])
        if t * FPS >= TOTAL:
            continue
        snd = load(x["file"], x.get("from", 0), x.get("dur"))
        pk = np.abs(snd).max() + 1e-9
        snd = snd / pk * db(x.get("db", -18))
        o = int(t * SR)
        L = min(len(snd), n - o)
        bed[o:o + L] += snd[:L]
    tmp = f"{TMP}/mix.wav"
    step = SR * 60

    def blocks():
        for o in range(0, n, step):
            e = min(n, o + step)
            vb = np.zeros((e - o, 2), np.float32)
            ve = min(e, nv)
            if ve > o:
                vb[:ve - o] = v[o:ve].astype(np.float32) / 32768
            vb *= gain[o:e, None]
            yield (np.clip(vb + bed[o:e], -1, 1) * 32767).astype(np.int16)
    _wav_write(tmp, blocks(), n)
    del bed, v
    os.remove(lev)
    probe = subprocess.run([FF, "-hide_banner", "-i", tmp, "-af", "loudnorm=I=-14:TP=-1.5:LRA=20:print_format=json", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
    m = json.loads(probe[probe.rindex("{"):probe.rindex("}") + 1])
    lin = (f"loudnorm=I=-14:TP=-1.5:LRA=20:linear=true:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
           f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}")
    subprocess.run([FF, "-v", "error", "-y", "-i", tmp, "-af", lin, "-ar", str(SR), "-c:a", "aac", "-b:a", "256k", f"{TMP}/audio.m4a"], check=True)
    os.remove(tmp)
    print("audio", round(n / SR, 2), "s, speech level", round(20 * np.log10(vrms), 1), "dB (lean)")


# ---------- graphics ----------
def gfx_items():
    items = []
    for i, g in enumerate(E.get("gfx", [])):
        t = at(g["at"])
        if t * FPS >= TOTAL:
            continue
        items.append({"id": f"g{i}", "kind": g["kind"], "frames": fr(g["dur"]), "p": g.get("p", {}), "at": round(t, 3)})
    return items


def gfx():
    items = gfx_items()
    reel = {"items": [{k: it[k] for k in ("id", "kind", "frames", "p")} for it in items], "frames": sum(it["frames"] for it in items)}
    with open(f"remotion/src/{E['name']}_gfx.json", "w", encoding="utf-8") as f:
        json.dump(reel, f, ensure_ascii=False, indent=1)
    with open(f"{TMP}/gfx_times.json", "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=1)
    print("gfx", len(items), "items,", reel["frames"], "frames: bundle remotion and render", E.get("gfx_comp", "LunchGfx"), "to", f"{TMP}/gfx.webm")


def sub_times():
    """Each subtitle line's output spans: the parts of its source stretch that survive in normal-speed clips."""
    out = []
    for ln in E.get("subs", []):
        spans = []
        for c, s0 in zip(CLIPS, STARTS):
            if c.get("src") != ln["src"] or "in" not in c or c.get("speed", 1) != 1:
                continue
            a, b = max(ln["s"], c["in"]), min(ln["e"], c["out"])
            if b - a > 0.15:
                spans.append([s0 / FPS + a - c["in"], s0 / FPS + b - c["in"]])
        spans.sort()
        merged = []
        for sp in spans:  # pieces split only by a tightened pause read as one line
            if merged and sp[0] - merged[-1][1] < 0.6:
                merged[-1][1] = sp[1]
            else:
                merged.append(sp)
        for a, b in merged:
            if b - a >= 0.5 and a * FPS < TOTAL:
                out.append({"a": a, "b": min(b, TOTAL / FPS), "who": ln.get("who", ""), "text": ln["text"]})
    out.sort(key=lambda x: x["a"])
    joined = []  # one line split into pieces (it crossed a join in the source) shows once, not as a flash + repeat
    for x in out:
        if joined and joined[-1]["text"] == x["text"] and x["a"] - joined[-1]["b"] < 0.6:
            joined[-1]["b"] = max(joined[-1]["b"], x["b"])
        else:
            joined.append(x)
    out = joined
    for x, y in zip(out + [None], out[1:] + [None]):  # readable: at least ~1.2 s (when the next line allows), at most its reading time
        if x is None:
            break
        nxt = y["a"] - 0.04 if y else TOTAL / FPS
        x["b"] = min(max(x["b"], min(x["a"] + 1.2, nxt)), x["a"] + sub_hold(x["text"]))
    for x, y in zip(out, out[1:]):  # never two lines at once
        if x["b"] > y["a"] - 0.04:
            x["b"] = y["a"] - 0.04
    merged = []  # a line squeezed under a second by the next one is shown with it as one two-line subtitle, not flashed
    for x in out:
        if merged and not merged[-1].get("two") and merged[-1]["b"] - merged[-1]["a"] < 1.0 and x["a"] - merged[-1]["b"] < 0.2:
            merged[-1].update(b=x["b"], text=merged[-1]["text"] + "\n" + x["text"], two=True)
        else:
            merged.append(dict(x))
    return [x for x in merged if x["b"] - x["a"] >= 0.4]


def sub_hold(text):
    """Longest time a subtitle stays up: its reading time, so a line never lingers over what's said next."""
    return min(7.5, 1.6 + len(text) / 13)


def _ts(t, sep):
    h, m, sec = int(t // 3600), int(t % 3600 // 60), t % 60
    return f"{h}:{m:02d}:{sec:05.2f}" if sep == "." else f"{h:02d}:{m:02d}:{int(sec):02d},{int(round((sec % 1) * 1000)):03d}"


def subs():
    lines = sub_times()
    base = E["out"].replace(".mp4", TAG)
    NL = "\n"
    with open(f"{base}.srt", "w", encoding="utf-8") as f:
        for i, x in enumerate(lines, 1):
            who = f"{x['who']}: " if x["who"] and E.get("sub_names", True) else ""
            f.write(f"{i}{NL}{_ts(x['a'], ',')} --> {_ts(x['b'], ',')}{NL}{who}{x['text']}{NL}{NL}")
    gold = "&H0015C9F6&"  # #F6C915 as ASS BGR
    rx, ry = E.get("sub_res", (1920, 1080))
    head = NL.join(["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {rx}", f"PlayResY: {ry}", "WrapStyle: 0", "", "[V4+ Styles]",
                    "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, "
                    "ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
                    E.get("sub_style") or "Style: Sub,Poppins,50,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,1,0,0,0,100,100,0,0,1,3.2,1.5,2,240,240,46,1", "",
                    "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text", ""])
    with open(f"{TMP}/subs.ass", "w", encoding="utf-8") as f:
        f.write(head)
        for x in lines:
            who = "{\\c" + gold + "}" + x["who"] + ":{\\c&H00FFFFFF&} " if x["who"] and E.get("sub_names", True) else ""
            text = x["text"].replace(NL, "\\N")  # ASS line break for two-line subtitles
            # stacked shots (cam "a+b") carry their caption on the seam: a line that crosses a cut between a
            # full-frame shot and a stacked one moves with the cut, so it never sits over the lower face
            for a, b, stacked in _layout_runs(x["a"], x["b"]):
                tag = E["sub_stack_tag"] if stacked else ""
                f.write(f"Dialogue: 0,{_ts(a, '.')},{_ts(b, '.')},Sub,,0,0,0,,{tag}{who}{text}{NL}")
    print("subs", len(lines), "lines ->", f"{base}.srt")


def cam_out(t):
    """Name of the camera on screen at output second t."""
    f = fr(t)
    for c, s0 in zip(CLIPS, STARTS):
        if s0 <= f < s0 + clip_frames(c) and "in" in c and c.get("speed", 1) == 1:
            ts = c["in"] + (f - s0) / FPS
            cams = c.get("cams") or [[c["in"], c.get("cam", "wide")]]
            cur = [k for k in cams if k[0] <= ts + 1e-6][-1:] or cams[:1]
            return cur[0][1]
    return ""


def _layout_runs(a, b):
    """[(a, b, stacked)] pieces of [a, b] by whether a stacked shot is on screen (one piece without sub_stack_tag)."""
    if not E.get("sub_stack_tag"):
        return [(a, b, False)]
    runs = []
    for f in range(fr(a), max(fr(a) + 1, fr(b))):
        st = "+" in cam_out(f / FPS + 0.001)
        if runs and runs[-1][2] == st:
            runs[-1][1] = (f + 1) / FPS
        else:
            runs.append([f / FPS, (f + 1) / FPS, st])
    runs[0][0], runs[-1][1] = a, b
    for i in range(len(runs) - 1, 0, -1):  # a sliver under 0.25 s joins its neighbour instead of flashing
        if runs[i][1] - runs[i][0] < 0.25:
            runs[i - 1][1] = runs[i][1]
            del runs[i]
    if len(runs) > 1 and runs[0][1] - runs[0][0] < 0.25:
        runs[1][0] = runs[0][0]
        del runs[0]
    return [tuple(r) for r in runs]


def final():
    items = json.load(open(f"{TMP}/gfx_times.json", encoding="utf-8")) if os.path.exists(f"{TMP}/gfx_times.json") else []
    reel = f"{TMP}/gfx.webm"
    # Each graphic is first cut out of the reel into its own small lossless clip (FFV1 keeps the transparency), then
    # read with the movie filter inside the graph. Reading 20+ parallel inputs of the reel deadlocked ffmpeg at 1440p.
    offs = np.cumsum([0] + [it["frames"] for it in items]).tolist()

    def cut_piece(k):
        it, off, piece = items[k], offs[k], f"{TMP}/g{k:02d}.mkv"
        if os.path.exists(piece) and _frames(piece) == it["frames"]:
            return
        # LEAN: seek near the graphic (keyframe), then count frames from there; otherwise decode from the start
        pre = max(0, off - 2 * FPS) if LEAN else 0
        seek = ["-ss", f"{pre / FPS:.4f}"] if pre else []
        subprocess.run([FF, "-v", "error", "-y", "-c:v", "libvpx-vp9"] + seek + ["-i", reel, "-vf",
                        f"select='between(n\\,{off - pre}\\,{off - pre + it['frames'] - 1})',setpts=N/{FPS}/TB",
                        "-frames:v", str(it["frames"]), "-c:v", "ffv1", "-pix_fmt", "yuva420p", "-an", piece], check=True)

    if not LEAN:  # LEAN cuts each graphic just before the chunk that needs it and deletes it after its last chunk
        for k in range(len(items)):
            cut_piece(k)
    # The picture is finished in one-minute chunks, each opening only the graphics that touch it: one graph holding all
    # 40+ graphic clips buffered them ahead and needed ~8 GB of memory (malloc failures, pagefile filling the disk).
    # Chunks are joined without re-encoding, then the audio is added.
    ass = fonts = None
    if os.path.exists(f"{TMP}/subs.ass"):
        ass = f"{TMP}/subs.ass".replace("\\", "/").replace(":", "\\:")
        fonts = os.path.abspath("remotion/public/fonts").replace("\\", "/").replace(":", "\\:")
    step = int(os.environ.get("CHUNK_S", "60")) * FPS
    if LEAN:
        seg_files = [f"{TMP}/{ln.strip()[6:-1]}" for ln in open(f"{TMP}/list.txt") if ln.strip()]
        seg_n = [_frames(x) for x in seg_files]
        seg_at = np.cumsum([0] + seg_n).tolist()
        if seg_at[-1] < TOTAL:
            raise SystemExit(f"segments hold {seg_at[-1]} frames, the timeline needs {TOTAL}")
    # video.mp4 can carry timestamp gaps at segment joins, so seek to each chunk's first frame by its real timestamp
    pts = [] if LEAN else sorted(float(x.strip(",")) for x in subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "packet=pts_time",
                 "-of", "csv=p=0", f"{TMP}/video.mp4"], capture_output=True, text=True, check=True).stdout.split() if x.strip(", "))
    parts = []
    for c, f0 in enumerate(range(0, TOTAL, step)):
        f1 = min(TOTAL, f0 + step)
        a, b = f0 / FPS, f1 / FPS
        out = f"{TMP}/final_c{c:02d}.mp4"
        parts.append(out)
        # -reinit_filter 0: never rebuild the graph mid-stream (it would restart the setpts frame counter).
        # setpts renumbers to an exact frame rate on the global timeline, so graphics and subtitles keep their times.
        if LEAN:  # this chunk's own segments, entered frame-exactly (trim counts frames, not timestamps)
            use = [i for i in range(len(seg_files)) if seg_at[i] < f1 and seg_at[i + 1] > f0]
            with open(f"{TMP}/chunk_in.txt", "w") as f:
                f.writelines(f"file '{os.path.basename(seg_files[i])}'\n" for i in use)
            cmd = [FF, "-v", "error", "-y", "-reinit_filter", "0", "-f", "concat", "-safe", "0", "-i", f"{TMP}/chunk_in.txt"]
            graph, last = [f"[0:v]trim=start_frame={f0 - seg_at[use[0]]},setpts=(N+{f0})/{FPS}/TB[v0]"], "v0"
        else:
            cmd = [FF, "-v", "error", "-y", "-reinit_filter", "0", "-ss", f"{pts[f0] - 0.005:.4f}", "-i", f"{TMP}/video.mp4"]
            graph, last = [f"[0:v]setpts=(N+{f0})/{FPS}/TB[v0]"], "v0"
        for k, it in enumerate(items):
            if it["at"] + it["frames"] / FPS <= a or it["at"] >= b:
                continue
            if LEAN:
                cut_piece(k)
            piece = f"{TMP}/g{k:02d}.mkv".replace("\\", "/").replace(":", "\\\\:")
            graph.append(f"movie='{piece}',scale={W}:{H},format=yuva420p,setpts=PTS-STARTPTS+{it['at']:.3f}/TB[g{k}]")
            graph.append(f"[{last}][g{k}]overlay=0:0:eof_action=pass:format=auto[o{k}]")
            last = f"o{k}"
        if ass:  # subtitles go on top of everything, at the bottom of the frame
            graph.append(f"[{last}]subtitles='{ass}':fontsdir='{fonts}'[s]")
            last = "s"
        graph.append(f"[{last}]format=yuv420p,setpts=PTS-STARTPTS[v]")
        cmd += ["-filter_complex", ";".join(graph), "-map", "[v]", "-frames:v", str(f1 - f0), "-c:v", "libx264"] + (["-threads", "4", "-x264-params", "rc-lookahead=12"] if LEAN else []) + ["-crf", os.environ.get("FCRF", "16") if not DRAFT else "24",
                "-preset", "medium" if not DRAFT else "veryfast", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                "-color_range", "tv", "-an", out]
        if not (REUSE and os.path.exists(out) and _frames(out) == f1 - f0):
            subprocess.run(cmd, check=True)
        if LEAN:  # graphics and segments wholly before the next chunk are done with
            for k, it in enumerate(items):
                if it["at"] + it["frames"] / FPS <= b and os.path.exists(f"{TMP}/g{k:02d}.mkv") and f1 < TOTAL:
                    os.remove(f"{TMP}/g{k:02d}.mkv")
            for i in range(len(seg_files)):
                if seg_at[i + 1] <= f1 and os.path.exists(seg_files[i]) and f1 < TOTAL:
                    os.remove(seg_files[i])
        print("chunk", c, f0, f1, flush=True)
    with open(f"{TMP}/final_list.txt", "w") as f:
        f.writelines(f"file '{os.path.basename(p)}'\n" for p in parts)
    dest = E["out"].replace(".mp4", f"{TAG}.mp4")
    os.makedirs(os.path.dirname(E["out"]), exist_ok=True)
    subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{TMP}/final_list.txt", "-i", f"{TMP}/audio.m4a",
                    "-map", "0:v", "-map", "1:a", "-c", "copy", "-t", f"{TOTAL / FPS:.3f}", "-movflags", "+faststart", dest], check=True)
    for p in parts:
        os.remove(p)
    print("final ->", dest)


if __name__ == "__main__":
    print("timeline", TOTAL, "frames,", round(TOTAL / FPS, 1), "s,", len(CLIPS), "clips")
    for s in STEPS:
        globals()[s]()
