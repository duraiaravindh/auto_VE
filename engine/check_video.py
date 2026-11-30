"""Final check for a finished video: pass/fail on the things that have gone wrong before.

Usage (from the AI Video Editor folder):
    python engine/check_video.py <video.mp4> [--frames N] [--reel | --youtube] [--sheet out.jpg] [--at t1,t2,...]

Checks:
  - picture: resolution and fps match the format, frame count matches the timeline (--frames), BT.709 tags, yuv420p
  - sound: an audio track exists, loudness about -14 LUFS, true peak at or under -0.9 dBTP
  - smoothness: no stretch of 3+ identical frames (freeze-frames, OnePlus timestamp bunching, dropped joins)
  - stills: a contact sheet of frames (evenly spaced, or at --at times) to look at for emojis, caption
    position, mirrored text and contrast. Those can't be judged by numbers; open the sheet and look.
"""
import argparse
import json
import re
import subprocess
import sys

import numpy as np

FORMATS = {"reel": (1080, 1920), "youtube": None}


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-show_entries",
                          "stream=codec_type,codec_name,width,height,pix_fmt,r_frame_rate,nb_read_packets,color_transfer,"
                          "color_primaries,color_space:format=duration,size", "-of", "json", path],
                         capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def loudness(path):
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    i = re.findall(r"^\s+I:\s+(-?[\d.]+) LUFS", err, re.M)
    p = re.findall(r"^\s+Peak:\s+(-?[\d.]+) dBFS", err, re.M)
    return (float(i[-1]) if i else None), (float(p[-1]) if p else None)


def frozen_runs(path, fps):
    proc = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-an", "-vf", "scale=640:360:flags=area,format=gray",
                             "-fps_mode", "passthrough", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    size, prev, n, run, runs = 640 * 360, None, 0, 0, []
    while True:
        b = proc.stdout.read(size)
        if len(b) < size:
            break
        f = np.frombuffer(b, np.uint8).astype(np.int16)
        if prev is not None:
            if np.abs(f - prev).mean() < 0.05:
                run += 1
            else:
                if run >= 3:
                    runs.append((round((n - run) / fps, 1), run))
                run = 0
        prev, n = f, n + 1
    proc.wait()
    return n, runs


def sheet(path, dur, out, times=None):
    times = times or [dur * (k + 0.5) / 9 for k in range(9)]
    times = times[:12]
    cols = 3
    rows = -(-len(times) // cols)
    tiles = []
    for k, t in enumerate(times):
        tile = out.replace(".jpg", f"_{k}.jpg")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", path, "-frames:v", "1",
                        "-vf", "scale=640:-2", tile], check=True)
        tiles.append(tile)
    while len(tiles) < rows * cols:
        tiles.append(tiles[-1])
    ins = sum([["-i", t] for t in tiles], [])
    rowsf = [f"{''.join(f'[{r * cols + c}]' for c in range(cols))}hstack={cols}[r{r}]" for r in range(rows)]
    graph = ";".join(rowsf) + (f";{''.join(f'[r{r}]' for r in range(rows))}vstack={rows}" if rows > 1 else "")
    if rows == 1:
        graph = graph.replace("[r0]", "")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", graph, out], check=True)
    import os
    for t in set(tiles):
        os.remove(t)
    return times


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--frames", type=int, help="frame count the timeline should have")
    ap.add_argument("--reel", action="store_true", help="expect 1080x1920 vertical")
    ap.add_argument("--youtube", action="store_true", help="expect 16:9")
    ap.add_argument("--sheet", help="write a contact sheet of stills here (.jpg)")
    ap.add_argument("--at", help="comma-separated times (s) for the stills")
    a = ap.parse_args()

    info = probe(a.video)
    v = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    au = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    dur = float(info["format"]["duration"])
    results = []

    def check(name, ok, detail):
        results.append((name, ok, detail))

    num, den = map(int, v["r_frame_rate"].split("/"))
    fps = num / den
    w, h = v["width"], v["height"]
    if a.reel:
        check("size", (w, h) == (1080, 1920), f"{w}x{h} (want 1080x1920)")
    elif a.youtube:
        check("size", abs(w / h - 16 / 9) < 0.01, f"{w}x{h} (want 16:9)")
    else:
        check("size", True, f"{w}x{h}")
    check("fps", abs(fps - 30) < 0.01, f"{fps:.3f}")
    nb = int(v.get("nb_read_packets", 0))
    if a.frames:
        check("frames", nb == a.frames, f"{nb} (timeline {a.frames})")
    else:
        check("frames", abs(nb - dur * fps) <= 2, f"{nb} for {dur:.2f} s")
    check("pixel format", v.get("pix_fmt") == "yuv420p", v.get("pix_fmt"))
    tags = (v.get("color_primaries"), v.get("color_transfer"), v.get("color_space"))
    check("colour tags", all(t in ("bt709", None) for t in tags) and any(tags), "/".join(str(t) for t in tags))
    check("audio track", au is not None, au["codec_name"] if au else "missing")
    if au:
        i, p = loudness(a.video)
        check("loudness", i is not None and -15.0 <= i <= -13.0, f"{i} LUFS (want about -14)")
        check("peak", p is not None and p <= -0.9, f"{p} dBFS (want <= -0.9)")
    n, runs = frozen_runs(a.video, fps)
    check("no frozen stretches", not runs, f"{len(runs)} found: {runs[:8]}" if runs else f"{n} frames scanned")

    width = max(len(r[0]) for r in results)
    for name, ok, detail in results:
        print(f"{'PASS' if ok else 'FAIL'}  {name.ljust(width)}  {detail}")
    if a.sheet:
        times = [float(x) for x in a.at.split(",")] if a.at else None
        used = sheet(a.video, dur, a.sheet, times)
        print("stills at", ", ".join(f"{t:.1f}s" for t in used), "->", a.sheet, "(open it and look: emojis, captions, mirrored text)")
    sys.exit(0 if all(ok for _, ok, _ in results) else 1)


if __name__ == "__main__":
    main()
