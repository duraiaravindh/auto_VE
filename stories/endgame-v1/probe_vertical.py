"""For each vertical story-save clip/window: screen rows (1080x1920 space) and sticker bbox (static saturated blob off-screen)."""
import subprocess, numpy as np, sys
W, H = 1080, 1920
def frames(p, ss, d):
    b = subprocess.run(["ffmpeg","-v","error","-ss",str(ss),"-t",str(d),"-i",p,"-vf",f"fps=2,scale={W}:{H},format=rgb24","-f","rawvideo","-"],capture_output=True,check=True).stdout
    return np.frombuffer(b,np.uint8).reshape(-1,H,W,3).astype(np.float32)
for p, ss, d in [("1_raw/VID_20260925_120755_534.mp4",39.5,10),("1_raw/VID_20260925_121008_347.mp4",12.5,12),
                 ("1_raw/VID_20260925_212415_998.mp4",15.5,14),("1_raw/VID_20260925_212434_375.mp4",41,16),
                 ("1_raw/VID_20260925_212424_829.mp4",36,20)]:
    f = frames(p, ss, d)
    lum = f.mean(3); mx = np.percentile(lum, 90, axis=0)
    rows = np.nonzero((mx > 26).mean(1) > 0.3)[0]
    top, bot = rows.min(), rows.max()
    med = np.median(f, axis=0)                 # static things (stickers) survive the median
    sat = med.max(2) - med.min(2)
    m = (sat > 60) & (med.max(2) > 90)
    m[top-20:bot+20] = False                   # ignore the screen
    ys, xs = np.nonzero(m)
    box = (xs.min(), ys.min(), xs.max(), ys.max()) if len(xs) > 30 else None
    print(p.split('/')[-1], f"screen rows {top}-{bot}", "sticker", box, len(xs))
