"""Overlay effects on a rendered Reel: light leaks and sparkles (screen blend) and green-screen elements (keyed).

Run from the AI Video Editor folder:
  python engine/fx_pass.py <video.mp4> <fx.json> <audio.m4a> <out.mp4>
fx.json is written by engine/mensday_build.py from the plan's "fx" list, already in output seconds:
  {"type": "leak",   "file", "at", "from", "peak", "dur", "mix"}  a light-leak burst whose brightest moment
                                                                   ("peak", seconds into the file) lands on "at"
  {"type": "screen", "file", "at", "from", "dur", "mix"}           any black-background overlay (sparkles, dust)
  {"type": "key",    "file", "at", "from", "dur", "x", "y", "w"}  a green-screen element, keyed, placed at x, y,
                                                                   w pixels wide (the green is sampled from the clip)
Screen blends never darken the picture: black in the overlay leaves the footage untouched.
"""
import json
import subprocess
import sys

sys.path.insert(0, "engine")
from analyze_references import FF

W, H, FPS = 1080, 1920, 30


def green(file, at):
    """The key colour: the clip's top-left corner pixel, as 0xRRGGBB."""
    raw = subprocess.run([FF, "-v", "error", "-ss", str(at), "-i", file, "-frames:v", "1", "-vf", "crop=8:8:4:4,scale=1:1",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return "0x%02X%02X%02X" % tuple(raw[:3])


def main(video, fx_path, audio, out):
    fx = json.load(open(fx_path, encoding="utf-8"))
    total = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video],
                                 capture_output=True, text=True, check=True).stdout)
    args, graph, last = [FF, "-v", "error", "-y", "-i", video, "-i", audio], ["[0:v]format=gbrp[b0]"], "b0"
    order = [e for e in fx if e["type"] in ("leak", "screen")] + [e for e in fx if e["type"] == "key"]
    for k, e in enumerate(order):
        i = k + 2
        dur = e["dur"]
        start = e["at"] - (e["peak"] - e["from"] if e["type"] == "leak" else 0)
        args += ["-ss", str(e["from"]), "-t", str(dur), "-i", e["file"]]
        fade = f"fade=in:st=0:d={min(0.15, dur / 4)}{':alpha=1' if e['type'] == 'key' else ''},fade=out:st={dur - min(0.25, dur / 3):.3f}:d={min(0.25, dur / 3):.3f}{':alpha=1' if e['type'] == 'key' else ''}"
        if e["type"] == "key":
            col = green(e["file"], e["from"])
            graph.append(f"[{i}:v]fps={FPS},setpts=PTS-STARTPTS,scale={e['w']}:-2,chromakey={col}:{e.get('sim', 0.16)}:0.08,despill=green,format=yuva444p,{fade},"
                         f"setpts=PTS+{start:.3f}/TB[o{k}]")
            graph.append(f"[{last}][o{k}]overlay={e['x']}:{e['y']}:eof_action=pass:format=gbrp[b{k + 1}]")
        else:
            m = e.get("mix", 1.0)
            graph.append(f"[{i}:v]fps={FPS},setpts=PTS-STARTPTS,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},format=gbrp,"
                         f"colorchannelmixer=rr={m}:gg={m}:bb={m},{fade},tpad=start_duration={max(start, 0):.3f}:color=black[o{k}]")
            graph.append(f"[{last}][o{k}]blend=all_mode=screen:eof_action=pass:shortest=0[b{k + 1}]")
        last = f"b{k + 1}"
    graph.append(f"[{last}]format=yuv420p[v]")
    args += ["-filter_complex", ";".join(graph), "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-crf", "16", "-preset", "medium",
             "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
             "-af", "apad", "-c:a", "aac", "-b:a", "256k", "-t", f"{total:.3f}", "-movflags", "+faststart", out]
    subprocess.run(args, check=True)
    print("fx", len(order), "->", out)


if __name__ == "__main__":
    main(*sys.argv[1:5])
