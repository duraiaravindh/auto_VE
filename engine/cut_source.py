"""Builds a story's source from chosen stretches of an unscripted take, plus its subtitles.

Run from the AI Video Editor folder:  python engine/cut_source.py stories/<story>-v1/cuts.json
cuts.json holds:
  "source":   the raw take (only ever read)
  "out":      the joined clip to write (the story's edit.json then uses it as its source)
  "segments": [[from, to], ...] stretches of the raw take to keep, in seconds, in order
  "cues":     [{"from", "to", "text", "en"}, ...] each spoken line in raw-take seconds,
              its Tanglish exactly as transcribed, and its English
  "srt", "srt_en": where to write the Tanglish and English subtitles, timed to the joined clip
Each cut moves to the quietest 10 ms within 0.12 s, so no syllable is clipped, and every
cut is snapped to a whole frame. Each joined stretch gets an 8 ms audio fade so cuts don't click.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import pauses
from common import ROOT, run, snap

FPS = 30
REACH = 0.12


def quietest(env, t, lo, hi):
    a, b = max(int((t - REACH) * 100), int(lo * 100)), min(int((t + REACH) * 100), int(hi * 100))
    if b <= a:
        return t
    return (a + int(env[a:b].argmin())) / 100


def clock(t):
    ms = round(t * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def main():
    os.chdir(ROOT)
    with open(sys.argv[1], encoding="utf-8") as f:
        cfg = json.load(f)
    env = pauses.envelope(cfg["source"])
    segs = []
    for a, b in cfg["segments"]:
        a = 0.0 if a == 0 else snap(quietest(env, a, a - REACH, b), FPS)
        b = snap(quietest(env, b, a, b + REACH), FPS)
        segs.append((a, b))
    for (_, b), (a, _) in zip(segs, segs[1:]):
        if a < b:
            raise SystemExit(f"segments overlap at {a:.2f}")

    def to_cut(t):
        pos = 0.0
        for a, b in segs:
            if a - REACH - 0.01 <= t <= b + REACH + 0.01:
                return pos + min(max(t, a), b) - a
            pos += b - a
        raise SystemExit(f"{t:.2f}s is not inside a kept segment")

    parts, labels = [], []
    for i, (a, b) in enumerate(segs):
        parts.append(f"[0:v]trim={a:.4f}:{b:.4f},setpts=PTS-STARTPTS[v{i}];"
                     f"[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,"
                     f"afade=t=out:st={b - a - 0.008:.4f}:d=0.008[a{i}]")
        labels.append(f"[v{i}][a{i}]")
    graph = ";".join(parts) + ";" + "".join(labels) + f"concat=n={len(segs)}:v=1:a=1[v][a]"
    os.makedirs(os.path.dirname(cfg["out"]), exist_ok=True)
    run("ffmpeg", "-v", "error", "-y", "-i", cfg["source"], "-filter_complex", graph, "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
        "-c:a", "pcm_s16le", "-ar", "48000", cfg["out"])

    rows = {"srt": [], "srt_en": []}
    last = -1.0
    for i, c in enumerate(cfg["cues"], 1):
        start, end = to_cut(c["from"]), to_cut(c["to"])
        if start < last - 1e-6 or end <= start:
            raise SystemExit(f"cue {i} is out of order or empty ({start:.3f}-{end:.3f}, previous end {last:.3f}): {c['text']}")
        last = end
        rows["srt"].append(f"{i}\n{clock(start)} --> {clock(end)}\n{c['text']}\n")
        rows["srt_en"].append(f"{i}\n{clock(start)} --> {clock(end)}\n{c['en']}\n")
    for key in rows:
        os.makedirs(os.path.dirname(cfg[key]), exist_ok=True)
        with open(cfg[key], "w", encoding="utf-8") as f:
            f.write("\n".join(rows[key]))
    total = sum(b - a for a, b in segs)
    with open(os.path.join(os.path.dirname(sys.argv[1]), "cut_map.json"), "w", encoding="utf-8") as f:
        json.dump({"segments": segs, "cue_starts": [round(to_cut(c["from"]), 3) for c in cfg["cues"]]}, f, indent=1)
    print(f"cut: {len(segs)} stretches, {total:.2f}s of the take; {len(cfg['cues'])} cues")
    for a, b in segs:
        print(f"  {a:7.3f}-{b:7.3f}")


if __name__ == "__main__":
    main()
