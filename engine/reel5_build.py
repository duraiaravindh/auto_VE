"""Builds a reel5-style talking-head Reel (SalaryReel.tsx) from a plan written in seconds of the raw take.

Run from the AI Video Editor folder:  python engine/reel5_build.py stories/<story>-v1/plan.json [data] [frames] [broll] [audio]
With no steps it runs all four. The raw take and the clips are only read.

plan.json
  "raw"       the take
  "cold"      [[a, b], ...] stretches played first as a cold open (a later line teased up front)
  "parts"     [[a, b], ...] the body, in play order
  "tail"      seconds of end card after the last spoken frame
  "hflip"     true when the take was recorded mirrored (check poster text at full size, not a thumbnail)
  "shots"     [{"at", "zoom", "zoomTo"?, "in"?}]   face framing; "in": "whip" for an RGB smear cut
  "scenes"    full-screen layouts that replace the face: phone, wide, bill, frame, choice
  "overlays"  headlines, stacks, the draining bar, the orbiting symbols
  "subs"      [[start, end, text], ...] the on-screen subtitles (the user's own English)
  "broll"     [{"name", "file", "from", "seconds", "size"?, "vf"?}] clips turned into frames for the scenes (16:9 unless "size"
              says otherwise; "vf" runs first, e.g. a slow-down); name them <story>_<clip>, the seq folder is shared
  "music"     {"file", "from", "start", "rel", "duck"}   "start" is a raw time; "rel" is dB against the voice
  "quiet"     [[a, b], ...] the bed steps back 9 dB
  "sfx"       [{"at", "file", "db", "lead"?, "dur"?}]   "at": "end" means the start of the end card
Times are raw-take seconds in the body; a string "c<seconds>" is a time inside the cold open.
Writes remotion/public/seq/<name> (face), remotion/public/seq/<clip> (clips), <work>/<name>_audio.m4a and
remotion/src/<name>.json (output-time data).
"""
import glob
import json
import os
import subprocess
import sys
import wave

import numpy as np

sys.path.insert(0, "engine")
from analyze_references import FF
import soundbed as sb

FPS, SR = 30, sb.SR
PLAN = json.load(open(sys.argv[1], encoding="utf-8"))
NAME, RAW, WORK = PLAN["name"], PLAN["raw"], PLAN["work"]
SEQ = f"remotion/public/seq/{NAME}"
TIME_KEYS = ("start", "end", "at", "notifyAt", "or")

COLD = [(round(a * FPS), round(b * FPS)) for a, b in PLAN.get("cold", [])]
BODY = [(round(a * FPS), round(b * FPS)) for a, b in PLAN["parts"]]
PARTS = COLD + BODY
STARTS = list(np.cumsum([0] + [b - a for a, b in PARTS])[:-1])
FACE = int(sum(b - a for a, b in PARTS))
TAIL = round(PLAN.get("tail", 0) * FPS)
FRAMES = FACE + TAIL


def out_at(v, what=""):
    """Output seconds for a raw time: numbers are in the body, "c.." in the cold open, "end" is the end card."""
    if v == "end":
        return FACE / FPS
    cold = isinstance(v, str)
    f = float(v[1:] if cold else v) * FPS
    pool = [(p, o) for p, o in zip(PARTS, STARTS) if (p in COLD) == cold]
    for (a, b), o in pool:
        if a <= f < b:
            return round((o + f - a) / FPS, 3)
    for (a, b), o in pool:  # a time just outside a part's edge snaps onto it
        if a - 9 <= f <= b + 9:
            return round((o + min(max(f - a, 0), b - a)) / FPS, 3)
    raise SystemExit(f"{what} at {v} is not inside any kept part")


def convert(x, what="item"):
    if isinstance(x, list):
        # [text, time] and [text, time, look] pairs inside scenes and stacks
        if len(x) >= 2 and isinstance(x[0], str) and isinstance(x[1], (int, float)):
            return [x[0], out_at(x[1], what), *x[2:]]
        return [convert(y, what) for y in x]
    if not isinstance(x, dict):
        return x
    what = x.get("type", what)
    return {k: (out_at(v, f"{what} {k}") if (k in TIME_KEYS or k.endswith("At")) and isinstance(v, (int, float, str)) and k != "type" else convert(v, what))
            for k, v in x.items()}


def data():
    shots = []
    for s in PLAN["shots"]:
        shots.append({**{k: v for k, v in s.items() if k != "at"}, "from": round(out_at(s["at"], "shot") * FPS)})
    shots.sort(key=lambda s: s["from"])
    for a, b in zip(shots, shots[1:] + [{"from": FRAMES}]):
        a["to"] = b["from"]
    subs = [{"start": out_at(a, "sub"), "end": out_at(b, "sub"), "text": t} for a, b, t in PLAN["subs"]]
    for x, y in zip(subs, subs[1:]):
        if y["start"] < x["end"]:
            x["end"] = y["start"]
    scenes = [convert(s) for s in PLAN.get("scenes", [])]
    overlays = [convert(o) for o in PLAN.get("overlays", [])]
    for item in scenes + overlays + subs:
        if item["end"] <= item["start"]:
            raise SystemExit(f"ends before it starts: {item}")
    clips = {c["name"]: round(c["seconds"] * FPS) for c in PLAN.get("broll", [])}
    d = {"total": round(FRAMES / FPS, 3), "frames": FRAMES, "face": FACE, "seq": NAME, "clips": clips, "shots": shots,
         "scenes": scenes, "overlays": overlays, "subs": subs, "endCard": PLAN.get("endCard")}
    with open(f"remotion/src/{NAME}.json", "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    print("data", FRAMES, "frames,", round(FRAMES / FPS, 2), "s;", len(shots), "shots,", len(scenes), "scenes,", len(overlays), "overlays,", len(subs), "subs")
    return d


def frames():
    os.makedirs(SEQ, exist_ok=True)
    for f in glob.glob(f"{SEQ}/*.jpg"):
        os.remove(f)
    # one part at a time: a cold open taken from late in the take would make one graph buffer 4K frames until it runs out of memory
    grade = PLAN.get("grade")
    for (a, b), o in zip(PARTS, STARTS):
        pre = max(a - 60, 0)  # seek to 2 s before, then trim exactly by frame number
        # "src_filter": colour conversion applied first (HLG phone footage -> BT.709); "frame_size": [w, h] for a landscape take
        # that the composition crops itself (default 1440x2560 for a vertical face take); "fix_ts": OnePlus bunched DTS
        w, h = PLAN.get("frame_size", [1440, 2560])
        src = PLAN.get("src_filter")
        subprocess.run([FF, "-v", "error", "-y", *(["-fflags", "+igndts"] if PLAN.get("fix_ts") else []), "-ss", f"{pre / FPS:.3f}", "-i", RAW, "-vf",
                        f"select='between(n,{a - pre},{b - pre - 1})',setpts=N/{FPS}/TB,{src + ',' if src else ''}{'hflip,' if PLAN.get('hflip') else ''}"
                        f"scale={w}:{h}:flags=lanczos{',' + grade if grade else ''}",
                        "-fps_mode", "passthrough", "-frames:v", str(b - a), "-q:v", str(PLAN.get("jpeg_q", 1)), "-start_number", str(int(o)), f"{SEQ}/%05d.jpg"], check=True)
    n = len(glob.glob(f"{SEQ}/*.jpg"))
    if n != FACE:
        raise SystemExit(f"expected {FACE} face frames, got {n}")
    print("face frames", n)
    # "pygrade": {"lut", "face": [cx, cy], "script"?}: a Python grade run over the frames in place (e.g. engine/face_light.py, the soft warm face light)
    pg = PLAN.get("pygrade")
    if pg:
        script = pg.get("script", "engine/face_light.py")
        subprocess.run([sys.executable, script, SEQ, pg["lut"], str(pg["face"][0]), str(pg["face"][1]), str(pg.get("workers", 6))], check=True)


def broll():
    for c in PLAN.get("broll", []):
        out = f"remotion/public/seq/{c['name']}"
        os.makedirs(out, exist_ok=True)
        for f in glob.glob(f"{out}/*.jpg"):
            os.remove(f)
        n = round(c["seconds"] * FPS)
        subprocess.run([FF, "-v", "error", "-y", "-ss", str(c.get("from", 0)), "-i", c["file"], "-frames:v", str(n), "-an",
                        "-vf", f"{c['vf'] + ',' if c.get('vf') else ''}fps={FPS},scale={c.get('size', '1280:720')}:flags=lanczos,format=yuvj420p", "-q:v", "2", "-start_number", "0",
                        f"{out}/%05d.jpg"], check=True)
        got = len(glob.glob(f"{out}/*.jpg"))
        if got != n:
            raise SystemExit(f"{c['name']}: expected {n} frames, got {got}")
        print("clip", c["name"], got)


def _load(path):
    """A sound as mono floats, peak-normalised and trimmed to start 5 ms before its hit, so "at" is when you hear it."""
    raw = subprocess.run([FF, "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype=np.float32).astype(np.float64)
    x = x / max(np.abs(x).max(), 1e-9)
    return x[max(int(np.argmax(np.abs(x) > 0.1)) - int(0.005 * SR), 0):]


def audio():
    os.makedirs(WORK, exist_ok=True)
    voice = f"{WORK}/{NAME}_voice.wav"
    fmt = "aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo"
    # "declick": true removes mic-handling crackle (a hand on the clip mic) without touching the speech
    DECLICK = "adeclick=w=55:o=75:t=2:b=2,adeclick=w=20:o=50:t=1.5:b=2," if PLAN.get("declick") else ""
    pieces = "".join(f"[0:a]atrim=start={a / FPS}:end={b / FPS},asetpts=PTS-STARTPTS,{fmt},highpass=f=70,"
                     f"afade=t=in:d=0.008,afade=t=out:st={(b - a) / FPS - 0.012}:d=0.012[a{i}];" for i, (a, b) in enumerate(PARTS))
    joined = "".join(f"[a{i}]" for i in range(len(PARTS)))
    subprocess.run([FF, "-v", "error", "-y", "-i", RAW, "-filter_complex",
                    f"{pieces}{joined}concat=n={len(PARTS)}:v=0:a=1,{DECLICK}apad=pad_dur={TAIL / FPS}[a]", "-map", "[a]", "-ac", "2", voice], check=True)
    with wave.open(voice) as w:
        v = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).reshape(-1, 2) / 32768.0
    n = round(FRAMES / FPS * SR)
    v = np.pad(v, ((0, max(n - len(v), 0)), (0, 0)))[:n]

    mus = {"rel": -17, "duck": 0.45, **PLAN.get("music", {})}
    bed = np.zeros((n, 2))
    if mus.get("file"):
        s0 = int(out_at(mus.get("start", 0), "music") * SR) if "start" in mus else 0
        raw = subprocess.run([FF, "-v", "error", "-ss", str(mus.get("from", 0)), "-i", mus["file"], "-t", str((n - s0) / SR + 0.1), "-ac", "2",
                              "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
        trk = np.frombuffer(raw, dtype=np.float32).astype(np.float64).reshape(-1, 2)[:n - s0]
        bed[s0:s0 + len(trk)] = trk
        loud = lambda a: np.sqrt(np.mean(a[np.abs(a).max(1) > 0.01] ** 2))
        bed *= loud(v) / loud(bed) * sb._db(mus["rel"])
        level = np.ones(n)
        level[s0:s0 + int(0.25 * SR)] = np.linspace(0, 1, len(level[s0:s0 + int(0.25 * SR)]))
        for a, b in PLAN.get("quiet", []):
            s, e = int(out_at(a) * SR), int(out_at(b) * SR)
            ramp = int(0.4 * SR)
            level[s:e] *= sb._db(-9)
            level[max(s - ramp, 0):s] *= np.linspace(1, sb._db(-9), s - max(s - ramp, 0))
            level[e:e + ramp] *= np.linspace(sb._db(-9), 1, len(level[e:e + ramp]))
        fade = np.clip((n - np.arange(n)) / (0.7 * SR), 0, 1)
        env = np.convolve(np.abs(v[:, 0]), np.ones(2400) / 2400, mode="same")
        bed *= (level * fade * (1 - mus["duck"] * np.clip(env / 0.03, 0, 1)))[:, None]

    for x in PLAN.get("sfx", []):
        sound = _load(x["file"])
        if x.get("dur"):
            sound = sound[:int(x["dur"] * SR)].copy()
            tail = min(len(sound), int(0.3 * SR))
            sound[len(sound) - tail:] *= np.linspace(1, 0, tail)
        s = int((out_at(x["at"], "sfx") - x.get("lead", 0)) * SR)
        e = min(n, s + len(sound))
        if e > s:
            bed[max(s, 0):e] += sound[max(-s, 0):e - s, None] * sb._db(x.get("db", -20))
    mix = np.clip(v + bed, -1, 1)
    tmp = f"{WORK}/{NAME}_mix.wav"
    with wave.open(tmp, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())
    # two-pass loudness: measure, then a linear correction to -14 LUFS with the true peak kept under -1.5 dB
    m = subprocess.run([FF, "-hide_banner", "-i", tmp, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    st = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={st['input_i']}:measured_TP={st['input_tp']}:measured_LRA={st['input_lra']}"
          f":measured_thresh={st['input_thresh']}:offset={st['target_offset']}:linear=true")
    subprocess.run([FF, "-v", "error", "-y", "-i", tmp, "-af", ln, "-ar", "48000", "-c:a", "aac", "-b:a", "256k", f"{WORK}/{NAME}_audio.m4a"], check=True)
    print("audio", round(n / SR, 3), "s; source loudness", st["input_i"], "LUFS")


if __name__ == "__main__":
    for step in sys.argv[2:] or ["data", "frames", "broll", "audio"]:
        globals()[step]()
