"""Part 3 of Suresh's farewell (Vibe with DEE!): "The Goodbye". Writes stories/farewell-v1/farewell3.json.
Run from the AI Video Editor folder:  python stories/farewell-v1/make_part3.py

v2, 2026-11-29 (user: "all kinds of emotions with emotion-based music; unclear but funny goes to funny bloopers;
different comic graphics; the whole video meaningful"). The arc closes the series: story time (funny, teasing,
awkward) -> what everyone will miss (nostalgic, proud, emotional; polaroid MEMORY cards of moments from Parts 1-2) ->
the era ends (emotional) -> "ALL THE BEST, SURESH!" (happy) -> bloopers -> end screen. "e" = take 4 again for the
cold open (the popcorn line is also in the main story). Seating as in Part 2.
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


def memory(at_, img, text, side="right", dur=3.4):
    g("polaroid", at_, dur, img=f"farewell/{img}.jpg", text=text, lead="MEMORY", side=side, w=380)
    s(f"{CL}/Glittering Clink 03.wav", at_, -25)


# ============ COLD OPEN: the popcorn ============
keep("e", 1426, 1454, "hook", fade_in=0.15, fade_out=0.3)
react(said("the popcorn was empty", "end", -0.3, src="e"), "shock", "POPCORN: GONE!", f"{ANIME}/Funny Fall.mp3", size=62)
m("Run Amok", {"clip": "hook", "t": 0}, at("e", 1454), rel=-26, duck=0.45, fade_out=0.6)

# ============ INTROS ============
insert(CHANNEL, 8.0, "intro_channel")
s(f"{WH}/Buildup Swoosh.mp3", {"clip": "intro_channel", "t": 0}, -22)
card(3.6, "title")
g("title", {"clip": "title", "t": 0}, 3.6, kicker="VIBE WITH DEE!", text="SURESH'S FAREWELL", sub="PART 3: THE GOODBYE")
s(f"{ANIME}/Epic Twinkle.mp3", {"clip": "title", "t": 0.1}, -21)
m("Life of Riley", {"clip": "title", "t": 0}, {"clip": "title", "t": 3.6}, rel=-8, duck=0.0, fade_in=0.1, fade_out=0.6)

# ============ CH 6: STORY TIME (funny, teasing, awkward) ============
keep("d", 1392, 1486, "story", fade_in=0.1)                         # Blast: nine people, one popcorn, six refills
keep("d", 1515, 1547, "story2")                                     # Spider-Man: Arul, please forgive us
keep("d", 1547, 1581, "story3")                                     # Thamarai: "Durai ya? Come, beat him up"
keep("d", 1612, 1675, "story4")                                     # Sathish's mom, please send Sathish on an outing
keep("d", 1773, 1804, "story5")                                     # "you could have called Sruthi, why did you call me?"
g("halftone", {"clip": "story", "t": 0}, 0.5, color="#FFD23F")
g("chapter", {"clip": "story", "t": 0.2}, 3.2, n="CHAPTER 6", title="STORY TIME")
s(f"{WH}/Cinem Wave Swoosh.wav", {"clip": "story", "t": 0.2}, -23)
mood({"clip": "story", "t": 3.6}, "funny", side="right")
g("note", said("Blast", "start", 0.2), 3.0, text="THE MOVIE: BLAST", side="left")
g("versus", said("just one popcorn bucket", "end", -0.3), 3.2, k1="People", t1="9", k2="Popcorn", t2="1", side="left")
s(f"{ANIME}/Funny Xylophone.mp3", said("just one popcorn bucket", "end", -0.3), -23)
g("meter", said("six times", "end", -0.3), 3.0, label="POPCORN REFILLS", value=100, reading="6 TIMES!", side="right")
s(f"{PH}/Multiple Small Pops 01.wav", said("six times", "end", -0.3), -23)
mood(said("Arul, please forgive us", "start", 0.0), "awkward", side="left")
react(said("Arul, please forgive us", "end", -0.3), "awkward", "SORRY, ARUL!", f"{ANIME}/Awkward Moment.mp3", size=62)
mood(said("Talking about Thamarai", "start", 0.0), "tease", side="right")
react(said("Come, beat him up", "end", -0.3), "laugh", "BEAT HIM UP!", f"{ANIME}/Funny Bonk.mp3", size=66, side="left")
g("bubble", said("please send Sathish on an outing", "end", -0.3), 3.0, lead="Dear Sathish's mom,", text="PLEASE SEND SATHISH!", side="right", size=56)
s(f"{ANIME}/Comical Question Mark.mp3", said("please send Sathish on an outing", "end", -0.3), -23)
stamp(said("I'll write and sign it for you", "end", -0.3), "SIGNED: DURAI", f"{ANIME}/Hollow Hit 01.mp3", sub="SATHISH'S SAFETY GUARANTEED", ink="#2E9C9A", size=58)
react(said("why did you call me", "end", -0.3), "smug", "CALL SRUTHI!", f"{ANIME}/Stupid Moment.mp3", size=66)
m("Monkeys Spinning Monkeys", {"clip": "story", "t": 0}, at("d", 1515), rel=-26, duck=0.45, fade_in=0.6, fade_out=1.0)
m("Local Forecast - Elevator", at("d", 1515), at("d", 1547), rel=-26, duck=0.45, fade_in=0.6, fade_out=0.8)
m("Quirky Dog", at("d", 1547), at("d", 1804), rel=-27, duck=0.45, fade_in=1.0, fade_out=1.0)

# ============ CH 7: WHAT WE'LL MISS (nostalgic, proud, emotional, happy, funny) ============
keep("d", 1964, 2056, "miss")                                       # at first I called him "Sir"; the positive vibe
keep("d", 2119, 2216, "miss2", cam="mid")                           # arisi paruppu sadham; still passing through our lives
keep("d", 2246, 2281, "miss3")                                      # the Saraswati video: Sathish's idea
keep("d", 2525, 2614, "miss4")                                      # the garlic gravy Saturday; what do I order now?
keep("d", 2680, 2737, "miss5")                                      # the sugar-cut cake: two Kattappas
keep("d", 2868, 2930, "miss6")                                      # without a full stop, a comma; the housewarming
keep("d", 2956, 2989, "miss7")                                      # Sony Music; come see the baby
keep("d", 3086, 3144, "era", cam="mid")                             # with today, Suresh's era in this office ends
keep("d", 3174, 3234, "last", fade_out=0.6)                         # come along next time; the Oscar award
g("halftone", {"clip": "miss", "t": 0}, 0.5, color="#5BA8E0")
g("chapter", {"clip": "miss", "t": 0.2}, 3.2, n="CHAPTER 7", title="WHAT WE'LL MISS")
s(f"{WH}/Cinem Wave Swoosh.wav", {"clip": "miss", "t": 0.2}, -23)
mood({"clip": "miss", "t": 3.6}, "nostalgic", side="right")
g("versus", said("called him \"Sir\"", "end", -0.3), 3.2, k1="Day 1", t1="\"SIR?\"", k2="Today", t2="FAMILY", side="left")
s(f"{ANIME}/Comical Question Mark.mp3", said("called him \"Sir\"", "end", -0.3), -24)
stamp(said("gives a positive vibe", "end", -0.3), "POSITIVE VIBES ONLY", f"{RW}/Bells 1 Upward 02.wav", ink="#2E9C9A", size=56)
mood(said("arisi paruppu sadham", "start", -1.0), "proud", side="right")
g("note", said("arisi paruppu sadham", "start", 0.2), 3.0, text="SURESH SPECIAL: ARISI PARUPPU SADHAM", side="left")
mood(said("such a person passed", "start", 0.0), "emotional", side="left")
memory(said("still passing through", "start", 0.0), "mem_cake", "THE SURPRISE, TODAY")
g("bubble", said("personally nothing has changed", "end", -0.3), 2.8, text="NOTHING HAS CHANGED", side="right", size=56)
s(f"{RW}/Bells 1 Upward 03.wav", said("personally nothing has changed", "end", -0.3), -25)
react(said("placed Saraswati right next to it", "end", -0.3), "proud", "EDITOR GENIUS!", f"{ANIME}/Discovery.mp3", size=60)
mood(said("garlic gravy", "start", -0.5), "happy", side="right")
g("thought", said("what do I order from now on", "end", -0.3), 2.8, lead="Durai, from tomorrow:", text="WHAT DO I ORDER NOW?", side="left", size=48)
s(f"{ANIME}/Depression.mp3", said("what do I order from now on", "end", -0.3), -26)
mood(said("Sruthi was sitting there lecturing him", "start", 0.0), "funny", side="left")
react(said("two Kattappas stabbed me", "end", -0.3), "shock", "2 KATTAPPAS!", f"{ANIME}/Epic Shock (Doom).mp3", size=66)
mood(said("continue with a comma", "start", -1.0), "emotional", side="right")
stamp(said("continue with a comma", "end", -0.3), "NOT A FULL STOP", f"{RW}/Strum Reward 01.wav", sub="JUST A COMMA", ink="#5BA8E0")
react(said("play Sony Music", "end", -0.3), "smug", "SONY MUSIC?!", f"{ANIME}/Comical Question Mark.mp3", size=66, side="left")
mood(said("Suresh's era in this office ends", "start", -0.5), "emotional", side="left")
memory(said("Suresh's era in this office ends", "start", 0.6), "mem_tears", "THE TEARS, TODAY")
g("meter", said("keep in touch, everyone", "start", 0.0), 3.0, label="TEAR-O-METER", value=100, reading="FULL!", side="right")
s(f"{RW}/Bells 2 Downward.wav", said("keep in touch, everyone", "start", 0.0), -25)
g("note", said("order the Oscar award", "start", 0.2), 2.8, text="BEST FAREWELL: THE OSCAR GOES TO...", side="left")
m("Dreamer", {"clip": "miss", "t": 0}, at("d", 2056), rel=-24, duck=0.55, fade_in=1.5, fade_out=1.0)
m("Touching Moments Two - Higher", at("d", 2119), at("d", 2216), rel=-23, duck=0.55, fade_in=1.5, fade_out=1.2)
m("Inspired", at("d", 2246), at("d", 2281), rel=-26, duck=0.5, fade_in=1.0, fade_out=0.8)
m("Hep Cats", at("d", 2525), at("d", 2737), rel=-26, duck=0.5, fade_in=1.0, fade_out=1.0)
m("Wallpaper", at("d", 2868), at("d", 2989), rel=-26, duck=0.5, fade_in=1.0, fade_out=1.0)
m("Heartwarming", at("d", 3086), {"clip": "sendoff", "t": 0}, rel=-21, duck=0.5, fade_in=1.5, fade_out=1.5)

# ============ SEND-OFF ============
card(4.0, "sendoff")
g("sendoff", {"clip": "sendoff", "t": 0}, 4.0, kicker="FROM ALL OF US", text="ALL THE BEST, SURESH!", sub="Not a full stop. Just a comma.", size=130)
s(f"{RW}/Classic Game Reward 02.wav", {"clip": "sendoff", "t": 0.2}, -21)
m("Carefree", {"clip": "sendoff", "t": 0}, {"clip": "sendoff", "t": 4.0}, rel=-9, duck=0.0, fade_in=0.2, fade_out=0.8)

# ============ BLOOPERS (funny leftovers, unclear-but-funny included) ============
card(2.2, "bloop")
g("later", {"clip": "bloop", "t": 0}, 2.2, text="BLOOPERS!", bg="#E8742C", size=170)
s(f"{ANIME}/Funny Bonk.mp3", {"clip": "bloop", "t": 0.1}, -22)
keep("d", 1867, 1897, "bl1", fade_in=0.1, fade_out=0.2)    # "Durai made me cry" - but not the six pieces of cake
keep("d", 1897, 1932, "bl1b", fade_in=0.1, fade_out=0.2)   # KPR, KPR (crosstalk, funny)
keep("d", 2312, 2341, "bl2", fade_in=0.1, fade_out=0.2)    # don't dump salt into the biryani
keep("d", 2430, 2462, "bl3", fade_in=0.1, fade_out=0.2)    # nose or eyes?
keep("d", 2737, 2773, "bl3b", fade_in=0.1, fade_out=0.2)   # we broke Mathi bro's penance with biryani
keep("d", 3055, 3086, "bl4", fade_in=0.1, fade_out=0.3)    # Kadayu! YouTube will censor it
BL = sum(c["out"] - c["in"] for c in clips if c["id"].startswith("bl") and "in" in c)
g("badge", {"clip": "bl1", "t": 0}, round(BL - 0.3, 2), text="BLOOPERS", side="right")
g("bubble", said("six pieces", "end", -0.3), 2.6, lead="She ate", text="6 PIECES OF CAKE!", side="right", size=56)
s(f"{ANIME}/Funny Xylophone.mp3", said("six pieces", "end", -0.3), -23)
react(said("KPR", "start", 0.2), "laugh", "KPR?!", f"{ANIME}/Comical Duck Quack.mp3", size=72, side="left")
stamp(said("Don't dump salt", "end", -0.3), "NO SALT!", f"{ANIME}/Stupid Gag 01.mp3", ink="#E0412F")
react(said("your nose or your eyes", "end", -0.3), "awkward", "NOSE OR EYES?!", f"{ANIME}/Icky Squish.mp3", size=58)
stamp(said("broke his penance", "end", -0.3), "PENANCE: BROKEN", f"{ANIME}/Funny Fall.mp3", sub="BY BIRYANI", ink="#E8742C")
react(said("Kadayu!", "end", -0.2), "shock", "KADAYU?!", f"{ANIME}/Comical Duck Quack.mp3", size=70, side="left")
m("Fluffing a Duck", {"clip": "bloop", "t": 0}, {"clip": "endscreen", "t": 0}, rel=-27, duck=0.45, fade_in=0.3, fade_out=1.0)

# ============ END SCREEN ============
keep("e", 3218, 3234, "endscreen", mute=True)
g("end", {"clip": "endscreen", "t": 0}, 10.0, title="VIBE WITH DEE!", left="WATCH PART 1", right="SUBSCRIBE")
m("Carefree", {"clip": "endscreen", "t": 0}, {"clip": "endscreen", "t": 10.0}, rel=-6, duck=0.0, fade_in=0.6, fade_out=2.0)

finish("farewell3", "Farewell3Gfx")
