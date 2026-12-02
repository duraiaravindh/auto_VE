"""Builds stories/lunch-v1/part1.json (the edit for engine/longform.py): Koottanchoru Ep 1, Part 1.

Run from the AI Video Editor folder:  python stories/lunch-v1/make_part1.py
Times are seconds in the source files (p1..p4 = Video Project 8 parts, l2 = lunch002). Ranges marked tighten have
pauses longer than 0.6 s shortened to 0.3 s; the speech either side is untouched.
"""
import json
import subprocess

import numpy as np

SRC = {"p1": "1_raw/Video Project 8 (1)-part1.mp4", "p2": "1_raw/Video Project 8 (1)-part2.mp4", "p3": "1_raw/Video Project 8 (1)-part3.mp4",
       "p4": "1_raw/Video Project 8 (1)-part4.mp4", "l2": "1_raw/lunch002 (1).mp4"}
LIB = "2_broll/library"
SFX = f"{LIB}/sound_effects"
ANI = f"{SFX}/Sound Effects/Anime SFX"
MUS = f"{LIB}/music_cc"

# virtual cameras: [x, y, width] of 16:9 crops of the 1920x1080 frame
ROOM = {"wide": [0, 0, 1920], "left": [0, 150, 1280], "right": [640, 110, 1280], "center": [360, 110, 1280], "durai": [340, 60, 1240],
        "thamarai": [60, 170, 1240], "suresh": [680, 40, 1240], "food": [520, 520, 1100],
        # people for the character cards (frames at p1 6.25 and 117.5)
        "f_thamarai": [0, 200, 1080], "f_arul": [100, 190, 1080], "f_durai": [425, 170, 1080], "f_suresh": [760, 120, 1080], "f_prathap": [840, 160, 1080],
        "f_sruthi": [0, 160, 1080], "f_sathish": [840, 90, 1080],
        "z_thamarai": [0, 150, 1200], "z_arul": [40, 140, 1200], "z_durai": [365, 110, 1200], "z_suresh": [700, 70, 1200], "z_prathap": [720, 110, 1200],
        "z_sruthi": [0, 110, 1200], "z_sathish": [720, 40, 1200]}
L2 = {"wide": [0, 0, 1920], "left": [0, 180, 1280], "right": [640, 150, 1280], "center": [360, 130, 1280], "durai": [480, 110, 1240], "arul": [160, 170, 1240]}
ANGLES = {"p1": ROOM, "p2": ROOM, "p3": ROOM, "p4": ROOM, "l2": L2}


def pauses(src, a, b, longer=0.6):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-t", str(b - a), "-i", SRC[src], "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True).stdout
    x = np.frombuffer(raw, np.float32)
    e = np.array([20 * np.log10(np.sqrt(np.mean(x[i:i + 800] ** 2)) + 1e-9) for i in range(0, len(x) - 800, 800)])
    thr = np.percentile(e, 12) + 9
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


clips, n = [], [0]


def cut(src, a, b, cams, tighten=False, cid=None):
    """One kept stretch. cams: [[src_time, cam] or [src_time, cam, 'push', cam2]]. With tighten, long pauses are shortened."""
    pieces = [(a, b)]
    if tighten:
        pieces, cur = [], a
        for p0, p1 in pauses(src, a, b):
            pieces.append((cur, p0 + 0.15))
            cur = p1 - 0.15
        pieces.append((cur, b))
    for k, (s, e) in enumerate(pieces):
        active = [c for c in cams if c[0] <= s][-1:] or cams[:1]
        inner = [c for c in cams if s < c[0] < e]
        cc = [[s] + active[0][1:]] + inner
        # a push only makes sense over its own stretch; if it started earlier, hold its end framing
        if len(cc[0]) > 3 and active and active[0][0] < s:
            cc[0] = [s, cc[0][3]]
        n[0] += 1
        clips.append({"id": cid if (cid and k == 0) else f"c{n[0]}", "src": src, "in": round(s, 3), "out": round(e, 3), "cams": cc})


def freeze(src, t, cam, to, secs, cid):
    clips.append({"id": cid, "src": src, "at": t, "freeze": secs, "cam": cam, "to": to})


def lapse(src, a, b, cam, speed, cid):
    clips.append({"id": cid, "src": src, "in": a, "out": b, "cam": cam, "speed": speed})


def card(secs, cid):
    clips.append({"id": cid, "card": secs})


gfx, sfx, music = [], [], []


def g(kind, anchor, dur, **p):
    gfx.append({"kind": kind, "at": anchor, "dur": dur, "p": p})


def s(file, anchor, db=-18, **kw):
    sfx.append({"file": file, "at": anchor, "db": db, **kw})


# ---------------- COLD OPEN: the plan vs the reality ----------------
cut("l2", 21.0, 32.55, [[21.0, "durai"], [26.3, "center"]], cid="open_plan")
g("punch", {"clip": "open_plan", "t": 0.4}, 3.2, lead="Durai's plan:", text="A GRIPPING MEN'S DAY TALK 🎤", y=70, size=66, tilt=-1.5)
cut("l2", 32.9, 44.4, [[32.9, "center"], [37.45, "center", "push", "durai"]], cid="open_reality")
g("punch", {"clip": "open_reality", "t": 0.3}, 2.6, lead="The reality:", text="ERODE AMMAN MESS ARRIVED 🍛", y=70, size=66, tilt=1.5)
g("punch", {"clip": "open_reality", "t": 9.4}, 2.0, text="4 MINUTES OF SILENCE 🤐", y=150, size=80)
lapse("p1", 255.0, 273.0, "wide", 6, "open_lapse")
s(f"{SFX}/Crickets.mp3", {"clip": "open_lapse", "t": 0}, -14, dur=3.0)
cut("p1", 132.1, 141.5, [[132.1, "suresh"], [137.0, "wide"]], cid="open_gta")
g("punch", {"clip": "open_gta", "t": 1.6}, 2.8, lead="Suresh bro's Men's Day wish:", text="GTA 6 + PS5 🎮", y=80, size=90)
g("punch", {"clip": "open_gta", "t": 6.4}, 2.8, text="GTA 6 சாப்பிட முடியுமா?! 😂", y=150, size=84)
s(f"{ANI}/Surprise Pop.mp3", {"clip": "open_gta", "t": 1.6}, -16)
s(f"{ANI}/Stupid Gag 01.mp3", {"clip": "open_gta", "t": 6.4}, -18)

# ---------------- STING ----------------
card(3.3, "sting")
g("sting", {"clip": "sting", "t": 0}, 3.3, word="KOOTTANCHORU", sub="EP 01 • Suresh Bro's Farewell Treat", emoji="🍛", opaque=True)
s(f"{SFX}/Sound Effects/Whooshes/Main Swoosh.wav", {"clip": "sting", "t": 0}, -14)
s(f"{SFX}/Sound Effects/Mister Horse Free SFX/Rewards/Drums Reward.wav", {"clip": "sting", "t": 0.5}, -16)

# ---------------- INTRO + CHARACTER CARDS ----------------
cut("p1", 0.0, 6.2, [[0.0, "wide"]], cid="intro")
g("chapter", {"clip": "intro", "t": 0.3}, 3.0, n="01", title="The Farewell Treat")
cards = [("f_thamarai", "z_thamarai", "THAMARAI", "Payasam Lover 🍮", "left"), ("f_arul", "z_arul", "ARUL AKKA", "Question Master ❓", "right"),
         ("f_durai", "z_durai", "DURAI", "Host • Ordered Everything 🛒", "left"), ("f_suresh", "z_suresh", "SURESH BRO", "The Farewell Treat Boss 👑", "left"),
         ("f_prathap", "z_prathap", "PRATHAP", "Slept for 2 Days 😴", "left")]
for k, (cam, zcam, name, title, side) in enumerate(cards):
    cid = f"card_{k}"
    freeze("p1", 6.25, zcam, cam, 1.15, cid)
    g("char", {"clip": cid, "t": 0}, 1.15, name=name, title=title, tag=f"PLAYER {k + 1}", side=side)
    s(f"{ANI}/Cute Appearance 1.mp3" if k % 2 else f"{ANI}/Surprise Pop.mp3", {"clip": cid, "t": 0.02}, -18)
cut("p1", 6.9, 37.22, [[6.9, "center"], [13.9, "center", "push", "suresh"], [19.3, "durai"], [25.6, "wide"], [30.2, "durai"]], tighten=True, cid="intro2")

# ---------------- THE MENU ----------------
cut("p1", 41.45, 96.55, [[41.45, "wide"], [50.55, "durai"], [55.0, "food@160"], [62.8, "center"], [72.3, "left"], [78.2, "food@220", "push", "center@220"],
                         [85.95, "wide"], [88.25, "thamarai"]], tighten=True, cid="menu")
g("chapter", {"clip": "menu", "t": 0.3}, 3.0, n="02", title="Today's Menu")
g("menu", ["p1", 52.0], 6.0, items=["Erode Amman Mess", "Nakshatra", "Boba Bhai (Korean)"], marks=["🍛", "🍗", "🥢"])
s(f"{ANI}/Discovery.mp3", ["p1", 52.0], -18)
g("punch", ["p1", 72.0], 2.6, text="KOREAN CULTURE?! 🇰🇷", y=150, size=80)
g("emoji", ["p1", 86.2], 1.6, text="🤤", x=1500, y=300)

# ---------------- MEN'S DAY DEBATE ----------------
for k, (cam, zcam, name, title, side) in enumerate([("f_sruthi", "z_sruthi", "SRUTHI", "The List Maker 📝", "right"),
                                                     ("f_sathish", "z_sathish", "SATHISH", "Watches Ramayana Alone 🏹", "left")]):
    cid = f"late_{k}"
    freeze("p1", 117.5, zcam, cam, 1.15, cid)
    g("char", {"clip": cid, "t": 0}, 1.15, name=name, title=title, tag="LATE ENTRY", side=side)
    s(f"{ANI}/Funny Whoosh.mp3", {"clip": cid, "t": 0}, -18)
cut("p1", 116.0, 194.8, [[116.0, "durai"], [120.1, "durai", "push", "center"], [126.95, "suresh"], [132.1, "suresh"], [138.0, "wide"],
                         [146.0, "right"], [153.15, "left"], [160.0, "thamarai"], [170.3, "wide"], [176.7, "suresh"], [185.3, "left"], [189.5, "suresh"],
                         [192.0, "wide"]], cid="mensday")
g("chapter", {"clip": "late_0", "t": 0.1}, 3.0, n="03", title="Men's Day Debate")
g("punch", {"clip": "mensday", "t": 133.6 - 116.0}, 2.6, text="GTA 6 + PS5 🎮", y=150, size=84)
g("emoji", {"clip": "mensday", "t": 139.0 - 116.0}, 1.6, text="😂", x=1600, y=260)
g("counter", ["p1", 190.0], 4.0, label="Serious Men's Day talk", **{"from": "10%", "to": "0%", "tickAt": 24})
s(f"{ANI}/Wimpy Trumpet.mp3", ["p1", 190.8], -18)
cut("p1", 197.15, 245.2, [[197.15, "right"], [201.8, "right", "push", "suresh"], [213.75, "thamarai"], [216.0, "wide"], [223.9, "durai"],
                          [231.0, "center"], [238.0, "wide"]], tighten=True, cid="origin")
g("fact", ["p1", 202.5], 6.5, head="DID YOU KNOW?", lines=["International Men's Day • Nov 19", "Started in 1999 by Dr. Jerome Teelucksingh", "Trinidad & Tobago"])
s(f"{ANI}/Comical Question Mark.mp3", ["p1", 202.5], -18)
g("emoji", ["p1", 214.0], 1.6, text="😅", x=420, y=280)

# ---------------- FULL vs FULFILLING, PAYASAM ----------------
cut("p1", 245.9, 261.95, [[245.9, "durai"], [250.1, "durai", "push", "z_durai"], [255.3, "left"]], cid="full")
g("punch", ["p1", 251.0], 2.6, lead="Durai:", text="FULFILLING ≠ FULL 🤓", y=150, size=80)
cut("p1", 275.55, 299.95, [[275.55, "wide"], [281.0, "thamarai"], [288.65, "suresh"], [294.8, "durai"]], tighten=True, cid="payasam")
g("chapter", {"clip": "payasam", "t": 0.3}, 3.0, n="04", title="The Payasam War")
g("emoji", ["p1", 292.4], 1.6, text="🍮", x=1550, y=260)
cut("p2", 0.0, 40.0, [[0.0, "wide"], [11.75, "suresh"], [23.9, "left"], [31.15, "durai"], [35.05, "wide"]], tighten=True, cid="kunafa")
g("punch", ["p2", 1.0], 2.6, text="BREAD HALWA WAR ⚔️", y=150, size=80)

# ---------------- THE 2-DAY SLEEP ----------------
cut("p2", 74.0, 136.4, [[74.0, "right"], [82.9, "right", "push", "z_prathap"], [97.8, "left"], [105.0, "wide"], [116.25, "thamarai"], [121.6, "durai"],
                        [128.0, "wide"]], tighten=True, cid="sleep")
g("chapter", {"clip": "sleep", "t": 0.3}, 3.0, n="05", title="The 2-Day Sleep")
g("punch", ["p2", 86.0], 2.8, text="KNOCKED OUT FOR 2 DAYS 😴", y=150, size=80)
s(f"{ANI}/Character Gone.mp3", ["p2", 86.0], -18)

# ---------------- SUBTITLES (English, from the user's translation) ----------------
subs = []


def block(src, a, b, lines):
    """Spreads lines over the speech inside [a, b] in proportion to their length."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-t", str(b - a), "-i", SRC[src], "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True).stdout
    x = np.frombuffer(raw, np.float32)
    e = np.array([20 * np.log10(np.sqrt(np.mean(x[i:i + 800] ** 2)) + 1e-9) for i in range(0, len(x) - 800, 800)])
    on = e > np.percentile(e, 12) + 9
    t = a + np.nonzero(on)[0] * 0.05  # moments with speech
    if len(t) == 0:
        return
    w = np.array([len(tx) + 8 for _, tx in lines], float)
    cum = np.concatenate([[0], np.cumsum(w) / w.sum()])
    idx = (cum * (len(t) - 1)).round().astype(int)
    for k, (who, tx) in enumerate(lines):
        s0, s1 = t[idx[k]], t[idx[k + 1]] + 0.05
        if k == len(lines) - 1:
            s1 = t[-1] + 0.3
        subs.append({"src": src, "s": round(float(s0), 2), "e": round(float(min(s1, b)), 2), "who": who, "text": tx})


block("l2", 21.0, 32.55, [("Durai", "Yesterday I called Akka and said,"), ("Durai", "\"Today we'll definitely talk about Men's Day — a gripping conversation.\"")])
block("l2", 32.9, 37.2, [("Durai", "The moment Erode Amman Mess hit the table, I knew none of them would talk!")])
block("l2", 37.45, 44.4, [("Durai", "Sure enough, the second Erode Amman Mess arrived..."), ("Durai", "four minutes of pure silence!")])
block("p1", 0.0, 6.2, [("Durai", "...Thamarai, Arul Akka, and two more are coming."), ("Durai", "So this is our team.")])
block("p1", 6.9, 37.22, [("Durai", "This is our first Koottanchoru series."), ("Durai", "Today is Suresh Bro's last week in this office."),
                         ("Durai", "And right on our first video, he's giving us a huge treat to say bye-bye!"),
                         ("Durai", "So join us and enjoy what we eat and the stories we chat about."), ("Durai", "Let's get into the video!")])
block("p1", 41.45, 50.0, [("Durai", "Okay, shall we see today's dishes? Let's start!")])
block("p1", 50.55, 85.5, [("Durai", "So Suresh Bro is giving us a massive treat today."), ("Durai", "We have Erode Amman Mess, Nakshatra, and this is... what's it called?"),
                          ("Arul", "Boba Bhai — Korean food."), ("Durai", "Boba Bhai Korean food. That's what we're eating today."),
                          ("Thamarai", "I didn't order mine — Durai ordered it."),
                          ("Durai", "We always eat biryani and parotta, so let's explore a bit of Korean culture...")])
block("p1", 85.95, 96.55, [("Everyone", "Wow! It looks so good!"), ("Arul", "Akka, let's move these to the side."),
                           ("Thamarai", "It's awesome! I'd have chipped in too..."), ("Thamarai", "The smell is so rich!")])
block("p1", 116.0, 126.0, [("Durai", "Okay, Men's Day is coming in four days."), ("Durai", "What are the three women going to do for us?")])
block("p1", 126.0, 137.5, [("Suresh", "I don't need anything big, okay?"), ("Suresh", "I'll be here till Men's Day, so I'm claiming my right..."),
                           ("Suresh", "Just GTA 6 and a PS5!")])
block("p1", 137.5, 152.8, [("Everyone", "GT-what? Can you eat GTA 6?!"), ("Everyone", "Give him a Rs 20 chips packet, buttermilk and an Amul chocolate!")])
block("p1", 153.15, 170.0, [("Durai", "Look, everything is being recorded."), ("Durai", "If I upload this as-is... are we guys going to be that petty?"),
                            ("Sruthi", "Why, didn't you celebrate Women's Day for us?")])
block("p1", 170.3, 194.8, [("Thamarai", "I never said we wouldn't celebrate..."), ("Thamarai", "Do you even know why Men's Day is celebrated?"),
                           ("Suresh", "You forgot! November 19th is Men's Day!"), ("Arul", "Leave that — first tell us why it's celebrated."),
                           ("Suresh", "For the same reasons Women's Day is celebrated!")])
block("p1", 197.15, 236.0, [("Durai", "I haven't given you any treat yet..."), ("Prathap", "Listen: in the US, Thomas Oaster started it on February 7th,"),
                            ("Prathap", "asking why there can't be a Men's Day if there's a Women's Day."), ("Prathap", "Then in 1999, Dr. Jerome proposed November 19th."),
                            ("Thamarai", "No, I just can't pronounce his name!"), ("Everyone", "Stop talking to yourself... that's the same excuse every time!")])
block("p1", 236.0, 261.95, [("Everyone", "How is it? You're eating exactly what we're eating..."), ("Everyone", "Full just by looking at it!"),
                            ("Durai", "I said it looks fulfilling — not that I'm full!"), ("Durai", "You only get full after eating."),
                            ("Thamarai", "Hey Sruthi, isn't there chicken?"), ("Arul", "Here it is!")])
block("p1", 275.55, 299.95, [("Prathap", "Want some payasam?"), ("Thamarai", "Payasam?! Why mention it now? I want payasam!"),
                             ("Suresh", "Only whoever finishes the pickle packet gets curd and payasam!"), ("Durai", "Wait, long ago, that Bread Halwa war ended...")])
block("p2", 0.0, 40.0, [("Everyone", "Starting another war over sweets now?"), ("", "Bro, I'd forgotten — why remind me?"), ("Durai", "Yeah, that war only just ended."),
                        ("Arul", "Super stressful? No — super awesome!"), ("Suresh", "You think it was the Bread Halwa war... it was the Kunafa war!"),
                        ("Thamarai", "Sorry, yes — the Kunafa war!"), ("Suresh", "Hearing 'bread halwa' reminded me — I need to buy some on the way home."),
                        ("Durai", "Suresh Bro is hosting a separate treat at home!")])
block("p2", 74.0, 136.4, [("Prathap", "Bro, honestly — remember the day we had your treat?"), ("Prathap", "The way I slept that day..."),
                          ("Everyone", "Don't know what they mixed in it — knocked out for two days!"), ("Prathap", "I went home around 8 PM and fell asleep..."),
                          ("Prathap", "Woke up only at 9:30 the next morning — when someone called about a meeting!"), ("Sruthi", "I was asleep by 8:15..."),
                          ("Sruthi", "I called Akka four times!"), ("Sruthi", "Karthik was sitting there waiting — neither Akka nor he was anywhere!"),
                          ("Arul", "And he came and started talking right away..."), ("Arul", "We were just making a list of everything we wanted to eat!")])

# ---------------- MUSIC ----------------
music += [
    {"file": f"{MUS}/Sneaky Snitch.mp3", "from": 0, "start": {"clip": "open_plan", "t": 0}, "end": {"clip": "sting", "t": 0}, "rel": -19},
    {"file": f"{MUS}/Monkeys Spinning Monkeys.mp3", "from": 0, "start": {"clip": "sting", "t": 0.2}, "end": {"clip": "menu", "t": 40}, "rel": -20},
    {"file": f"{MUS}/Carefree.mp3", "from": 0, "start": {"clip": "late_0", "t": 0}, "end": {"clip": "full", "t": 0}, "rel": -22},
    {"file": f"{MUS}/Fluffing a Duck.mp3", "from": 0, "start": {"clip": "full", "t": 0}, "end": {"clip": "kunafa", "t": 20}, "rel": -21},
    {"file": f"{MUS}/Local Forecast - Elevator.mp3", "from": 0, "start": {"clip": "sleep", "t": 0}, "end": {"clip": "sleep", "t": 60}, "rel": -22},
]

edit = {
    "name": "lunch_p1", "work": "stories/lunch-v1/work", "out": "4_previews/lunch-v1/koottanchoru-ep1-part1.mp4", "fps": 30,
    "sources": SRC, "angles": ANGLES,
    "grade": "eq=contrast=1.06:saturation=1.16:gamma=1.03,colorbalance=rm=0.03:gm=0.0:bm=-0.03,unsharp=5:5:0.45:5:5:0",
    "clips": clips, "gfx": gfx, "sfx": sfx, "music": music, "subs": subs, "duck": 0.55,
}
json.dump(edit, open("stories/lunch-v1/part1.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
tot = 0
for c in clips:
    tot += c.get("card", c.get("freeze", 0)) or (c["out"] - c["in"]) / c.get("speed", 1)
print(len(clips), "clips,", len(gfx), "graphics,", len(sfx), "sounds; about", round(tot / 60, 2), "min")
