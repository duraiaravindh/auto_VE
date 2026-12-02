"""Part 2 of Suresh's farewell (Vibe with DEE!): "The Speeches". Writes stories/farewell-v1/farewell2.json.
Run from the AI Video Editor folder:  python stories/farewell-v1/make_part2.py

v2, 2026-11-29 (user: "all kinds of emotions with emotion-based music; unclear but funny goes to funny bloopers;
different comic graphics; the whole video meaningful"). The arc: Suresh looks back (sad -> grateful), then thanks
everyone one by one (teasing, proud, funny), then how it feels to leave (emotional) and the good times (happy).
Every stretch has a mood, music chosen for it, and a MOOD tag where the feeling turns. Take 4 times are transcript
seconds mapped by D() (work/anchors_d.json, make_anchors.py). Seating in take 4 (camera view): Arul front left (pink,
back to camera), Prathap behind the table left, Suresh centre left (orange), Suruthi centre (grey), Durai right
(maroon), Sathish front right (brown printed shirt). place_gfx.py moves corner graphics off faces.
"""
import sys

sys.path.insert(0, "stories/farewell-v1")
from flib import *  # noqa: F401,F403
from flib import clips, subs  # noqa: F401

POP = f"{ANIME}/Cute Appearance 1.mp3"
RW, PH, CL = f"{MH}/Rewards", f"{MH}/Pop", f"{MH}/Clink"


def mood(at_, kind, side="left", dur=2.6):
    g("mood", at_, dur, mood=kind, side=side)
    s(f"{PH}/Hollow Pop 02.wav", at_, -26)


def react(at_, face, text, snd, db=-23, dur=2.2, **p):
    g("react", at_, dur, face=face, text=text, side=p.pop("side", "right"), **p)
    s(snd, at_, db)


def stamp(at_, text, snd=f"{ANIME}/Hollow Hit 01.mp3", db=-22, dur=2.4, **p):
    g("stamp", at_, dur, text=text, side=p.pop("side", "right"), **p)
    s(snd, at_, db)


# ============ COLD OPEN: the Biryani Brothers ============
keep("c", 837, 862, "hook", fade_in=0.15, fade_out=0.3)
stamp(said("Biryani Brothers", "end", -0.2), "BIRYANI BROTHERS", f"{RW}/Classic Game Reward 01.wav", sub="EST. BY MATHI BRO", ink="#E8742C")
react(said("What a tragedy", "start", 0.2), "cry", "TRAGEDY!", f"{ANIME}/Comical Disappointment.mp3", side="left", color="#9CC7FF", ink="#5BA8E0")
m("Life of Riley", {"clip": "hook", "t": 0}, at("c", 862), rel=-26, duck=0.45, fade_out=0.6)

# ============ INTROS ============
insert(CHANNEL, 8.0, "intro_channel")
s(f"{WH}/Buildup Swoosh.mp3", {"clip": "intro_channel", "t": 0}, -22)
card(3.6, "title")
g("title", {"clip": "title", "t": 0}, 3.6, kicker="VIBE WITH DEE!", text="SURESH'S FAREWELL", sub="PART 2: THE SPEECHES")
s(f"{ANIME}/Epic Twinkle.mp3", {"clip": "title", "t": 0.1}, -21)
m("Life of Riley", {"clip": "title", "t": 0}, {"clip": "title", "t": 3.6}, rel=-8, duck=0.0, fade_in=0.1, fade_out=0.6)

# ============ CH 4: SURESH SPEAKS (sad -> grateful -> proud -> happy -> funny) ============
keep("d", 0, 73, "speak", cam="mid", fade_in=0.1)                    # don't cry; the last one to leave; the real hell
keep("d", 73, 147, "speak2")                                       # the first person he'll miss: Mathi bro
keep("d", 147, 197, "speak3")                                      # Sudhi's stubbornness; the Community Manager
keep("d", 449, 507, "speak4")                                      # nobody celebrated anything; it started on Women's Day
keep("d", 539, 577, "speak5")                                      # biryani two or three times a month
g("halftone", {"clip": "speak", "t": 0}, 0.5, color="#5BA8E0")
g("chapter", {"clip": "speak", "t": 0.2}, 3.2, n="CHAPTER 4", title="SURESH SPEAKS")
s(f"{WH}/Cinem Wave Swoosh.wav", {"clip": "speak", "t": 0.2}, -23)
g("char", {"clip": "speak", "t": 3.8}, 3.4, name="SURESH", title="The one leaving", side="left")
s(POP, {"clip": "speak", "t": 3.8}, -28)
mood(said("That is the real hell", "start", 0.0), "sad", side="right")
g("thought", said("That is the real hell", "end", -0.3), 3.0, lead="Last one to leave:", text="NOBODY LEFT. ALL NEW FACES.", side="right", size=42)
s(f"{ANIME}/Depression.mp3", said("That is the real hell", "end", -0.3), -25)
mood(said("The first person I'll miss here is Mathi bro", "start", 0.0), "emotional", side="right")
g("bubble", said("The first person I'll miss here is Mathi bro", "end", -0.3), 2.8, lead="Missing no. 1:", text="MATHI BRO", side="right", size=62)
s(f"{RW}/Bells 1 Upward 02.wav", said("The first person I'll miss here is Mathi bro", "end", -0.3), -25)
g("char", said("what I really liked about Sudhi", "start", 0.4), 3.0, name="SURUTHI", title="Stubborn, in a good way", side="left")
s(POP, said("what I really liked about Sudhi", "start", 0.4), -28)
mood(said("Needless to say about the Community Manager", "start", 0.0), "tease", side="left")
g("arrow", said("Needless to say about the Community Manager", "start", 0.6), 2.8, text="THE COMMUNITY MANAGER", tx=1420, ty=250, lx=1690, ly=430, lw=440)  # aimed by hand at Durai (maroon, right); label over the glass cabinet
s(f"{ANIME}/Cartoony Point.mp3", said("Needless to say about the Community Manager", "start", 0.6), -24)
react(said("You are the reason for everything", "end", -0.3), "laugh", "BLAME DURAI!", f"{ANIME}/Funny Xylophone.mp3", size=66)
mood(said("nobody celebrated anything", "start", 0.0), "happy", side="right")
g("versus", said("nobody celebrated anything", "end", -0.2), 3.2, k1="Before", t1="NO CELEBRATIONS", k2="After", t2="EVERY EVENT", side="left")
s(f"{ANIME}/Funny Whoosh.mp3", said("nobody celebrated anything", "end", -0.2), -24)
stamp(said("started on Women's Day", "start", 0.3), "WHERE IT BEGAN", f"{RW}/Strum Reward 01.wav", sub="WOMEN'S DAY", ink="#F28DB2", size=58)
g("meter", said("biryani at least two or three times a month", "end", -0.3), 3.2, label="BIRYANI LEVEL", value=100, reading="3x A MONTH!", side="right")
s(f"{ANIME}/Funny Xylophone.mp3", said("biryani at least two or three times a month", "end", -0.3), -23)
m("Gymnopedie No 1", {"clip": "speak", "t": 0}, at("d", 73), rel=-23, duck=0.55, fade_in=1.5, fade_out=1.0)
m("Touching Moments Two - Higher", at("d", 73), at("d", 147), rel=-24, duck=0.55, fade_in=1.0, fade_out=1.0)
m("Hep Cats", at("d", 147), at("d", 197), rel=-26, duck=0.5, fade_in=1.0, fade_out=1.0)
m("Wholesome", at("d", 449), at("d", 507), rel=-26, duck=0.5, fade_in=1.0, fade_out=1.0)
m("Monkeys Spinning Monkeys", at("d", 539), at("d", 577), rel=-27, duck=0.45, fade_in=0.8, fade_out=1.0)

# ============ CH 5: ONE BY ONE (teasing, proud, funny, sneaky -> emotional -> happy) ============
keep("d", 577, 607, "one")                                         # Sathish: edited before it enters his ears
keep("d", 708, 735, "one2")                                        # bored? reels. bored again? back to work
keep("d", 761, 832, "one3", fix={761: "Going to Ahmedabad, Gujarat for his project... at this young age he has learned so much. That maturity struck me as very unique. Next, Arul."})
keep("d", 861, 897, "one4")                                        # Arul's crochet
keep("d", 930, 1000, "one5")                                       # passion; Prathap's league; the playlist in his code
keep("d", 1039, 1102, "one6")                                      # Friday evening: "He messaged me"
keep("d", 1134, 1167, "one7")                                      # the team clicked in three months
keep("d", 1194, 1265, "one8", cam="mid")                            # the people left behind feel it more; life moves on
keep("d", 1299, 1392, "one9")                                      # New Year party; his wife and daughter; Vetri Kodi Kattu
keep("d", 1392, 1399, "cliff", fix={1392: "Yes, what movie was it where we bought just one popcorn and nine of us got caught eating it?"}, fade_out=0.3)
g("halftone", {"clip": "one", "t": 0}, 0.5, color="#E8742C")
g("chapter", {"clip": "one", "t": 0.2}, 3.2, n="CHAPTER 5", title="ONE BY ONE")
s(f"{WH}/Cinem Wave Swoosh.wav", {"clip": "one", "t": 0.2}, -23)
mood({"clip": "one", "t": 3.6}, "tease", side="left")
g("char", said("When it comes to Sathish", "start", 0.3), 3.0, name="SATHISH", title="The Editor", side="right")
s(POP, said("When it comes to Sathish", "start", 0.3), -28)
stamp(said("edited before it even enters his ears", "end", -0.3), "AUTO-EDIT: ON", f"{ANIME}/Funny Xylophone.mp3", ink="#8E7CC3")
g("thought", said("He'll watch reels", "end", -0.2), 2.8, lead="Sathish's day:", text="WORK. REELS. WORK. SLEEP.", side="left", size=42)
s(f"{ANIME}/Cuckoo Moment.mp3", said("He'll watch reels", "end", -0.2), -25)
mood(said("That maturity struck me", "start", 0.0), "proud", side="left")
react(said("That maturity struck me", "end", -0.3), "proud", "RESPECT!", f"{RW}/Bells 1 Upward 03.wav", size=70, color="#9FE3D8")
g("char", said("Next, Arul", "start", 0.3), 3.0, name="ARUL", title="The crochet queen", side="left")
s(POP, said("Next, Arul", "start", 0.3), -28)
stamp(said("Ah, correct, crochet", "start", 0.3), "CROCHET QUEEN", f"{ANIME}/Discovery.mp3", sub="NOT BASKET WEAVING", ink="#F28DB2")
mood(said("Next is Prathap", "start", 0.0), "funny", side="right")
g("char", said("Next is Prathap", "start", 0.3), 3.0, name="PRATHAP", title="The playlist DJ", side="left")
s(POP, said("Next is Prathap", "start", 0.3), -28)
react(said("typing those lyrics", "end", -0.3), "laugh", "LYRICS IN THE CODE!", f"{ANIME}/Funny Xylophone.mp3", size=54)
mood(said("he was leaving on Friday evening", "start", 0.0), "awkward", side="left")
react(said("He messaged me", "start", 0.2), "shock", "HE MESSAGED ME!", f"{ANIME}/Epic Shock (Doom).mp3", size=58, db=-25)
mood(said("the team clicked really well", "start", 0.0), "proud", side="right")
stamp(said("the team clicked really well", "end", -0.3), "TEAM: CLICKED", f"{RW}/Bells 1 Upward 02.wav", sub="IN 3 MONTHS", ink="#2E9C9A")
mood(said("Half the people here", "start", 0.0), "emotional", side="left")
g("polaroid", said("the people left behind", "start", 0.3), 3.4, img="farewell/mem_circle.jpg", text="THE PEOPLE LEFT BEHIND", lead="MEMORY", side="right", w=380)
s(f"{CL}/Glittering Clink 03.wav", said("the people left behind", "start", 0.3), -25)
g("bubble", said("Life has to move on", "start", 0.2), 2.8, text="LIFE HAS TO MOVE ON", side="right", size=56)
mood(said("He rejected us and left", "start", -1.5), "happy", side="right")
react(said("He rejected us and left", "end", -0.2), "smug", "REJECTED!", f"{ANIME}/Wimpy Trumpet.mp3", size=70, side="left")
g("note", said("Vetri Kodi Kattu", "start", 0.3), 3.0, text="THE OFFICE ANTHEM: VETRI KODI KATTU", side="left")
s(f"{RW}/Strum Reward 02.wav", said("Vetri Kodi Kattu", "start", 0.3), -25)
g("thought", {"clip": "cliff", "t": 1.0}, 2.6, lead="Coming up:", text="9 PEOPLE. 1 POPCORN?", side="right", size=46)
m("Quirky Dog", {"clip": "one", "t": 0}, at("d", 761), rel=-27, duck=0.45, fade_in=1.0, fade_out=1.0)
m("Inspired", at("d", 761), at("d", 800), rel=-26, duck=0.5, fade_in=1.0, fade_out=0.8)
m("Wallpaper", at("d", 800), at("d", 930), rel=-27, duck=0.45, fade_in=1.0, fade_out=0.8)
m("Pixel Peeker Polka - faster", at("d", 930), at("d", 1000), rel=-28, duck=0.45, fade_in=0.8, fade_out=0.8)
m("Hidden Agenda", at("d", 1039), at("d", 1102), rel=-27, duck=0.45, fade_in=0.8, fade_out=0.8)
m("Inspired", at("d", 1134), at("d", 1167), rel=-26, duck=0.5, fade_in=1.0, fade_out=0.8)
m("Touching Moments Two - Higher", at("d", 1194), at("d", 1265), rel=-23, duck=0.55, fade_in=1.5, fade_out=1.2)
m("Merry Go", at("d", 1299), at("d", 1392), rel=-27, duck=0.45, fade_in=1.0, fade_out=0.8)
m("Investigations", at("d", 1392), at("d", 1399), rel=-24, duck=0.4, fade_in=0.3, fade_out=0.5)

# ============ CLIFFHANGER ============
card(2.6, "tbc")
g("later", {"clip": "tbc", "t": 0}, 2.6, text="TO BE CONTINUED...", bg="#2E9C9A", size=130)
s(f"{ANIME}/Dark Gleam.mp3", {"clip": "tbc", "t": 0}, -21)

# ============ BLOOPERS (funny leftovers, unclear-but-funny included) ============
card(2.2, "bloop")
g("later", {"clip": "bloop", "t": 0}, 2.2, text="BLOOPERS!", bg="#E8742C", size=170)
s(f"{ANIME}/Funny Bonk.mp3", {"clip": "bloop", "t": 0.1}, -22)
keep("c", 747, 803, "bl0", fade_in=0.1, fade_out=0.2)    # lemon soda; four cakes (crosstalk, funny)
keep("d", 289, 324, "bl1", fade_in=0.1, fade_out=0.2)    # "Am I the oldest guy?" Hey Durai, cut this out!
keep("d", 384, 418, "bl2", fade_in=0.1, fade_out=0.2)    # he ignores us even without headphones
keep("d", 642, 678, "bl3", fade_in=0.1, fade_out=0.2)    # the RCB cup
keep("d", 1000, 1039, "bl4", fade_in=0.1, fade_out=0.3)  # Editor, do your job
BL = sum(c["out"] - c["in"] for c in clips if c["id"].startswith("bl") and "in" in c)
g("badge", {"clip": "bl0", "t": 0}, round(BL - 0.3, 2), text="BLOOPERS", side="right")
react(said("like lemon soda", "end", -0.3), "smug", "LEMON SODA?!", f"{ANIME}/Comical Duck Quack.mp3", size=62, side="left")
stamp(said("Hey Durai, cut this out", "start", 0.2), "CUT THIS OUT!", f"{ANIME}/Stupid Moment.mp3", ink="#E0412F")
react(said("he'll just ignore us", "end", -0.3), "awkward", "IGNORED!", f"{ANIME}/Awkward Pause.mp3", size=66, side="left")
g("bubble", said("like the RCB cup", "end", -0.3), 2.6, lead="Available once in", text="18 YEARS?!", side="left", size=60)
s(f"{ANIME}/Comical Question Mark.mp3", said("like the RCB cup", "end", -0.3), -23)
stamp(said("Editor, do your job", "start", 0.2), "EDITOR, DO YOUR JOB", f"{ANIME}/Gag 01.mp3", ink="#8E7CC3", size=56)
m("Fluffing a Duck", {"clip": "bloop", "t": 0}, {"clip": "endscreen", "t": 0}, rel=-27, duck=0.45, fade_in=0.3, fade_out=1.0)

# ============ END SCREEN ============
keep("d", 1405, 1420, "endscreen", mute=True)
g("end", {"clip": "endscreen", "t": 0}, 13.0, title="VIBE WITH DEE!", left="PART 3: THE GOODBYE", right="SUBSCRIBE")
m("Carefree", {"clip": "endscreen", "t": 0}, {"clip": "endscreen", "t": 13.0}, rel=-6, duck=0.0, fade_in=0.6, fade_out=2.0)

finish("farewell2", "Farewell2Gfx")
