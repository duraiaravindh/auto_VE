"""Make a 1080x1920 copy of the raw take with phone stutters (2+ repeated frames) redrawn by optical flow.

  ~/.video-skill/Scripts/python.exe deglitch_raw.py      -> 4_previews/rewind8-v1/work/raw_1080_dg.mp4
Same method as engine/deglitch_video.py (repeats on a small grey copy, DIS flow tweens between the good frames).
"""
import pathlib, subprocess
import numpy as np
import cv2

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parents[1]
SRC = ROOT / "1_raw/VID_20261218_133936_648_bsl.mp4"
DST = ROOT / "4_previews/rewind8-v1/work/raw_1080_dg.mp4"
W, H, FPS = 1080, 1920, 30
SC = "scale=1080:1920:flags=lanczos"

small = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(SRC), "-vf", f"{SC},scale=180:320:flags=area,format=gray",
                          "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
same, prev = [], None
while True:
    b = small.stdout.read(180 * 320)
    if len(b) < 180 * 320: break
    f = np.frombuffer(b, np.uint8).astype(np.int16)
    same.append(prev is not None and np.abs(f - prev).mean() < 0.12)
    prev = f
small.wait()
total = len(same); runs = []; i = 0
while i < total:
    if same[i]:
        j = i
        while j < total and same[j]: j += 1
        if j - i >= 2 and i - 1 >= 0 and j < total: runs.append((i - 1, j))
        i = j
    else: i += 1
print("stutters:", [(round(a / FPS, 2), b - a - 1) for a, b in runs])


def tween(f0, f1, t):
    g0, g1 = cv2.cvtColor(f0, cv2.COLOR_BGR2GRAY), cv2.cvtColor(f1, cv2.COLOR_BGR2GRAY)
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    fw, bw = dis.calc(g0, g1, None), dis.calc(g1, g0, None)
    h, w = g0.shape
    gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    a = cv2.remap(f0, gx - t * fw[..., 0], gy - t * fw[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    b = cv2.remap(f1, gx - (1 - t) * bw[..., 0], gy - (1 - t) * bw[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(a, 1 - t, b, t, 0)


fix = {k: (a, b) for a, b in runs for k in range(a + 1, b)}
need = {k for r in runs for k in r}
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(SRC), "-vf", f"{SC},format=bgr24", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                       stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-crf", "13", "-preset", "medium", "-pix_fmt", "yuv420p",
                        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", str(DST)],
                       stdin=subprocess.PIPE)
size = W * H * 3; keep, held, n = {}, [], 0
while True:
    b = dec.stdout.read(size)
    if len(b) < size: break
    f = np.frombuffer(b, np.uint8).reshape(H, W, 3)
    if n in need: keep[n] = f
    if n in fix: held.append(n)
    else:
        for m in held:
            k0, k1 = fix[m]; enc.stdin.write(tween(keep[k0], keep[k1], (m - k0) / (k1 - k0)).tobytes())
        held = []; enc.stdin.write(f.tobytes())
    n += 1
for m in held: enc.stdin.write(keep[fix[m][0]].tobytes())
enc.stdin.close(); enc.wait(); dec.wait()
print("wrote", DST, n, "frames")
