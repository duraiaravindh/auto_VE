"""Morning routine "The Rules", Instagram cut (2026-12-09): the same standalone brushing video, tighter (about 1:40, from
2:37) and funnier, with text-only meme formats drawn in code (no meme template images: copyright), bigger subtitles on
black plates (a landscape video is shown small on a phone), and an end card with no WATCH MORE / SUBSCRIBE buttons.

What was cut and why (the user: "if you feel anywhere not interesting tell me"):
- intro said three times ("now I'm going to brush... that's why I turned on the video") -> once, as a NOBODY: meme
- "I want them separately... can't watch them in a single video" and the whole "daily routine" talk (91-105 s): confusing
- the repeated "whatever it is, don't do anything with the tap running" and "Alright?"; "Now I'm done brushing. Juice..."
- dead air: brushing lapses run faster, the tap stretch after the payoff is shorter, a shorter end screen
Her "now I am going to brush" repeats become a running counter joke instead of dead air.

Run from the AI Video Editor folder:  python stories/morning-v1/make_part1_ig.py
then  python engine/longform.py stories/morning-v1/part1_ig.json video audio gfx subs  (+ Remotion MorningIgGfx, then final)
"""
import json
import os

# the shared helpers (energy, pauses, cut, lapse, card, g, s, sub, said, within, shade_keys, make_scratch, paths, ANGLES)
exec(open("stories/morning-v1/make_part1.py", encoding="utf-8").read().split("# ---------------- subtitles")[0])

# ---------------- subtitles: the user's English, verbatim (source seconds, from the speech pauses) ----------------
sub(1.0, 5.6, "Now I am going to brush. That's why I have turned on this video.")
sub(26.2, 29.4, "This is my paste, and this is my brush. Okay?")
sub(30.3, 35.2, "I'm going to take the paste. It will be in strawberry flavour.")
sub(47.1, 49.2, "You shouldn't swallow it like this either.")
sub(50.9, 55.3, "I'm a big kid, it's safe for me, so I'll swallow it.")
sub(66.7, 69.6, "Did I tell you about this? It will be in a pink colour like this.")
sub(80.5, 81.8, "I have to shoot all the videos myself.")
sub(83.7, 86.05, "I shot the entire routine myself. Okay?")
sub(107.05, 108.5, "Now I am going to brush.")
sub(118.7, 120.75, "Water should never be wasted.")
sub(122.0, 123.05, "This is very important.")
sub(126.6, 127.9, "This is very important.")
sub(128.3, 130.6, "So, you shouldn't brush with the tap running.")
sub(140.8, 144.1, "Okay. I am going to brush.")
sub(144.1, 148.4, "Watch how I brush and learn to do it the same way, okay?")
sub(176.9, 179.8, "You have to do it three times like this, okay?")
sub(188.9, 195.8, "I have to do it like this all over here, okay?")
sub(216.6, 218.5, "Let's open the tap a little.")
sub(241.0, 250.8, "Mm, I washed it, did you see? Washed it neatly. Okay.")
sub(250.8, 254.0, "Now let's turn off that water and wash my face.")

# ---------------- picture ----------------
cut(50.7, 55.6, [[50.7, "close", "push", "tight"]], cid="cold")  # the hook: the rule-breaking in one line
card(2.4, "title")  # the rule book, stamped STRICTLY FOLLOWED
cut(0.8, 5.65, [[0.8, "wide"]], cid="intro")
cut(26.0, 35.4, [[26.0, "wide"], [30.2, "close"]], cid="paste", tighten=True)
cut(46.9, 57.4, [[46.9, "close"], [50.7, "wide"]], cid="swallow")  # wide: the sunglasses land on her tracked eyes
# full-screen meme: the two-row "no / yes" layout built from her own two faces (work/drake.mp4, silent)
clips.append({"id": "drake", "insert": f"{WORK}/drake.mp4", "dur": 3.4, "rel": -2})
cut(66.5, 69.8, [[66.5, "wide"]], cid="pink")
cut(80.4, 86.15, [[80.4, "wide"], [83.5, "close"]], cid="director", tighten=True)
cut(106.95, 108.6, [[106.95, "close"]], cid="brush2")
cut(118.4, 120.85, [[118.4, "wide"]], cid="lecture")
cut(121.95, 123.1, [[121.95, "close"]], cid="zoom1")  # "very important": zoom...
clips[-1]["vf"] = "crop=iw-40:ih-40:20+14*sin(n*1.9):20+10*cos(n*2.6),scale=1920:1080"
cut(126.5, 127.95, [[126.5, "punch"]], cid="zoom2")  # ...and "very important" again: zoom further, shake harder
clips[-1]["vf"] = "crop=iw-60:ih-60:30+26*sin(n*2.1):30+20*cos(n*2.9),scale=1920:1080"
cut(128.2, 130.7, [[128.2, "wide"]], cid="tapline")
cut(140.6, 148.6, [[140.6, "wide"]], cid="tutorial", tighten=True)
lapse(149.0, 176.0, "wide", 8, "lapse1")
cut(176.7, 180.0, [[176.7, "close"]], cid="three")
cut(188.7, 196.1, [[188.7, "close"]], cid="allover", tighten=True)
lapse(196.1, 214.0, "wide", 6, "lapse2")
cut(215.0, 219.4, [[215.0, "wide"]], cid="tap")
lapse(216.5, 218.1, "wide", 0.5, "replay")  # instant replay of the hand reaching for the tap (slow-mo, voice pitched down)
clips.append({"id": "versus", "insert": f"{WORK}/versus.mp4", "dur": 3.0, "rel": -2})  # what she said | what she did
cut(219.4, 222.6, [[219.4, "wide"]], cid="tap2")
clips[-1]["vf"] = "hue=s=0"  # black and white: a moment of silence for Rule #2
cut(240.8, 254.2, [[240.8, "close"], [250.6, "wide"]], cid="washed", tighten=True)
lapse(254.2, 265.5, "wide", 3, "facewash")
card(4.8, "score")  # the rule book again, marked: the ending
cut(265.5, 268.8, [[265.5, "wide"]], cid="endscreen", mute=True)  # her moving behind the end card, not a still

BOOM = f"{MH}/Boom/Medium/Medium Cinematic Boom 03.wav"

# ---------------- graphics: ComicGfx pop-art + rule-book + meme pack; text only, no emojis; right side, off her face ----
# the hook: give the viewer a job (count the broken rules); the rule book at the end gives the answer
g("hook", {"clip": "cold", "t": 0.15}, 3.3, lines=["SHE MADE 3 RULES.", "COUNT HOW MANY", "SHE BREAKS."], y=60, size=72, gap=14)
s(f"{ANIME}/Surprise Pop.mp3", {"clip": "cold", "t": round(0.15 + 28 / 30, 2)}, -17)
g("stamp", {"clip": "cold", "t": 3.55}, 1.35, text="BIG KID LOGIC", side="right", y=150, size=110, tilt=6)
s(f"{ANIME}/Cartoony Point.mp3", {"clip": "cold", "t": 3.55}, -17)
g("rulebook", {"clip": "title", "t": 0}, 2.4, title="MY MORNING RULES", by="by a very big kid", stamp="STRICTLY FOLLOWED", stampAt=18, stampBottom=60)
s(f"{WHOOSH}/Main Swoosh.wav", {"clip": "title", "t": 0}, -16)
s(BOOM, {"clip": "title", "t": 18 / 30}, -15)

# NOBODY: meme on her first "now I am going to brush"
g("meme", {"clip": "intro", "t": 0.2}, 4.5, side="right", y=50, w=560, lines=[
    {"t": "NOBODY:"}, {"t": "ABSOLUTELY NOBODY:", "at": 16}, {"t": "HER, AT 7 AM:", "at": 34, "c": "#E0412F"},
    {"t": "\"NOW I AM GOING TO BRUSH.\"", "at": 50, "big": True, "size": 58}])
s(f"{ANIME}/Comical Question Mark.mp3", {"clip": "intro", "t": round(0.2 + 50 / 30, 2)}, -18)

g("stamp", {"clip": "paste", "t": 0.6}, 2.0, text="NOT SPONSORED", sub="(yet)", side="right", y=130, size=92, tilt=-5, ink="#2E9C9A")
s(f"{ANIME}/Stupid Moment.mp3", {"clip": "paste", "t": 0.6}, -19)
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
s(BOOM, {"clip": "swallow", "t": SHADES_AT - 46.9 + 0.47}, -15)
s(SCRATCH, {"clip": "swallow", "t": SHADES_AT - 46.9 + 0.7}, -15)
# the "calculating" meme while she works out that she's allowed to swallow it (around her head, never on her face)
g("calc", {"clip": "swallow", "t": 4.15}, 3.8, items=[
    {"t": "5 YEARS = BIG KID", "x": 70, "y": 50, "r": -4}, {"t": "PASTE + BIG KID = SAFE?", "x": 540, "y": 170, "r": 3},
    {"t": "x² + swallow = ?", "x": 60, "y": 230, "r": 5}, {"t": "√ STRAWBERRY", "x": 30, "y": 430, "r": -6, "size": 42},
    {"t": "RULES ÷ ME = 0", "x": 20, "y": 620, "r": 4, "size": 40}, {"t": "π × PINK", "x": 1030, "y": 440, "r": -5, "size": 42},
    {"t": "= SAFE", "x": 1050, "y": 690, "r": 6, "size": 50}, {"t": "BIG KID LOGIC: 100%", "x": 600, "y": 40, "r": -2, "size": 40}])
s(f"{ANIME}/Dream Bubble.mp3", {"clip": "swallow", "t": 4.15}, -19)
g("drake", {"clip": "drake", "t": 0}, 3.4, no="RULE #1: DON'T SWALLOW THE PASTE", yes="ME, A BIG KID: SWALLOWS IT ANYWAY", at=40, size=86)
s(f"{ANIME}/Comical Question Mark.mp3", {"clip": "drake", "t": 0.1}, -17)
s(f"{ANIME}/Cartoony Point.mp3", {"clip": "drake", "t": round(40 / 30, 2)}, -16)

g("burst", said("pink colour", "end", -0.4), 2.0, text="VERY PINK", side="right", y=50, size=100, tilt=-5, color="#F28DB2", inner="#E0412F")
s(f"{MH}/Pop/Echoing Pop 02.wav", said("pink colour", "end", -0.4), -18)

# "I shot the entire routine myself": movie credits
g("credits", {"clip": "director", "t": 0.25}, 3.9, side="right", y=40, w=560, title="A FILM BY HER", gap=14,
  lines=[["DIRECTED BY", "HER"], ["CAMERA", "HER"], ["STARRING", "HER"], ["CATERING", "STRAWBERRY PASTE"]])
s(f"{ANIME}/Epic Twinkle.mp3", {"clip": "director", "t": 0.25}, -19)

# her repeated "now I am going to brush" becomes a running count
g("counter", {"clip": "brush2", "t": 0.05}, 2.6, side="right", y=50, title="\"NOW I AM GOING TO BRUSH\"",
  rows=[{"label": "Times she said it", "from": 1, "to": 2, "at": 14}, {"label": "Times she brushed", "from": 0, "to": 0, "at": 9999}])
s(f"{ANIME}/Cuckoo Moment.mp3", {"clip": "brush2", "t": round(0.05 + 14 / 30, 2)}, -17)

g("rule", said("never be wasted", "end", -0.2), 2.2, lead="RULE #2", text="Never waste water.", y=40, h=230)
s(f"{ANIME}/Critical Point.mp3", said("never be wasted", "end", -0.2), -18)
s(BOOM, {"clip": "zoom1", "t": 0}, -14)
s(BOOM, {"clip": "zoom2", "t": 0}, -11)
s(f"{ANIME}/Comical Vein Popping 1.mp3", {"clip": "zoom2", "t": 0.1}, -18, dur=1.3)
g("stamp", {"clip": "tapline", "t": 0.1}, 2.3, text="VERY IMPORTANT", sub="(she said it twice)", side="right", y=140, size=100, tilt=6)

g("counter", {"clip": "tutorial", "t": 0.1}, 2.3, side="right", y=50, title="\"NOW I AM GOING TO BRUSH\"",
  rows=[{"label": "Times she said it", "from": 2, "to": 3, "at": 12}, {"label": "Times she brushed", "from": 0, "to": 0, "at": 9999}])
s(f"{ANIME}/Cuckoo Clock (3 times).mp3", {"clip": "tutorial", "t": round(0.1 + 12 / 30, 2)}, -18, dur=1.9)
g("stamp", said("learn to do it", "end", -1.2), 1.45, text="TUTORIAL MODE: ON", side="right", y=140, size=92, tilt=-5, ink="#2E9C9A")
s(f"{ANIME}/Funny Xylophone.mp3", said("learn to do it", "end", -1.2), -18)
g("burst", {"clip": "lapse1", "t": 0.25}, 2.6, text="FINALLY!", sub="brushing has started", side="right", y=50, size=104, w=620, h=360, tilt=-4, color="#FFD23F", inner="#2E9C9A")
s(f"{ANIME}/Done Bell.mp3", {"clip": "lapse1", "t": 0.25}, -18, dur=1.8)
g("stamp", said("three times like this", "end", -0.3), 2.0, text="3 TIMES. MINIMUM.", side="right", y=140, size=100, tilt=5)
s(f"{MH}/Pop/Hollow Pop 03.wav", said("three times like this", "end", -0.3), -17)
g("meter", {"clip": "lapse2", "t": 0.2}, 2.6, label="BRUSH-O-METER", value=100, reading="MAXIMUM", side="right", y=50)
s(f"{MH}/Rewards/Classic Game Reward 02.wav", {"clip": "lapse2", "t": 0.6}, -20)

# the payoff: the tap goes on, the needle scratches, Rule #2 gets crossed out, her own rule replays beside it
g("arrow", {"clip": "tap", "t": 1.7}, 1.6, text="THE TAP", lx=330, ly=150, tx=190, ty=790, lw=300, size=56)
s(BOOM, {"clip": "tap", "t": 1.7}, -14)
g("replay", {"clip": "replay", "t": 0}, 3.2, side="right", y=44, text="INSTANT REPLAY", tag="0.5x", cx=250, cy=880, rx=250, ry=150, ringAt=12)
s(f"{WHOOSH}/Main Swoosh.wav", {"clip": "replay", "t": 0}, -16)
s(f"{ANIME}/Epic Shock (Doom).mp3", {"clip": "replay", "t": 0.4}, -17, dur=2.6)
s(SCRATCH, said("open the tap a little", "end", -0.6), -12)
g("rule", said("open the tap a little", "end", -0.55), 1.8, lead="RULE #2", text="Never waste water.", broken=True, breakAt=4, y=40, h=230)
s(f"{ANIME}/Funny Bonk.mp3", said("open the tap a little", "end", -0.4), -17)
g("split", {"clip": "versus", "t": 0}, 3.0, left="WHAT SHE SAID", leftSub="97 seconds ago", right="WHAT SHE DID", rightSub="just now")
s(f"{WHOOSH}/Slice Woosh.wav", {"clip": "versus", "t": 0}, -16)
g("rip", {"clip": "tap2", "t": 0.15}, 3.0, side="right", y=110, title="RULE #2", text="Never waste water.", sub="lived 97 seconds")
s(f"{ANIME}/Wimpy Trumpet.mp3", {"clip": "tap2", "t": 0.2}, -15)

g("stamp", said("Washed it neatly", "end", -0.4), 2.2, text="NEATLY.", sub="source: trust me", side="right", y=140, size=110, tilt=6)
s(f"{MH}/Rewards/Classic Game Reward 01.wav", said("Washed it neatly", "end", -0.4), -20)
g("stamp", ["m", 252.95], 1.35, text="OH, NOW SHE REMEMBERS", side="right", y=150, size=72, tilt=-5, ink="#2E9C9A")
s(f"{ANIME}/Awkward Pause.mp3", ["m", 252.95], -18, dur=1.4)
g("burst", {"clip": "facewash", "t": 0.3}, 2.4, text="FACE WASH SPEEDRUN", sub="3x speed", side="right", y=50, size=78, w=640, h=360, tilt=4, color="#5BA8E0", ink="#FFD23F")
s(f"{ANIME}/Funny Whoosh.mp3", {"clip": "facewash", "t": 0.3}, -18)

# the ending: the rule book comes back and gets marked - the answer to the hook
g("rulebook", {"clip": "score", "t": 0}, 4.8, title="MY MORNING RULES", gap=7, markAt=30,
  rules=[{"text": "Don't swallow the paste", "mark": "x", "note": "BROKEN"}, {"text": "Never waste water", "mark": "x", "note": "BROKEN"},
         {"text": "Brush three times", "mark": "tick", "note": "ALLEGEDLY"}],
  stamp="SCORE: 1 / 3", stampSub="task failed successfully", stampAt=70, stampBottom=-40)
s(f"{WHOOSH}/Main Swoosh.wav", {"clip": "score", "t": 0}, -16)
for i, snd in enumerate(["Funny Bonk.mp3", "Funny Bonk.mp3", "Cartoony Point.mp3"]):
    s(f"{ANIME}/{snd}", {"clip": "score", "t": round((30 + i * 12) / 30, 2)}, -17)
s(BOOM, {"clip": "score", "t": round(70 / 30, 2)}, -14)
s(f"{ANIME}/Wimpy Trumpet.mp3", {"clip": "score", "t": round(76 / 30, 2)}, -17)
g("end", {"clip": "endscreen", "t": 0}, 3.3, plain=True, title="MORNING ROUTINE: COMPLETE", sub="HOW MANY RULES DID SHE BREAK? COMMENT BELOW")

# ---------------- music: Kevin MacLeod, CC-BY (credited in CREDITS.txt) ----------------
music += [
    {"file": f"{MUS}/Monkeys Spinning Monkeys.mp3", "from": 0, "start": {"clip": "cold", "t": 0}, "end": {"clip": "lecture", "t": 0}, "rel": -21, "duck": 0.5},
    {"file": f"{MUS}/Investigations.mp3", "from": 0, "start": {"clip": "lecture", "t": 0}, "end": {"clip": "tutorial", "t": 0}, "rel": -22, "duck": 0.5},
    {"file": f"{MUS}/Fluffing a Duck.mp3", "from": 0, "start": {"clip": "tutorial", "t": 0}, "end": {"clip": "tap", "t": 4.4}, "rel": -20, "duck": 0.5},
    {"file": f"{MUS}/Life of Riley.mp3", "from": 0, "start": {"clip": "washed", "t": 0}, "end": {"clip": "score", "t": 0}, "rel": -20, "duck": 0.5},
    {"file": f"{MUS}/Carefree.mp3", "from": 0, "start": {"clip": "score", "t": 0}, "end": {"clip": "endscreen", "t": 3.3}, "rel": -8},
]

make_scratch()
os.makedirs("4_previews/morning-v1", exist_ok=True)
# subtitles for a phone screen: bigger, white on a black plate
STYLE = "Style: Sub,Poppins,62,&H00FFFFFF,&H00FFFFFF,&H33000000,&H00000000,1,0,0,0,100,100,0,0,3,12,0,2,220,220,36,1"
edit = {"name": "morning_p1ig", "work": WORK, "out": "4_previews/morning-v1/morning-rules-memes.mp4", "fps": 30, "size": [1920, 1080],
        "sources": {"m": SRC}, "angles": {"m": ANGLES}, "grade": "", "clips": clips, "gfx": gfx, "sfx": sfx, "music": music,
        "subs": subs, "sub_names": False, "duck": 0.5, "boost": boosts, "gfx_comp": "MorningIgGfx", "sub_style": STYLE}
json.dump(edit, open("stories/morning-v1/part1_ig.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
tot = sum(c.get("card", 0) or c.get("dur", 0) or (c["out"] - c["in"]) / c.get("speed", 1) for c in clips)
print(len(clips), "clips,", len(gfx), "graphics,", len(sfx), "sounds,", len(subs), "subtitle lines; about", round(tot, 1), "s")
