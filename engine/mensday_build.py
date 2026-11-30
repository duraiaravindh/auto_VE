"""Builds a talking-head Reel (Men's Day, Appa ...) from a plan written in SOURCE seconds of the raw take.

Run from the AI Video Editor folder:  python engine/mensday_build.py <plan.json> [frames] [cutouts] [audio] [data]
With no steps it runs all four. The raw take is only read.
  plan.json  {"raw", "seq", "parts": [[src_in, src_out], ...] in play order, "shots": [{"at", "zoom", "in"}],
              "beats": [...], "quiet": [[src_a, src_b], ...], optional "work" folder, "sfx": [{"type", "at", "db"}],
              "popBig": dB for a soft pop on each big caption word, "hflip": true to un-mirror front-camera footage,
              "holds": [[src, seconds], ...] a held frame with silence (a breath before a key moment),
              "lift": [[src_a, src_b, dB], ...] the music bed rises for a payoff line;
              an sfx entry may give "file" (e.g. a sound from 2_broll/library, see engine/assets.py) instead of a type,
              "music": {"file", "from", "rel"} uses a track as the bed ("rel" dB against the voice) instead of the synth,
              "broll": [{"file", "at", "end", "from", "dx"}] full-screen cutaways (landscape clips are centre-cropped,
              "dx" shifts the crop), "fx": [...] overlay effects for engine/fx_pass.py (times converted like beats)}
Writes remotion/public/seq/<seq> (frames), remotion/public/seq/<seq>_cut (cutouts for "behind" beats),
<work>/<seq>_audio.m4a, and remotion/src/<seq>.json (output-time data for the story's composition).
"""
import glob
import json
import re
import os
import shutil
import subprocess
import sys
import wave

import numpy as np
from PIL import Image

sys.path.insert(0, "engine")
from analyze_references import FF
import soundbed as sb

FPS, SR = 30, sb.SR
TIME_KEYS = ("start", "end", "at", "leadAt", "wordAt", "typeAt", "strike")
PLAN = json.load(open(sys.argv[1], encoding="utf-8"))
RAW, SEQ_NAME = PLAN["raw"], PLAN["seq"]
SEQ, CUT = f"remotion/public/seq/{SEQ_NAME}", f"remotion/public/seq/{SEQ_NAME}_cut"
WORK = PLAN.get("work", "stories/mensday-v1/work")
NAME = PLAN.get("name", SEQ_NAME)  # names the timeline json and the sound; "seq" names the frame folder, so versions can share frames
MODEL = os.path.expanduser("~/.cache/seg/u2net_human_seg.onnx")

# parts in frames; out_at maps a source time inside a part to output time
PARTS = [(round(a * FPS), round(b * FPS)) for a, b in PLAN["parts"]]
GAPS = []  # removed stretches of long pauses, in source frames


def _silences():
    r = subprocess.run([FF, "-hide_banner", "-i", f"{WORK}/full/voice_16k.wav", "-af", "silencedetect=n=-32dB:d=0.32", "-f", "null", "-"],
                       capture_output=True, text=True)
    st = [float(m) for m in re.findall(r"silence_start: ([0-9.]+)", r.stderr)]
    en = [float(m) for m in re.findall(r"silence_end: ([0-9.]+)", r.stderr)]
    return list(zip(st, en))


if PLAN.get("tighten"):
    # long pauses inside a kept stretch shrink to about 0.2 s; the words either side are untouched
    keep = PLAN.get("keep_pause", 0.10)
    sil, split = _silences(), []
    for a, b in PARTS:
        cur = a
        for s, e in sil:
            fa, fb = round((s + keep) * FPS), round((e - keep) * FPS)
            if fa > cur + 3 and fb < b - 3 and fb - fa >= 4:
                split.append((cur, fa))
                GAPS.append((fa, fb))
                cur = fb
        split.append((cur, b))
    PARTS = split
# holds: the part is split at the hold, and a frozen frame of n frames (with silence) plays in between.
# SEGS is the play order: (a, b, 0) plays source frames a..b, (f, f, n) holds source frame f for n frames.
SEGS = [(a, b, 0) for a, b in PARTS]
for at, secs in PLAN.get("holds", []):
    f = round(at * FPS)
    i = next((i for i, (a, b, n) in enumerate(SEGS) if not n and a < f < b), None)
    if i is None:
        raise SystemExit(f"hold at source {at:.2f}s is not inside a kept part")
    a, b, _ = SEGS[i]
    SEGS[i:i + 1] = [(a, f, 0), (f, f, round(secs * FPS)), (f, b, 0)]
SEG_LEN = [n or b - a for a, b, n in SEGS]
SEG_START = np.cumsum([0] + SEG_LEN)
PARTS = [(a, b) for a, b, n in SEGS if not n]
STARTS = [int(o) for (a, b, n), o in zip(SEGS, SEG_START) if not n]
FRAMES = int(SEG_START[-1])


def out_at(src, what=""):
    f = src * FPS
    for (a, b), o in zip(PARTS, STARTS):  # a part that really contains the time wins over one it only touches at an edge
        if a <= f < b:
            return round((o + f - a) / FPS, 3)
    for (a, b), o in zip(PARTS, STARTS):
        if a - 0.5 <= f <= b + 0.5:
            return round((o + min(max(f - a, 0), b - a)) / FPS, 3)
    for ga, gb in GAPS:  # a time inside a removed pause lands where the pause now is
        if ga <= f <= gb:
            i = next(i for i, (a, b) in enumerate(PARTS) if b == ga)
            return round((STARTS[i] + PARTS[i][1] - PARTS[i][0]) / FPS, 3)
    raise SystemExit(f"{what} at source {src:.2f}s is not inside any kept part")


def convert(b, what="beat"):
    """Every time key, at any depth (stack lines, subtitle phrases, caption groups), moves to output time."""
    if isinstance(b, list):
        return [convert(x, what) for x in b]
    if not isinstance(b, dict):
        return b
    what = b.get("type", what)
    return {k: (out_at(v, f"{what} {k}") if k in TIME_KEYS and isinstance(v, (int, float)) else convert(v, what)) for k, v in b.items()}


def shots():
    out = []
    for s in PLAN["shots"]:
        extra = {k: v for k, v in s.items() if k not in ("at", "zoom", "in")}  # zoomTo (a slow push), oy ...
        out.append({"from": round(out_at(s["at"], "shot") * FPS), "zoom": s.get("zoom", 1.0), "in": s.get("in", "cut"), **extra})
    out.sort(key=lambda s: s["from"])
    for a, b in zip(out, out[1:] + [{"from": FRAMES}]):
        a["to"] = b["from"]
    return out


def data():
    beats = [convert(b) for b in PLAN["beats"]]
    for b in beats:
        if b["end"] <= b["start"]:
            raise SystemExit(f"beat ends before it starts: {b}")
    d = {"total": round(FRAMES / FPS, 3), "frames": FRAMES, "seq": SEQ_NAME, "shots": shots(), "beats": beats}
    with open(f"remotion/src/{NAME}.json", "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    if PLAN.get("fx"):
        os.makedirs(WORK, exist_ok=True)
        with open(f"{WORK}/{NAME}_fx.json", "w", encoding="utf-8") as f:
            json.dump(convert(PLAN["fx"], "fx"), f, ensure_ascii=False, indent=1)
    print("data", FRAMES, "frames,", round(FRAMES / FPS, 2), "s,", len(d["shots"]), "shots,", len(beats), "beats")
    return d


def frames():
    os.makedirs(SEQ, exist_ok=True)
    for f in glob.glob(f"{SEQ}/*.jpg"):
        os.remove(f)
    pieces = "".join((f"[0:v]trim=start_frame={a}:end_frame={a + 1},setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop={n - 1}[v{i}];" if n else
                      f"[0:v]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS[v{i}];") for i, (a, b, n) in enumerate(SEGS))
    joined = "".join(f"[v{i}]" for i in range(len(SEGS)))
    graph = f"{pieces}{joined}concat=n={len(SEGS)}:v=1:a=0,{'hflip,' if PLAN.get('hflip') else ''}scale=1440:2560:flags=lanczos{',eq=contrast=1.04:saturation=1.06' if PLAN.get('grade', True) else ''}[v]"
    subprocess.run([FF, "-v", "error", "-y", "-i", RAW, "-filter_complex", graph, "-map", "[v]", "-q:v", "2", "-start_number", "0",
                    f"{SEQ}/%05d.jpg"], check=True)
    n = len(glob.glob(f"{SEQ}/*.jpg"))
    if n != FRAMES:
        raise SystemExit(f"expected {FRAMES} frames, got {n}")
    if PLAN.get("deglitch"):
        deglitch()
    for b in PLAN.get("broll", []):  # cutaways overwrite the take's frames for their stretch
        f0, f1 = round(out_at(b["at"], "broll") * FPS), round(out_at(b["end"], "broll") * FPS)
        crop = f"crop='min(iw,ih*9/16)':ih:'(iw-min(iw,ih*9/16))/2+{b.get('dx', 0)}':0"
        subprocess.run([FF, "-v", "error", "-y", "-ss", str(b.get("from", 0)), "-i", b["file"], "-frames:v", str(f1 - f0),
                        "-vf", f"fps={FPS},{crop},scale=1440:2560:flags=lanczos,eq=contrast=1.04:saturation=1.06", "-q:v", "2",
                        "-start_number", str(f0), f"{SEQ}/%05d.jpg"], check=True)
        print("broll", b["file"].split("/")[-1], f0, "-", f1)
    print("frames", n)


def _stutters():
    """Phone takes sometimes repeat a frame 2-6 times and then jump ahead (a visible hitch). Returns (a, b) source
    frame pairs: a is the last good frame, b the frame after the jump; a+1..b-1 are the repeats."""
    raw = subprocess.run([FF, "-v", "error", "-i", RAW, "-vf", "scale=90:160,format=gray", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    v = np.frombuffer(raw, np.uint8).reshape(-1, 160, 90).astype(float)
    d = np.abs(np.diff(v, axis=0)).mean((1, 2))
    out, k = [], 0
    while k < len(d):
        normal = np.median(d[max(0, k - 6):k]) if k else 1
        still = max(0.25, 0.15 * normal)  # in fast movement, a near-repeat can still differ a little
        if d[k] < still:
            j = k
            while j < len(d) and d[j] < still:
                j += 1
            if j - k >= 2 and j < len(d) and d[j] > max(3 * normal, 2.5):
                out.append((k, j + 1))
            k = j
        else:
            k += 1
    return out


def deglitch():
    """Replaces each stutter's repeated frames with motion-interpolated ones, when the whole stutter plays inside one part."""
    fixed = 0
    for a, b in _stutters():
        for (sa, sb, n), o in zip(SEGS, SEG_START):
            if not n and sa <= a and b < sb:
                oa, ob = int(o + a - sa), int(o + b - sa)
                tmp = f"{WORK}/_deglitch"
                os.makedirs(f"{tmp}/in", exist_ok=True)
                for f in glob.glob(f"{tmp}/*.jpg") + glob.glob(f"{tmp}/in/*.jpg"):
                    os.remove(f)
                shutil.copy(f"{SEQ}/{oa:05d}.jpg", f"{tmp}/in/0.jpg")
                shutil.copy(f"{SEQ}/{ob:05d}.jpg", f"{tmp}/in/1.jpg")
                # the two good frames one second apart, padded so minterpolate has look-ahead; scd=none or a big jump
                # counts as a scene change and nothing is interpolated
                subprocess.run([FF, "-v", "error", "-y", "-framerate", "1", "-i", f"{tmp}/in/%d.jpg", "-vf",
                                f"format=yuv420p,tpad=stop_mode=clone:stop=2,minterpolate=fps={ob - oa}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none",
                                "-q:v", "2", f"{tmp}/%03d.jpg"], check=True)
                made = sorted(glob.glob(f"{tmp}/*.jpg"))  # made[0] is frame a, made[i] lands on a + i
                for i in range(1, ob - oa):
                    if i < len(made):
                        os.replace(made[i], f"{SEQ}/{oa + i:05d}.jpg")
                fixed += 1
    print("deglitch", fixed, "stutters smoothed")


def cutouts():
    import onnxruntime as ort
    os.makedirs(CUT, exist_ok=True)
    for f in glob.glob(f"{CUT}/*.png"):
        os.remove(f)
    sess = ort.InferenceSession(MODEL, providers=["CPUExecutionProvider"])
    name = sess.get_inputs()[0].name
    mean, std = np.array([0.485, 0.456, 0.406]), np.array([0.229, 0.224, 0.225])
    ranges = [(int(out_at(b["start"]) * FPS), int(np.ceil(out_at(b["end"]) * FPS))) for b in PLAN["beats"] if b["type"] == "behind" or b.get("behind")]
    count = 0
    for a, z in ranges:
        tops, masks = [], []
        for i in range(a, min(z + 1, FRAMES)):
            top = Image.open(f"{SEQ}/{i:05d}.jpg").convert("RGB").crop((0, 0, 1440, 1440))
            x = np.asarray(top.resize((320, 320), Image.LANCZOS), dtype=np.float32) / 255.0
            x = ((x / max(x.max(), 1e-6)) - mean) / std
            o = sess.run(None, {name: x.transpose(2, 0, 1)[None].astype(np.float32)})[0][0, 0]
            o = (o - o.min()) / max(o.max() - o.min(), 1e-6)
            masks.append(np.asarray(Image.fromarray((o * 255).astype(np.uint8)).resize((1080, 1080), Image.BICUBIC), dtype=np.float32) / 255)
            tops.append(top.resize((1080, 1080), Image.LANCZOS))
        for j, i in enumerate(range(a, min(z + 1, FRAMES))):
            m = np.mean(masks[max(j - 1, 0):j + 2], axis=0)  # steadier edges
            m = np.clip((m - 0.35) / 0.3, 0, 1)
            m = m * m * (3 - 2 * m)
            Image.fromarray(np.dstack([np.asarray(tops[j]), (m * 255).astype(np.uint8)])).save(f"{CUT}/{i:05d}.png", compress_level=3)
            count += 1
    print("cutouts", count)


def _rip(rng, seconds=0.32):
    n = int(seconds * SR)
    noise = rng.standard_normal(n)
    noise = noise - np.convolve(noise, np.ones(6) / 6, mode="same")
    chop = np.repeat(rng.random(n // 240 + 1) ** 2, 240)[:n]
    env = np.minimum(np.arange(n) / (0.01 * SR), 1) * np.exp(-np.arange(n) / (0.16 * SR))
    y = noise * chop * env
    return y / np.max(np.abs(y))


def _pop():
    n = int(0.09 * SR)
    t = np.arange(n) / SR
    y = np.sin(2 * np.pi * (900 * t - 2600 * t * t)) * np.exp(-t * 45)
    return y / np.max(np.abs(y))


def _tick(rng):
    n = int(0.05 * SR)
    t = np.arange(n) / SR
    y = np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 90) + 0.3 * rng.standard_normal(n) * np.exp(-t * 200)
    return y / np.max(np.abs(y))


def _coin(rng):
    """A coin dropped onto a brass plate: bright inharmonic ring, a quick second bounce."""
    n = int(0.9 * SR)
    t = np.arange(n) / SR
    ring = sum(g * np.sin(2 * np.pi * f * t + rng.random() * 6) * np.exp(-t * d)
               for f, g, d in ((2350, 1.0, 7), (3810, 0.7, 9), (5230, 0.5, 12), (6900, 0.3, 16)))
    y = ring * np.minimum(t / 0.002, 1)
    b = int(0.11 * SR)
    y[b:] += 0.45 * ring[:n - b] * np.minimum(t[:n - b] / 0.002, 1)
    return y / np.max(np.abs(y))


def _bell():
    """Soft temple bell: detuned partials that ring on."""
    n = int(4 * SR)
    t = np.arange(n) / SR
    y = sum(g * np.sin(2 * np.pi * 587.33 * r * t) * np.exp(-t * d)
            for r, g, d in ((1, 1, 0.8), (2.01, 0.6, 1.1), (2.74, 0.4, 1.5), (3.76, 0.25, 2.2), (5.4, 0.12, 3)))
    y *= np.minimum(t / 0.004, 1)
    return y / np.max(np.abs(y))


def _bass(n, bar):
    """Warm sustained bass: each chord's root an octave down (about 44-65 Hz) plus its octave, slow swell, no attack."""
    out, step = np.zeros((n, 2)), int(bar * SR)
    tail = int(1.2 * SR)
    for i, start in enumerate(range(0, n, step)):
        size = min(step + tail, n - start)
        t = np.arange(size) / SR
        env = np.minimum(t / 0.6, 1) * np.clip((step + tail - t * SR) / tail, 0, 1)
        env = env * env * (3 - 2 * env)
        f = sb._hz(sb.CHORDS[i % 4][0] - 12)
        tone = np.sin(2 * np.pi * f * t) + 0.45 * np.sin(4 * np.pi * f * t) + 0.12 * np.sin(6 * np.pi * f * t)
        out[start:start + size, 0] += env * tone
        out[start:start + size, 1] += env * tone
    return out


def _load(path):
    """A sound file as mono floats at the mix rate (any format ffmpeg reads), peak-normalised and trimmed so it
    starts 5 ms before its hit: "at" is when you hear it and "db" means the same for every file."""
    raw = subprocess.run([FF, "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype=np.float32).astype(np.float64)
    x = x / max(np.abs(x).max(), 1e-9)
    return x[max(int(np.argmax(np.abs(x) > 0.1)) - int(0.005 * SR), 0):]


def audio():
    d = data()
    os.makedirs(WORK, exist_ok=True)
    voice = f"{WORK}/{NAME}_voice.wav"
    fmt = "aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo"
    pieces = "".join((f"aevalsrc=0|0:s=48000:d={n / FPS},{fmt}[a{i}];" if n else
                      f"[0:a]atrim=start={a / FPS}:end={b / FPS},asetpts=PTS-STARTPTS,{fmt},afade=t=in:d=0.008,afade=t=out:st={(b - a) / FPS - 0.012}:d=0.012[a{i}];")
                     for i, (a, b, n) in enumerate(SEGS))
    joined = "".join(f"[a{i}]" for i in range(len(SEGS)))
    subprocess.run([FF, "-v", "error", "-y", "-i", RAW, "-filter_complex", f"{pieces}{joined}concat=n={len(SEGS)}:v=0:a=1[a]",
                    "-map", "[a]", "-ac", "2", voice], check=True)
    with wave.open(voice) as w:
        v = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).reshape(-1, 2) / 32768.0
    n = len(v)
    rng = np.random.default_rng(7)
    mus = {"pad": -36, "piano": -27, "bass": None, "duck": 0.45, **PLAN.get("music", {})}
    if mus.get("file"):  # a real track: its loudness is set against the voice's speech level
        raw = subprocess.run([FF, "-v", "error", "-ss", str(mus.get("from", 0)), "-i", mus["file"], "-t", str(n / SR + 0.1), "-ac", "2", "-ar", str(SR),
                              "-f", "f32le", "-"], capture_output=True, check=True).stdout
        bed = np.zeros((n, 2))
        trk = np.frombuffer(raw, dtype=np.float32).astype(np.float64).reshape(-1, 2)[:n]
        bed[:len(trk)] = trk
        loud = lambda a: np.sqrt(np.mean(a[np.abs(a).max(1) > 0.01] ** 2)) if (np.abs(a).max(1) > 0.01).any() else 1e-9
        bed *= loud(v) / loud(bed) * sb._db(mus.get("rel", -14))
    else:
        bed = sb._pad(n, 2.4) * sb._db(mus["pad"]) + sb._piano(n, 0.6, rng) * sb._db(mus["piano"])
        if mus["bass"] is not None:
            bed += _bass(n, 2.4) * sb._db(mus["bass"])
    level = np.ones(n)
    for a, b in PLAN.get("quiet", []):  # serious moments: the bed steps well back
        s, e = int(out_at(a) * SR), int(out_at(b) * SR)
        ramp = int(0.4 * SR)
        level[s:e] = sb._db(-9)
        level[max(s - ramp, 0):s] = np.linspace(1, sb._db(-9), s - max(s - ramp, 0))
        level[e:e + ramp] = np.linspace(sb._db(-9), 1, len(level[e:e + ramp]))
    for a, b, db in PLAN.get("lift", []):  # a payoff line: the bed swells up and settles back
        s, e = int(out_at(a) * SR), min(int(out_at(b) * SR), n)
        up, down = int(0.5 * SR), int(1.0 * SR)
        g = np.ones(e - s) * sb._db(db)
        g[:up] = np.linspace(1, sb._db(db), min(up, e - s))[:len(g[:up])]
        level[s:e] *= g
        tail = level[e:e + down]
        level[e:e + down] = tail * np.linspace(sb._db(db), 1, len(tail))
    fade = np.minimum(np.arange(n) / (0.6 * SR), 1) * np.clip((n - np.arange(n)) / (1.2 * SR), 0, 1)
    env = np.convolve(np.abs(v[:, 0]), np.ones(2400) / 2400, mode="same")
    bed *= (level * fade * (1 - mus["duck"] * np.clip(env / 0.03, 0, 1)))[:, None]

    def place(sound, at, db):
        s = int(at * SR)
        e = min(n, s + len(sound))
        if e > s:
            bed[s:e] += sound[:e - s, None] * sb._db(db)

    for s in d["shots"][1:]:
        at = s["from"] / FPS
        if s["in"] == "whip":
            place(sb._whoosh(rng, 0.45, 300, 5200), at - 0.3, -15)
            place(sb._hit(rng), at, -18)
        elif s["in"] == "torn":
            place(_rip(rng), at - 0.02, -16)
        else:
            place(sb._hit(rng), at, -24)
    for b in d["beats"]:
        if b["type"] == "stack" and not b.get("quietSfx"):
            for l in b["lines"]:
                if l.get("key"):
                    place(_pop(), l["at"], -26)
        if b["type"] == "top" and b.get("count") is not None:
            for k in range(6):
                place(_tick(rng), b["wordAt"] + k * 0.09, -30)
        if b["type"] == "cap" and PLAN.get("popBig") is not None:
            for g in (b.get("top"), b.get("bottom")):
                if g and g.get("big"):
                    place(_pop(), g["big"]["at"], PLAN["popBig"])
    makers = {"coin": lambda: _coin(rng), "bell": _bell, "pop": _pop, "whoosh": lambda: sb._whoosh(rng, 0.45, 300, 5200), "hit": lambda: sb._hit(rng)}
    for x in PLAN.get("sfx", []):
        sound = _load(x["file"]) if x.get("file") else makers[x["type"]]()
        if x.get("dur"):  # keep only the first "dur" seconds, fading out over the last 0.3 s
            sound = sound[:int(x["dur"] * SR)].copy()
            tail = min(len(sound), int(0.3 * SR))
            sound[len(sound) - tail:] *= np.linspace(1, 0, tail)
        place(sound, out_at(x["at"], "sfx"), x.get("db", -20))
    mix = np.clip(v + bed, -1, 1)
    tmp = f"{WORK}/{NAME}_mix.wav"
    with wave.open(tmp, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())
    subprocess.run([FF, "-v", "error", "-y", "-i", tmp, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "256k",
                    f"{WORK}/{NAME}_audio.m4a"], check=True)
    print("audio", round(n / SR, 3), "s")


if __name__ == "__main__":
    steps = sys.argv[2:] or ["data", "frames", "cutouts", "audio"]
    for s in steps:
        globals()[s]()
