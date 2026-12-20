"""Morning routine Part 2, Instagram cut, v2 "Her first film" (2026-12-09). A standalone video.

The user rejected v1 (the spy mission) for four reasons: too slow, memes not funny, no emotion, and the stealing framing.
v2 tells it as a little director making her first film on dad's borrowed phone:
- fun: a clapperboard title card, an UH-OH when a grown-up spots the phone, THE SHOW MUST GO ON, the no/yes meme from her
  own faces, "she offered you juice... offer expired", a fast "juice critic" montage of her faces, MURUKKU: ENDANGERED,
  and a CUT! clapper on her "That's all"
- heart: her "now my dad will wake up" turns the music soft, then her giggle in slow motion with "Dad woke up. / Dad found
  out. / He wasn't angry. / He edited her film.", then a note to the little director, ending on
  "EVERY BIG DIRECTOR STARTS WITH A BORROWED CAMERA."

Cut: the repeated phone confession, the walk, "let's sit outside", the empty frame, about 3 minutes of sipping (now a
montage), the background chatter, and "I'll show you the house" (that's the House Tour video).
Line times: speech pauses plus a windowed Whisper translate pass that only placed her lines (it can't read her Tamil).
The subtitles are the user's own English translation, word for word.

Run from the AI Video Editor folder:  python stories/morning-v1/make_part2_ig.py
then  python engine/longform.py stories/morning-v1/part2_ig.json video audio gfx subs  (+ Remotion MorningP2Gfx, then final)
"""
import json
import os

# shared helpers from Part 1: energy, pauses, cut, lapse, card, g, s, sub, spread, said, make_scratch, paths, ANGLES
exec(open("stories/morning-v1/make_part1.py", encoding="utf-8").read().split("# ---------------- subtitles")[0])

# ---------------- subtitles: the user's English, verbatim (source seconds) ----------------
sub(263.9, 266.7, "For me, the main thing... eating is the main thing.")
sub(270.3, 273.5, "That's why I'm making the video now.")
sub(274.3, 278.85, "I brought the phone without my dad knowing.")
sub(279.0, 280.1, "Is that a phone?")
sub(280.2, 282.7, "I'm just shooting a video.")
sub(282.7, 284.65, "I'm done brushing.")
sub(297.2, 300.3, "Now I can give you juice...")
sub(535.0, 538.8, "There's just a little bit of murukku left to eat.")
sub(552.75, 553.9, "That's all.")
spread(555.4, 560.2, ["Now my dad will wake up, okay?", "This is dad's phone, I brought it without him knowing."])

# ---------------- picture ----------------
cut(274.1, 278.95, [[274.1, "close", "push", "tight"]], cid="cold")  # the hook: her confession
card(3.0, "title")  # clapperboard: MY MORNING, directed by her, camera: dad's phone (borrowed)
cut(263.7, 273.6, [[263.7, "wide"], [270.1, "close"]], cid="main", tighten=True)
cut(278.95, 280.15, [[278.95, "close"]], cid="busted")  # a grown-up's voice: "Is that a phone?"
clips[-1]["vf"] = "crop=iw-60:ih-60:30+26*sin(n*2.1):30+20*cos(n*2.9),scale=1920:1080"
cut(280.15, 284.7, [[280.15, "wide"]], cid="answer")
cut(284.7, 287.3, [[284.7, "wide"]], cid="giggle")
clips.append({"id": "drake", "insert": f"{WORK}/drake2.mp4", "dur": 3.4, "rel": -2})  # her frown / her sneaky face
cut(297.0, 300.45, [[297.0, "wide"]], cid="juice")
cut(384.0, 386.6, [[384.0, "close"]], cid="sip", mute=True)  # ...and she drinks it herself
# the juice critic: a fast montage of her faces (picture only, under the music)
FACES = [(372.6, "wide", "THE FIRST SIP"), (356.6, "close", "THE TASTE TEST"), (430.6, "wide", "THE HMPH."),
         (445.6, "close", "THE SIDE-EYE"), (499.6, "wide", "THE SECOND OPINION"), (502.6, "close", "THE THIRD OPINION")]
for i, (t0, ang, _) in enumerate(FACES):
    cut(t0, t0 + 0.8, [[t0, ang]], cid=f"face{i}", mute=True)
cut(505.8, 507.8, [[505.8, "wide"]], cid="verdict", mute=True)
cut(534.7, 539.0, [[534.7, "close"]], cid="murukku")
cut(552.5, 554.2, [[552.5, "wide"]], cid="thatsall")
cut(555.2, 560.4, [[555.2, "wide"]], cid="dadwake")
lapse(285.4, 288.0, "wide", 0.5, "smile")  # her giggle again, slow and quiet: the heart of the ending
clips[-1]["mute"] = True
card(4.6, "letter")
cut(319.0, 322.3, [[319.0, "wide"]], cid="endscreen", mute=True)  # she has left the frame: the plants behind the end card

BOOM = f"{MH}/Boom/Medium/Medium Cinematic Boom 03.wav"
CLAP = f"{ANIME}/Bamboo Hit.mp3"

# ---------------- graphics: ComicGfx; text only, no emojis, kept off her face ----------------
g("hook", {"clip": "cold", "t": 0.15}, 4.6, lines=["SHE BORROWED DAD'S PHONE", "TO MAKE HER", "FIRST FILM."], y=60, size=70, gap=16, w=700)
s(f"{ANIME}/Surprise Pop.mp3", {"clip": "cold", "t": round(0.15 + 32 / 30, 2)}, -18)
g("clapper", {"clip": "title", "t": 0}, 3.0, title="MY MORNING", snapAt=54,
  rows=[["DIRECTOR", "Her"], ["CAMERA", "Dad's phone (borrowed)"], ["SCENE", "1        TAKE: 1"]])
s(f"{WHOOSH}/Main Swoosh.wav", {"clip": "title", "t": 0}, -16)
s(CLAP, {"clip": "title", "t": round(54 / 30, 2)}, -10)

g("thought", said("main thing", "start", 0.4), 3.4, side="right", y=60, lead="her business plan:", text="FIRST FOOD. THEN FAME.", size=50)
s(f"{ANIME}/Dream Bubble.mp3", said("main thing", "start", 0.4), -19)

# a grown-up spots the phone
s(SCRATCH, ["m", 279.85], -12)
g("burst", ["m", 279.85], 1.9, text="UH-OH.", sub="a grown-up has seen the phone", side="right", y=50, size=120, w=640, h=380, tilt=-5, color="#FFD23F", inner="#E0412F")
s(f"{ANIME}/Comical Vein Popping 1.mp3", ["m", 279.95], -17, dur=1.3)
g("stamp", said("just shooting a video", "end", -0.2), 2.0, text="THE SHOW MUST GO ON.", sub="zero panic", side="right", y=150, size=78, tilt=5, ink="#2E9C9A")
s(f"{ANIME}/Dark Gleam.mp3", said("just shooting a video", "end", -0.2), -17)
g("burst", {"clip": "giggle", "t": 0.8}, 1.75, text="HEHEHE", side="right", y=50, size=110, tilt=-5, color="#F28DB2", inner="#E0412F")
s(f"{ANIME}/Cartoon Tickle Sound Effect.mp3", {"clip": "giggle", "t": 0.8}, -18)
g("drake", {"clip": "drake", "t": 0}, 3.4, no="ASK DAD FOR THE PHONE", yes="BORROW IT WHILE HE SLEEPS", at=40, size=92)
s(f"{ANIME}/Comical Question Mark.mp3", {"clip": "drake", "t": 0.1}, -17)
s(f"{ANIME}/Cartoony Point.mp3", {"clip": "drake", "t": round(40 / 30, 2)}, -16)

# "Now I can give you juice..." - aww... and then she drinks it
g("meme", said("give you juice", "start", 0.5), 2.9, side="right", y=50, w=560, lines=[
    {"t": "SHE OFFERED YOU JUICE.", "at": 0}, {"t": "AWWW.", "at": 26, "big": True, "c": "#E0412F", "size": 90}])
s(f"{ANIME}/Cute Appearance 1.mp3", said("give you juice", "start", 1.3), -17)
s(SCRATCH, {"clip": "sip", "t": 0.0}, -12)
g("stamp", {"clip": "sip", "t": 0.15}, 2.4, text="OFFER EXPIRED.", side="right", y=140, size=110, tilt=-6)
s(f"{ANIME}/Stupid Moment.mp3", {"clip": "sip", "t": 0.2}, -17)

# the juice critic montage
g("note", {"clip": "face0", "t": 0}, round(0.8 * len(FACES) + 2.0, 2), text="JUICE CRITIC MODE: ON")
for i, (_, _, label) in enumerate(FACES):
    g("stamp", {"clip": f"face{i}", "t": 0.02}, 0.78, text=label, side="right", y=60, size=64, tilt=(-5 if i % 2 else 5), ink=("#2E9C9A" if i % 2 else "#E0412F"))
    s(f"{ANIME}/Camera Whoosh 0{1 + i % 2}.mp3", {"clip": f"face{i}", "t": 0.0}, -20)
g("stamp", {"clip": "verdict", "t": 0.2}, 1.8, text="FINAL VERDICT: 10/10", sub="would sip again", side="right", y=60, size=80, tilt=4, ink="#2E9C9A")
s(f"{MH}/Rewards/Classic Game Reward 01.wav", {"clip": "verdict", "t": 0.2}, -19)

g("stamp", said("murukku left", "start", 0.6), 2.6, text="MURUKKU: ENDANGERED", sub="only a few left in the wild", side="right", y=140, size=80, tilt=-5)
s(f"{ANIME}/Tense Moment.mp3", said("murukku left", "start", 0.6), -19)
g("clapper", {"clip": "thatsall", "t": 0.35}, 1.35, small=True, text="CUT!", size=110, snapAt=8, side="right", y=50)
s(CLAP, {"clip": "thatsall", "t": round(0.35 + 8 / 30, 2)}, -11)

# the heart: her giggle in slow motion while the story finishes
g("story", {"clip": "smile", "t": 0.2}, 5.0, side="right", y=110, w=740, lines=[
    {"t": "Dad woke up.", "at": 6}, {"t": "Dad found out.", "at": 36}, {"t": "He wasn't angry.", "at": 70}, {"t": "He edited her film.", "at": 104, "big": True}])
g("letter", {"clip": "letter", "t": 0}, 4.6, lines=[
    {"t": "Dear little director,", "at": 6}, {"t": "thank you for the juice you almost shared.", "at": 22},
    {"t": "EVERY BIG DIRECTOR STARTS WITH A BORROWED CAMERA.", "at": 46, "big": True}])
s(f"{ANIME}/Epic Twinkle.mp3", {"clip": "letter", "t": round(46 / 30, 2)}, -20)
g("end", {"clip": "endscreen", "t": 0}, 3.3, plain=True, title="A FILM BY HER", sub="SAY SOMETHING NICE TO THE LITTLE DIRECTOR")

# ---------------- music: Kevin MacLeod, CC-BY (credited in CREDITS.txt) ----------------
music += [
    {"file": f"{MUS}/Sneaky Snitch.mp3", "from": 0, "start": {"clip": "cold", "t": 0}, "end": {"clip": "sip", "t": 0}, "rel": -21, "duck": 0.5},
    {"file": f"{MUS}/Pixel Peeker Polka - faster.mp3", "from": 0, "start": {"clip": "sip", "t": 0}, "end": {"clip": "murukku", "t": 0}, "rel": -15},
    {"file": f"{MUS}/Quirky Dog.mp3", "from": 0, "start": {"clip": "murukku", "t": 0}, "end": {"clip": "dadwake", "t": 0}, "rel": -21, "duck": 0.5},
    {"file": f"{MUS}/Touching Moments Two - Higher.mp3", "from": 0, "start": {"clip": "dadwake", "t": 0}, "end": {"clip": "endscreen", "t": 3.3}, "rel": -12, "duck": 0.6},
]

make_scratch()
os.makedirs("4_previews/morning-v1", exist_ok=True)
STYLE = "Style: Sub,Poppins,62,&H00FFFFFF,&H00FFFFFF,&H33000000,&H00000000,1,0,0,0,100,100,0,0,3,12,0,2,220,220,36,1"
edit = {"name": "morning_p2ig", "work": WORK, "out": "4_previews/morning-v1/morning-first-film.mp4", "fps": 30, "size": [1920, 1080],
        "sources": {"m": SRC}, "angles": {"m": ANGLES}, "grade": "", "clips": clips, "gfx": gfx, "sfx": sfx, "music": music,
        "subs": subs, "sub_names": False, "duck": 0.5, "boost": boosts, "gfx_comp": "MorningP2Gfx", "sub_style": STYLE}
json.dump(edit, open("stories/morning-v1/part2_ig.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
tot = sum(c.get("card", 0) or c.get("dur", 0) or (c["out"] - c["in"]) / c.get("speed", 1) for c in clips)
print(len(clips), "clips,", len(gfx), "graphics,", len(sfx), "sounds,", len(subs), "subtitle lines; about", round(tot, 1), "s")
