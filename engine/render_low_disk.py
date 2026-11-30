"""Renders a story with little free disk: speaker frames are extracted, rendered and deleted one chunk at a time.

Same result as extract_frames.py + render_chunks.sh, but only one chunk of frames exists at any moment.
For stories without B-roll beats (picture frames still need extract_frames.py).
Run from the AI Video Editor folder, after build_story.py and a bundle:
    python engine/render_low_disk.py <story> <Composition> <bundle folder>
Finished chunks are kept in 4_previews/<story>-v1/parts, so a re-run resumes.
"""
import glob
import json
import os
import shutil
import subprocess
import sys

sys.path.insert(0, "engine")
from analyze_references import FF
from extract_frames import picture_chain

STORY, COMP, BUNDLE = sys.argv[1], sys.argv[2], os.path.abspath(sys.argv[3])
FPS, STEP = 30, 150
BASE = f"4_previews/{STORY}-v1/{STORY}-v1-base.mp4"
OUT = f"4_previews/{STORY}-v1"
PARTS = f"{OUT}/parts"
SEQ = f"{BUNDLE}/public/seq/base"


def main():
    with open(f"remotion/src/{STORY}.json", encoding="utf-8") as f:
        data = json.load(f)
    if any(b.get("clip") for b in data["beats"]):
        raise SystemExit("this story has B-roll beats; use extract_frames.py and render_chunks.sh")
    grade = data.get("grade") or {}
    chain = picture_chain(grade.get("face") if ("face" in grade or "broll" in grade) else grade)
    shown = [(round(b["start"] * FPS), round(b["end"] * FPS)) for b in data["beats"] if b["type"] in ("head", "split")]
    frames = round(data["total"] * FPS)
    os.makedirs(PARTS, exist_ok=True)
    names = []
    for a in range(0, frames, STEP):
        z = min(a + STEP, frames)
        part = f"{PARTS}/p{a:05d}.mp4"
        names.append(os.path.basename(part))
        if os.path.exists(part) and os.path.getsize(part) > 0:
            print("have", a, z - 1)
            continue
        # this chunk's speaker frames, named by their frame number in the Reel (a held pause reads one frame earlier)
        want = [(max(x, a - 1), min(y, z)) for x, y in shown if x < z and y > a - 1]
        shutil.rmtree(SEQ, ignore_errors=True)
        os.makedirs(SEQ)
        if want:
            pick = "+".join(f"between(n,{x},{y - 1})" for x, y in want)
            subprocess.run([FF, "-v", "error", "-y", "-i", BASE, "-an", "-vf", f"select='{pick}',{chain}", "-fps_mode", "passthrough",
                            "-frame_pts", "1", "-q:v", "2", f"{SEQ}/%05d.jpg"], check=True)
            if len(glob.glob(f"{SEQ}/*.jpg")) != sum(y - x for x, y in want):
                raise SystemExit(f"chunk {a}: speaker frames missing")
        for attempt in range(3):
            done = subprocess.run(["npx", "remotion", "render", BUNDLE, COMP, os.path.abspath(f"{part}.tmp.mp4"), f"--frames={a}-{z - 1}",
                                   "--crf=20", "--pixel-format=yuv420p", "--concurrency=1", "--timeout=120000", "--muted", "--log=error"],
                                  cwd="remotion", shell=True, capture_output=True, text=True)
            if done.returncode == 0:
                break
            print(f"retry {attempt + 1} for {a}: {done.stderr[-400:]}")
        else:
            raise SystemExit(f"FAILED at frames {a}-{z - 1}")
        os.replace(f"{part}.tmp.mp4", part)
        print("done", a, z - 1, flush=True)
    shutil.rmtree(f"{BUNDLE}/public/seq", ignore_errors=True)
    with open(f"{PARTS}/list.txt", "w") as f:
        f.writelines(f"file '{n}'\n" for n in names)
    subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{PARTS}/list.txt", "-c", "copy", f"{OUT}/video-only.mp4"], check=True)
    subprocess.run([FF, "-v", "error", "-y", "-i", f"{OUT}/video-only.mp4", "-i", BASE, "-map", "0:v", "-map", "1:a", "-c", "copy",
                    "-shortest", "-movflags", "+faststart", f"{OUT}/preview.mp4"], check=True)
    print("preview written", f"{OUT}/preview.mp4")


if __name__ == "__main__":
    main()
