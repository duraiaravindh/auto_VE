"""Checks a story's beats against the real timeline and writes the data for its composition.

Run from the AI Video Editor folder, after `nk.py plan`:  python engine/build_story.py ramayana
Stops on any rule failure. Before the base exists it uses the planned length; run it again after `nk.py base`.
Also writes the sound cues into effects.json, so the next `nk.py base` places them.
"""
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, "engine")
import captions
from analyze_references import FP
from common import parse_srt

STORY = sys.argv[1]
EDIT = f"stories/{STORY}-v1"
REMOTION = "remotion"
CLIP_SECONDS = 10.0
# brightness, contrast, saturation, warmth as multipliers: applied to all footage, never to text
GRADES = {"diwali2": {"brightness": 0.93, "contrast": 1.08, "saturation": 0.94, "warmth": 0.05}}
COLLAGE = [] if STORY != "deepavali" else ["morning-1", "dress-4.5", "crackers-4", "doorstep-3", "terrace-4", "morning-5", "dress-1", "crackers-8", "doorstep-7", "terrace-7", "dress-7", "crackers-1"]


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def clip_seconds(name):
    path = f"{REMOTION}/public/broll/{name}.mp4"
    if not os.path.exists(path):
        return CLIP_SECONDS
    return float(subprocess.run([FP, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                                capture_output=True, text=True, check=True).stdout.strip())


def balanced_pieces(text, most=60):
    """Splits a line into the fewest pieces of at most `most` characters, evenly sized,
    breaking after punctuation when one is near the even point."""
    words = text.split()
    k = 1
    while True:
        k += 0 if len(text) <= most * k else 1
        if len(text) <= most * k:
            break
    while True:
        ends, pos = [], 0
        for w in words:
            pos += len(w) + 1
            ends.append(pos)
        cuts, last = [], 0
        for i in range(1, k):
            target = len(text) * i / k
            options = [j for j in range(last + 1, len(words)) if j - 1 >= last]
            best = min(options, key=lambda j: abs(ends[j - 1] - target) - (10 if words[j - 1][-1] in ".,?!—\"" else 0))
            cuts.append(best)
            last = best
        pieces = [" ".join(words[a:b]) for a, b in zip([0] + cuts, cuts + [len(words)])]
        if max(len(x) for x in pieces) <= most + 6 or k >= len(words):
            return pieces
        k += 1


def translated(path, phrases, most=60, anchors=None, shots=None):
    """On-screen subtitles in another language: each translated cue spans its own cue's phrases on the output.

    The translation's word order differs from the speech, so a long line is split only at sentence or comma
    breaks into pieces of at most two short lines, shown in turn across the cue's time by their length."""
    cues = {i: c["text"] for i, c in enumerate(parse_srt(path), 1)}
    out = []
    for cue, text in cues.items():
        mine = [p for p in phrases if p["cue"] == cue]
        if not mine:
            raise SystemExit(f"translation cue {cue} has no spoken phrase: {text}")
        start, end = mine[0]["out_start"], mine[-1]["out_end"]
        # anchored pieces: each piece of the line starts when its matching words are spoken (raw-take seconds)
        if anchors and str(cue) in anchors:
            parts = anchors[str(cue)]
            if "".join(x for x, _ in parts).replace(" ", "") != text.replace(" ", ""):
                raise SystemExit(f"anchored pieces don't spell cue {cue} exactly: {text}")
            times = [start] + [max(start, captions.to_output_time(at, shots)) for _, at in parts[1:]] + [end]
            for (x, _), t0, t1 in zip(parts, times, times[1:]):
                out.append({"text": x, "start": round(t0, 2), "end": round(t1, 2)})
            continue
        pieces = balanced_pieces(text, most)
        total = sum(len(x) for x in pieces)
        at = start
        for x in pieces:
            length = (end - start) * len(x) / total
            out.append({"text": x, "start": round(at, 2), "end": round(at + length, 2)})
            at += length
    return out


def main():
    timeline, beats = load(f"{EDIT}/timeline.json"), load(f"stories/{STORY}-v1/beats.json")
    edit, effects = load(f"{EDIT}/edit.json"), load(f"{EDIT}/effects.json")
    phrases, shots = timeline["phrases"], timeline["shots"]
    # the base decides the length: the source can end a frame or two before the plan's last cut
    base = f"4_previews/{edit['name']}/{edit['name']}-base.mp4"
    total = timeline["output_seconds"]
    if os.path.exists(base):
        total = int(subprocess.run([FP, "-v", "error", "-count_frames", "-select_streams", "v", "-show_entries", "stream=nb_read_frames",
                                    "-of", "csv=p=0", base], capture_output=True, text=True, check=True).stdout.strip()) / 30
    calm = [(captions.to_output_time(x["from"], shots), captions.to_output_time(x["to"], shots)) for x in edit["pause_policy"]["protected"]]
    spoken = " ".join(p["text"] for p in phrases).casefold()
    bad, out = [], []

    for i, b in enumerate(beats):
        # "at": a beat can start at a moment in the raw take (a spoken word), not at a phrase
        if "at" in b:
            b.setdefault("from", f"at {b['at']}")
            out.append(dict(b, start=0.0 if i == 0 else round(captions.to_output_time(b["at"], shots) * 30) / 30))
            continue
        hits = [p for p in phrases if p["text"] == b["from"]]
        if len(hits) != 1:
            bad.append(f"phrase not unique or missing: {b['from']}")
            continue
        # whole frames, so Python and the browser can never round a beat boundary differently
        out.append(dict(b, start=0.0 if i == 0 else round((hits[0]["out_start"] + b.get("lag", 0)) * 30) / 30))
    if bad:
        raise SystemExit("\n".join(bad))
    for x, y in zip(out, out[1:]):
        if y["start"] <= x["start"]:
            raise SystemExit(f"beats out of order at {y['start']:.2f}: {y['from']}")
    for a, b in zip(out, out[1:] + [{"start": total}]):
        a["end"] = b["start"]

    for b in out:
        if b.get("secondFrom"):
            hits = [p for p in phrases if p["text"] == b["secondFrom"]]
            if len(hits) != 1:
                bad.append(f"phrase not unique or missing: {b['secondFrom']}")
            else:
                b["secondAt"] = round(hits[0]["out_start"] * 30) / 30
        # "approved" marks text the user asked for by name, even though it is not spoken in the take
        for words in () if b.get("approved") else (b.get("kicker", ""), *b.get("text", "").split("|"), *b.get("text2", "").split("|"), *b.get("stack", [])):
            for word in words.replace("?", "").split():
                if word.casefold().strip(",.!\"") not in spoken:
                    bad.append(f"not spoken: {word} ({b['from']})")
        if b["type"] != "head" or b.get("text") or b.get("sparks"):
            if any(x < b["end"] - 1 / 30 and b["start"] < y for x, y in calm):  # a frame of rounding is allowed
                bad.append(f"graphics in the protected section: {b['from']} {b['start']:.2f}-{b['end']:.2f}")
        if b.get("clip") and not b.get("clipFrames") and b.get("clipStart", 0) + (b["end"] - b["start"]) * b.get("speed", 1.0) > clip_seconds(b["clip"]):
            bad.append(f"runs off the end of {b['clip']}: {b['from']}")
        if b.get("clip2") and b["clip2Start"] + (b["end"] - b.get("secondAt", b["start"])) > clip_seconds(b["clip2"]):
            bad.append(f"runs off the end of {b['clip2']}: {b['from']}")
        for name in (b.get("clip"), b.get("clip2")):
            if name and not os.path.exists(f"{REMOTION}/public/broll/{name}.mp4"):
                bad.append(f"missing clip: {name}")
        if b.get("under") and not os.path.exists(f"{REMOTION}/public/broll/{b['under'].rsplit('-', 1)[0]}.mp4"):
            bad.append(f"no clip for still: {b['under']}")
    for name in COLLAGE:
        if not os.path.exists(f"{REMOTION}/public/stills/{name}.jpg"):
            bad.append(f"missing still: {name}")
    if bad:
        raise SystemExit("\n".join(bad))

    # where the face sits, so the additional styles can keep text off it
    face = None
    if os.path.exists(f"{EDIT}/cache/faces.json") and shots:
        boxes = [x["box"] for x in load(f"{EDIT}/cache/faces.json") if x.get("box")]
        w0, h0, x0, y0 = shots[0]["crop"]
        k = 1920 / h0
        if boxes:
            grow = lambda v: 960 + (v - 960) * 1.045
            face = {"top": round(grow(min((b[1] - y0) * k for b in boxes)) - 70),
                    "bottom": round(grow(max((b[1] + b[3] - y0) * k for b in boxes)) + 30),
                    "left": round(min((b[0] - x0) * k for b in boxes)), "right": round(max((b[0] + b[2] - x0) * k for b in boxes))}
    # a story can switch on additional styles (captions, player, accent colours) in its style.json
    style = load(f"{EDIT}/style.json") if os.path.exists(f"{EDIT}/style.json") else {}
    shown = [{"text": p["text"], "start": p["out_start"], "end": p["out_end"]} for p in phrases]
    if style.get("translation"):
        anchors = load(f"{EDIT}/anchors.json") if os.path.exists(f"{EDIT}/anchors.json") else None
        shown = translated(style["translation"], phrases, style.get("pieceChars", 60), anchors, shots)
    data = {**style, "anchored": os.path.exists(f"{EDIT}/anchors.json"), "face": face, "bpm": effects["sound"].get("bpm"), "total": total, "splitLift": 420, "collage": COLLAGE, "beats": out, "subPlate": {"diwali2": True, "ramayana5": 0.5}.get(STORY, False), "grade": style.get("grade", GRADES.get(STORY)),
            "phrases": shown}
    with open(f"{REMOTION}/src/{STORY}.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=0)

    effects["sound"]["cues"] = []
    for b in out:
        sounds = b.get("sfx") or []
        for item in [sounds] if isinstance(sounds, str) else sounds:
            kind, _, after = item.partition("@")
            effects["sound"]["cues"].append({"at": max(b["start"] + float(after or 0), 0), "kind": kind})
    effects["sound"]["cues"] += [{"at": b["secondAt"], "kind": b["sfx2"]} for b in out if b.get("sfx2")]
    with open(f"{EDIT}/effects.json", "w", encoding="utf-8") as f:
        json.dump(effects, f, ensure_ascii=False, indent=1)
    lengths = sorted(b["end"] - b["start"] for b in out)
    print(f"ok: {len(out)} beats over {total:.2f}s, median {lengths[len(lengths) // 2]:.2f}s, longest {lengths[-1]:.2f}s")
    for b in out:
        print(f"  {b['start']:6.2f}-{b['end']:6.2f} {b['type']:8}{b.get('clip', ''):9} {b.get('kicker', '')} | {b.get('text', '')}")


if __name__ == "__main__":
    main()
