"""Finds and removes the fixed sparkle watermark that AI video tools add to B-roll.

Run from the AI Video Editor folder:
  python engine/watermark.py check  2_broll            # which clips carry the mark, and how strongly
  python engine/watermark.py learn  2_broll            # (re)measure the mark from clips that carry it
  python engine/watermark.py clean  2_broll 2_broll/clean   # cleaned copies; originals are only read
  add --mark=sparkle_wide for 16:9 clips; a single file works in place of a folder

How it works: the mark is a half-transparent white shape blended into every frame at a fixed place,
  seen = a * white + (1 - a) * picture
so with its strength `a` measured per pixel (engine/watermarks/<name>.npy), the picture comes back as
  picture = (seen - a * white) / (1 - a).
A second mark that moves with the picture (seen in the first ~2 s of some clips) can't be reversed this
way: use those clips from about 2 s on. The invisible SynthID marker is not touched.
"""
import glob
import json
import os
import subprocess
import sys
from collections import deque

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analyze_references import FF, FP
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
STORE = os.path.join(HERE, "watermarks")
# the sparkle star: a search box in 720x1280 source pixels (scaled for other sizes)
MARKS = {"sparkle": {"box": [540, 1095, 130, 130], "size": [720, 1280]},
         # the same star on 16:9 clips (e.g. the Koottanchoru series intro), bottom right
         "sparkle_wide": {"box": [1680, 820, 180, 160], "size": [1920, 1080]}}


def size_of(path):
    w, h = subprocess.run([FP, "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0", path],
                          capture_output=True, text=True, check=True).stdout.strip().split(",")
    return int(w), int(h)


def fps_of(path):
    a, b = subprocess.run([FP, "-v", "error", "-select_streams", "v", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", path],
                          capture_output=True, text=True, check=True).stdout.strip().split("/")
    return float(a) / float(b)


def frames(path, w, h, start=0.0, fps=None):
    vf = (f"fps={fps}," if fps else "") + f"scale={w}:{h},format=rgb24"
    raw = subprocess.run([FF, "-v", "error", "-ss", str(start), "-i", path, "-vf", vf, "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.uint8).reshape(-1, h, w, 3)


def blur(g, r):
    return np.asarray(Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), dtype=np.float32)


def fast_blur(a, s):
    """Gaussian blur of an (h, w[, c]) float array in its own precision, edges repeated."""
    r = int(3 * s) + 1
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / s) ** 2)
    k /= k.sum()
    pad = [(r, r), (r, r)] + [(0, 0)] * (a.ndim - 2)
    p = np.pad(a, pad, mode="edge")
    h, w = a.shape[:2]
    p = sum(k[i] * p[i:i + h] for i in range(2 * r + 1))
    return sum(k[i] * p[:, i:i + w] for i in range(2 * r + 1))


def blur_masked(img, keep, r):
    num = blur(img * keep, r)
    den = blur(keep * 255, r) / 255
    return num / np.maximum(den, 1e-3)


def clips(folder):
    if os.path.isfile(folder):  # a single clip works too
        return [folder]
    return sorted(p for p in glob.glob(os.path.join(folder, "*.mp4")) if os.path.isfile(p))


def learn(folder, name="sparkle"):
    m = MARKS[name]
    x0, y0, bw, bh = m["box"]
    W, H = m["size"]
    lift, crops = [], []
    for p in clips(folder):
        fr = frames(p, W, H, start=1.6, fps=8)[:, y0:y0 + bh, x0:x0 + bw].astype(np.float32).mean(axis=3)
        crops.append(fr)
        lift += [g - blur(g, 9) for g in fr]
    shape = np.mean(lift, axis=0)
    # the mark is the connected blob around the strongest steady lift
    core = shape > 0.35 * shape.max()
    cy, cx = np.unravel_index(np.argmax(shape), shape.shape)
    blob = np.zeros(core.shape, dtype=np.uint8)
    q = deque([(cy, cx)])
    blob[cy, cx] = 1
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            v, u = y + dy, x + dx
            if 0 <= v < bh and 0 <= u < bw and core[v, u] and not blob[v, u]:
                blob[v, u] = 1
                q.append((v, u))
    mask = (np.asarray(Image.fromarray(blob * 255).filter(ImageFilter.MaxFilter(5))) > 0).astype(np.float32)
    keep = 1 - np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7)), dtype=np.float32) / 255
    est = []
    for fr in crops:
        for g in fr:
            bg = blur_masked(g, keep, 7)
            est.append(np.where(bg < 200, (g - bg) / np.maximum(255 - bg, 1), np.nan))
    alpha = np.clip(np.nan_to_num(np.nanmedian(np.array(est), axis=0)), 0, 0.9)
    alpha *= np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)), dtype=np.float32) / 255
    alpha = blur(alpha * 255, 0.6) / 255
    os.makedirs(STORE, exist_ok=True)
    np.save(os.path.join(STORE, f"{name}.npy"), alpha)
    print(f"{name}: {int(mask.sum())} pixels, peak strength {alpha.max():.2f}, from {len(clips(folder))} clips")


def score(path, name="sparkle"):
    """How strongly the mark's shape shows in a clip: near 1 when present, near 0 when not."""
    m = MARKS[name]
    alpha = np.load(os.path.join(STORE, f"{name}.npy"))
    x0, y0, bw, bh = m["box"]
    W, H = m["size"]
    fr = frames(path, W, H, start=1.6, fps=4)[:, y0:y0 + bh, x0:x0 + bw].astype(np.float32).mean(axis=3)
    lift = np.mean([g - blur(g, 9) for g in fr], axis=0)
    a = alpha - alpha.mean()
    l = lift - lift.mean()
    return float((a * l).sum() / (np.sqrt((a * a).sum() * (l * l).sum()) + 1e-9))


def check(folder, name="sparkle"):
    out = {}
    for p in clips(folder):
        s = score(p, name)
        out[os.path.basename(p)] = round(s, 2)
        print(f"{'MARK' if s > 0.18 else 'clean'}  {s:5.2f}  {os.path.basename(p)}")
    return out


def clean(folder, out_folder, name="sparkle"):
    m = MARKS[name]
    alpha0 = np.load(os.path.join(STORE, f"{name}.npy"))
    os.makedirs(out_folder, exist_ok=True)
    for p in clips(folder):
        if score(p, name) <= 0.18:
            print("no mark, skipped", os.path.basename(p))
            continue
        out = os.path.join(out_folder, os.path.basename(p))
        if os.path.exists(out):
            print("exists, skipped", out)
            continue
        w, h = size_of(p)
        sx, sy = w / m["size"][0], h / m["size"][1]
        x0, y0, bw, bh = (round(v * s) for v, s in zip(m["box"], (sx, sy, sx, sy)))
        alpha = np.asarray(Image.fromarray((alpha0 * 255).astype(np.uint8)).resize((bw, bh), Image.BILINEAR), dtype=np.float32)[..., None] / 255
        fps = fps_of(p)
        enc = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
                                "-i", p, "-map", "0:v", "-map", "1:a?", "-c:a", "copy", "-c:v", "libx264", "-crf", "14", "-preset", "medium",
                                "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", out], stdin=subprocess.PIPE)
        # the mark's soft rim can't be reversed exactly (it leaves a faint dark outline), so a thin band along the
        # rim is rebuilt from the corrected pixels on both sides of it (a small diffusion inpaint)
        a2 = alpha[..., 0]
        gy, gx = np.gradient(a2)
        gm = np.hypot(gx, gy)
        band = np.asarray(Image.fromarray(((gm > 0.12 * gm.max()) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7))) > 0
        known = ~band
        for fr in frames(p, w, h):
            f = fr.astype(np.float32)
            box = f[y0:y0 + bh, x0:x0 + bw]
            fixed = np.clip((box - alpha * 255) / (1 - alpha), 0, 255)
            filled = fixed.copy()
            for _ in range(40):
                filled = fast_blur(filled, 1.5)
                filled[known] = fixed[known]
            f[y0:y0 + bh, x0:x0 + bw] = filled
            enc.stdin.write(f.astype(np.uint8).tobytes())
        enc.stdin.close()
        enc.wait()
        print("cleaned", out)


if __name__ == "__main__":
    cmd, folder = sys.argv[1], sys.argv[2]
    name = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--mark=")), "sparkle")
    if cmd == "learn":
        learn(folder, name)
    elif cmd == "check":
        check(folder, name)
    elif cmd == "clean":
        clean(folder, sys.argv[3], name)
    else:
        raise SystemExit(__doc__)
