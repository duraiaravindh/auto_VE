"""Move each corner graphic off people's faces. Run after longform.py's "gfx" step (it needs gfx_times.json):
    ~/.video-skill/Scripts/python.exe stories/farewell-v1/place_gfx.py stories/farewell-v1/farewell1.json
For every graphic it grabs three frames from the source under it, finds faces (OpenCV YuNet, work/models/yunet.onnx),
tries each allowed spot (left/right x top/middle/bottom) and keeps the one covering the least face area, away from
the subtitle strip. Writes work/place_<name>.json ({index: {side, y}}); flib.finish() applies it, so rebuild the plan
and run the gfx step again. Graphic coordinates are the 1920x1080 Remotion canvas (the source is 2x that).
"""
import json
import math
import subprocess
import sys

import cv2
import numpy as np

E = json.load(open(sys.argv[1], encoding="utf-8"))
FPS = E["fps"]
TMP = f"{E['work']}/{E['name']}"
items = json.load(open(f"{TMP}/gfx_times.json", encoding="utf-8"))
det = cv2.FaceDetectorYN.create(f"{E['work']}/models/yunet.onnx", "", (1280, 720), 0.55, 0.3, 5000)

# timeline: (start s, end s, clip)
tl, pos = [], 0
for c in E["clips"]:
    n = round(c.get("card", 0) * FPS) if "card" in c else round(c["dur"] * FPS) if "insert" in c else round(c["out"] * FPS) - round(c["in"] * FPS)
    tl.append((pos / FPS, (pos + n) / FPS, c))
    pos += n


def faces_at(t):
    for a, b, c in tl:
        if a <= t < b:
            if "src" not in c:
                return []
            st = c["in"] + (t - a)
            raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{st:.2f}", "-i", E["sources"][c["src"]], "-frames:v", "1",
                                  "-vf", "scale=1280:720", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
            if len(raw) < 1280 * 720 * 3:
                return []
            img = np.frombuffer(raw, np.uint8).reshape(720, 1280, 3).copy()
            if c.get("vf"):  # dark stretch: brighten for the detector
                img = cv2.convertScaleAbs(img, alpha=1.8, beta=20)
            _, f = det.detect(img)
            out = []
            for x, y, w, h in ([] if f is None else f[:, :4]):
                x, y, w, h = x * 1.5, y * 1.5, w * 1.5, h * 1.5  # to the 1920x1080 canvas
                out.append((x - 0.8 * w, y - 1.0 * h, x + 1.8 * w, y + 2.0 * h))  # face + hair + chin, with room around
            return out
    return []


def tw(text, size, k=0.47):
    return len(text or "") * size * k


def boxes(it):
    """Candidate (side, y, box) for a graphic; box = (x0, y0, x1, y1). The first candidate is the preferred spot."""
    k, p = it["kind"], it["p"]
    if k == "burst":
        w, h, ys, edge = p.get("w", 560), p.get("h", 340), [40, 300, 540], 40
    elif k == "bubble":
        size = p.get("size", 64)
        w = min(820, max(tw(p.get("text"), size), tw(p.get("lead"), 28, 0.55)) + 92)
        lines = math.ceil((tw(p.get("text"), size) + 80) / 820)
        w, h, ys, edge = w, 32 + lines * size * 1.05 + (34 if p.get("lead") else 0) + 62, [50, 300, 540], 50
    elif k == "chapter":
        w, h, ys, edge = tw(p.get("title"), p.get("size", 70)) + 90, 150, [44, 300, 560], 50
    elif k == "meanwhile":
        tx = tw(p.get("text"), p.get("size", 52), 0.45) + 64
        w, h, ys, edge = min(900, tx), 30 + 62 * math.ceil(tx / 900), [44, 300, 560], 50
    elif k == "char":
        w = max(tw(p.get("name"), 72, 0.45) + 64, tw(p.get("title"), 30, 0.62) + 56)
        w, h, ys, edge = w, 145, [770, 560, 300, 60], 50
    elif k == "note":
        w, h, ys, edge = min(1100, tw(p.get("text"), 46, 0.5) + 60), 80, [44, 300, 560], 50
    elif k == "mood":
        w, h, ys, edge = 130 + tw(p.get("text") or p.get("mood", "funny"), 46, 0.52) + 50, 80, [44, 300, 560], 50
    elif k == "react":
        w, h, ys, edge = tw(p.get("text"), p.get("size", 84), 0.5) + 70, p.get("size", 84) + 30, [80, 330, 600], 40  # text-only label
    elif k == "stamp":
        w, h, ys, edge = tw(p.get("text"), p.get("size", 70), 0.55) + 90, 110 + (28 if p.get("sub") else 0), [90, 330, 600], 50
    elif k == "thought":
        w, h, ys, edge = 460, 320, [40, 260, 480], 50
    elif k == "versus":
        w, h, ys, edge = 880, 180, [44, 300, 600], 40
    elif k == "meter":
        w, h, ys, edge = 460, 330, [60, 300, 560], 50
    elif k == "polaroid":
        pw = p.get("w", 420)
        w, h, ys, edge = pw + 40, pw * 9 / 16 + 110, [70, 330], 60
    else:
        return []
    out = []
    for y in ys:
        sides = [p.get("side", "left"), "right" if p.get("side", "left") == "left" else "left"]
        for side in (sides[:1] if k == "char" else sides):  # a name card stays on its person's side
            x0 = edge if side == "left" else 1920 - edge - w
            out.append((side, y, (x0 - 15, y - 15, x0 + w + 25, y + h + 25)))
    return out


def key(it):
    p = it["p"]
    return f"{it['kind']}|{p.get('text') or p.get('name') or p.get('title')}"


def overlap(a, b):
    return max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))


SUBS = (260, 925, 1660, 1080)  # the subtitle strip at the bottom
place = {}
placed = []  # (t0, t1, box)
for it in items:  # the corner BLOOPERS badge is fixed (top right): keep other graphics off it
    if it["kind"] == "badge":
        side = it["p"].get("side", "right")
        x0 = 40 if side == "left" else 1920 - 40 - 260
        placed.append((it["at"], it["at"] + it["frames"] / FPS, (x0 - 15, 30, x0 + 275, 120)))
for i, it in enumerate(items):
    if it["kind"] == "arrow" and "tx" in it["p"]:
        continue  # aimed by hand in the plan
    if it["kind"] == "arrow":
        # aim at the face nearest the hint (p["hx"], 0..1 across the frame); the label goes above that head
        t = it["at"] + 0.4
        fl = faces_at(t)
        if fl:
            cents = []
            for b in fl:
                fw, fh = (b[2] - b[0]) / 2.6, (b[3] - b[1]) / 3.0
                cents.append((b[0] + 1.3 * fw, b[1] + 1.5 * fh, fw))
            cx, cy, fw = min(cents, key=lambda c: abs(c[0] - it["p"].get("hx", 0.5) * 1920))
            right = cx < 960
            lx = min(max(260, cx + (380 if right else -380)), 1660)
            ly = max(110, cy - 2.6 * fw - 40)
            place[str(i)] = {"key": key(it), "tx": round(cx + (1.0 * fw if right else -1.0 * fw)), "ty": round(cy - 0.6 * fw), "lx": round(lx), "ly": round(ly)}
            print(f"{i:2d} arrow     {it['p'].get('text', '')[:28]:28s} -> face at x{cx:5.0f} y{cy:5.0f}")
        continue
    cand = boxes(it)
    if not cand:
        continue
    d = it["frames"] / FPS
    fs = [faces_at(it["at"] + d * q) for q in (0.15, 0.5, 0.85)]
    best = None
    for rank, (side, y, bx) in enumerate(cand):
        area = (bx[2] - bx[0]) * (bx[3] - bx[1])
        hit = np.mean([sum(overlap(bx, f) for f in ff) / area + 0.3 * any(overlap(bx, f) > 0 for f in ff) for ff in fs]) + 0.6 * overlap(bx, SUBS) / area
        clash = sum(overlap(bx, q) for t0, t1, q in placed if t0 < it["at"] + d and it["at"] < t1)
        score = hit + 2.0 * clash / area + 0.5 * (clash > 0) + 0.015 * rank
        if best is None or score < best[0]:
            best = (score, side, y, hit)
    nf = max(len(ff) for ff in fs)
    first = cand[0]
    moved = (best[1], best[2]) != (first[0], first[1])
    print(f"{i:2d} {it['kind']:9s} {str(it['p'].get('text') or it['p'].get('name') or it['p'].get('title'))[:28]:28s} faces {nf}  "
          f"-> {best[1]:5s} y{best[2]:4d}  cover {best[3]:.2f}{'  (moved)' if moved else ''}")
    place[str(i)] = {"key": key(it), "side": best[1], "y": best[2]}
    placed.append((it["at"], it["at"] + d, [b for sd, yy, b in cand if sd == best[1] and yy == best[2]][0]))
json.dump(place, open(f"{E['work']}/place_{E['name']}.json", "w"), indent=1)
