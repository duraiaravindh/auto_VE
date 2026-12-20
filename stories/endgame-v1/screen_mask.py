"""Static screen-area masks for a theatre clip window (handheld, so dilated generously).

region.png : white where the cinema screen is (blur everything here)
lower.png  : bottom part of the screen area, where audience heads/hands may stay sharp
Usage: python screen_mask.py <clip> <start> <dur> <out_prefix>
"""
import subprocess, sys, pathlib
import numpy as np
from PIL import Image, ImageFilter

W, H = 1080, 1920

def frames(clip, ss, dur, w, h, fps=2):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-t", str(dur), "-i", str(clip),
                          "-vf", f"fps={fps},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},format=gray",
                          "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w)

def build(clip, ss, dur, prefix, thr=26):
    sw, sh = W // 4, H // 4
    f = frames(clip, ss, dur, sw, sh)
    mx = np.percentile(f, 90, axis=0)            # bright at least 10% of the time
    m = (mx > thr).astype(np.uint8) * 255
    # fill each row between its first and last screen pixel (screen is a convex-ish band)
    for y in range(sh):
        xs = np.nonzero(m[y])[0]
        if len(xs) > sw * 0.15: m[y, xs[0]:xs[-1] + 1] = 255
        else: m[y] = 0
    im = Image.fromarray(m).filter(ImageFilter.MaxFilter(9))          # ~ +16 px at full size
    rows = np.nonzero(np.array(im).max(1))[0]
    top, bot = rows[0], rows[-1]
    im = im.resize((W, H), Image.BILINEAR).filter(ImageFilter.GaussianBlur(6))
    im.save(f"{prefix}_region.png")
    low = np.zeros((H, W), np.uint8)
    cut = int((top + (bot - top) * 0.45) * 4)
    low[cut:] = 255
    Image.fromarray(low).filter(ImageFilter.GaussianBlur(30)).save(f"{prefix}_lower.png")
    print(f"screen rows {top*4}-{bot*4} (of {H}), silhouettes allowed below {cut}")

if __name__ == "__main__":
    build(sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4])
