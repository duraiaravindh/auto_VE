"""Writes stories/safety-v1/plan.json for engine/reel5_build.py (composition Viewfinder.tsx, id Safety).

"Creative risk, not life risk": Aravindh asks, Arun (photographer) answers. General awareness, nobody blamed, the
Kerala incident not named. Raw-take seconds throughout (cut points snapped to pauses, see work/pauses.json and
work/locate_en.txt); face positions per shot from work/faces_1fps.jsonl (Windows detector, 1 fps, 1280x720).
B-roll: the user's AI illustration 2_broll/photo_broll.mp4, symbolic parts only (no drowning, rescue, crying or the
memorial photo), labelled as an illustration on screen.

python stories/safety-v1/make_plan.py
"""
import json
import statistics

RAW = "1_raw/VID20261214222711.mp4"
B = "2_broll/photo_broll.mp4"
M = "2_broll/library/sound_effects/Sound Effects/Mister Horse Free SFX"
SHUTTER, ROLL = f"{M}/Click/Camera Shutter Click 01.wav", f"{M}/Click/Camera Roll Click 01.wav"
SWOOSH, BOOM = f"{M}/Swoosh/Swoosh 01 - 03.wav", f"{M}/Boom/Soft/Soft Cinematic Boom 03.wav"

# ---- faces: per second, left face = Aravindh, right face = Arun (both stay on their side all take) --------------
rows = [json.loads(l) for l in open("stories/safety-v1/work/faces_1fps.jsonl", encoding="utf-8") if l.startswith("{")]
FACES = []
for r in rows:
    fs = sorted([f for f in r["faces"] if f[2] > 40], key=lambda f: f[0])
    FACES.append((fs[0], fs[-1]) if len(fs) >= 2 else (None, None))


def face(who, a, b):
    """median face centre (x, y as 0-1 of the frame) of 'arun' or 'aravindh' between raw seconds a and b"""
    k = 1 if who == "arun" else 0
    pts = [FACES[i][k] for i in range(int(a), min(int(b) + 1, len(FACES))) if FACES[i][k]]
    if not pts:
        raise SystemExit(f"no {who} face {a}-{b}")
    return round(statistics.median((f[0] + f[2] / 2) / 1280 for f in pts), 4), round(statistics.median((f[1] + f[3] / 2) / 720 for f in pts), 4)


def single(at, who, zoom, until, **kw):
    cx, cy = face(who, at if isinstance(at, (int, float)) else float(at[1:]), until)
    return {"at": at, "layout": "single", "cx": cx, "cy": cy, "zoom": zoom, **kw}


def split(at, until, **kw):
    t = at if isinstance(at, (int, float)) else float(at[1:])
    ax, ay = face("aravindh", t, until)
    bx, by = face("arun", t, until)
    return {"at": at, "layout": "split", "a": {"cx": ax, "cy": ay, "zoom": 1.9}, "b": {"cx": bx, "cy": by, "zoom": 1.9}, **kw}


# ---- the cut (v2, ~1:46): cold open teaser, then the body in play order -----------------------------------------
# v1 was 2:16; v2 drops "that becomes a big problem", "rather than photos they shoot Reels", "got 10 photos? fine",
# "what I tell photographers", the repeated "1000 more photos", "keep it safe", "another set of photos",
# "so many families" and "correct, I understand". Every cut sits in a quiet gap (checked below -38 dB).
COLD = [[490.12, 492.9], [512.5, 514.66]]
PARTS = [
    [97.6, 104.92],    # Aravindh: do they really take that much risk? one or two such news a year
    [209.46, 219.04],  # Arun: photography is a creative field; it has turned into a risky field
    [225.66, 235.27],  # why: enthusiasm, extreme passion
    [239.0, 245.93],   # business competition, something just for a Reel
    [344.47, 349.97],  # once we start working, we forget where we are
    [356.53, 359.99],  # but we have to control that excitement
    [364.64, 367.96],  # no rush, shoot patiently
    [371.76, 375.52],  # 10 good photos is enough
    [477.14, 489.58],  # take creative risks; experiment; but don't take life risks, physical risks
    [502.1, 504.76],   # but if you're not there, nothing can be done
    [512.48, 514.66],  # your life is only one
    [593.86, 602.06],  # if not today, tomorrow; a life can't be given back
    [670.42, 675.2],   # your family depends on you; you're the only one for your family
    [749.84, 757.97],  # safety 100% first; everyone has only one life
    [770.3, 779.5],    # Aravindh: share this Reel with photographer friends; take care, bye
]

# framing changes every 2-4 s; Aravindh listening cutaways inside Arun's longer answers
SHOTS = [
    single("c490.12", "arun", 1.24, 493),
    single("c512.5", "arun", 1.3, 515, zoomTo=1.42),
    split(97.6, 105, shutter=True),
    single(209.46, "arun", 1.1, 214, focus=True),
    single(213.9, "arun", 1.32, 219),
    single(225.66, "arun", 1.14, 231, shutter=True),
    single(230.5, "arun", 1.34, 233),
    single(233.0, "aravindh", 1.26, 235),
    single(239.0, "arun", 1.12, 243),
    single(243.3, "arun", 1.32, 246),
    single(344.47, "arun", 1.15, 350),
    single(356.53, "arun", 1.34, 360, focus=True),
    single(364.64, "arun", 1.12, 368),
    single(371.76, "arun", 1.3, 376, zoomTo=1.38),
    single(477.14, "arun", 1.12, 479, shutter=True),
    single(479.0, "arun", 1.3, 483),
    single(483.0, "arun", 1.16, 486),
    single(486.3, "aravindh", 1.26, 489.5),
    single(502.1, "arun", 1.2, 505),
    single(512.48, "arun", 1.25, 515, zoomTo=1.42, focus=True),
    single(593.86, "arun", 1.14, 597, shutter=True),
    single(596.6, "arun", 1.34, 599),
    single(670.42, "arun", 1.22, 675, zoomTo=1.38),
    single(749.84, "arun", 1.15, 753, shutter=True),
    single(752.1, "arun", 1.32, 755.2),
    split(770.3, 779, shutter=True),
]

SCENES = [
    {"type": "broll", "clip": "safety_wave", "start": 217.6, "end": 219.04, "subs": True, "label": "illustration"},
    {"type": "broll", "clip": "safety_lake", "start": 344.47, "end": 346.3, "subs": True, "label": "illustration"},
    {"type": "broll", "clip": "safety_shoot", "start": 346.3, "end": 349.97, "subs": True, "label": "illustration"},
    {"type": "broll", "clip": "safety_camera", "start": 502.1, "end": 504.76, "subs": True, "label": "illustration"},
    {"type": "broll", "clip": "safety_sunset", "start": 755.2, "end": 757.97, "subs": True, "label": "illustration"},
    {"type": "end", "start": 779.35, "end": 779.5, "kicker": "a gentle reminder", "title": "Safety first.",
     "line": "Creative risk, yes. Life risk, never.", "share": "Save this. Share it with a photographer friend.",
     "handle": "@experience_durai", "credit": "Arun, photographer  \u00b7  with Aravindh"},
]
BROLL = [
    {"name": "safety_wave", "file": B, "from": 10.0, "seconds": 1.44, "size": "1080:1920", "vf": "setpts=1.45*PTS,minterpolate=fps=30:mi_mode=mci"},
    {"name": "safety_lake", "file": B, "from": 0.2, "seconds": 1.83, "size": "1080:1920"},
    {"name": "safety_shoot", "file": B, "from": 5.95, "seconds": 3.67, "size": "1080:1920"},
    {"name": "safety_camera", "file": B, "from": 15.95, "seconds": 2.66, "size": "1080:1920", "vf": "setpts=1.8*PTS,minterpolate=fps=30:mi_mode=mci"},
    {"name": "safety_sunset", "file": B, "from": 28.2, "seconds": 2.77, "size": "1080:1920", "vf": "setpts=4.2*PTS,minterpolate=fps=30:mi_mode=mci"},
]

OVERLAYS = [
    {"type": "hook", "start": "c490.12", "end": "c514.66", "y": 120, "text": "photographers, watch this"},
    {"type": "count", "start": "c490.12", "end": "c514.66", "y": 250, "instant": True, "from": 1000, "countAt": "c512.6", "countDur": 1.0,
     "label1": "PHOTOS", "label2": "LIFE", "kicker1": "if you're alive", "kicker2": "but only one"},
    {"type": "chapter", "start": 97.7, "end": 104.9, "n": "01", "text": "the question"},
    {"type": "tag", "start": 98.2, "end": 103.5, "name": "Aravindh", "role": "asks", "y": 250},
    {"type": "tag", "start": 209.7, "end": 213.6, "name": "Arun", "role": "photographer", "y": 250},
    {"type": "head", "start": 214.1, "end": 217.55, "y": 230, "side": "left", "w": 780, "kicker": "photography",
     "lines": [["a creative field", 214.2, "mid"], ["turned risky.", 215.6, "accent"]]},
    {"type": "chapter", "start": 225.8, "end": 229.5, "n": "02", "text": "why it happens"},
    {"type": "focus", "start": 226.5, "end": 245.93, "y": 270, "kicker": "what pushes us",
     "items": [["enthusiasm", 226.8], ["extreme passion", 232.6], ["competition", 240.2], ["\u201cfor the reel\u201d", 244.0]]},
    {"type": "chapter", "start": 356.6, "end": 359.99, "n": "03", "text": "awareness"},
    {"type": "head", "start": 357.0, "end": 359.95, "y": 250, "side": "right", "w": 700, "lines": [["Control", 357.1, "big"], ["the excitement.", 357.6, "italic"]]},
    {"type": "head", "start": 364.8, "end": 367.9, "y": 240, "side": "left", "w": 700, "kicker": "no rush", "lines": [["Shoot patiently.", 365.0, "mid"]]},
    {"type": "frames", "start": 371.8, "end": 375.5, "y": 230, "fillAt": 371.95, "fillDur": 1.3, "wordAt": 373.6, "kicker": "shot count", "word": "enough."},
    {"type": "chapter", "start": 477.2, "end": 479.6, "n": "04", "text": "the rule"},
    {"type": "versus", "start": 477.2, "end": 489.5, "y": 240, "tickAt": 477.6, "rightAt": 483.3, "crossAt": 484.1},
    {"type": "head", "start": 512.6, "end": 514.66, "y": 240, "kicker": "your life is", "lines": [["only one.", 512.75, "accent"]]},
    {"type": "chapter", "start": 593.9, "end": 596.5, "n": "05", "text": "one life"},
    {"type": "head", "start": 594.0, "end": 602.0, "y": 250, "side": "left", "w": 800, "kicker": "if not today",
     "lines": [["tomorrow.", 594.3, "big"], ["A life can't be given back.", 597.4, "italic"]]},
    {"type": "head", "start": 670.5, "end": 675.2, "y": 250, "side": "right", "w": 780, "kicker": "remember",
     "lines": [["your family", 670.6, "mid"], ["depends on you.", 671.2, "accent"]]},
    {"type": "head", "start": 750.1, "end": 755.15, "y": 250, "lines": [["Safety", 750.2, "big"], ["100% first.", 750.9, "accent"]]},
]

SUBS = [
    ["c490.12", "c492.9", "If you're alive, you can take *1000 more photos*."],
    ["c512.5", "c514.66", "But your life is *only one*."],
    [97.6, 100.4, "Do they really take *that much risk*?"],
    [100.4, 104.92, "Every year I see one or two news items like this."],
    [209.46, 213.9, "In photography, it's a *creative field*."],
    [213.9, 219.04, "But a creative field has turned into a *risky field*."],
    [225.66, 230.5, "The first thing is the photographer's *enthusiasm*."],
    [230.5, 235.27, "Too much enthusiasm. *Extreme passion*."],
    [239.0, 243.3, "Another is *business competition*, always doing something new,"],
    [243.3, 245.93, "something just for a *Reel*."],
    [344.47, 347.6, "Once we start working, we *forget*."],
    [347.6, 349.97, "We forget *where we are*."],
    [356.53, 359.99, "But we have to *control* that excitement."],
    [364.64, 367.96, "No rush. Shoot *patiently*."],
    [371.76, 375.52, "*10 good photos* is enough."],
    [477.14, 479.0, "Take *creative risks*."],
    [479.0, 483.0, "Test many shots. Experiment. Do whatever you want."],
    [483.0, 489.58, "But don't take *life risks*. Don't take physical risks."],
    [502.1, 504.76, "Because if you're not there, *nothing* can be done."],
    [512.48, 514.66, "Your life is *only one*."],
    [593.86, 596.6, "If not today, *tomorrow*. It's not going anywhere."],
    [596.6, 602.06, "But if a life is lost, *nobody can give it back*."],
    [670.42, 673.0, "Your family depends on you."],
    [673.0, 675.2, "You are the *only one* for your family."],
    [749.84, 752.1, "Safety is *100% first*."],
    [752.1, 755.2, "The photographer's life or the couple's life,"],
    [755.2, 757.97, "everyone has *only one life*."],
    [770.3, 777.0, "Share this Reel with your *photographer friends*."],
    [777.0, 779.5, "Take care. Bye."],
]

# no sound in the very first second (music only); shutters on chapter cuts and focus snaps, a soft boom on "only one"
SFX = [
    {"at": "c512.6", "file": BOOM, "db": -16},
    {"at": "c513.6", "file": SHUTTER, "db": -15},
    {"at": 97.6, "file": SHUTTER, "db": -13},
    {"at": 98.2, "file": SWOOSH, "db": -26},
    {"at": 209.7, "file": SWOOSH, "db": -26},
    {"at": 215.6, "file": SHUTTER, "db": -17},
    {"at": 217.6, "file": SWOOSH, "db": -21},
    {"at": 225.66, "file": SHUTTER, "db": -13},
    {"at": 226.8, "file": SHUTTER, "db": -19},
    {"at": 232.6, "file": SHUTTER, "db": -19},
    {"at": 240.2, "file": SHUTTER, "db": -19},
    {"at": 244.0, "file": SHUTTER, "db": -19},
    {"at": 344.47, "file": SWOOSH, "db": -22},
    {"at": 356.6, "file": SWOOSH, "db": -25},
    {"at": 371.95, "file": ROLL, "db": -18},
    {"at": 373.6, "file": SHUTTER, "db": -17},
    {"at": 477.14, "file": SHUTTER, "db": -13},
    {"at": 477.6, "file": SHUTTER, "db": -18},
    {"at": 484.1, "file": BOOM, "db": -20},
    {"at": 502.1, "file": SWOOSH, "db": -21},
    {"at": 512.75, "file": BOOM, "db": -18},
    {"at": 593.86, "file": SHUTTER, "db": -13},
    {"at": 594.3, "file": SHUTTER, "db": -19},
    {"at": 671.2, "file": SHUTTER, "db": -19},
    {"at": 749.84, "file": SHUTTER, "db": -13},
    {"at": 750.9, "file": SHUTTER, "db": -18},
    {"at": 755.2, "file": SWOOSH, "db": -23},
    {"at": 770.3, "file": SHUTTER, "db": -13},
    {"at": "end", "file": SHUTTER, "db": -15},
]

plan = {
    "name": "safety", "raw": RAW, "work": "stories/safety-v1/work", "hflip": False, "fix_ts": True, "declick": True,
    "src_filter": "zscale=t=linear:npl=400,format=gbrpf32le,zscale=p=bt709,tonemap=mobius,zscale=t=bt709:m=bt709:r=tv,format=yuv420p",
    "frame_size": [3200, 1800],
    "cold": COLD, "parts": PARTS, "tail": 3.6,
    "shots": SHOTS, "scenes": SCENES, "overlays": OVERLAYS, "subs": SUBS, "broll": BROLL,
    "music": {"file": "2_broll/library/music_cc/Gymnopedie No 1.mp3", "rel": -17, "duck": 0.35, "start": "c490.12"},
    "quiet": [[512.48, 514.6]],
    "sfx": SFX,
}
json.dump(plan, open("stories/safety-v1/plan.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
body = sum(b - a for a, b in PARTS)
cold = sum(b - a for a, b in COLD)
print(f"plan: cold {cold:.1f}s + body {body:.1f}s + tail 3.6s = {cold + body + 3.6:.1f}s; {len(SHOTS)} shots, {len(OVERLAYS)} overlays, {len(SUBS)} subs")
