"""Part 1 of Suresh's farewell (Vibe with DEE!): "Operation Farewell". Writes stories/farewell-v1/farewell1.json.
Run from the AI Video Editor folder:  python stories/farewell-v1/make_part1.py

Names: Suresh orange T-shirt (leaving), Suruthi next to him (grey top), Durai maroon, Arul pink, Prathap cream
trousers (light printed shirt), Sathish the brown printed shirt.
v3, 2026-11-29 (user: "collect all kinds of emotions with emotion-based music; unclear but funny goes to funny
bloopers; different comic graphics; tighten Part 1; the whole video should be meaningful"). About 9 min of story:
the plan (sneaky) -> the surprise (surprise, happy, emotional) -> one of our own (nostalgic, proud, funny, tears),
then ~2.5 min of bloopers. Every stretch has a mood, music chosen for it, and a MOOD tag where the feeling turns.
Cuts fall on transcript row starts (subtitles are timed per row). Times in keep()/at() are transcript seconds.
"""
import sys

sys.path.insert(0, "stories/farewell-v1")
from flib import *  # noqa: F401,F403
from flib import clips, subs  # noqa: F401

DARK = "eq=gamma=1.55:saturation=1.08"  # lifts the lights-off wait so faces read (no dark shading)
POP = f"{ANIME}/Cute Appearance 1.mp3"
RW, PH = f"{MH}/Rewards", f"{MH}/Pop"


def mood(at_, kind, side="left", dur=2.6):
    g("mood", at_, dur, mood=kind, side=side)
    s(f"{PH}/Hollow Pop 02.wav", at_, -26)


def react(at_, face, text, snd, db=-23, dur=2.2, **p):
    g("react", at_, dur, face=face, text=text, side=p.pop("side", "right"), **p)
    s(snd, at_, db)


def stamp(at_, text, snd=f"{ANIME}/Hollow Hit 01.mp3", db=-22, dur=2.4, **p):
    g("stamp", at_, dur, text=text, side=p.pop("side", "right"), **p)
    s(snd, at_, db)


# ============ COLD OPEN ============
keep("b", 20, 40, "hook", fade_in=0.15, fade_out=0.3)
g("burst", {"clip": "hook", "t": 0.2}, 2.6, text="SURPRISE!", side="right", y=40, tilt=6)
s(f"{ANIME}/Surprise Pop.mp3", {"clip": "hook", "t": 0.2}, -20)
react(said("feeling very emotional", "end", -0.2), "cry", "EMOTIONAL?", f"{ANIME}/Blushing .mp3", size=66, color="#9CC7FF", ink="#5BA8E0")
m("Run Amok", {"clip": "hook", "t": 0}, at("b", 40), rel=-26, duck=0.45, fade_out=0.6)

# ============ INTROS ============
insert(CHANNEL, 8.0, "intro_channel")
s(f"{WH}/Buildup Swoosh.mp3", {"clip": "intro_channel", "t": 0}, -22)
card(3.6, "title")
g("title", {"clip": "title", "t": 0}, 3.6, kicker="VIBE WITH DEE!", text="SURESH'S FAREWELL", sub="PART 1: OPERATION FAREWELL")
s(f"{ANIME}/Epic Twinkle.mp3", {"clip": "title", "t": 0.1}, -21)
m("Life of Riley", {"clip": "title", "t": 0}, {"clip": "title", "t": 3.6}, rel=-8, duck=0.0, fade_in=0.1, fade_out=0.6)

# ============ CH 1: THE PLAN (sneaky, funny) ============
keep("a", 40, 50, "setup", fade_in=0.1)          # Sathish is teasing a lot (meet the crew)
keep("a", 160, 180, "setup3")                    # the echo
keep("a", 202, 220, "setup4")                    # mother-in-law: none other than Preethi
keep("a", 288, 298, "setup6")                    # community manager x3
keep("a", 328, 338, "setup7")                    # lights-off plan
g("halftone", {"clip": "setup", "t": 0}, 0.5, color="#FFD23F")
g("chapter", {"clip": "setup", "t": 0.2}, 3.2, n="CHAPTER 1", title="THE PLAN")
s(f"{WH}/Cinem Wave Swoosh.wav", {"clip": "setup", "t": 0.2}, -23)
mood({"clip": "setup", "t": 3.6}, "sneaky", side="right")
g("char", {"clip": "setup", "t": 1.0}, 3.0, name="SATHISH", title="The Editor", side="right")
g("char", {"clip": "setup", "t": 5.0}, 3.0, name="DURAI", title="The Community Manager", side="left")
s(POP, {"clip": "setup", "t": 1.0}, -28)
g("char", {"clip": "setup3", "t": 11.0}, 3.0, name="PRATHAP", title="The playlist DJ", side="left")
s(POP, {"clip": "setup3", "t": 11.0}, -28)
g("thought", said("That's an echo", "end", -0.3), 2.6, text="ECHO... ECHO... ECHO...", side="left", size=46)
s(f"{ANIME}/Comical Question Mark.mp3", said("That's an echo", "end", -0.3), -24)
lift({"clip": "setup4", "t": 0}, {"clip": "setup4", "t": 15.0}, 4.0)  # the quiet Preethi line
g("burst", said("none other than Preethi", "end", -0.3), 2.6, text="PLOT TWIST!", side="left", size=84, tilt=-5)
s(f"{ANIME}/Epic Shock (Doom).mp3", said("none other than Preethi", "end", -0.3), -24)
stamp(said("say three things", "end", -0.3), "COMMUNITY MANAGER", f"{ANIME}/Funny Xylophone.mp3", sub="SAID THREE TIMES", size=58, ink="#E8742C")
g("thought", said("if some light or something is on", "start", 0.2), 2.6, lead="The plan:", text="LIGHTS OFF. HIDE.", side="right", size=50)
s(f"{ANIME}/Dark Gleam.mp3", said("if some light or something is on", "start", 0.2), -24)
m("Scheming Weasel faster", {"clip": "setup", "t": 0}, at("a", 338), rel=-26, duck=0.45, fade_in=0.8, fade_out=0.8)

# ============ MEANWHILE... IN THE DARK (sneaky) ============
keep("a", 428, 439, "dark", vf=DARK)               # sign like MS Dhoni, in the dark
g("meanwhile", {"clip": "dark", "t": 0.2}, 3.4, text="MEANWHILE... IN THE DARK", side="left")
s(f"{ANIME}/Dark Gleam.mp3", {"clip": "dark", "t": 0.2}, -22)
g("bubble", said("MS Dhoni", "start", 0.3), 2.2, lead="Signature style:", text="MS DHONI", side="right", size=60)
s(f"{RW}/Bells 1 Upward 02.wav", said("MS Dhoni", "start", 0.3), -24)
m("Sneaky Snitch", {"clip": "dark", "t": 0}, at("a", 439), rel=-22, duck=0.45, fade_in=0.4, fade_out=0.6)

# ============ CH 2: THE SURPRISE (surprise -> happy -> emotional -> funny) ============
keep("b", 0, 20, "arrive", vf=DARK, tighten=False)  # he walks in, lights come on
keep("b", 80, 110, "arrive2")                      # your service is needed; we will miss you; don't cry
keep("b", 120, 130, "arrive2b")                    # cake like a beedi
keep("b", 201, 240, "arrive4")                     # a long leave
keep("b", 250, 271, "cake")                        # Thamarai's share
keep("b", 359, 381, "gift")                        # the gift: not even my face
keep("b", 388, 439, "gift2")                       # Sathish's mom, take note; no farewell speech
g("halftone", {"clip": "arrive", "t": 0}, 0.5, color="#E0412F")
g("chapter", {"clip": "arrive", "t": 0.3}, 3.2, n="CHAPTER 2", title="THE SURPRISE")
s(f"{WH}/Cinem Wave Swoosh.wav", {"clip": "arrive", "t": 0.3}, -23)
mood({"clip": "arrive", "t": 3.8}, "surprise", side="right")
g("char", {"clip": "arrive", "t": 7.0}, 3.4, name="SURESH", title="The guest of honour", side="right")
s(f"{ANIME}/Epic Twinkle.mp3", {"clip": "arrive", "t": 7.0}, -23)
lift({"clip": "arrive", "t": 0}, {"clip": "arrive", "t": 8.0}, 2.5)
g("arrow", {"clip": "arrive2", "t": 1.0}, 2.8, text="THE ONE LEAVING", tx=930, ty=250, lx=660, ly=100)  # aimed by hand at Suresh (orange), cutting the cake
s(f"{ANIME}/Cartoony Point.mp3", {"clip": "arrive2", "t": 1.0}, -24)
g("char", {"clip": "arrive2", "t": 4.5}, 3.0, name="ARUL", title="The crochet queen", side="left")
s(POP, {"clip": "arrive2", "t": 4.5}, -28)
stamp(said("service is needed for this country", "end", -0.3), "NATIONAL SERVICE", f"{RW}/Strum Reward 01.wav", sub="APPROVED", ink="#2E9C9A")
mood(said("definitely miss you", "start", 0.0), "emotional", side="left")
react(said("definitely miss you", "end", -0.3), "love", "WE'LL MISS YOU!", f"{ANIME}/Blushing .mp3", size=58, color="#F28DB2")
g("char", {"clip": "arrive2", "t": 23.0}, 3.0, name="SURUTHI", title="Cake department", side="left")
s(POP, {"clip": "arrive2", "t": 23.0}, -28)
g("burst", said("like a beedi", "end", -0.3), 2.4, text="CAKE ATTACK!", side="right", size=84, tilt=6)
s(f"{ANIME}/Funny Bonk.mp3", said("like a beedi", "end", -0.3), -23)
g("thought", said("taken a long leave", "end", -0.3), 2.8, lead="Durai, coping:", text="JUST A LONG LEAVE...", side="left", size=48)
s(f"{ANIME}/Depression.mp3", said("taken a long leave", "end", -0.3), -25)
mood(said("we ate your share", "start", 0.0), "funny", side="left")
stamp(said("dedicate this photo", "end", -0.3), "FOR THAMARAI", f"{ANIME}/Cartoony Point.mp3", sub="WITH LOVE, AND NO CAKE", ink="#E0412F")
react(said("not even my face", "end", -0.3), "shock", "GIFT REVEAL!", f"{ANIME}/Discovery.mp3", size=64)
g("bubble", said("Sathish's mom, take note", "end", -0.3), 2.6, lead="Dear Sathish's mom,", text="PLEASE TAKE NOTE", side="left", size=58)
s(f"{ANIME}/Comical Question Mark.mp3", said("Sathish's mom, take note", "end", -0.3), -24)
react(said("no other farewell speech", "end", -0.3), "smug", "NO SPEECH!", f"{ANIME}/Awkward Spring Pluck.mp3", size=66, side="left")
m("Life of Riley", {"clip": "arrive", "t": 0}, at("b", 90), rel=-25, duck=0.45, fade_in=0.4, fade_out=1.2)
m("Touching Moments Two - Higher", at("b", 90), at("b", 120), rel=-24, duck=0.55, fade_in=1.2, fade_out=0.8)
m("Monkeys Spinning Monkeys", at("b", 120), at("b", 130), rel=-26, duck=0.45, fade_in=0.3, fade_out=0.8)
m("Gymnopedie No 1", at("b", 201), at("b", 240), rel=-23, duck=0.55, fade_in=1.5, fade_out=1.2)
m("Quirky Dog", at("b", 250), at("b", 439), rel=-26, duck=0.45, fade_in=1.0, fade_out=0.8)

# ============ CH 3: ONE OF OUR OWN (nostalgic, proud, funny, tears) ============
keep("c", 220, 288, "sit", fade_in=0.1)           # a quiet team became family; joy in his family
keep("c", 362, 398, "speech3")                    # Nov 16: joined, and leaving
keep("c", 419, 458, "speech4")                    # doors always open; Sony Music
keep("c", 589, 624, "morning")                    # we thought Suresh bro would come one day; a proper send-off
keep("c", 636, 678, "morning2")                   # a permanent release; only when Durai comes
keep("c", 696, 723, "tears", fade_out=0.5)        # the tears start
g("halftone", {"clip": "sit", "t": 0}, 0.5, color="#2E9C9A")
g("chapter", {"clip": "sit", "t": 0.2}, 3.2, n="CHAPTER 3", title="ONE OF OUR OWN")
s(f"{WH}/Cinem Wave Swoosh.wav", {"clip": "sit", "t": 0.2}, -23)
mood({"clip": "sit", "t": 3.6}, "nostalgic", side="right")
g("versus", said("one of our own is leaving", "start", 0.0), 3.4, k1="Day 1", t1="STRANGERS", k2="Today", t2="FAMILY", side="left")
s(f"{ANIME}/Funny Whoosh.mp3", said("one of our own is leaving", "start", 0.0), -24)
g("polaroid", said("especially with his family", "start", 0.2), 3.4, img="farewell/mem_cake.jpg", text="TODAY, 6:30 PM", lead="MEMORY", side="right", w=380)
s(f"{MH}/Clink/Glittering Clink 03.wav", said("especially with his family", "start", 0.2), -25)
g("versus", said("coincidence turning into irony", "end", -0.3), 3.4, k1="Joined", t1="NOV 16, 2025", k2="Leaving", t2="NOV 16, 2026", side="left")
s(f"{ANIME}/Discovery.mp3", said("coincidence turning into irony", "end", -0.3), -24)
mood(said("my doors will always be open", "start", 0.0), "proud", side="left")
stamp(said("my doors will always be open", "end", -0.3), "DOORS: ALWAYS OPEN", f"{RW}/Bells 1 Upward 03.wav", ink="#2E9C9A", size=56)
react(said("no other intention", "end", -0.3), "smug", "SONY MUSIC?!", f"{ANIME}/Comical Question Mark.mp3", size=70)
g("thought", said("Suresh bro would come one day", "end", -0.3), 2.8, lead="Everyone, every day:", text="SURESH BRO WILL COME...", side="left", size=44)
mood(said("permanent release", "start", 0.0), "funny", side="right")
react(said("only when Durai comes", "end", -0.3), "laugh", "BLAME DURAI!", f"{ANIME}/Cartoony Point.mp3", size=66, side="left")
mood({"clip": "tears", "t": 0.5}, "emotional", side="left")
g("meter", {"clip": "tears", "t": 6.0}, 3.4, label="TEAR-O-METER", value=100, reading="FULL!", side="right")
s(f"{RW}/Bells 2 Downward.wav", {"clip": "tears", "t": 6.0}, -25)
m("Dreamer", {"clip": "sit", "t": 0}, at("c", 398), rel=-24, duck=0.55, fade_in=1.0, fade_out=1.2)
m("Inspired", at("c", 419), at("c", 458), rel=-25, duck=0.5, fade_in=1.0, fade_out=1.0)
m("Touching Moments Two - Higher", at("c", 589), at("c", 624), rel=-23, duck=0.55, fade_in=1.5, fade_out=1.0)
m("Quirky Dog", at("c", 636), at("c", 678), rel=-27, duck=0.45, fade_in=0.8, fade_out=1.0)
m("Heartwarming", at("c", 696), at("c", 723), rel=-17, duck=0.45, fade_in=1.0, fade_out=0.6)

# ============ CLIFFHANGER ============
card(2.6, "tbc")
g("later", {"clip": "tbc", "t": 0}, 2.6, text="TO BE CONTINUED...", bg="#2E9C9A", size=130)
s(f"{ANIME}/Dark Gleam.mp3", {"clip": "tbc", "t": 0}, -21)

# ============ BLOOPERS (funny leftovers, also the unclear-but-funny chaos) ============
card(2.2, "bloop")
g("later", {"clip": "bloop", "t": 0}, 2.2, text="BLOOPERS!", bg="#E8742C", size=170)
s(f"{ANIME}/Funny Bonk.mp3", {"clip": "bloop", "t": 0.1}, -22)
keep("a", 92, 110, "bl1", fade_in=0.1, fade_out=0.2)     # where does the topper go
keep("a", 220, 231, "bl2", fade_in=0.1, fade_out=0.2)    # write the name with your own hand
keep("a", 241, 250, "bl2b", fade_in=0.1, fade_out=0.2)   # the Mani sir call (unclear, funny)
keep("b", 40, 60, "bl3", fade_in=0.1, fade_out=0.2)      # "come closer, everyone" chaos (unclear, funny)
keep("b", 130, 150, "bl4", fade_in=0.1, fade_out=0.2)    # cake pass-around: "give that to your dad" (unclear, funny)
keep("b", 280, 298, "bl5", fade_in=0.1, fade_out=0.2)    # not a detox
keep("b", 328, 348, "bl6", fade_in=0.1, fade_out=0.2)    # we don't know when this video comes out: the editor
keep("b", 449, 468, "bl7", fade_in=0.1, fade_out=0.2)    # sis hasn't spoken; he's serving rice
keep("c", 458, 478, "bl8", fade_in=0.1, fade_out=0.3)    # they'll explain it in the comments
BL = sum(c["out"] - c["in"] for c in clips if c["id"].startswith("bl") and "in" in c)
g("badge", {"clip": "bl1", "t": 0}, round(BL - 0.3, 2), text="BLOOPERS", side="right")
react({"clip": "bl1", "t": 3.0}, "awkward", "WHERE?!", f"{ANIME}/Awkward Pause.mp3", size=70, side="left")
react({"clip": "bl3", "t": 2.0}, "shock", "CHAOS!", f"{ANIME}/Funny Fall.mp3", size=76, side="left")
react({"clip": "bl4", "t": 3.0}, "laugh", "CAKE PARTY!", f"{ANIME}/Cartoon Tickle Sound Effect.mp3", size=62, side="left")
stamp(said("people will immediately misunderstand", "end", -0.3), "NOT A DETOX", f"{ANIME}/Awkward Pause 02.mp3", ink="#E0412F")
g("bubble", said("editor guy is the reason", "end", -0.3), 2.4, text="BLAME THE EDITOR", side="right", size=58)
s(f"{ANIME}/Stupid Moment.mp3", said("editor guy is the reason", "end", -0.3), -24)
react(said("He's serving rice", "start", 0.2), "smug", "SERVING RICE!", f"{ANIME}/Comical Duck Quack.mp3", size=60, side="left")
m("Fluffing a Duck", {"clip": "bloop", "t": 0}, {"clip": "endscreen", "t": 0}, rel=-27, duck=0.45, fade_in=0.3, fade_out=1.0)

# ============ END SCREEN ============
keep("c", 732, 747, "endscreen", mute=True)
g("end", {"clip": "endscreen", "t": 0}, 15.0, title="VIBE WITH DEE!", left="PART 2: THE SPEECHES", right="SUBSCRIBE")
m("Carefree", {"clip": "endscreen", "t": 0}, {"clip": "endscreen", "t": 15.0}, rel=-6, duck=0.0, fade_in=0.6, fade_out=2.0)

finish("farewell1", "Farewell1Gfx")
