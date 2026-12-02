"""Find stretches where the view is blocked (someone right in front of the lens, camera handled): the frame differs
from the take's usual scene over a large area. python stories/farewell-v1/blocked.py <key> <clip>  -> work/blocked_<key>.json"""
import json, subprocess, sys
import numpy as np
key, clip = sys.argv[1], sys.argv[2]
p = subprocess.Popen(["ffmpeg", "-v", "error", "-skip_frame", "nokey", "-i", clip, "-vf", "scale=96:54,format=gray", "-fps_mode", "passthrough",
                      "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
t = subprocess.run(["ffprobe", "-v", "error", "-skip_frame", "nokey", "-select_streams", "v", "-show_entries", "frame=pts_time", "-of", "csv=p=0", clip],
                   capture_output=True, text=True).stdout.split()
fr = []
while True:
    b = p.stdout.read(96 * 54)
    if len(b) < 96 * 54: break
    fr.append(np.frombuffer(b, np.uint8).astype(np.float32))
F = np.array(fr); ts = np.array([float(x) for x in t[:len(F)]])
out = []
for i in range(len(F)):
    lo, hi = max(0, i - 60), min(len(F), i + 60)   # local scene (people move between rooms/lighting)
    ref = np.median(F[lo:hi], 0)
    out.append(float((np.abs(F[i] - ref) > 40).mean()))
json.dump({"t": ts.round(2).tolist(), "blocked": np.round(out, 3).tolist()}, open(f"stories/farewell-v1/work/blocked_{key}.json", "w"))
bad = [(ts[i], out[i]) for i in range(len(F)) if out[i] > 0.30]
print(key, len(F), "keyframes;", "blocked at:", " ".join(f"{int(a//60)}:{a%60:04.1f}({v:.2f})" for a, v in bad))
