"""Speech / pause map of a stretch of a source, for choosing cut points.

Run from the AI Video Editor folder:  python engine/speechmap.py <clip> <from_s> <to_s> [min_pause_s]
Prints blocks like "12.34-15.10 speech (peak -9 dB)" and "15.10-15.62 pause"; loud peaks (likely laughs) are marked.
"""
import subprocess
import sys

import numpy as np

clip, a, b = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
gap = float(sys.argv[4]) if len(sys.argv) > 4 else 0.25
raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-t", str(b - a), "-i", clip, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
x = np.frombuffer(raw, np.float32)
hop = 800  # 50 ms
e = np.array([20 * np.log10(np.sqrt(np.mean(x[i:i + hop] ** 2)) + 1e-9) for i in range(0, len(x) - hop, hop)])
floor = np.percentile(e, 12)
thr = floor + 9
on = e > thr
blocks, i = [], 0
while i < len(on):
    j = i
    while j < len(on) and on[j] == on[i]:
        j += 1
    blocks.append([on[i], i, j])
    i = j
# merge short pauses into speech
merged = []
for blk in blocks:
    if merged and not blk[0] and (blk[2] - blk[1]) * 0.05 < gap:
        merged[-1][2] = blk[2]
    elif merged and blk[0] and merged[-1][0]:
        merged[-1][2] = blk[2]
    else:
        merged.append(blk)
loud = np.percentile(e, 97)
for s, i, j in merged:
    t0, t1 = a + i * 0.05, a + j * 0.05
    if s:
        pk = e[i:j].max()
        print(f"{t0:7.2f}-{t1:7.2f} speech {t1 - t0:4.1f}s peak {pk:5.1f}{'  LOUD' if pk >= loud else ''}")
    else:
        print(f"{t0:7.2f}-{t1:7.2f}   pause {t1 - t0:4.1f}s")
print(f"floor {floor:.1f} dB, threshold {thr:.1f}")
