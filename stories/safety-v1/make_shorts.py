"""Three 9:16 Shorts cut from the long version (same take, same words, same look as the Reel: Viewfinder.tsx).
Each points back to the full conversation on YouTube.
  safetynear   "A near miss"                 the wave at the beach, the groom caught her (~47 s)
  safetyten    "10 good photos is enough"    control the excitement, shoot patiently (~30 s)
  safetyfamily "Your family depends on you"  one risk ruins the business and a life (~33 s)
Subtitles and graphics come from plan_long.json (raw-take seconds), so the words match the approved long video.

python stories/safety-v1/make_shorts.py   ->  stories/safety-v1/plan_<name>.json
"""
import json
import statistics

LONG = json.load(open("stories/safety-v1/plan_long.json", encoding="utf-8"))
M = "2_broll/library/sound_effects/Sound Effects/Mister Horse Free SFX"
SHUTTER, SWOOSH = f"{M}/Click/Camera Shutter Click 01.wav", f"{M}/Swoosh/Swoosh 01 - 03.wav"
BOOM = f"{M}/Boom/Soft/Soft Cinematic Boom 03.wav"

rows = [json.loads(l) for l in open("stories/safety-v1/work/faces_1fps.jsonl", encoding="utf-8") if l.startswith("{")]
FACES = []
for r in rows:
    fs = sorted([f for f in r["faces"] if f[2] > 40], key=lambda f: f[0])
    FACES.append(fs[-1] if len(fs) >= 2 else None)  # right face = Arun


def arun(a, b):
    pts = [FACES[i] for i in range(int(a), min(int(b) + 1, len(FACES))) if FACES[i]]
    return round(statistics.median((f[0] + f[2] / 2) / 1280 for f in pts), 4), round(statistics.median((f[1] + f[3] / 2) / 720 for f in pts), 4)


SHORTS = {
    "safetynear": {
        "parts": [[555.37, 602.06]], "hook": "a near miss, seen in person", "push": (579.0, 589.3), "quiet": [[579.0, 589.3]],
        "broll": [("safety_wave", 579.0)], "title": "Not worth it.", "line": "A life can't be given back."},
    "safetyten": {
        "parts": [[344.47, 367.96], [371.76, 378.15]], "hook": "photographers, read this", "push": None, "quiet": [],
        "broll": [("safety_shoot", 346.47), ("safety_lake", 350.0)], "title": "Enough.", "line": "10 good photos. Shot safely."},
    "safetyfamily": {
        "parts": [[648.8, 681.6]], "hook": "think about this", "push": None, "quiet": [],
        "broll": [], "title": "Come home.", "line": "Your family depends on you."},
}
CLIPS = {c["name"]: c for c in LONG["broll"]}


def inside(t, parts):
    return any(a <= t < b for a, b in parts)


for name, S in SHORTS.items():
    parts = S["parts"]
    end = parts[-1][1]
    subs = []
    for a, b, text in LONG["subs"]:
        if isinstance(a, str):
            continue
        for pa, pb in parts:
            lo, hi = max(a, pa), min(b, pb)
            if hi - lo > 0.4:
                subs.append([round(lo, 2), round(hi, 2), text])
    # graphics: the long version's cards, in the Reel's own coordinates (no panel offsets)
    overlays = [{"type": "hook", "start": parts[0][0], "end": round(parts[0][0] + 4.0, 2), "y": 120, "text": S["hook"], "instant": True}]
    for o in LONG["overlays"]:
        if isinstance(o["start"], str) or o["type"] in ("chapter", "tag", "hook", "count"):
            continue
        if inside(o["start"], parts) and inside(o["end"] - 0.05, parts):
            o = {k: v for k, v in o.items() if k not in ("x", "scale", "w")}
            o.setdefault("y", 250)
            if o["type"] == "head":
                o["w"] = 820
            overlays.append(o)
    scenes = []
    for clip, a in S["broll"]:
        c = CLIPS[clip]
        if inside(a, parts):
            scenes.append({"type": "broll", "clip": clip, "start": a, "end": round(a + c["seconds"] - 0.04, 2), "subs": True, "label": "illustration"})
    scenes.append({"type": "end", "start": round(end - 0.15, 2), "end": end, "kicker": "from the full conversation", "title": S["title"],
                   "line": S["line"], "share": "Full video on YouTube.",
                   "handle": "@experience_durai", "credit": "Arun, photographer  ·  with Aravindh"})
    # shots: Arun single, alternating medium / tight at line starts every ~3 s; one slow push-in through the near miss
    shots, last, k = [], -99, 0
    starts = sorted({s[0] for s in subs} | {a for a, b in parts} | {o["start"] for o in overlays})
    for t in starts:
        jump = t in {a for a, b in parts}
        if S["push"] and S["push"][0] < t < S["push"][1]:
            continue
        if not jump and t - last < 2.8:
            continue
        nxt_end = next(b for a, b in parts if a <= t < b)
        cx, cy = arun(t, min(t + 5, nxt_end))
        if S["push"] and abs(t - S["push"][0]) < 0.01:
            shot = {"at": t, "layout": "single", "cx": cx, "cy": cy, "zoom": 1.14, "zoomTo": 1.42}
        else:
            shot = {"at": t, "layout": "single", "cx": cx, "cy": cy, "zoom": [1.12, 1.32][k % 2]}
            k += 1
        if not shots or jump:
            shot["shutter"] = True
        shots.append(shot)
        last = t
    sfx = [{"at": a, "file": SHUTTER, "db": -13} for a, b in parts[1:]]
    sfx += [{"at": s["start"], "file": SWOOSH, "db": -22} for s in scenes if s["type"] == "broll"]
    for o in overlays:
        if o["type"] == "head" and o["lines"][-1][2] == "accent":
            sfx.append({"at": o["lines"][-1][1], "file": SHUTTER, "db": -19})
        if o["type"] == "focus":
            sfx += [{"at": it[1], "file": SHUTTER, "db": -21} for it in o["items"] if inside(it[1], parts)]
    sfx.append({"at": "end", "file": SHUTTER, "db": -15})
    plan = {
        "name": name, "raw": LONG["raw"], "work": "stories/safety-v1/work", "hflip": False, "fix_ts": True, "declick": True,
        "src_filter": LONG["src_filter"], "frame_size": [3200, 1800], "jpeg_q": 3,
        "parts": parts, "tail": 3.6, "shots": shots, "scenes": scenes, "overlays": overlays, "subs": subs, "broll": [CLIPS[s["clip"]] for s in scenes if s["type"] == "broll"],
        "music": {"file": "2_broll/library/music_cc/Gymnopedie No 1.mp3", "rel": -17, "duck": 0.35, "start": parts[0][0]},
        "quiet": S["quiet"], "sfx": sfx,
    }
    json.dump(plan, open(f"stories/safety-v1/plan_{name}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    dur = sum(b - a for a, b in parts) + 3.6
    print(f"{name}: {dur:.1f}s, {len(shots)} shots, {len(overlays)} overlays, {len(subs)} subs, {len(scenes)} scenes")
