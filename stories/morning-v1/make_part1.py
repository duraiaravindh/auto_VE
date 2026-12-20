"""Morning routine, Part 1 "The Rules": the brushing routine, 16:9, for engine/longform.py. A standalone video: each
part of the morning routine is its own complete video (no part numbers, cliffhangers or "next part" end screens).

Run from the AI Video Editor folder:  python stories/morning-v1/make_part1.py
Writes stories/morning-v1/part1.json; then  python engine/longform.py stories/morning-v1/part1.json ...
Source: work/morning709.mov, the iPhone HLG recording converted to BT.709 at a steady 30 fps (raw is only read).
The joke: she gives viewers strict rules (the rule book), then breaks them; the rule book returns at the end, marked.
Subtitles are the user's English translation; times come from the speech pauses (Whisper only located the lines).
"""
import json
import os
import subprocess

import numpy as np

SRC = "stories/morning-v1/work/morning709.mov"
WORK = "stories/morning-v1/work"
LIB = "2_broll/library"
ANIME = f"{LIB}/sound_effects/Sound Effects/Anime SFX"
MH = f"{LIB}/sound_effects/Sound Effects/Mister Horse Free SFX"
WHOOSH = f"{LIB}/sound_effects/Sound Effects/Whooshes"
MUS = f"{LIB}/music_cc"
SCRATCH = f"{WORK}/sfx_record_scratch.wav"

# 16:9 crops [x, y, width] of the 1920x1080 frame; her face sits around x 780
ANGLES = {"wide": [0, 0, 1920], "close": [60, 40, 1440], "tight": [160, 110, 1240], "punch": [160, 200, 1240]}

clips, gfx, sfx, music, subs, boosts = [], [], [], [], [], []
_n = [0]


def energy(a, b):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-t", str(b - a), "-i", SRC, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True).stdout
    x = np.frombuffer(raw, np.float32)
    return np.array([20 * np.log10(np.sqrt(np.mean(x[i:i + 800] ** 2)) + 1e-9) for i in range(0, len(x) - 800, 800)])


def pauses(a, b, longer=0.7):
    e = energy(a, b)
    thr = np.percentile(e, 15) + 9
    out, i = [], 0
    while i < len(e):
        if e[i] <= thr:
            j = i
            while j < len(e) and e[j] <= thr:
                j += 1
            if (j - i) * 0.05 >= longer and i > 0 and j < len(e):
                out.append((a + i * 0.05, a + j * 0.05))
            i = j
        else:
            i += 1
    return out


def cut(a, b, cams, cid=None, tighten=False, mute=False):
    """A stretch of the take; tighten drops pauses longer than 0.7 s (keeping 0.15 s either side)."""
    pieces = [(a, b)]
    if tighten:
        pieces, cur = [], a
        for p0, p1 in pauses(a, b):
            pieces.append((cur, p0 + 0.15))
            cur = p1 - 0.15
        pieces.append((cur, b))
    for k, (s0, e0) in enumerate(pieces):
        active = [c for c in cams if c[0] <= s0][-1:] or cams[:1]
        inner = [c for c in cams if s0 < c[0] < e0 - 0.4]
        cc = [[s0] + active[0][1:]] + inner
        if len(cc[0]) > 3 and active[0][0] < s0:  # a push that began earlier holds its end framing
            cc[0] = [s0, cc[0][3]]
        _n[0] += 1
        c = {"id": cid if (cid and k == 0) else f"c{_n[0]}", "src": "m", "in": round(s0, 3), "out": round(e0, 3), "cams": cc}
        if mute:
            c["mute"] = True
        clips.append(c)


def lapse(a, b, cam, speed, cid):
    clips.append({"id": cid, "src": "m", "in": a, "out": b, "cam": cam, "speed": speed})


def card(secs, cid):
    clips.append({"id": cid, "card": secs})


def g(kind, anchor, dur, **p):
    gfx.append({"kind": kind, "at": anchor, "dur": dur, "p": p})


def s(file, anchor, db=-18, **kw):
    sfx.append({"file": file, "at": anchor, "db": db, **kw})


def sub(a, b, text):
    subs.append({"src": "m", "s": a, "e": b, "who": "", "text": text})


def spread(a, b, lines):
    """Lines whose exact split isn't known: the speech between a and b is shared out by line length."""
    e = energy(a, b)
    t = a + np.nonzero(e > np.percentile(e, 15) + 9)[0] * 0.05
    w = np.array([len(x) + 8 for x in lines], float)
    idx = (np.concatenate([[0], np.cumsum(w) / w.sum()]) * (len(t) - 1)).round().astype(int)
    for k, x in enumerate(lines):
        s0 = t[idx[k]] - 0.1
        s1 = t[-1] + 0.3 if k == len(lines) - 1 else t[idx[k + 1]] - 0.05
        sub(round(float(s0), 2), round(float(min(s1, b)), 2), x)


def said(text, where="end", dt=0.0):
    for ln in subs:
        if text.lower() in ln["text"].lower():
            end = min(ln["e"], ln["s"] + min(7.5, 1.6 + len(ln["text"]) / 13))
            return ["m", round((end if where == "end" else ln["s"]) + dt, 2)]
    raise SystemExit(f"no subtitle with {text!r}")


def within(cid, anchor):
    """The same moment inside a particular clip (a line used twice, e.g. in the cold open, resolves to its first use)."""
    c = next(c for c in clips if c["id"] == cid)
    return {"clip": cid, "t": round(anchor[1] - c["in"], 2)}


SHADES_AT = 54.9  # source second the sunglasses start to drop (just after "so I'll swallow it")


def shade_keys():
    """Her eye line per frame from engine/eye_track.py (MediaPipe face landmarks) in the wide shot's pixels:
    [seconds after the drop starts, eye centre x, eye centre y, outer-corner eye span, head roll in degrees]."""
    return json.load(open(f"{WORK}/eyes_swallow.json"))


def make_scratch():
    """A record scratch (the pack has none): a noisy burst whose pitch whips down then up, like a needle dragged."""
    sr = 48000
    t = np.arange(int(0.55 * sr)) / sr
    f = 900 + 1400 * np.sin(2 * np.pi * 3.2 * t) ** 2
    ph = 2 * np.pi * np.cumsum(f) / sr
    rng = np.random.default_rng(3)
    y = (0.6 * np.sign(np.sin(ph)) * 0.4 + 0.6 * rng.standard_normal(len(t)) * np.abs(np.sin(ph / 3))) * np.exp(-t * 2.5)
    y = np.convolve(y, np.ones(6) / 6, "same")
    y /= np.abs(y).max()
    import wave
    with wave.open(SCRATCH, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((y * 0.9 * 32767).astype(np.int16).tobytes())


# ---------------- subtitles (source seconds) ----------------
sub(1.0, 7.3, "Now I am going to brush. That's why I have turned on this video.")
sub(7.8, 12.0, "Now, after brushing, I will call you in the next routines, okay?")
sub(12.7, 16.8, "Now is the brushing routine, that's why I have turned on the video now.")
sub(24.1, 29.4, "Those two are... This is my paste, and this is my brush. Okay?")
sub(30.3, 35.2, "I'm going to take the paste. It will be in strawberry flavour.")
sub(47.1, 49.2, "You shouldn't swallow it like this either.")
sub(50.9, 55.3, "I'm a big kid, it's safe for me, so I'll swallow it.")
sub(66.7, 69.6, "Did I tell you about this? It will be in a pink colour like this.")
spread(77.8, 89.3, ["Now I'll put this down... I have to shoot all the videos myself.", "I shot the entire routine myself. Okay?",
                    "I want them separately; if I shoot them separately, I can't watch them in a single video."])
spread(89.4, 108.3, ["So I put it down now... I'm showing this to you.", "Daily, after waking up in the morning, brushing, drinking juice...",
                     "I follow a routine like this, I'll show it to you completely.", "Now I am going to brush."])
sub(118.7, 120.9, "Water should never be wasted.")
sub(121.0, 125.1, "This is very important. Alright?")
sub(125.2, 128.3, "This is very important. So...")
sub(128.4, 131.4, "you shouldn't brush with the tap running.")
sub(131.5, 136.3, "Whatever it is, you shouldn't do anything with the tap running. Okay?")
sub(140.8, 144.1, "Okay. I am going to brush.")
sub(144.1, 148.4, "Watch how I brush and learn to do it the same way, okay?")
sub(176.9, 179.8, "You have to do it three times like this, okay?")
sub(188.9, 195.8, "I have to do it like this all over here, okay?")
sub(216.6, 218.5, "Let's open the tap a little.")
sub(232.0, 236.2, "Now I'm done brushing. Juice...")
sub(241.0, 250.8, "Mm, I washed it, did you see? Washed it neatly. Okay.")
sub(250.8, 254.0, "Now let's turn off that water and wash my face.")

# ---------------- picture ----------------
# A standalone video (the user: every part is its own single video - no "Part 1", no cliffhanger, no "to be continued").
# cold open: the rule-breaking in one line
cut(50.7, 55.6, [[50.7, "close", "push", "tight"]], cid="cold")
card(3.0, "title")  # the rule book: MY MORNING RULES, stamped STRICTLY FOLLOWED
cut(0.8, 17.0, [[0.8, "wide"], [7.7, "close"], [12.6, "wide"]], cid="intro", tighten=True)
cut(23.9, 35.4, [[23.9, "wide"], [30.2, "close"]], cid="paste", tighten=True)
cut(46.9, 57.4, [[46.9, "close"], [50.7, "wide"]], cid="swallow")  # wide: the sunglasses land on her tracked eyes
cut(66.5, 69.8, [[66.5, "wide"]], cid="pink")
cut(77.6, 89.3, [[77.6, "wide"], [83.5, "close"]], cid="director", tighten=True)
cut(89.3, 108.4, [[89.3, "wide"], [100.8, "close"]], cid="routine", tighten=True)
cut(118.4, 121.0, [[118.4, "wide"]], cid="lecture")  # wide, so the snap-zoom that follows really jumps
cut(121.0, 122.6, [[121.0, "punch"]], cid="zoom")  # meme snap-zoom with a shake on "This is very important"
clips[-1]["vf"] = "crop=iw-40:ih-40:20+18*sin(n*1.9):20+14*cos(n*2.6),scale=1920:1080"
cut(122.6, 136.5, [[122.6, "close"], [128.3, "wide"]], cid="lecture2")
cut(140.6, 148.6, [[140.6, "wide"]], cid="tutorial")
lapse(149.0, 176.0, "wide", 6, "lapse1")
cut(176.7, 180.0, [[176.7, "close"]], cid="three")
cut(188.7, 196.1, [[188.7, "close"]], cid="allover")
lapse(196.1, 214.0, "wide", 6, "lapse2")
cut(214.0, 219.4, [[214.0, "wide"]], cid="tap")
clips.append({"id": "versus", "insert": f"{WORK}/versus.mp4", "dur": 3.0, "rel": -2})  # what she said | what she did
cut(219.4, 226.0, [[219.4, "wide"]], cid="tap2")
cut(231.8, 236.4, [[231.8, "close"]], cid="done")
cut(240.8, 254.2, [[240.8, "close"], [250.6, "wide"]], cid="washed", tighten=True)
lapse(254.2, 265.5, "wide", 3, "facewash")
card(4.8, "score")  # the rule book again, marked: the ending
cut(265.5, 272.0, [[265.5, "wide"]], cid="endscreen", mute=True)  # her moving behind the end screen, not a still card

# ---------------- graphics: ComicGfx pop-art + the rule-book pack (text only, no emojis), all on the right, off her face ----
g("stamp", {"clip": "cold", "t": 3.6}, 1.6, text="BIG KID LOGIC", side="right", y=150, size=110, tilt=6)
s(f"{ANIME}/Cartoony Point.mp3", {"clip": "cold", "t": 3.6}, -17)
g("rulebook", {"clip": "title", "t": 0}, 3.0, title="MY MORNING RULES", by="by a very big kid", stamp="STRICTLY FOLLOWED", stampAt=20, stampBottom=60)
s(f"{WHOOSH}/Main Swoosh.wav", {"clip": "title", "t": 0}, -16)
s(f"{MH}/Boom/Medium/Medium Cinematic Boom 03.wav", {"clip": "title", "t": 20 / 30}, -15)

g("burst", said("strawberry flavour", "end", -0.5), 2.2, text="STRAWBERRY!", sub="flavour of the day", side="right", y=50, size=92, tilt=5)
s(f"{MH}/Pop/Hollow Pop 01.wav", said("strawberry flavour", "end", -0.5), -16)

# Rule #1 is pinned up while she explains it... and stays there while she breaks it
R1 = said("swallow it like this either", "end", -0.4)
r1_t = R1[1] - 46.9
g("rule", {"clip": "swallow", "t": round(r1_t, 2)}, round(SHADES_AT + 2.5 - 46.9 - r1_t, 2), lead="RULE #1", text="Don't swallow the paste.",
  broken=True, breakAt=round((SHADES_AT + 0.7 - 46.9 - r1_t) * 30), stampSub="in 4 seconds", y=40, h=230)
s(f"{MH}/Pop/Hollow Pop 02.wav", {"clip": "swallow", "t": round(r1_t, 2)}, -17)
g("shades", {"clip": "swallow", "t": SHADES_AT - 46.9}, 2.5, keys=shade_keys(), text="DEAL WITH IT", textY=440)
s(f"{ANIME}/Funny Whoosh.mp3", {"clip": "swallow", "t": SHADES_AT - 46.9}, -16)
s(f"{MH}/Boom/Medium/Medium Cinematic Boom 03.wav", {"clip": "swallow", "t": SHADES_AT - 46.9 + 0.47}, -15)
s(SCRATCH, {"clip": "swallow", "t": SHADES_AT - 46.9 + 0.7}, -15)

g("burst", said("pink colour", "end", -0.4), 2.0, text="VERY PINK", side="right", y=50, size=100, tilt=-5, color="#F28DB2", inner="#E0412F")
s(f"{MH}/Pop/Echoing Pop 02.wav", said("pink colour", "end", -0.4), -18)
g("stamp", said("entire routine myself", "end", -0.2), 2.6, text="DIRECTOR. CAMERA. STAR.", sub="one-person crew", side="right", y=120, size=84, tilt=5)
s(f"{MH}/Rewards/Bells 1 Upward 01.wav", said("entire routine myself", "end", -0.2), -19)

g("rule", said("never be wasted", "end", -0.2), 3.0, lead="RULE #2", text="Never waste water.", y=40, h=230)
s(f"{ANIME}/Critical Point.mp3", said("never be wasted", "end", -0.2), -18)
s(f"{MH}/Boom/Medium/Medium Cinematic Boom 03.wav", {"clip": "zoom", "t": 0}, -13)
g("stamp", said("tap running. Okay", "end", -0.3), 2.2, text="VERY IMPORTANT", sub="(she said it twice)", side="right", y=140, size=100, tilt=6)
g("stamp", said("learn to do it", "end", -0.3), 1.5, text="TUTORIAL MODE: ON", side="right", y=140, size=92, tilt=-5, ink="#2E9C9A")
s(f"{ANIME}/Funny Xylophone.mp3", said("learn to do it", "end", -0.3), -18)
g("meanwhile", {"clip": "lapse1", "t": 1.1}, 3.3, text="MEANWHILE... STILL BRUSHING", side="right", y=50, size=50, tilt=2)
g("stamp", said("three times like this", "end", -0.3), 2.0, text="3 TIMES. MINIMUM.", side="right", y=140, size=100, tilt=5)
s(f"{MH}/Pop/Hollow Pop 03.wav", said("three times like this", "end", -0.3), -17)
g("meter", {"clip": "lapse2", "t": 0.2}, 2.6, label="BRUSH-O-METER", value=100, reading="MAXIMUM", side="right", y=50)
s(f"{MH}/Rewards/Classic Game Reward 02.wav", {"clip": "lapse2", "t": 0.6}, -20)

# the payoff: the tap goes on, the needle scratches, Rule #2 gets crossed out, her own rule replays beside it
g("arrow", {"clip": "tap", "t": 2.7}, 1.6, text="THE TAP", lx=330, ly=150, tx=190, ty=790, lw=300, size=56)
s(f"{MH}/Boom/Medium/Medium Cinematic Boom 03.wav", {"clip": "tap", "t": 2.7}, -14)
s(SCRATCH, said("open the tap a little", "end", -0.6), -12)
g("rule", said("open the tap a little", "end", -0.55), 1.8, lead="RULE #2", text="Never waste water.", broken=True, breakAt=4, y=40, h=230)
s(f"{ANIME}/Funny Bonk.mp3", said("open the tap a little", "end", -0.4), -17)
g("split", {"clip": "versus", "t": 0}, 3.0, left="WHAT SHE SAID", leftSub="97 seconds ago", right="WHAT SHE DID", rightSub="just now")
s(f"{WHOOSH}/Slice Woosh.wav", {"clip": "versus", "t": 0}, -16)
g("stamp", {"clip": "tap2", "t": 0.3}, 3.0, text="RULE #2 LASTED 97 SECONDS", side="right", y=130, size=76, tilt=5)
s(f"{ANIME}/Wimpy Trumpet.mp3", {"clip": "tap2", "t": 0.3}, -15)

g("stamp", said("Washed it neatly", "end", -0.4), 2.2, text="NEATLY.", sub="her words", side="right", y=140, size=110, tilt=6)
s(f"{MH}/Rewards/Classic Game Reward 01.wav", said("Washed it neatly", "end", -0.4), -20)
g("burst", {"clip": "facewash", "t": 0.2}, 2.4, text="FACE WASH SPEEDRUN", sub="3x speed", side="right", y=50, size=78, w=640, h=360, tilt=4, color="#5BA8E0", ink="#FFD23F")
s(f"{ANIME}/Funny Whoosh.mp3", {"clip": "facewash", "t": 0.2}, -18)

# the ending: the rule book comes back and gets marked
g("rulebook", {"clip": "score", "t": 0}, 4.8, title="MY MORNING RULES", gap=7, markAt=30,
  rules=[{"text": "Don't swallow the paste", "mark": "x", "note": "BROKEN"}, {"text": "Never waste water", "mark": "x", "note": "BROKEN"},
         {"text": "Brush three times", "mark": "tick", "note": "ALLEGEDLY"}],
  stamp="SCORE: 1 / 3", stampSub="still a big kid", stampAt=70, stampBottom=-40)
s(f"{WHOOSH}/Main Swoosh.wav", {"clip": "score", "t": 0}, -16)
for i, snd in enumerate(["Funny Bonk.mp3", "Funny Bonk.mp3", "Cartoony Point.mp3"]):
    s(f"{ANIME}/{snd}", {"clip": "score", "t": round((30 + i * 12) / 30, 2)}, -17)
s(f"{MH}/Boom/Medium/Medium Cinematic Boom 03.wav", {"clip": "score", "t": round(70 / 30, 2)}, -14)
s(f"{ANIME}/Wimpy Trumpet.mp3", {"clip": "score", "t": round(76 / 30, 2)}, -17)
g("end", {"clip": "endscreen", "t": 0}, 6.5, title="MORNING ROUTINE: COMPLETE", left="WATCH MORE", right="SUBSCRIBE")

# ---------------- music: Kevin MacLeod, CC-BY (credited in CREDITS.txt) ----------------
music += [
    {"file": f"{MUS}/Monkeys Spinning Monkeys.mp3", "from": 0, "start": {"clip": "cold", "t": 0}, "end": {"clip": "lecture", "t": 0}, "rel": -21, "duck": 0.5},
    {"file": f"{MUS}/Investigations.mp3", "from": 0, "start": {"clip": "lecture", "t": 0}, "end": {"clip": "tutorial", "t": 0}, "rel": -22, "duck": 0.5},
    {"file": f"{MUS}/Fluffing a Duck.mp3", "from": 0, "start": {"clip": "tutorial", "t": 0}, "end": {"clip": "tap", "t": 4.4}, "rel": -20, "duck": 0.5},
    {"file": f"{MUS}/Life of Riley.mp3", "from": 0, "start": {"clip": "tap2", "t": 1.0}, "end": {"clip": "score", "t": 0}, "rel": -20, "duck": 0.5},
    {"file": f"{MUS}/Carefree.mp3", "from": 0, "start": {"clip": "score", "t": 0}, "end": {"clip": "endscreen", "t": 6.5}, "rel": -8},
]

make_scratch()
os.makedirs("4_previews/morning-v1", exist_ok=True)
edit = {"name": "morning_p1", "work": WORK, "out": "4_previews/morning-v1/morning-part1.mp4", "fps": 30, "size": [1920, 1080],
        "sources": {"m": SRC}, "angles": {"m": ANGLES}, "grade": "", "clips": clips, "gfx": gfx, "sfx": sfx, "music": music,
        "subs": subs, "sub_names": False, "duck": 0.5, "boost": boosts, "gfx_comp": "MorningP1Gfx"}
json.dump(edit, open("stories/morning-v1/part1.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
tot = sum(c.get("card", 0) or c.get("dur", 0) or (c["out"] - c["in"]) / c.get("speed", 1) for c in clips)
print(len(clips), "clips,", len(gfx), "graphics,", len(sfx), "sounds,", len(subs), "subtitle lines; about", round(tot, 1), "s")
