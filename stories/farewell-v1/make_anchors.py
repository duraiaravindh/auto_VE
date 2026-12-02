"""Take 4 timing anchors: transcript seconds (farewell.txt rows) -> file seconds of VID20261120190105.mp4.
Whisper in English mode (work/words_d.json, anchor_words.py) catches the English words; they are matched in order
against each transcript row's English text (monotonic alignment). Rows with 2+ matched words give an anchor (row start
-> first matched word time); anchors that break the order are dropped (longest increasing run), then thinned.
Writes work/anchors_d.json, used by flib.D().   python stories/farewell-v1/make_anchors.py
"""
import difflib
import json
import re
import sys

import numpy as np

sys.path.insert(0, "stories/farewell-v1")
from flib import ROWS, WORK  # noqa: E402

STOP = set("a an the and or but so to of in on at for is are was were be been i you we he she it they me my your our her his them this that "
           "what which who how when where why do did does done not no yes okay ok alright right hmm oh hey then now there here very just "
           "all any some one two with from by as if like say said tell told good super bro yeah sir".split())


def toks(s):
    return [w for w in re.findall(r"[a-z0-9]+", s.lower()) if len(w) > 3 and w not in STOP]


rows = ROWS["d"]
T = [(w, i) for i, (t, _, en) in enumerate(rows) for w in toks(en)]
W = [(w, t) for seg in json.load(open(f"{WORK}/words_d.json", encoding="utf-8")) for w0, t in seg["w"] for w in toks(w0)]
n, m = len(T), len(W)
print(n, "transcript words,", m, "spoken words")
S = np.zeros((n + 1, m + 1), np.float32)
B = np.zeros((n + 1, m + 1), np.int8)
sim_cache = {}


def sim(a, b):
    k = (a, b)
    if k not in sim_cache:
        sim_cache[k] = 1.0 if a == b else difflib.SequenceMatcher(None, a, b).ratio()
    return sim_cache[k]


# banded DP: transcript time scaled to file time, +-180 s window, keeps it fast
tt = np.array([rows[i][0] for _, i in T]) * (2867.5 / 3240)
wt = np.array([t for _, t in W])
for i in range(1, n + 1):
    lo = np.searchsorted(wt, tt[i - 1] - 180)
    hi = np.searchsorted(wt, tt[i - 1] + 180)
    S[i, :] = S[i - 1, :]
    B[i, :] = 1
    for j in range(max(1, lo), min(m, hi) + 1):
        best, bk = S[i - 1, j], 1
        if S[i, j - 1] > best:
            best, bk = S[i, j - 1], 2
        sc = sim(T[i - 1][0], W[j - 1][0])
        if sc >= 0.8 and S[i - 1, j - 1] + sc > best:
            best, bk = S[i - 1, j - 1] + sc, 3
        S[i, j], B[i, j] = best, bk
    for j in range(min(m, hi) + 1, m + 1):  # carry the best score to the right
        if S[i, j - 1] > S[i, j]:
            S[i, j], B[i, j] = S[i, j - 1], 2
pairs, i, j = [], n, m
while i > 0 and j > 0:
    if B[i, j] == 3:
        pairs.append((i - 1, j - 1))
        i, j = i - 1, j - 1
    elif B[i, j] == 1:
        i -= 1
    else:
        j -= 1
pairs.reverse()
hits = {}
for ti, wj in pairs:
    hits.setdefault(T[ti][1], []).append(W[wj][1])
anch = sorted((rows[k][0], min(v)) for k, v in hits.items() if len(v) >= 2)
# longest increasing run in file time
best = []
for a in anch:
    cand = [b for b in best if b[1][1] < a[1]]
    best.append((max(cand, key=lambda x: len(x[0]))[0] + [a] if cand else [a], a))
run = max((b[0] for b in best), key=len)
# drop anchors that imply an impossible speed between neighbours (a common word matched in the wrong row):
# the file runs about 0.88 s per transcript second, so a slope under 0.35 or over 2.2 is wrong
run = [[0, 0]] + [list(a) for a in run] + [[3240, 2867.5]]
while True:
    sl = [(run[k + 1][1] - run[k][1]) / max(1e-6, run[k + 1][0] - run[k][0]) for k in range(len(run) - 1)]
    bad = [k for k in range(1, len(run) - 1) if min(sl[k - 1], sl[k]) < 0.35 or max(sl[k - 1], sl[k]) > 2.2]
    if not bad:
        break

    def cost(k):  # how far the slopes around k sit from normal once k is removed (plus its other neighbours)
        r = run[:k] + run[k + 1:]
        s = [(r[q + 1][1] - r[q][1]) / max(1e-6, r[q + 1][0] - r[q][0]) for q in range(max(0, k - 2), min(len(r) - 1, k + 1))]
        return sum(abs(np.log(max(x, 1e-3) / 0.88)) for x in s)
    cand = sorted({c for k in bad for c in (k - 1, k, k + 1) if 0 < c < len(run) - 1})
    run.pop(min(cand, key=cost))
run = [tuple(a) for a in run[1:-1]]
# thin: at least 20 s apart
out = [[0, 0]]
for t, f in run:
    if t - out[-1][0] >= 20 and f > out[-1][1]:
        out.append([t, round(f, 2)])
out.append([3240, 2867.5])
json.dump(out, open(f"{WORK}/anchors_d.json", "w"))
r = np.array(out[1:-1], float)
print(len(pairs), "word matches;", len(anch), "rows anchored;", len(run), "in order;", len(out), "anchors kept")
print("ratio file/transcript over the take:", np.round(np.diff(r[:, 1]).sum() / np.diff(r[:, 0]).sum(), 3))
for t, f in out[::6]:
    print(f"  transcript {int(t // 60)}:{int(t % 60):02d} -> file {int(f // 60)}:{f % 60:04.1f}")
