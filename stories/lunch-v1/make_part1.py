"""Builds stories/lunch-v1/part1.json (the edit for engine/longform.py): Koottanchoru Ep 1, Part 1 "The Lunch Table Chaos".

Run from the AI Video Editor folder:  python stories/lunch-v1/make_part1.py
Follows plan version 3 (https://claude.ai/artifact/YMALxJdGiwhR2jdAWoCbpU). Times are seconds in the source files
(p1..p4 = Video Project 8 parts, l2 = lunch002). Every footage range appears once in the part (no replays).
First version was restrained (5 punches, 4 sounds, no music under the debate); on 2026-11-24 the user asked for much more:
funnier and louder music, more comic sounds and fun elements, and a bloopers segment at the end.
"""
import sys

sys.path.insert(0, "stories/lunch-v1")
from lunchlib import (bloopers_open, blooper, ANIME, INTRO, MH, MUS, SFX, WHOOSH, block, card, clips, cut, finish, g, lapse, laugh, music, s, said)

# ======================= COLD OPEN =======================
cut("l2", 20.9, 32.55, [[20.9, "durai"], [26.3, "center"]], cid="open_plan")
g("punch", {"clip": "open_plan", "t": 8.4}, 3.2, lead="Durai's plan:", text="A GRIPPING CONVERSATION 🎤", y=70, size=66, tilt=-1.5)
cut("l2", 32.9, 44.85, [[32.9, "center"], [37.45, "center", "push", "durai"]], cid="open_reality")
g("punch", {"clip": "open_reality", "t": 0.3}, 2.8, lead="The reality:", text="ERODE AMMAN MESS ARRIVED 🍛", y=70, size=66, tilt=1.5)
lapse("p1", 262.9, 275.5, "wide", 5, "open_lapse")  # a visible comic fast-forward, not a record of the silence
g("badge", {"clip": "open_lapse", "t": 0}, 2.5, text="5× speed")
s(f"{SFX}/Crickets.mp3", {"clip": "open_lapse", "t": 0}, -15, dur=2.5)  # effect 1 of 4
cut("p1", 131.7, 137.2, [[131.7, "suresh"], [136.4, "wide"]], cid="open_gta", fade_out=0.35)
g("punch", {"clip": "open_gta", "t": 1.6}, 3.2, lead="Suresh bro's Men's Day wish:", text="GTA 6 + PS5 🎮", y=80, size=88)  # punch 3

# the series intro the user made (10 s, with its own music) replaces the title card
clips.append({"id": "sting", "insert": INTRO, "dur": 10.0, "rel": -2})

# ======================= THE TABLE =======================
cut("p1", 0.0, 6.2, [[0.0, "wide"]], cid="intro", j=0.3)
# names pinned over the people in the wide shot (positions from the frame at 0:06)
g("labels", {"clip": "intro", "t": 1.6}, 4.4, people=[{"name": "Thamarai", "x": 440, "y": 330}, {"name": "Arul Akka", "x": 640, "y": 360},
                                                     {"name": "Durai", "x": 960, "y": 270}, {"name": "Suresh Bro", "x": 1290, "y": 240},
                                                     {"name": "Prathap", "x": 1530, "y": 280}])
cut("p1", 6.8, 37.15, [[6.8, "center"], [13.9, "center", "push", "suresh"], [19.3, "durai"], [25.6, "wide"], [30.2, "durai"]], tighten=True, cid="intro2")
g("chapter", {"clip": "intro2", "t": 0.3}, 3.0, n="01", title="The Farewell Treat")

cut("p1", 41.3, 85.7, [[41.3, "wide"], [50.55, "durai"], [55.0, "food@160"], [62.8, "center"], [72.3, "left"], [78.2, "center"]], tighten=True, cid="menu", j=0.3)
g("chapter", {"clip": "menu", "t": 0.3}, 3.0, n="02", title="Today's Menu")
g("menu", ["p1", 52.0], 6.0, items=["Erode Amman Mess", "Nakshatra", "Boba Bhai (Korean)"], marks=["🍛", "🍗", "🥢"])
cut("p1", 85.85, 96.7, [[85.85, "wide"], [88.25, "thamarai"]], tighten=True, cid="wow")
# the bridge over the source's own jump (bag closed -> food served): the real first seconds after it, on the food
cut("p1", 99.8, 101.9, [[99.8, "food"]], cid="bridge", fade_in=0.15)

# ======================= EVERY ATTEMPT AT A PROPER TALK GETS DERAILED =======================
cut("p1", 115.9, 195.0, [[115.9, "wide"], [117.2, "durai"], [120.1, "durai", "push", "center"], [126.95, "suresh"], [132.1, "suresh", "push", "z_suresh"],
                         [137.0, "wide"], [146.0, "right"], [153.15, "left"], [160.0, "thamarai"], [170.3, "wide"], [176.7, "suresh"], [185.3, "left"],
                         [189.5, "suresh"], [192.0, "wide"]], cid="mensday", j=0.3)
g("chapter", {"clip": "mensday", "t": 0.2}, 3.0, n="03", title="Men's Day Debate")
g("labels", {"clip": "mensday", "t": 0.0}, 1.3, people=[{"name": "Sruthi", "x": 455, "y": 300}, {"name": "Sathish", "x": 1680, "y": 190}])
g("counter", {"clip": "mensday", "t": 190.6 - 115.9}, 4.0, label="Men's Day talk", **{"from": "10%", "to": "0%", "tickAt": 24})
s(f"{SFX}/Sound Effects/Anime SFX/Wimpy Trumpet.mp3", {"clip": "mensday", "t": 191.6 - 115.9}, -22)  # effect 3 of 4, after the laugh
cut("p1", 197.05, 236.0, [[197.05, "wide"], [198.5, "prathap"], [201.8, "prathap", "push", "z_suresh"], [213.75, "thamarai"], [216.0, "wide"],
                          [223.9, "durai"], [231.0, "center"]], tighten=True, cid="origin", j=0.3)
g("fact", {"clip": "origin", "t": 5.0}, 6.5, head="INTERNATIONAL MEN'S DAY", lines=["19 November", "First marked on this date in Trinidad & Tobago, 1999",
                                                                                      "Organised by Dr Jerome Teelucksingh"])
g("counter", ["p1", 216.5], 3.5, label="Men's Day talk", **{"from": "0%", "to": "0%", "tickAt": 18})

# ======================= FOOD WINS =======================
cut("p1", 236.0, 262.9, [[236.0, "wide"], [245.9, "durai"], [250.1, "durai", "push", "z_durai"], [255.3, "left"]], tighten=True, cid="full")
g("chapter", {"clip": "full", "t": 0.3}, 3.0, n="04", title="Food Wins")
g("punch", "FULFILL_AT", 2.6, lead="Durai:", text="FULFILLING ≠ FULL 🤓", y=150, size=80)  # punch 4
cut("p1", 275.5, 300.0, [[275.5, "wide"], [281.0, "thamarai"], [288.65, "suresh"], [294.8, "durai"]], tighten=True, cid="payasam", j=0.3)
cut("p2", 0.0, 36.1, [[0.0, "wide"], [11.75, "suresh"], [23.9, "left"], [31.15, "durai"]], tighten=True, cid="kunafa")

# ======================= THE FOOD COMA =======================
cut("p2", 73.9, 136.4, [[73.9, "wide"], [75.5, "right"], [82.9, "right", "push", "prathap"], [97.8, "left"], [105.0, "wide"], [116.25, "thamarai"],
                        [121.6, "durai"], [128.0, "wide"]], tighten=True, cid="sleep", j=0.4)
g("chapter", {"clip": "sleep", "t": 0.3}, 3.0, n="05", title="The Food Coma")
cut("p2", 136.4, 174.3, [[136.4, "durai"], [140.0, "left"], [150.0, "wide"], [163.05, "suresh"], [171.7, "wide"]], tighten=True, cid="lists", fade_out=0.45)

# ======================= ENDING =======================
cut("l2", 0.0, 20.75, [[0.0, "wide"], [6.8, "durai"], [13.05, "right"], [16.95, "durai"]], tighten=True, cid="kt", j=0.4)
g("punch", {"clip": "kt", "t": 15.9}, 2.8, lead="Durai feeds us, chats AND...", text="GIVES KT TOO?! 💻", y=150, size=80)  # punch 5
cut("l2", 45.0, 61.8, [[45.0, "durai"], [53.05, "durai", "push", "center"]], tighten=True, cid="admit", j=0.3)
g("counter", {"clip": "admit", "t": 10.0}, 4.5, label="Men's Day talk", **{"from": "0%", "to": "0% 💀", "tickAt": 30})

# ======================= BLOOPERS (outtakes never used in either part; before the Part 2 teaser) =======================
bloopers_open("bloop1")
blooper("k4", 89.0, 102.5, "b1_take1", lines=[("", "Even Sathish is here..."), ("Durai", "Hi guys, this is our team...")], stamp=(9.0, "TAKE 1 ❌"))
blooper("p1", 101.9, 115.9, "b1_dark", lines=[("", "Hey, look at this..."), ("", "It looks so dark on camera!"),
                                              ("", "They won't give us a copyright strike, right?"),
                                              ("Durai", "Only food reviews get copyright trouble — we're just eating and chatting!")])
blooper("l2", 61.8, 83.3, "b1_blame", cams=[[61.8, "wide"], [72.0, "left"]],
        lines=[("Suresh", "Let's ask him a question to make him talk..."), ("Suresh", "and if he doesn't, we'll blame him! That's how he flipped it!"),
               ("Arul", "I don't have bad intentions like that..."), ("Durai", "Look — if Sruthi leans out a bit, we'll see Madam's pose!"),
               ("Durai", "Because of you, she's been hiding this whole time!")])

card(1.4, "next_card")
g("later", {"clip": "next_card", "t": 0}, 1.4, text="IN PART 2...", bg="#1F5E2A")
s(f"{WHOOSH}/Main Swoosh2.wav", {"clip": "next_card", "t": 0}, -16)  # effect 4 of 4
cut("p3", 170.0, 174.3, [[170.0, "durai"]], cid="tease_q", fade_out=0.2)  # ends on the question; Part 2 answers it
cut("l2", 159.5, 163.2, [[159.5, "left"]], cid="tease_canada", fade_out=0.4)
cut("p2", 40.0, 55.0, [[40.0, "wide", "push", "center"]], cid="endscreen", mute=True)
g("end", {"clip": "endscreen", "t": 0}, 15.0, title="WATCH PART 2", left="Part 2 ▶", right="Subscribe")

# ======================= SUBTITLES =======================
block("l2", 20.9, 32.55, [("Durai", "Yesterday I called Akka and said,"), ("Durai", "\"Today we'll definitely talk about Men's Day — a gripping conversation.\"")])
block("l2", 32.9, 37.2, [("Durai", "The moment Erode Amman Mess hit the table, I knew none of them would talk!")])
block("l2", 37.45, 44.85, [("Durai", "Sure enough, the second Erode Amman Mess arrived..."), ("Durai", "four minutes of pure silence!")])
block("p1", 131.7, 137.2, [("Suresh", "...I'm claiming my right: just GTA 6 and a PS5!")])
block("p1", 0.0, 6.2, [("Durai", "...Thamarai, Arul Akka, and two more are coming."), ("Durai", "So this is our team.")])
block("p1", 6.8, 37.15, [("Durai", "This is our first Koottanchoru series."), ("Durai", "Today is Suresh Bro's last week in this office."),
                         ("Durai", "And right on our first video, he's giving us a huge treat to say bye-bye!"),
                         ("Durai", "So join us and enjoy what we eat and the stories we chat about."), ("Durai", "Let's get into the video!")])
block("p1", 41.3, 50.0, [("Durai", "Okay, shall we see today's dishes? Let's start!")])
block("p1", 50.55, 85.7, [("Durai", "So Suresh Bro is giving us a massive treat today."), ("Durai", "We have Erode Amman Mess, Nakshatra, and this is... what's it called?"),
                          ("", "Boba Bhai — Korean food."), ("Durai", "Boba Bhai Korean food. That's what we're eating today."),
                          ("", "I didn't order mine — Durai ordered it."),
                          ("Durai", "We always eat biryani and parotta, so let's explore a bit of Korean culture...")])
block("p1", 85.85, 96.7, [("Everyone", "Wow! It looks so good!"), ("", "Akka, let's move these to the side."),
                          ("", "It's awesome! I'd have chipped in too..."), ("", "The smell is so rich!")])
block("p1", 115.9, 126.0, [("Durai", "Okay, Men's Day is coming in four days."), ("Durai", "What are the three women going to do for us?")])
block("p1", 126.0, 137.5, [("Suresh", "I don't need anything big, okay?"), ("Suresh", "I'll be here till Men's Day, so I'm claiming my right..."),
                           ("Suresh", "Just GTA 6 and a PS5!")])
block("p1", 137.5, 152.8, [("Everyone", "GT-what? Can you eat GTA 6?!"), ("Everyone", "Give him a Rs 20 chips packet, buttermilk and an Amul chocolate!")])
block("p1", 153.15, 170.0, [("Durai", "Look, everything is being recorded."), ("Durai", "If I upload this as-is... are we guys going to be that petty?"),
                            ("", "Why, didn't you celebrate Women's Day for us?")])
block("p1", 170.3, 195.0, [("", "I never said we wouldn't celebrate..."), ("", "Do you even know why Men's Day is celebrated?"),
                           ("Suresh", "You forgot! November 19th is Men's Day!"), ("", "Leave that — first tell us why it's celebrated."),
                           ("Suresh", "For the same reasons Women's Day is celebrated!")])
block("p1", 197.05, 236.0, [("Durai", "I haven't given you any treat yet..."), ("Prathap", "Listen: in the US, Thomas Oaster started it on February 7th,"),
                            ("Prathap", "asking why there can't be a Men's Day if there's a Women's Day."), ("Prathap", "Then in 1999, Dr. Jerome proposed November 19th."),
                            ("", "No, I just can't pronounce his name!"), ("Everyone", "Stop talking to yourself... that's the same excuse every time!")])
block("p1", 236.0, 262.9, [("Everyone", "How is it? You're eating exactly what we're eating..."), ("Everyone", "Full just by looking at it!"),
                           ("Durai", "I said it looks fulfilling — not that I'm full!"), ("Durai", "You only get full after eating."),
                           ("", "Hey Sruthi, isn't there chicken?"), ("", "Here it is!")])
block("p1", 275.5, 300.0, [("", "Want some payasam?"), ("", "Payasam?! Why mention it now? I want payasam!"),
                           ("Suresh", "Only whoever finishes the pickle packet gets curd and payasam!"), ("Durai", "Wait, long ago, that Bread Halwa war ended...")])
block("p2", 0.0, 36.1, [("Everyone", "Starting another war over sweets now?"), ("", "Bro, I'd forgotten — why remind me?"), ("Durai", "Yeah, that war only just ended."),
                        ("", "Super stressful? No — super awesome!"), ("Suresh", "You think it was the Bread Halwa war... it was the Kunafa war!"),
                        ("", "Sorry, yes — the Kunafa war!"), ("Suresh", "Hearing 'bread halwa' reminded me — I need to buy some on the way home."),
                        ("Durai", "Suresh Bro is hosting a separate treat at home!")])
block("p2", 73.9, 136.4, [("Prathap", "Bro, honestly — remember the day we had your treat?"), ("Prathap", "The way I slept that day..."),
                          ("Everyone", "Don't know what they mixed in it — knocked out for two days!"), ("Prathap", "I went home around 8 PM and fell asleep..."),
                          ("Prathap", "Woke up only at 9:30 the next morning — when someone called about a meeting!"), ("", "I was asleep by 8:15..."),
                          ("", "I called Akka four times!"), ("", "Karthik was sitting there waiting — neither Akka nor he was anywhere!"),
                          ("", "And he came and started talking right away..."), ("", "We were just making a list of everything we wanted to eat!")])
block("p2", 136.4, 174.3, [("Durai", "Making a list means setting someone up!"), ("", "I made a separate list for Nithya, and another for Karthik."),
                           ("Everyone", "Eating this much and still saying you didn't eat?!"),
                           ("", "Swimming, flying, hopping... they even had duck and rabbit — we didn't eat those!"),
                           ("Durai", "We never even go to places like that."), ("Suresh", "If we call them, they'll come..."),
                           ("Suresh", "Half the food gets digested just calling them over!")])
block("l2", 0.0, 20.75, [("", "After a while, I think I'll be lying down over there!"), ("Durai", "Sruthi will be lying somewhere under this..."),
                         ("Durai", "Sathish in one corner, Suresh Bro..."), ("Prathap", "No — Arul and I will sit at our systems and sleep sitting upright!"),
                         ("Durai", "They'll be nodding off..."), ("Durai", "\"Durai fed us, chatted — and gave us KT too!\"")])
block("l2", 45.0, 61.8, [("Durai", "I kept waiting for them to talk..."), ("Durai", "And at the very first question, I forgot what to say!"),
                         ("Durai", "Just remembering what I'd planned was a big deal."),
                         ("Durai", "And when asked \"Why is Men's Day celebrated?\"... he didn't even know himself!")])
block("p3", 170.0, 174.3, [("Durai", "Wait, wait — tell me the name of that bird character!")])
block("l2", 159.5, 163.2, [("Thamarai", "When you're talking to your mom, I'm going to yell...")])

# ======================= MUSIC (by mood; the user asked for more and louder comic music, so it now runs under most
# of the part, ducking less in the jokes; quiet only where a line needs to be heard clean) =======================
music += [
    {"file": f"{MUS}/Sneaky Snitch.mp3", "from": 0, "start": {"clip": "open_plan", "t": 0}, "end": {"clip": "sting", "t": 0}, "rel": -18, "duck": 0.45},
    {"file": f"{MUS}/Monkeys Spinning Monkeys.mp3", "from": 4.0, "start": {"clip": "intro", "t": 0.3}, "end": {"clip": "bridge", "t": 2.2}, "rel": -20, "duck": 0.5},
    # the Men's Day debate: a light comic bounce under the teasing
    {"file": f"{MUS}/Quirky Dog.mp3", "from": 0, "start": {"clip": "mensday", "t": 0}, "end": {"clip": "origin", "t": 0.5}, "rel": -23, "duck": 0.55},
    # Prathap's history lesson nobody asked for: quirky
    {"file": f"{MUS}/Wallpaper.mp3", "from": 0, "start": {"clip": "origin", "t": 0}, "end": {"clip": "full", "t": 0.5}, "rel": -23, "duck": 0.55},
    {"file": f"{MUS}/Fluffing a Duck.mp3", "from": 0, "start": {"clip": "full", "t": 0}, "end": {"clip": "kunafa", "t": 28}, "rel": -20, "duck": 0.5},
    {"file": f"{MUS}/Local Forecast - Elevator.mp3", "from": 0, "start": {"clip": "sleep", "t": 0}, "end": {"clip": "lists", "t": 18}, "rel": -21, "duck": 0.5},
    # the list-making and the KT joke: light and bouncy to the end of the story
    {"file": f"{MUS}/Merry Go.mp3", "from": 0, "start": {"clip": "lists", "t": 17}, "end": {"clip": "bloop1", "t": 0.5}, "rel": -22, "duck": 0.5},
    {"file": f"{MUS}/Run Amok.mp3", "from": 0, "start": {"clip": "bloop1", "t": 0.3}, "end": {"clip": "next_card", "t": 0.2}, "rel": -20, "duck": 0.5},
    {"file": f"{MUS}/Sneaky Snitch.mp3", "from": 40, "start": {"clip": "next_card", "t": 0}, "end": {"clip": "endscreen", "t": 0.5}, "rel": -16, "duck": 0.45},
    {"file": f"{MUS}/Monkeys Spinning Monkeys.mp3", "from": 60, "start": {"clip": "endscreen", "t": 0}, "end": {"clip": "endscreen", "t": 15}, "rel": -6},
]

# ======================= FUN LAYER (the user asked for more fun elements and sounds): reactions, meme stamps and comic
# sounds on the lines that get laughs; a whoosh on every chapter card =======================
for ch in ("intro2", "menu", "mensday", "full", "sleep"):
    s(f"{MH}/Swoosh/Swoosh 01 - 03.wav", {"clip": ch, "t": 0.2}, -22)
# punch 4 lands just after Durai says "fulfilling" (it showed a second after his line ended)
from lunchlib import gfx
for _g in gfx:
    if _g["at"] == "FULFILL_AT":
        _g["at"] = said("looks fulfilling", "start", 1.0)

s(f"{ANIME}/Anime wow sound effect.mp3", said("It looks so good", "start"), -22)
g("float", said("It looks so good"), 2.6, text="😍🤤", n=7, side="right")
laugh("Can you eat GTA 6", "🤣", fx=f"{ANIME}/Stupid Gag 01.mp3")
g("stamp", said("Amul chocolate", "end", -0.6), 2.6, text="₹20 GIFT 💸", sub="Happy Men's Day!", y=200, tilt=-5)
s(f"{MH}/Clink/Coins Shake Clinking 01.wav", said("Amul chocolate", "end", -0.6), -20)
g("stamp", said("celebrate Women's Day for us", "end", -0.3), 2.4, text="COUNTER-ATTACK ⚔️", y=200, size=104, tilt=4)
s(f"{ANIME}/Dark Gleam.mp3", said("celebrate Women's Day for us", "end", -0.3), -20)
laugh("same reasons Women's Day", "😂", lift=3)
laugh("can't pronounce his name", "😅", fx=f"{ANIME}/Awkward Spring Pluck.mp3")
s(f"{ANIME}/Funny Bonk.mp3", ["p1", 251.0], -21)  # lands with the FULFILLING punch
g("stamp", said("I want payasam", "end", -0.4), 2.4, text="PAYASAM ALERT 🚨", y=200, size=104, tilt=-4)
s(f"{ANIME}/Surprise Pop.mp3", said("I want payasam", "end", -0.4), -20)
g("stamp", said("finishes the pickle packet", "end", -0.3), 2.4, text="*CONDITIONS APPLY", y=200, size=96, tilt=3, color="white")
s(f"{ANIME}/Critical Point.mp3", said("finishes the pickle packet", "end", -0.3), -21)
g("stamp", said("it was the Kunafa war", "end", -0.2), 2.6, text="THE KUNAFA WAR ⚔️", y=200, tilt=-5)
s(f"{SFX}/4 SFX/cinematic-hits-2025-02-19-18-27-16-utc/Cinematic Hit 3.mp3", said("it was the Kunafa war", "end", -0.2), -20)
laugh("separate treat at home", "😂")
g("stamp", said("knocked out for two days", "end", -0.2), 2.6, text="KNOCKED OUT 😴", y=200, tilt=-4)
s(f"{ANIME}/Funny Fall.mp3", said("knocked out for two days", "end", -0.2), -20)
s(f"{ANIME}/Cuckoo Moment.mp3", said("Woke up only at 9:30", "end", -0.3), -21)
g("float", said("Woke up only at 9:30", "end", -0.3), 2.6, text="😴💤", n=6, side="left")
s(f"{ANIME}/Comical Duck Quack.mp3", said("Swimming, flying, hopping", "end", -0.3), -19)
g("float", said("Swimming, flying, hopping", "end", -0.3), 2.8, text="🦆🐇", n=7, side="right")
laugh("Half the food gets digested", "🤣", fx=f"{ANIME}/Stupid Gag 02.mp3")
laugh("gave us KT too", "😂", lift=2)
s(f"{ANIME}/Big Disappointment.mp3", said("didn't even know himself", "end", -0.2), -21)

finish("lunch_p1", "stories/lunch-v1/part1.json", "4_previews/lunch-v1/koottanchoru-ep1-part1.mp4",
       # gentle film look: soft S-curve with lifted blacks, warm skin, slightly cool shadows; never darker than the footage
       grade="eq=contrast=1.04:saturation=1.12:gamma=1.04,curves=m='0/0.03 0.25/0.25 0.5/0.52 0.75/0.78 1/0.98',"
             "colorbalance=rs=-0.02:bs=0.03:rm=0.03:bm=-0.02:rh=0.02:bh=-0.02,unsharp=5:5:0.4:5:5:0")
