"""Speech/pause blocks for every lunch recording (50 ms loudness frames), saved to work/blocks.json for plan checking."""
import json
import subprocess

import numpy as np

SRC = {"p1": "1_raw/Video Project 8 (1)-part1.mp4", "p2": "1_raw/Video Project 8 (1)-part2.mp4", "p3": "1_raw/Video Project 8 (1)-part3.mp4",
       "p4": "1_raw/Video Project 8 (1)-part4.mp4", "l2": "1_raw/lunch002 (1).mp4"}
out = {}
for k, f in SRC.items():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32)
    e = np.array([20 * np.log10(np.sqrt(np.mean(x[i:i + 800] ** 2)) + 1e-9) for i in range(0, len(x) - 800, 800)])
    thr = np.percentile(e, 12) + 9
    loud = np.percentile(e, 97)
    on = e > thr
    blocks, i = [], 0
    while i < len(on):
        j = i
        while j < len(on) and on[j] == on[i]:
            j += 1
        blocks.append([bool(on[i]), i, j])
        i = j
    merged = []
    for b in blocks:  # pauses under 0.35 s belong to the speech around them
        if merged and not b[0] and (b[2] - b[1]) * 0.05 < 0.35:
            merged[-1][2] = b[2]
        elif merged and b[0] and merged[-1][0]:
            merged[-1][2] = b[2]
        else:
            merged.append(b)
    out[k] = [{"s": round(a * 0.05, 2), "e": round(b * 0.05, 2), "speech": sp, "peak": round(float(e[a:b].max()), 1),
               "laugh_or_loud": bool(sp and e[a:b].max() >= loud)} for sp, a, b in merged]
    print(k, len(out[k]), "blocks")
json.dump(out, open("stories/lunch-v1/work/blocks.json", "w"), indent=0)
