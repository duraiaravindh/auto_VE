"""Turns the rough piece list into exact cut points: between two neighbouring pieces, 1 s windows every 0.1 s are
compared with the original at both offsets; the cut is where the second offset starts matching better.
Writes work/map4k_vp.json: [[vp_from, vp_to, offset]] covering Video Project 8 with no gaps."""
import json

import numpy as np

W = "stories/lunch-v1/work"
SR = 8000
A = np.fromfile(f"{W}/a4k.f32", np.float32)
X = np.fromfile(f"{W}/avp.f32", np.float32)
rough = [p for p in json.load(open(f"{W}/map4k.json"))["vp"] if p[1] - p[0] >= 16]


def sim(t, d):
    a = X[int(t * SR):int((t + 1.0) * SR)]
    s0 = int((t + d) * SR)
    b = A[s0:s0 + len(a)]
    if len(b) < len(a) or s0 < 0:
        return -1
    a = a - a.mean()
    b = b - b.mean()
    return float((a * b).sum() / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-9))


pieces = [list(rough[0])]
pieces[0][0] = 0.0
for p in rough[1:]:
    q = pieces[-1]
    lo, hi = max(q[0], p[0] - 2), min(q[1], p[1]) + 2  # the cut lies in the overlap of the two pieces' windows
    lo = min(lo, p[0])
    ts = np.arange(lo, hi, 0.1)
    s1 = np.array([sim(t, q[2]) for t in ts])
    s2 = np.array([sim(t, p[2]) for t in ts])
    better = s2 > s1
    # first time from which the new offset wins for the next 0.5 s
    cut = None
    for i in range(len(ts)):
        if better[i:i + 5].all():
            cut = round(float(ts[i]) + 0.5, 2)  # the 1 s window starts matching once half of it is past the cut
            break
    if cut is None:
        cut = round((p[0] + q[1]) / 2, 2)
    q[1] = cut
    pieces.append([cut, p[1], p[2]])
pieces[-1][1] = round(len(X) / SR, 2)
for a, b, d in pieces:
    print(f"vp {a:8.2f} - {b:8.2f}  ->  4K {a + d:8.2f} - {b + d:8.2f}   offset {d:+9.3f}")
json.dump(pieces, open(f"{W}/map4k_vp.json", "w"), indent=1)
