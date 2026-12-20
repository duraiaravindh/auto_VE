"""Tracks the eye line in a stretch of video with MediaPipe's face landmarker (local model, nothing uploaded), so
face-attached graphics (meme sunglasses) follow the eyes frame by frame, tilting with the head.

Run with the video-skill Python:
  ~/.video-skill/Scripts/python.exe engine/eye_track.py <video> <start s> <end s> <out.json> [--crop x,y,w]
Writes [[t, cx, cy, width, angle_deg], ...] at 30 per second, t from <start>. Coordinates are in the output frame of a
16:9 crop [x, y, w] scaled to 1920 wide (no --crop: the 1920x1080 source itself). Frames without a face are filled
from their neighbours, then lightly smoothed (3 frames) so the glasses don't jitter.
Model: tools/mediapipe/face_landmarker.task (storage.googleapis.com/mediapipe-models/face_landmarker).
"""
import json
import subprocess
import sys

import mediapipe as mp
import numpy as np
from mediapipe.tasks import python as mpt
from mediapipe.tasks.python import vision

video, a, b, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
crop = [0, 0, 1920]
if "--crop" in sys.argv:
    crop = [float(v) for v in sys.argv[sys.argv.index("--crop") + 1].split(",")]
W, H = 1920, 1080
raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", video, "-vf", "fps=30,scale=1920:1080", "-f", "rawvideo",
                      "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
frames = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
opts = vision.FaceLandmarkerOptions(base_options=mpt.BaseOptions(model_asset_path="tools/mediapipe/face_landmarker.task"),
                                    running_mode=vision.RunningMode.VIDEO, num_faces=1)
rows = []
with vision.FaceLandmarker.create_from_options(opts) as lm:
    for i, fr in enumerate(frames):
        res = lm.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(fr)), int(i * 1000 / 30))
        if not res.face_landmarks:
            rows.append(None)
            continue
        p = res.face_landmarks[0]
        # outer eye corners (33: her right eye, 263: her left eye) and the upper/lower lids for the eye line
        l, r = np.array([p[33].x * W, p[33].y * H]), np.array([p[263].x * W, p[263].y * H])
        lids = np.mean([[p[k].x * W, p[k].y * H] for k in (159, 145, 386, 374)], 0)
        c = (l + r) / 2 * 0.5 + lids * 0.5
        rows.append([c[0], c[1], float(np.linalg.norm(r - l)), float(np.degrees(np.arctan2(r[1] - l[1], r[0] - l[0])))])
ok = [i for i, r in enumerate(rows) if r]
if not ok:
    raise SystemExit("no face found")
arr = np.array([rows[i] if rows[i] else [np.nan] * 4 for i in range(len(rows))], float)
for j in range(4):
    col = arr[:, j]
    m = ~np.isnan(col)
    arr[:, j] = np.interp(np.arange(len(col)), np.nonzero(m)[0], col[m])
k = np.ones(3) / 3
arr = np.stack([np.convolve(np.pad(arr[:, j], 1, mode="edge"), k, "valid") for j in range(4)], 1)
x0, y0, cw = crop
s = 1920 / cw
keys = [[round(i / 30, 3), round((cx - x0) * s, 1), round((cy - y0) * s, 1), round(w * s, 1), round(ang, 2)] for i, (cx, cy, w, ang) in enumerate(arr)]
json.dump(keys, open(out, "w"))
print(len(keys), "frames,", len(ok), "with a face; first", keys[0], "last", keys[-1])
