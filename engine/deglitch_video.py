"""Smooth phone stutters in a long-form base cut: frames the phone repeated (2+ identical frames, then a jump) are
redrawn from the motion between the good frames on either side (optical flow), so the picture moves evenly.
The frame count and timing never change, so sound, graphics and subtitles stay in sync.

Run with the tools environment (needs opencv):
    ~/.video-skill/Scripts/python.exe engine/deglitch_video.py <edit.json>
It works on <work>/<name>/video.mp4 (from longform.py's "video" step), only inside clips from the sources listed in
the plan's "deglitch" (default: every source), never on inserted clips or cards, and replaces video.mp4 when done
(the original is kept as video_raw.mp4). Then run longform.py's "final" step again.
"""
import json
import os
import subprocess
import sys

import cv2
import numpy as np

E = json.load(open(sys.argv[1], encoding="utf-8"))
FPS = E.get("fps", 30)
W, H = E.get("size", (1920, 1080))
TMP = f"{E['work']}/{E['name']}"
SRC = f"{TMP}/video.mp4"
RAW = f"{TMP}/video_raw.mp4"
keys = set(E.get("deglitch", E["sources"].keys()))


def frames_of(c):
    if "insert" in c:
        return round(c["dur"] * FPS)
    if "card" in c:
        return round(c["card"] * FPS)
    if "freeze" in c:
        return round(c["freeze"] * FPS)
    return int(round((round(c["out"] * FPS) - round(c["in"] * FPS)) / c.get("speed", 1)))


ok = np.zeros(0, bool)  # frames where smoothing is allowed
spans = []
pos = 0
for c in E["clips"]:
    n = frames_of(c)
    if c.get("src") in keys and "in" in c and c.get("speed", 1) == 1:
        spans.append((pos, pos + n))
    pos += n
total = pos
allowed = np.zeros(total, bool)
for a, b in spans:
    allowed[a:b] = True

# keep an existing raw copy only if it is newer than video.mp4 (a re-run after smoothing); a fresh base cut
# from the "video" step replaces a stale raw copy from an earlier edit
if not os.path.exists(RAW) or os.path.getmtime(SRC) > os.path.getmtime(RAW):
    os.replace(SRC, RAW)

# pass 1: find repeated frames on a small grey copy
small = subprocess.Popen(["ffmpeg", "-v", "error", "-i", RAW, "-fps_mode", "passthrough", "-vf", "scale=320:180:flags=area,format=gray", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
same, prev = [], None
while True:
    b = small.stdout.read(320 * 180)
    if len(b) < 320 * 180:
        break
    f = np.frombuffer(b, np.uint8).astype(np.int16)
    same.append(prev is not None and np.abs(f - prev).mean() < 0.12)
    prev = f
small.wait()
same = np.array(same + [False] * max(0, total - len(same)))[:total]
runs, i = [], 0
while i < total:
    if same[i]:
        j = i
        while j < total and same[j]:
            j += 1
        k0, k1 = i - 1, j  # good frame before, next new frame
        # 2+ repeats, inside phone footage, with both neighbours in the same clip span
        if j - i >= 2 and k0 >= 0 and k1 < total and allowed[k0] and allowed[k1] and any(a <= k0 and k1 < b for a, b in spans):
            runs.append((k0, k1))
        i = j
    else:
        i += 1
print("stutters to smooth:", len(runs))


def tween(f0, f1, t):
    g0, g1 = cv2.cvtColor(f0, cv2.COLOR_BGR2GRAY), cv2.cvtColor(f1, cv2.COLOR_BGR2GRAY)
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    fw, bw = dis.calc(g0, g1, None), dis.calc(g1, g0, None)
    h, w = g0.shape
    gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    a = cv2.remap(f0, gx - t * fw[..., 0], gy - t * fw[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    b = cv2.remap(f1, gx - (1 - t) * bw[..., 0], gy - (1 - t) * bw[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(a, 1 - t, b, t, 0)


# pass 2: full-size frames through, stutters redrawn, re-encoded at the same quality as the base cut
fix = {}
for k0, k1 in runs:
    for k in range(k0 + 1, k1):
        fix[k] = (k0, k1)
need = {k for r in runs for k in r}
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", RAW, "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
encp = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                         "-c:v", "libx264", "-crf", "13", "-preset", "medium", "-g", str(FPS * 2), "-pix_fmt", "yuv420p",
                         "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", SRC], stdin=subprocess.PIPE)
size = W * H * 3
keep, held, n = {}, [], 0
while True:
    b = dec.stdout.read(size)
    if len(b) < size:
        break
    f = np.frombuffer(b, np.uint8).reshape(H, W, 3)
    if n in need:
        keep[n] = f
    if n in fix:  # a repeated frame: held back until the run's next real frame arrives
        held.append(n)
    else:
        for m in held:  # n is that next real frame: draw the in-betweens from the motion
            k0, k1 = fix[m]
            encp.stdin.write(tween(keep[k0], keep[k1], (m - k0) / (k1 - k0)).tobytes())
        held = []
        encp.stdin.write(f.tobytes())
    n += 1
for m in held:
    encp.stdin.write(keep[fix[m][0]].tobytes())
encp.stdin.close()
encp.wait()
dec.wait()
print("deglitch:", len(runs), "stutters smoothed,", n, "frames (want", total, ")")
