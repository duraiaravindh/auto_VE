"""Option A, the approved face light: a soft warm lift on the face only, in place, over a folder of face frames.
The person matte (u2net) times a face ellipse (rx 420, ry 520 at 1080 wide): +28% and a touch of warmth.
The wall and posters are left exactly as filmed. Same recipe as frontlight.py (the test clip the user picked).
python stories/durai-v1/grade_front.py <seq folder> [lut ignored] [cx ignored] [cy ignored] [workers]
(the ignored arguments keep the reel5_build "pygrade" call shape)"""
import glob, os, sys
import numpy as np
import onnxruntime as ort
from multiprocessing import Pool
from PIL import Image

MODEL = os.path.expanduser("~/.cache/seg/u2net_human_seg.onnx")


def chunk(files):
    sess = ort.InferenceSession(MODEL, providers=["CPUExecutionProvider"])
    nm = sess.get_inputs()[0].name
    masks = []
    for p in files:
        x = np.asarray(Image.open(p).convert("RGB").resize((320, 320), Image.LANCZOS), np.float32) / 255
        x = ((x / max(x.max(), 1e-6)) - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]
        o = sess.run(None, {nm: x.transpose(2, 0, 1)[None].astype(np.float32)})[0][0, 0]
        masks.append((o - o.min()) / max(o.max() - o.min(), 1e-6))
    masks = np.array(masks)
    W, H = Image.open(files[0]).size
    s = W / 1080.0
    pos = []
    for o in masks:
        m = np.clip((o - 0.35) / 0.3, 0, 1)
        rows = np.where(m.max(1) > 0.5)[0]
        top = rows.min() * H / 320 if len(rows) else 540 * s * 16 / 9
        c = np.where(m[min(int(top * 320 / H) + 25, 319)] > 0.5)[0]
        pos.append((c.mean() * W / 320 if len(c) else W * 0.56, top + 260 * s))
    pos = np.array(pos, np.float32)
    k = 9
    padp = np.pad(pos, ((k, k), (0, 0)), mode="edge")
    pos = np.array([padp[i:i + 2 * k + 1].mean(0) for i in range(len(pos))])
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    for i, p in enumerate(files):
        mm = np.mean(masks[max(i - 1, 0):i + 2], 0)
        m = np.asarray(Image.fromarray((np.clip((mm - 0.35) / 0.3, 0, 1) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
        cx, fy = pos[i]
        kk = (np.exp(-(((xx - cx) / (420 * s)) ** 2 + ((yy - fy) / (520 * s)) ** 2)) * m)[..., None]
        img = np.asarray(Image.open(p).convert("RGB"), np.float32) / 255
        out = np.clip(img * (1 + 0.28 * kk) + kk * np.array([0.05, 0.03, 0.0], np.float32), 0, 1)
        Image.fromarray((out * 255 + 0.5).astype(np.uint8)).save(p, quality=96, subsampling=0)
    return len(files)


if __name__ == "__main__":
    seq = sys.argv[1]
    workers = int(sys.argv[5]) if len(sys.argv) > 5 else 6
    files = sorted(glob.glob(f"{seq}/*.jpg"))
    n = max(1, len(files) // (workers * 4))
    parts = [files[i:i + n] for i in range(0, len(files), n)]
    done = 0
    with Pool(workers) as pool:
        for c in pool.imap_unordered(chunk, parts):
            done += c
            print("face light", done, "/", len(files), flush=True)
    print("face light on", len(files), "frames")
