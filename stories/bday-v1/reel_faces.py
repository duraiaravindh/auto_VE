"""Face centres (4K pixels) for story-Reel segments: run with ~/.video-skill python (mediapipe).
  reel_faces.py in.json out.json   in: [[src, t], ...]   out: [[durai_xy, arun_xy], ...]
FaceLandmarker misses faces on the full frame, so it runs on 960x780 crops of a 1920x1080 frame (as for the wish Reel).
"""
import json, subprocess, sys
import numpy as np
import mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions

FILES = {"t1": "1_raw/VID20261211003023.mp4", "t2": "1_raw/VID20261211005050.mp4"}
DEF = [(980, 900), (2260, 900)]
det = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
    base_options=BaseOptions(model_asset_path="tools/mediapipe/face_landmarker.task"), num_faces=1))


def frame(src, t):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", FILES[src], "-frames:v", "1", "-vf", "scale=1920:1080",
                          "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(1080, 1920, 3)


def faces(src, t):
    im = frame(src, t)
    got = [None, None]
    for side, x0 in enumerate((0, 960)):
        for y0 in (0, 300):
            c = np.ascontiguousarray(im[y0:y0 + 780, x0:x0 + 960])
            r = det.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=c))
            if r.face_landmarks:
                lm = r.face_landmarks[0]
                got[side] = (int((x0 + np.mean([p.x for p in lm]) * 960) * 2), int((y0 + np.mean([p.y for p in lm]) * 780) * 2))
                break
    return got


out = []
for src, a, b in json.load(open(sys.argv[1])):
    pts = [faces(src, a + (b - a) * k) for k in (0.25, 0.5, 0.75)]
    pair = []
    for side in (0, 1):
        v = [p[side] for p in pts if p[side]]
        pair.append([int(np.median([q[0] for q in v])), int(np.median([q[1] for q in v]))] if v else list(DEF[side]))
    out.append(pair)
    print(src, round(a, 1), pair, flush=True)
json.dump(out, open(sys.argv[2], "w"))
