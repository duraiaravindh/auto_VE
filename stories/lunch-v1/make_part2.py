"""Builds stories/lunch-v1/part2.json (the edit for engine/longform.py): Koottanchoru Ep 1, Part 2
"Random Talks, Real Memories".

Run from the AI Video Editor folder:  python stories/lunch-v1/make_part2.py
Follows plan version 3's Part 2 (four movements: random talks -> little things about ourselves -> a shared memory ->
time's up), with the user's later asks on top: more fun elements, and music wherever it helps, chosen by the mood of
each scene (comic, sneaky, warm, nostalgic, sad, happy). 2026-11-24: louder, less-ducked comic music, many more
comic sounds, reactions and meme stamps, and a bloopers segment before the end screen. The hearse joke stays (the user kept it). Religious jokes are
cut except "Sadayu". No sparkle overlays, no on-screen sound-effect labels, no freeze-frames of a talking head.
"""
import sys

sys.path.insert(0, "stories/lunch-v1")
from lunchlib import (bloopers_open, blooper, ANIME, INTRO, MH, MUS, SFX, WHOOSH, block, card, clips, cut, finish, g, lapse, laugh, music, s, said)

# measured moments (source seconds; see the notes where they were found)
T_SAD = 176.0      # p3: Durai's "SADAYU!" (Whisper on 8 s windows: "Jatayu!" 174.2-176.0, "Sadayu!" 176.0-176.7)
T_Q = 168.4        # p3: Durai starts asking for the bird character's name
T_TAIL = 178.6     # p3: "first thing in the morning he says Sadayu" starts (178.7)
T_MIC = 186.0      # p3: "Oh no, it got picked up on the mic!" (186.1)
REL = (188.98, 201.05)  # p3: the "religious issue" sentence, the Rama line and unclear crosstalk, cut out of the mic scene
T_37 = 84.0        # p3: Suresh's "37!" correction
T_EDITOR = 173.5   # l2: Durai points at the editor ("the guy at the side with glasses" 170.4-175.1, "this editor guy is the reason" 175.1-179.5)
T_55 = 97.0        # p4: Thamarai's "55 minutes!" (97.0-98.2, after "One hour already?" 93.8-96.5)

# ======================= OPENING: the answer to Part 1's teaser =======================
cut("p3", T_Q, T_TAIL, [[T_Q, "durai"], [174.3, "center"], [T_SAD - 0.15, "z_durai"], [T_SAD + 1.4, "wide"]], cid="hook", fade_out=0.3)
s(f"{MH}/Boom/Soft/Soft Cinematic Boom 03.wav", {"clip": "hook", "t": T_SAD - 0.15 - T_Q}, -20)  # the snap zoom lands
lapse("p3", T_SAD - 0.1, T_SAD + 1.3, "z_durai", 0.5, "replay")  # one labelled slow-motion replay of the shout
g("replay", {"clip": "replay", "t": 0}, 3.0, text="REPLAY", speed="0.5x")
clips.append({"id": "sting", "insert": INTRO, "dur": 10.0, "rel": -2})

# ======================= MOVEMENT 1: RANDOM TALKS =======================
# body condition / ice water / the black van (kept bare: no punch text, no effect on the line itself)
cut("p2", 246.7, 273.75, [[246.7, "wide"], [251.5, "sruthi"], [256.0, "wide"], [262.0, "suresh"], [267.5, "suresh", "push", "z_suresh"], [270.6, "wide"]],
    tighten=True, cid="body", j=0.3)
g("chapter", {"clip": "body", "t": 0.3}, 3.0, n="01", title="After Lunch")
# the team, labelled over the second wide (positions from the output frame at 0:33.4; the phone drifts, so it stays short;
# Sathish is out of shot here and is named on the editor card)
g("labels", ["p2", 256.4], 1.9, people=[{"name": "Sruthi", "x": 195, "y": 215}, {"name": "Arul Akka", "x": 585, "y": 325},
                                        {"name": "Durai", "x": 960, "y": 305}, {"name": "Suresh Bro", "x": 1230, "y": 280},
                                        {"name": "Prathap", "x": 1545, "y": 250}])

# IPL retention confusion, then "we're speaking Korean", then Durai explains the 37-run over
cut("p2", 274.8, 300.0, [[274.8, "prathap"], [279.0, "durai"], [283.5, "left"], [287.0, "prathap"], [291.0, "suresh"], [295.5, "wide"]],
    tighten=True, cid="ipl", j=0.3)
g("chapter", {"clip": "ipl", "t": 0.3}, 3.0, n="02", title="IPL Confusion")
g("counter", {"clip": "ipl", "t": 3.4}, 3.4, label="Topics changed", **{"from": "1", "to": "2", "tickAt": 22})
g("punch", ["p2", 287.4], 2.6, lead="Harshal or Axar?", text="NOBODY KNOWS 🤔", y=150, size=78, tilt=1.5)
s(f"{ANIME}/Comical Question Mark.mp3", ["p2", 287.4], -22)
cut("p3", 41.8, 109.95, [[41.8, "sruthi"], [45.0, "prathap"], [47.2, "wide"], [57.6, "sruthi"], [65.9, "durai"], [T_37 - 0.1, "z_suresh"],
                         [T_37 + 1.4, "durai"], [92.0, "thamarai"], [97.0, "durai"], [104.0, "wide"]], tighten=True, cid="cricket")
g("punch", ["p3", 46.6], 2.4, lead="Prathap:", text="WE'RE SPEAKING KOREAN 🇰🇷", y=150, size=72, tilt=-1.5)
s(f"{WHOOSH}/fast woosh 2.mp3", ["p3", T_37 - 0.12], -24)  # the snap zoom to Suresh's "37!"
g("fact", ["p3", T_37 + 1.0], 6.5, head="IPL 2021 · CSK vs RCB", lines=["37 runs in one over", "Jadeja vs Harshal Patel (incl. a no-ball)",
                                                                       "Harshal still won that season's Purple Cap"])

# ======================= MOVEMENT 2: LITTLE THINGS ABOUT OURSELVES =======================
cut("p3", 123.15, T_Q, [[123.15, "thamarai"], [128.0, "sruthi"], [135.1, "suresh"], [146.1, "wide"], [149.4, "sruthi"], [157.0, "wide"]],
    tighten=True, cid="ramayana", j=0.3, fade_out=0.35)
g("chapter", {"clip": "ramayana", "t": 0.3}, 3.0, n="03", title="Movie Plans")
g("tag", {"clip": "ramayana", "t": 0.6}, 3.2, name="Thamarai")
g("counter", ["p3", 146.5], 3.4, label="Topics changed", **{"from": "3", "to": "4", "tickAt": 22})
cut("p3", T_TAIL, T_MIC, [[T_TAIL, "durai"], [182.5, "wide"]], cid="sadayu_tail", fade_in=0.25)  # the callback, after the build-up
cut("p3", T_MIC, REL[0], [[T_MIC, "sruthi"]], cid="mic", fade_out=0.06)
cut("p3", REL[1], 227.45, [[REL[1], "durai"], [209.0, "left"], [219.0, "suresh"], [223.5, "wide"]], cid="mic2", fade_in=0.06)
g("punch", {"clip": "mic", "t": 0.6}, 2.4, lead="Sruthi:", text="IT GOT PICKED UP ON THE MIC 🎙️", y=150, size=70, tilt=1.5)

cut("p3", 227.45, 300.0, [[227.45, "durai"], [236.0, "thamarai"], [246.0, "wide"], [251.0, "sruthi"], [262.0, "thamarai"], [272.0, "wide"],
                          [281.0, "durai"], [290.0, "thamarai"]], tighten=True, cid="family")
g("chapter", {"clip": "family", "t": 0.3}, 3.0, n="04", title="Our Families Watched It")
cut("p4", 0.0, 68.0, [[0.0, "prathap"], [4.5, "thamarai"], [10.0, "wide"], [15.0, "durai"], [24.0, "wide"], [31.0, "durai"], [40.6, "wide"],
                      [50.5, "durai"], [56.0, "left"], [62.5, "durai"]], tighten=True, cid="mom")
# Part 1's running gag comes back: Durai admits he came to talk about Men's Day
g("counter", ["p4", 59.0], 4.5, label="Men's Day talk", **{"from": "0%", "to": "STILL 0% 💀", "tickAt": 40})
s(f"{ANIME}/Wimpy Trumpet.mp3", ["p4", 60.4], -23)

# the editor gets the blame, then theatre or Hotstar
cut("l2", 153.2, 190.3, [[153.2, "wide"], [157.0, "left"], [163.5, "wide"], [T_EDITOR - 1.0, "durai"], [T_EDITOR + 2.0, "right"], [182.0, "wide"]],
    tighten=True, cid="canada", j=0.3)
g("chapter", {"clip": "canada", "t": 0.3}, 3.0, n="05", title="The Editor Gets the Blame")
g("char", ["l2", T_EDITOR + 2.2], 3.6, tag="MEET", name="THE EDITOR", title="Sathish · reason for the delay", side="right")
s(f"{ANIME}/Cartoony Point.mp3", ["l2", T_EDITOR + 2.2], -22)
cut("l2", 205.75, 242.0, [[205.75, "center"], [212.0, "left"], [220.0, "wide"], [228.0, "arul"], [234.0, "center"], [238.0, "wide"]], tighten=True, cid="theatre")
g("counter", {"clip": "theatre", "t": 1.0}, 3.4, label="Topics changed", **{"from": "6", "to": "7", "tickAt": 22})
g("punch", ["l2", 224.0], 2.8, lead="Thamarai's theory:", text="A VIDEO-CALL MOVIE DATE 📱", y=150, size=70, tilt=-1.5)

# ======================= MOVEMENT 3: A SHARED MEMORY =======================
cut("l2", 283.15, 336.1, [[283.15, "durai"], [300.0, "center"], [309.0, "durai"]], tighten=True, cid="kamba", j=0.4)
g("chapter", {"clip": "kamba", "t": 0.3}, 3.0, n="06", title="A School Memory")

# ======================= MOVEMENT 4: TIME'S UP =======================
cut("l2", 105.5, 152.35, [[105.5, "wide"], [112.0, "durai"], [120.0, "wide"], [128.0, "durai"], [136.0, "wide"], [145.0, "durai"]], tighten=True,
    cid="bye", j=0.4)
g("chapter", {"clip": "bye", "t": 0.3}, 3.0, n="07", title="Time's Up")
cut("p4", 68.0, 98.7, [[68.0, "thamarai"], [74.0, "wide"], [85.65, "durai"], [T_55 - 0.6, "thamarai"]], tighten=True, cid="clock", fade_out=0.4)
g("punch", ["p4", T_55 + 0.3], 2.6, text="55 MINUTES?! ⏰", y=150, size=90, tilt=2)
s(f"{ANIME}/Cuckoo Clock (3 times).mp3", ["p4", T_55 + 0.4], -24)
# the farewell line was filmed before the food arrived: a beat of room sound, the tag, then the line, held
cut("p4", 99.5, 106.1, [[99.5, "durai"]], cid="farewell", fade_in=0.4)
g("note", {"clip": "farewell", "t": 0.0}, 2.6, text="Earlier that day...")
cut("p4", 106.45, 147.0, [[106.45, "wide"], [112.0, "durai"], [120.0, "left"], [127.0, "wide"], [133.0, "suresh"], [139.0, "durai"]], tighten=True,
    cid="retake", fade_out=0.6)
# ======================= BLOOPERS (outtakes never used in either part; before the end screen) =======================
bloopers_open("bloop2")
blooper("k4", 0.0, 9.3, "b2_setup", stamp=(3.2, "WHO'S THE CAMERAMAN? 🎥"))
blooper("p2", 50.1, 73.9, "b2_walk", cams=[[50.1, "wide"], [60.0, "durai"]],
        lines=[("Arul", "They gave a small piece this time... Who's eating the egg?"),
               ("Durai", "Let's set all this aside and go out for a 10-minute walk!")], stamp=(18.0, "THE WALK NEVER HAPPENED 🚶"))
blooper("l2", 190.3, 198.0, "b2_diwali", lines=[("Durai", "Sathish, somehow get this done fast..."), ("Durai", "Hey, just pretend we didn't even celebrate Diwali!")])
cut("k4", 62.0, 77.0, [[62.0, "wide", "push", "center"]], cid="endscreen", mute=True)
g("end", {"clip": "endscreen", "t": 0}, 15.0, title="KOOTTANCHORU · EP 01", left="◀ Watch Part 1", right="Subscribe")

# ======================= MUSIC (by mood; ducked under speech, never above the laughter) =======================
music += [
    # dark-comic body talk: sneaky pizzicato
    {"file": f"{MUS}/Investigations.mp3", "from": 0, "start": {"clip": "body", "t": 0}, "end": {"clip": "ipl", "t": 0.5}, "rel": -22, "duck": 0.5},
    # IPL / Korean / cricket confusion: busy comic polka, out before the fact card
    {"file": f"{MUS}/Pixel Peeker Polka - faster.mp3", "from": 0, "start": {"clip": "ipl", "t": 0}, "end": ["p3", 80.0], "rel": -21, "duck": 0.5},
    # light again after the cricket
    {"file": f"{MUS}/Carefree.mp3", "from": 10, "start": ["p3", 92.0], "end": {"clip": "ramayana", "t": 2.0}, "rel": -22, "duck": 0.5},
    # teasing about watching alone: sneaky, out before the "Ramayana forgotten" punch and the Sadayu tail
    {"file": f"{MUS}/Sneaky Snitch.mp3", "from": 20, "start": {"clip": "ramayana", "t": 0}, "end": ["p3", 158.0], "rel": -21, "duck": 0.5},
    # caught on the mic: "uh-oh" spy groove
    {"file": f"{MUS}/Hidden Agenda.mp3", "from": 0, "start": {"clip": "mic", "t": 0}, "end": {"clip": "family", "t": 0.5}, "rel": -21, "duck": 0.5},
    # families watching the last video: warm and happy
    {"file": f"{MUS}/Wholesome.mp3", "from": 0, "start": {"clip": "family", "t": 0}, "end": ["p4", 4.0], "rel": -22, "duck": 0.5},
    # mom teasing: playful
    {"file": f"{MUS}/Fluffing a Duck.mp3", "from": 0, "start": ["p4", 3.0], "end": ["p4", 50.0], "rel": -20, "duck": 0.5},
    # the editor and the Canada teasing: cheeky slapstick
    {"file": f"{MUS}/Scheming Weasel faster.mp3", "from": 0, "start": {"clip": "canada", "t": 0}, "end": {"clip": "kamba", "t": 0.8}, "rel": -22, "duck": 0.5},
    # the school memory: soft and nostalgic
    {"file": f"{MUS}/Dreamer.mp3", "from": 0, "start": {"clip": "kamba", "t": 0}, "end": {"clip": "bye", "t": 0.8}, "rel": -26, "fade_in": 2.0, "fade_out": 2.0},
    # the group's own goodbye: happy, out on "Bye!"
    {"file": f"{MUS}/Life of Riley.mp3", "from": 0, "start": ["l2", 116.0], "end": ["l2", 141.0], "rel": -20, "duck": 0.5, "fade_out": 2.0},
    # the farewell line: gentle, sad piano that carries a little into the retake and then gives way to the laughter
    {"file": f"{MUS}/Gymnopedie No 1.mp3", "from": 0, "start": {"clip": "farewell", "t": 0}, "end": {"clip": "retake", "t": 6.0}, "rel": -22,
     "fade_in": 1.5, "fade_out": 3.0},
    # the retake chaos and the end screen: the series' friendly theme
    {"file": f"{MUS}/Monkeys Spinning Monkeys.mp3", "from": 0, "start": {"clip": "retake", "t": 5.0}, "end": {"clip": "bloop2", "t": 0.5}, "rel": -20,
     "duck": 0.5, "fade_in": 2.5, "fade_out": 0.8},
    {"file": f"{MUS}/Run Amok.mp3", "from": 0, "start": {"clip": "bloop2", "t": 0.3}, "end": {"clip": "endscreen", "t": 0.4}, "rel": -20, "duck": 0.5},
    # the end screen: the theme comes up clearly (it was too quiet)
    {"file": f"{MUS}/Monkeys Spinning Monkeys.mp3", "from": 60, "start": {"clip": "endscreen", "t": 0}, "end": {"clip": "endscreen", "t": 15.0}, "rel": -6,
     "fade_in": 0.6, "fade_out": 2.5},
    # mom teasing to the editor scene: keeps the comic energy going between the Fluffing a Duck cue and the editor
    {"file": f"{MUS}/Spazzmatica Polka.mp3", "from": 0, "start": ["p4", 49.0], "end": {"clip": "canada", "t": 0.5}, "rel": -23, "duck": 0.55},

]
s(f"{WHOOSH}/Main Swoosh2.wav", {"clip": "endscreen", "t": 0}, -18)

# ======================= SUBTITLES (English, from the transcript; plain, no names) =======================
block("p3", T_Q, T_TAIL, [("Durai", "Wait, wait — tell me the name of that bird character!"), ("Everyone", "Jatayu!"), ("Durai", "SADAYU!")])
block("p2", 246.7, 273.75, [("Sruthi", "Hey, how's your body condition? No ice water at all."), ("Everyone", "Who's talking about body condition?!"),
                            ("Everyone", "Ice-water training isn't good these days anyway."),
                            ("Suresh", "Basically: no chance of surviving the hospital —"), ("Suresh", "straight away, make way for the black van!")])
block("p2", 274.8, 300.0, [("Prathap", "Today is IPL retention day too!"), ("Durai", "We don't even know if Thalaivan will be there or not..."),
                           ("Arul", "They retained Harshal Patel!"), ("Prathap", "Huh? Harshal Patel? Wasn't it Axar Patel?"), ("Arul", "Axar Patel is DC!"),
                           ("Suresh", "He went from DC to Gujarat... or SRH?"), ("Durai", "Wherever — not Axar, Harshal Patel!"), ("Suresh", "Oh, Harshal, okay...")])
block("p3", 41.8, 65.8, [("Sruthi", "I don't understand... they're speaking a foreign language!"), ("Prathap", "No, we're just speaking Korean here, that's all!"),
                         ("Thamarai", "But Sathish, it just slips out for me..."), ("Suresh", "If Harshal Patel ever peaked, it peaked right there!"),
                         ("Sruthi", "Tell us what you're talking about!"), ("Durai", "Hey, they're talking about a bowler.")])
block("p3", 65.8, 109.95, [("Durai", "He bowls well. He was once the highest wicket-taker in the IPL."),
                           ("Durai", "When CSK played RCB, Jadeja hammered him for 35 runs..."), ("Suresh", "37!"),
                           ("Durai", "37, sorry. So in that tournament he was in peak form."), ("Durai", "Now he's moved from one team to another — he got traded."),
                           ("Thamarai", "Do you know what 'traded' means? Another IPL team picked him up!"),
                           ("Durai", "That's literally what we just said!"), ("Prathap", "Did he go to GT now?"),
                           ("Durai", "Why did GT buy him... good team though. Ashish Nehra!")])
block("p3", 123.15, T_Q, [("Thamarai", "I'm telling you, he wants to watch the Ramayana movie alone!"), ("Sruthi", "Gotta watch it alone, only then..."),
                            ("Suresh", "Wait, did anyone see the Instagram story he posted yesterday?"), ("Everyone", "I liked it! I saw it on Instagram..."),
                            ("Suresh", "Okay, come on, let's drink... What did Sathish do?"),
                            ("Sruthi", "Even the Ramayana would be forgotten if someone watched it with you!")])
block("p3", T_TAIL, T_MIC, [("Durai", "First thing in the morning he says \"Sadayu\"...")])
block("p3", T_MIC, REL[0], [("Sruthi", "Oh no, it got picked up on the mic!"), ("Sruthi", "How are we going to cut this?!")])
block("p3", REL[1], 227.45, [("Durai", "If you talk too much, in editing I'll..."), ("Arul", "You already put out the Diwali one — when will this footage come out?"),
                             ("Suresh", "We'll launch it for Diwali or Pongal!")])
block("p3", 227.45, 300.0, [("Durai", "Seeing Sathish's creativity, I put in the Rajini meme myself! \"Beautiful!\""),
                            ("Durai", "I thought, \"Sathish did next-level work in that edit!\""),
                            ("Thamarai", "Everyone at my house was so happy!"), ("Thamarai", "I even played it on the TV at home."), ("Everyone", "You played it on TV?!"),
                            ("Sruthi", "My dad saw Madhi Bro saying \"Hey Thame!\" and laughed so hard!"),
                            ("Sruthi", "He asked, \"Why are they calling out 'Thame'?\""), ("Durai", "She's the culprit! She must have shown it to them!"),
                            ("Thamarai", "No, he only asked that Ramayana question just now...")])
block("p4", 0.0, 40.6, [("Prathap", "With that same thought, my mom was expecting..."),
                        ("Thamarai", "His mom got scared — looks like they need to get him married soon!"),
                        ("Durai", "\"Did my son go to work and lose his heart to someone?!\""),
                        ("Everyone", "What is he even going to watch alone? He'll just watch it at home!"),
                        ("Durai", "Sathish's house is super quiet, so whatever he says, his mom overhears it!")])
block("p4", 40.6, 68.0, [("Everyone", "There's no more payasam!"), ("Prathap", "We're doing an ice cream review next!"),
                         ("Durai", "Actually, I came here thinking we'd talk a bit about Men's Day..."),
                         ("Arul", "He himself doesn't know about Men's Day, so we stopped talking about it!"),
                         ("Durai", "It's not like that at all — just seeing the food made us...")])
block("l2", 153.2, 190.3, [("Durai", "Akka, the food and the boys' meeting are all done!"),
                           ("Thamarai", "When you're talking to your mom, I'm going to yell, \"Hey, how's your girlfriend in Canada?!\""),
                           ("Durai", "Wait — an important note: we have no idea how many months later this video will come out."),
                           ("Durai", "See that guy with glasses? Prathap, turn the camera to him!"),
                           ("Durai", "This editor guy is the reason for the delay — look at him!"),
                           ("Suresh", "I think he'll move to his next company before they release this!")])
block("l2", 205.75, 242.0, [("Suresh", "But the Lakshmanan character is super..."), ("Thamarai", "Did you watch it?"),
                            ("Suresh", "What? Dare to go watch it in the theatre!"), ("Thamarai", "\"She's in Canada, she can't come — I'll watch it alone on Hotstar!\""),
                            ("Prathap", "Go watch it in the theatre, man — Hotstar is nothing compared to that..."),
                            ("Thamarai", "Silly, his girlfriend is in Canada — they'll video call and watch it together!"),
                            ("Arul", "That's why since yesterday he's been saying \"I have to watch it alone!\""),
                            ("Suresh", "No — first, nobody at home wanted to come..."), ("Thamarai", "We're all going, come with us!"),
                            ("Suresh", "Then come on, let's go! Don't fight over something good...")])
block("l2", 283.15, 336.1, [("Durai", "Actually, Parashurama shows up, right? Do you know that scene?"), ("Thamarai", "I saw it, I saw that reel..."),
                            ("Durai", "Thinking nobody could ever catch it, he throws it — and Rama catches it effortlessly."),
                            ("Durai", "Parashurama realises who he is, and hands it over..."),
                            ("Durai", "Then comes the line: \"With this, my era has ended.\""),
                            ("Durai", "Back in school, I loved Kamba Ramayanam — our teacher taught it wonderfully."),
                            ("Durai", "So when he says \"the Parashurama Yuga ends and the Rama Yuga begins\"..."),
                            ("Durai", "it felt really special to me — it's a line I had read, and hearing it felt amazing.")])
block("l2", 105.5, 152.35, [("Suresh", "Recently I've gotten addicted to Pepsi, don't know why."),
                            ("Durai", "Alright, with this the program comes to an end! Hey, he's asking you for Coke!"),
                            ("Suresh", "No, no bro, I can't ask them directly!"),
                            ("Durai", "Thamarai Amma, take note! There's a video on her phone where I poured brandy for her!"),
                            ("Durai", "So guys, with this we're wrapping up this episode."),
                            ("Durai", "Our very first Koottanchoru episode has gone completely off the rails!"),
                            ("Durai", "Bye! Everyone please say bye!"), ("Everyone", "Bye!"),
                            ("Durai", "Thamarai Amma, don't forget to check that photo!"), ("Suresh", "No, it'll get cut in the edit!"),
                            ("Durai", "Whether it makes the edit or not... Sathish has to be generous!")])
block("p4", 68.0, 98.7, [("Thamarai", "Hey, you're not even recording — it's off!"), ("Prathap", "Oh, it is recording! I can see it..."),
                         ("Arul", "Pause this and do another take..."), ("Durai", "Has it been one hour already?"), ("Thamarai", "55 minutes!")])
block("p4", 99.5, 106.1, [("Durai", "It really hurts that Suresh Bro is leaving right in our very first series.")])
block("p4", 106.45, 147.0, [("Thamarai", "Bro, give a proper intro! Say why this lunch is special — \"Hello guys...\""),
                            ("Durai", "Hi guys! So today, Suresh Bro is leaving the office this weekend, so today is his treat..."),
                            ("Arul", "No, no — mention office mates... put all that separately."), ("Sruthi", "Hey, speak from the beginning!"),
                            ("Suresh", "They can clip this separately and add it at the front or the back."), ("Durai", "No need for \"Hello guys.\""),
                            ("Durai", "Actually, I wanted to give this a name — start it like a series, \"Time Pass\" or \"Lunch Time\".")])

# ======================= FUN LAYER (the user asked for more fun elements and sounds): reactions, meme stamps and comic
# sounds on the lines that get laughs; a whoosh on every chapter card. The hearse line itself stays bare. =======================
for ch in ("body", "ipl", "ramayana", "family", "canada", "kamba", "bye"):
    s(f"{MH}/Swoosh/Swoosh 01 - 03.wav", {"clip": ch, "t": 0.2}, -22)
laugh("Who's talking about body condition", "😂")
s(f"{ANIME}/Bamboo Hit.mp3", said("Axar Patel is DC", "end", -0.3), -21)
s(f"{ANIME}/Awkward Pause 02.mp3", said("Oh, Harshal, okay", "end", -0.1), -21)
laugh("speaking Korean here", "🤣", lift=2)
s(f"{ANIME}/Anime wow sound effect.mp3", ["p3", T_37 + 0.5], -23)
g("stamp", said("literally what we just said", "end", -0.3), 2.4, text="BRUH 🤦", y=210, size=130, tilt=-6)
s(f"{ANIME}/Stupid Moment.mp3", said("literally what we just said", "end", -0.3), -20)
laugh("Ramayana would be forgotten", "🤣", fx=f"{ANIME}/Funny Bonk.mp3", lift=3)
s(f"{ANIME}/sweat.mp3", {"clip": "mic", "t": 0.9}, -21)
s(f"{ANIME}/Anime wow sound effect.mp3", said("You played it on TV", "start"), -21)
g("float", said("You played it on TV"), 2.6, text="📺😂", n=7, side="right")
g("stamp", said("She's the culprit", "end", -0.3), 2.5, text="CULPRIT FOUND 🔍", y=210, size=104, tilt=4)
s(f"{ANIME}/Dark Gleam.mp3", said("She's the culprit", "end", -0.3), -20)
laugh("get him married soon", "💍😂", fx=f"{ANIME}/Blushing .mp3", lift=3)
s(f"{ANIME}/Cute Appearance 1.mp3", said("lose his heart to someone", "end", -0.3), -21)
g("float", said("lose his heart to someone", "end", -0.3), 2.6, text="💘", n=6, side="left")
g("stamp", said("There's no more payasam", "end", -0.2), 2.4, text="NO MORE PAYASAM 😭", y=210, size=100, tilt=-4)
s(f"{ANIME}/Big Disappointment.mp3", said("There's no more payasam", "end", -0.2), -20)
laugh("girlfriend in Canada?!", "🤣", fx=f"{ANIME}/Surprise Pop.mp3", lift=3)
g("stamp", said("move to his next company", "end", -0.2), 2.6, text="EMOTIONAL DAMAGE", sub="to the editor", y=210, size=110, tilt=-5)
s(f"{ANIME}/Epic Shock (Doom).mp3", said("move to his next company", "end", -0.2), -21)
laugh("Don't fight over something good", "😂")
s(f"{ANIME}/Gag 01.mp3", said("addicted to Pepsi", "end", -0.2), -21)
laugh("poured brandy for her", "😂", fx=f"{ANIME}/Dark Gleam.mp3", lift=3)
s(f"{MH}/Rewards/Bells 1 Upward 02.wav", said("Bye!", "start", 0.1), -21)
s(f"{ANIME}/Cartoony Point.mp3", said("Sathish has to be generous", "end", -0.3), -21)
s(f"{SFX}/Stamp Fail Sound Effect.mp3", said("you're not even recording", "end", -0.2), -21)
s(f"{ANIME}/Awkward Pause.mp3", said("No need for \"Hello guys.\"", "end", -0.1), -22)

finish("lunch_p2", "stories/lunch-v1/part2.json", "4_previews/lunch-v1/koottanchoru-ep1-part2.mp4",
       grade="eq=contrast=1.04:saturation=1.12:gamma=1.04,curves=m='0/0.03 0.25/0.25 0.5/0.52 0.75/0.78 1/0.98',"
             "colorbalance=rs=-0.02:bs=0.03:rm=0.03:bm=-0.02:rh=0.02:bh=-0.02,unsharp=5:5:0.4:5:5:0")
