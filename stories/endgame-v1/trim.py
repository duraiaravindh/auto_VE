"""Find the speech in each talking-head take and write cuts.json (keep-ranges per take).
Speech = 20 ms frames above a level relative to the take's loudest speech; short gaps merged,
long pauses squeezed to PAUSE seconds."""
import json, subprocess, sys, numpy as np, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
RAW = ROOT / "1_raw/Talking head-20261216T205920Z-1-001/Talking head"
SR, HOP = 16000, 320            # 20 ms frames
MERGE, PAD, PAUSE = 0.30, 0.15, 0.30

# my file order -> (user's Audio number, role)
TAKES = {
 "VID20261217021904": (6, "doomsday_line"),
 "VID20261217021919": (7, "intro_h"),
 "VID20261217021942": (8, "m1_title"),
 "VID20261217022008": (9, "m2_timeheist"),
 "VID20261217022111": (10, "m3_thanos"),
 "VID20261217022134": (1, "m4_portal"),
 "VID20261217022150": (2, "m5_signatures"),
 "VID20261217022254": (3, "end_h"),
 "VID20261217022505": (4, "intro_v"),
 "VID20261217022530": (5, "end_v"),
}

def level(path):
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", str(SR),
                          "-af", "highpass=f=100,lowpass=f=4000", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
    n = len(x) // HOP
    rms = np.sqrt((x[:n*HOP].reshape(n, HOP) ** 2).mean(1)) + 1e-9
    return 20 * np.log10(rms), len(x) / SR

out = {}
for stem, (aud, role) in TAKES.items():
    db, dur = level(RAW / f"{stem}.mp4")
    thr = np.percentile(db, 95) - 18          # 18 dB under the loud speech
    on = db > thr
    segs, i = [], 0
    while i < len(on):
        if on[i]:
            j = i
            while j < len(on) and on[j]: j += 1
            segs.append([i*HOP/SR, j*HOP/SR]); i = j
        else: i += 1
    segs = [s for s in segs if s[1]-s[0] >= 0.10]           # drop clicks
    merged = []
    for s in segs:
        if merged and s[0] - merged[-1][1] < MERGE: merged[-1][1] = s[1]
        else: merged.append(s)
    # pad, and squeeze long pauses to PAUSE
    keep = []
    for s in merged:
        a, b = max(0, s[0]-PAD), min(dur, s[1]+PAD)
        if keep and a - keep[-1][1] < PAUSE: keep[-1][1] = b
        else: keep.append([a, b])
    out[role] = {"file": stem, "audio_no": aud, "dur": round(dur, 2), "thr_db": round(float(thr), 1),
                 "keep": [[round(a, 2), round(b, 2)] for a, b in keep]}
    total = sum(b-a for a, b in keep)
    print(f"{role:14s} {stem}  {dur:5.1f}s -> {total:4.1f}s  {out[role]['keep']}")
(pathlib.Path(__file__).parent / "cuts.json").write_text(json.dumps(out, indent=1))
