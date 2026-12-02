"""Maps Video Project 8 (and lunch002) time to the 4K original by matching sound.

Windows of 12 s, every 4 s, are located in the original by correlating loudness envelopes (100 per second), then
refined to the sample on the raw 8 kHz audio. Consecutive windows with the same offset form one continuous piece;
a change of offset is a cut in the Video Project 8 edit. Writes work/map4k.json: {source: [[from, to, offset]]}.
"""
import json
import sys

import numpy as np

W = "stories/lunch-v1/work"
SR = 8000


def env(x):
    hop = SR // 100
    n = len(x) // hop
    e = np.log10(np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-6)
    return (e - e.mean()) / (e.std() + 1e-9)


A = np.fromfile(f"{W}/a4k.f32", np.float32)
EA = env(A)
FA = None


def locate(xw):
    """Best offset (seconds into the original) for a short window, and its correlation strength."""
    global FA
    ew = env(xw)
    ew = (ew - ew.mean()) / (ew.std() + 1e-9)
    L = len(EA) + len(ew)
    nfft = 1 << (L - 1).bit_length()
    if FA is None or len(FA) != nfft // 2 + 1:
        FA = np.fft.rfft(EA, nfft)
    c = np.fft.irfft(FA * np.conj(np.fft.rfft(ew, nfft)), nfft)[:len(EA) - len(ew)]
    # normalise by local energy of the original envelope
    cs = np.cumsum(np.concatenate([[0], EA ** 2]))
    loc = np.sqrt(cs[len(ew):len(ew) + len(c)] - cs[:len(c)]) + 1e-9
    score = c / loc / np.sqrt((ew ** 2).sum())
    k = int(np.argmax(score))
    # refine on raw audio within +-30 ms
    t0 = k / 100
    a0 = int(t0 * SR) - 240
    seg = A[max(0, a0):a0 + len(xw) + 480]
    if len(seg) > len(xw):
        r = np.correlate(seg - seg.mean(), xw - xw.mean(), "valid")
        t0 = (max(0, a0) + int(np.argmax(r))) / SR
    return t0, float(score[k])


out = {}
for key, name in (("vp", "avp"), ("l2", "al2")):
    X = np.fromfile(f"{W}/{name}.f32", np.float32)
    dur = len(X) / SR
    rows = []
    t = 0.0
    while t + 12 <= dur:
        off, sc = locate(X[int(t * SR):int((t + 12) * SR)])
        rows.append((t, off - t, sc))
        t += 4.0
    # group windows into pieces with a constant offset (within 60 ms)
    pieces = []
    for t, d, sc in rows:
        if sc < 0.5:
            continue
        if pieces and abs(pieces[-1][2] - d) < 0.06:
            pieces[-1][1] = t + 12
        else:
            pieces.append([t, t + 12, d])
    out[key] = [[round(a, 2), round(b, 2), round(d, 3)] for a, b, d in pieces]
    low = sum(1 for r in rows if r[2] < 0.5)
    print(key, f"{dur:.0f}s,", len(rows), "windows,", low, "weak;", len(pieces), "pieces")
    for a, b, d in out[key]:
        print(f"   {key} {a:7.1f}-{b:7.1f}  ->  original {a + d:8.2f}-{b + d:8.2f}   (offset {d:+.3f})")
json.dump(out, open(f"{W}/map4k.json", "w"), indent=1)
