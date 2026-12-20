"""Story Reels (9:16) from the Rajini podcast, one per story in reels_plan.py: hook line, then the story, then the end card.

  python stories/bday-v1/make_reels.py [id ...]   cuts clips into remotion/public/bday/reels/<id>/ and writes
                                                  remotion/src/bday_reels.json; render each BdayStory-<id> composition.
Same split screen and captions as the teaser (make_teaser.cut / timed). Take times come from the episode timeline.
"""
import io
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(__file__))
import make_teaser as T  # noqa: E402
from reels_plan import STORIES, TEXT_FIX  # noqa: E402

E = json.load(open("stories/bday-v1/work/bday_ep.json", encoding="utf-8"))
SRT = "5_exports/bday-v1/happy_birthday_rajinikanth_sir.srt"
VS_PY = os.path.expanduser("~/.video-skill/Scripts/python.exe")
JS = "remotion/src/bday_reels.json"

SEGS, _t = [], 0.0
for c in E["clips"]:
    if "insert" in c:
        _t += c["dur"]
        continue
    SEGS.append((_t, _t + c["out"] - c["in"], c["src"], c["in"]))
    _t += c["out"] - c["in"]


def to_take(ep):
    for a, b, src, i in SEGS:
        if a <= ep < b:
            return src, i + ep - a
    raise SystemExit(f"episode time {ep} is not in a clip")


def srt_rows():
    def ts(x):
        h, m, s = x.strip().replace(",", ".").split(":")
        return int(h) * 3600 + int(m) * 60 + float(s)
    rows = []
    for b in io.open(SRT, encoding="utf-8").read().strip().split("\n\n"):
        l = b.split("\n")
        s, e = l[1].split("-->")
        rows.append((ts(s), ts(e), " ".join(l[2:])))
    return rows


def clean(text):
    t = re.sub(r"\s*\.\.\.\s*\.\.\.\s*", " ", text)
    t = re.sub(r"^\.\.\.\s*|\s*\.\.\.$", "", t.strip())
    t = re.sub(r",\s*okay\?", ".", t)
    t = re.sub(r"\s+", " ", t).strip()
    for a, b in TEXT_FIX.items():
        t = t.replace(a, b)
    return t[0].upper() + t[1:]


ABBR = ("A.R. ", "S.P. ", "vs. ")


def split_lines(text, maxc=54):
    for ab in ABBR:  # abbreviations are not sentence ends
        text = text.replace(ab, ab[:-1] + "\u2060")
    parts = [p for p in re.split(r"(?:(?<=[.!?;:])|(?<=[.!?;:]\"))\s+", text) if p]
    out = []

    def cut(p):
        if len(p) <= maxc:
            out.append(p)
            return
        mid = len(p) / 2
        cands = [m.end() for m in re.finditer(r",\s", p)] or [m.start() for m in re.finditer(r"\s", p)]
        k = min(cands, key=lambda i: abs(i - mid))
        cut(p[:k].strip())
        cut(p[k:].strip())
    for p in parts:
        cut(p)
    merged, carry = [], ""
    for p in out:  # glue tiny pieces onto the line before, or the one after
        p = (carry + " " + p).strip() if carry else p
        carry = ""
        if len(p) < 16 and merged and len(merged[-1]) + len(p) + 1 <= maxc:
            merged[-1] += " " + p
        elif len(p) < 16 and not merged:
            carry = p
        else:
            merged.append(p)
    if carry:
        merged.append(carry)
    return [m.replace("\u2060", " ") for m in merged]


def segments(st, rows):
    segs = []
    h = st["hook"]
    if isinstance(h, tuple):
        segs.append((h[0], h[1], h[2], h[3], True))
    elif h:
        segs.append((*_run(rows, h[0], h[-1]), True))
    for a, b in st["runs"]:
        segs.append((*_run(rows, a, b), False))
    return segs


def _run(rows, a, b):
    s0, t0 = to_take(rows[a - 1][0])
    s1, t1 = to_take(rows[b - 1][1] - 0.01)
    assert s0 == s1 and t1 > t0
    return s0, t0, t1, clean(" ".join(r[2] for r in rows[a - 1:b]))


def main(only):
    rows = srt_rows()
    data = json.load(open(JS, encoding="utf-8")) if os.path.exists(JS) else []
    data = {d["id"]: d for d in data}
    for n, st in enumerate(STORIES):
        if only and st["id"] not in only:
            continue
        out = T.OUT = f"remotion/public/bday/reels/{st['id']}"
        os.makedirs(out, exist_ok=True)
        segs = [(src, T.L.snap_in(src, a, 0.5), T.L.snap_out(src, b, 0.6), text, hook) for src, a, b, text, hook in segments(st, rows)]
        json.dump([[s[0], s[1], s[2]] for s in segs], open(f"{out}/segs.json", "w"))
        subprocess.run([VS_PY, "stories/bday-v1/reel_faces.py", f"{out}/segs.json", f"{out}/faces.json"], check=True,
                       stderr=subprocess.DEVNULL)
        faces = json.load(open(f"{out}/faces.json"))
        clips = []
        for k, ((src, a, b, text, hook), (durai, arun)) in enumerate(zip(segs, faces)):
            nfr = T.cut(k, src, a, b, durai, arun)
            clips.append({"src": f"bday/reels/{st['id']}/c{k}.mp4", "frames": nfr, "lines": T.timed(src, a, b, split_lines(text)),
                          "key": st["key"], "hook": hook})
            print(st["id"], "clip", k, src, round(a, 2), round(b, 2), nfr, "frames", flush=True)
        music = st["music"]
        src_m = "stories/bday-v1/work/sfx/massbed.wav" if music == "massbed" else f"2_broll/library/music_cc/{music}.mp3"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src_m, "-ar", "48000", "-ac", "2", f"{out}/music.wav"], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"stories/bday-v1/work/sfx/{st['end']}.wav", f"{out}/end.wav"], check=True)
        END = 150
        data[st["id"]] = {"id": st["id"], "n": n + 1, "title": st["title"], "dir": f"bday/reels/{st['id']}", "clips": clips, "end": END,
                          "frames": sum(c["frames"] for c in clips) + END, "credit": None if music == "massbed" else music}
        json.dump([data[s["id"]] for s in STORIES if s["id"] in data], open(JS, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        print(st["id"], "reel", data[st["id"]]["frames"], "frames =", round(data[st["id"]]["frames"] / 30, 1), "s", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
