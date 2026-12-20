"""Cuts the Buffett B-roll (2_broll/warren_buffet.mp4, a 720x1280 Reel with a 720x540 picture band at y 370) into
frame folders for LedgerReel: the band only (the source's own header is cropped away), 1080x810, each stretch
retimed to fill its scene exactly. Run from the AI Video Editor folder: python stories/buffett-v1/broll.py"""
import glob, json, os, subprocess, sys

sys.path.insert(0, "engine")
from analyze_references import FF

SRC = "2_broll/warren_buffet.mp4"
FPS = 30
# name: (from, to) in the source
CLIPS = {
    "wb_obit": (139.4, 143.7),
    "wb_boy": (9.0, 13.3),
    "wb_jar": (20.0, 24.9),
    "wb_bldg": (62.9, 65.2),
    "wb_desk": (65.2, 68.0),
    "wb_house": (41.7, 47.6),
    "wb_family": (104.2, 108.8),
    "wb_porch1": (0.0, 2.25),
    "wb_porch2": (129.0, 131.95),
    "wb_kids": (86.2, 89.25),
    "wb_door": (132.0, 136.1),
    "wb_bike": (125.1, 128.05),
}
plan = json.load(open("stories/buffett-v1/plan.json", encoding="utf-8"))
need = {}
for s in plan["scenes"]:
    if s.get("clip"):
        need[s["clip"]] = round((s["end"] - s["start"]) * FPS) + 2
out = {}
for name, (a, b) in CLIPS.items():
    n = need[name]
    speed = (b - a) * FPS / n  # < 1 slows the stretch down to fill the scene
    d = f"remotion/public/seq/{name}"
    os.makedirs(d, exist_ok=True)
    for f in glob.glob(f"{d}/*.jpg"):
        os.remove(f)
    subprocess.run([FF, "-v", "error", "-y", "-ss", f"{a:.3f}", "-i", SRC, "-an", "-vf",
                    f"crop=720:540:0:370,setpts=(PTS-STARTPTS)/{speed:.5f},fps={FPS},scale=1080:810:flags=lanczos",
                    "-frames:v", str(n), "-q:v", "2", "-start_number", "0", f"{d}/%05d.jpg"], check=True)
    got = len(glob.glob(f"{d}/*.jpg"))
    out[name] = got
    print(name, got, "frames, speed", round(speed, 3))
    if got != n:
        raise SystemExit(f"{name}: expected {n}, got {got}")
json.dump(out, open("remotion/src/buffett_clips.json", "w"), indent=1)
