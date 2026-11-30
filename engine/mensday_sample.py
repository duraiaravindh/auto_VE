"""Prepares the 11-second Men's Day sample: frames, person cutouts for the hook, and the sound mix.

Run from the AI Video Editor folder:  python engine/mensday_sample.py
The raw take is only read. Writes remotion/public/seq/mens (frames), remotion/public/seq/mens_cut
(cutouts for the hook), and stories/mensday-v1/work/sample_audio.m4a.
Two stretches of the take, frame-aligned and reordered for the hook: 119-339 (the four rules) first,
then 9-107 (the opening line) as the reveal, with the big word behind the head.
"""
import glob
import os
import subprocess
import sys
import wave

import numpy as np
import onnxruntime as ort
from PIL import Image

sys.path.insert(0, "engine")
from analyze_references import FF
import soundbed as sb

RAW = "1_raw/VID_20261118_064127_210_bsl.mp4"
SEQ = "remotion/public/seq/mens"
CUT = "remotion/public/seq/mens_cut"
WORK = "stories/mensday-v1/work"
PARTS = [(119, 339), (9, 107)]           # source frames [start, end), in output order
CUT_FROM = PARTS[0][1] - PARTS[0][0]     # output frames from here on get cutouts (the opening line)
HOOK = sum(b - a for a, b in PARTS) - CUT_FROM
MODEL = os.path.expanduser("~/.cache/seg/u2net_human_seg.onnx")
SR = sb.SR


def frames():
    os.makedirs(SEQ, exist_ok=True)
    for f in glob.glob(f"{SEQ}/*.jpg"):
        os.remove(f)
    pieces = "".join(f"[0:v]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS[v{i}];" for i, (a, b) in enumerate(PARTS))
    joined = "".join(f"[v{i}]" for i in range(len(PARTS)))
    graph = f"{pieces}{joined}concat=n={len(PARTS)}:v=1:a=0,scale=1440:2560:flags=lanczos,eq=contrast=1.04:saturation=1.06[v]"
    subprocess.run([FF, "-v", "error", "-y", "-i", RAW, "-filter_complex", graph, "-map", "[v]", "-q:v", "2", "-start_number", "0",
                    f"{SEQ}/%05d.jpg"], check=True)
    n = len(glob.glob(f"{SEQ}/*.jpg"))
    want = sum(b - a for a, b in PARTS)
    if n != want:
        raise SystemExit(f"expected {want} frames, got {n}")
    print("frames", n)


def cutouts():
    """Person cutouts for the top square of each hook frame, where the big word sits behind the head."""
    os.makedirs(CUT, exist_ok=True)
    sess = ort.InferenceSession(MODEL, providers=["CPUExecutionProvider"])
    name = sess.get_inputs()[0].name
    mean, std = np.array([0.485, 0.456, 0.406]), np.array([0.229, 0.224, 0.225])
    tops, masks = [], []
    for f in glob.glob(f"{CUT}/*.png"):
        os.remove(f)
    for i in range(CUT_FROM, CUT_FROM + HOOK):
        top = Image.open(f"{SEQ}/{i:05d}.jpg").convert("RGB").crop((0, 0, 1440, 1440))
        x = np.asarray(top.resize((320, 320), Image.LANCZOS), dtype=np.float32) / 255.0
        x = ((x / max(x.max(), 1e-6)) - mean) / std
        out = sess.run(None, {name: x.transpose(2, 0, 1)[None].astype(np.float32)})[0][0, 0]
        out = (out - out.min()) / max(out.max() - out.min(), 1e-6)
        masks.append(np.asarray(Image.fromarray((out * 255).astype(np.uint8)).resize((1080, 1080), Image.BICUBIC), dtype=np.float32) / 255)
        tops.append(top.resize((1080, 1080), Image.LANCZOS))
    for j, i in enumerate(range(CUT_FROM, CUT_FROM + HOOK)):
        # average with neighbours so the edge doesn't shimmer, then firm it up
        m = np.mean(masks[max(j - 1, 0):j + 2], axis=0)
        m = np.clip((m - 0.35) / 0.3, 0, 1)
        m = m * m * (3 - 2 * m)
        rgba = np.dstack([np.asarray(tops[j]), (m * 255).astype(np.uint8)])
        Image.fromarray(rgba).save(f"{CUT}/{i:05d}.png", optimize=False, compress_level=3)
    print("cutouts", HOOK)


def _rip(rng, seconds=0.32):
    """Paper tearing: bright noise chopped into fast irregular bursts."""
    n = int(seconds * SR)
    noise = rng.standard_normal(n)
    noise = noise - np.convolve(noise, np.ones(6) / 6, mode="same")
    chop = np.repeat(rng.random(n // 240 + 1) ** 2, 240)[:n]
    env = np.minimum(np.arange(n) / (0.01 * SR), 1) * np.exp(-np.arange(n) / (0.16 * SR))
    y = noise * chop * env
    return y / np.max(np.abs(y))


def _pop(rng):
    n = int(0.09 * SR)
    t = np.arange(n) / SR
    y = np.sin(2 * np.pi * (900 * t - 2600 * t * t)) * np.exp(-t * 45)
    return y / np.max(np.abs(y))


def audio():
    os.makedirs(WORK, exist_ok=True)
    voice = f"{WORK}/sample_voice.wav"
    pieces = "".join(f"[0:a]atrim=start={a / 30}:end={b / 30},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={(b - a) / 30 - 0.012}:d=0.012[a{i}];"
                     for i, (a, b) in enumerate(PARTS))
    joined = "".join(f"[a{i}]" for i in range(len(PARTS)))
    subprocess.run([FF, "-v", "error", "-y", "-i", RAW, "-filter_complex", f"{pieces}{joined}concat=n={len(PARTS)}:v=0:a=1,aresample=48000[a]",
                    "-map", "[a]", "-ac", "2", voice], check=True)
    with wave.open(voice) as w:
        v = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).reshape(-1, 2) / 32768.0
    n = len(v)
    rng = np.random.default_rng(7)
    bed = sb._pad(n, 2.4) * sb._db(-36) + sb._piano(n, 0.6, rng) * sb._db(-27)
    fade = np.minimum(np.arange(n) / (0.6 * SR), 1) * np.clip((n - np.arange(n)) / (0.5 * SR), 0, 1)
    bed *= fade[:, None]
    # a little room for the voice: the bed dips while he speaks
    env = np.convolve(np.abs(v[:, 0]), np.ones(2400) / 2400, mode="same")
    bed *= (1 - 0.45 * np.clip(env / 0.03, 0, 1))[:, None]

    def place(sound, at, db):
        s = int(at * SR)
        e = min(n, s + len(sound))
        bed[s:e] += sound[:e - s, None] * sb._db(db)

    for at in (57 / 30, 104 / 30):                                    # punch cuts between the rules
        place(sb._hit(rng), at, -22)
    place(sb._whoosh(rng, 0.45, 300, 5200), 158 / 30 - 0.3, -15)    # smear whip into "anyone"
    place(sb._hit(rng), 158 / 30, -18)
    for at in (0.99, 2.69, 4.61):                                     # key word lands
        place(_pop(rng), at, -26)
    place(_rip(rng), CUT_FROM / 30 - 0.02, -16)                       # torn paper into the reveal
    mix = np.clip(v + bed, -1, 1)
    tmp = f"{WORK}/sample_mix.wav"
    with wave.open(tmp, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())
    subprocess.run([FF, "-v", "error", "-y", "-i", tmp, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "256k",
                    f"{WORK}/sample_audio.m4a"], check=True)
    print("audio", round(n / SR, 3), "s")


if __name__ == "__main__":
    steps = sys.argv[1:] or ["frames", "cutouts", "audio"]
    for s in steps:
        globals()[s]()
