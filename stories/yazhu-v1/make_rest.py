"""Chapters 2-10 and the bloopers of Talks with Yazhu Ep 1. Called by make_ep.py (full build).
Rough times are Whisper segment starts in work/loc.txt; word times for the bleeps are in work/words.txt."""
from yazhulib import *  # noqa
from lines import L


def S(i):
    return ("S", L[i][1])


def rel(a, b):
    """Seconds of kept footage between source times a and b (pauses removed by tightening do not count)."""
    tot = 0.0
    for c in clips:
        if c.get("src") == SRC and "in" in c:
            tot += max(0.0, min(b, c["out"]) - max(a, c["in"]))
    return tot


def onset(a, b):
    """Start of the first voiced phrase between a and b."""
    ph = phrases(a, b)
    return ph[0][0] if ph else a


def bleep_first(a, b, secs=0.75, stamp=True):
    """Bleep the first `secs` of the phrase that starts after a (a name at the start of a Tamil question)."""
    t0 = onset(a, b)
    bleep_voiced(t0, t0 + secs, stamp=stamp)


# =========================== 2. SCHOOL DAYS ===========================
def school():
    chapter("SCHOOL DAYS", "UKG, English and two pages", ["book", "pencil", "star", "bag", "bowl"])
    talk(146.45, 150.3, [ln(36), 148.45, ln(37), 149.3, H("UKG. Okay.")], cid="s1", snap=False, fade_in=0.1)
    sticker(said("UKG.", "start", 0.2)[1], "UKG STAR", color="sky", size=96, doodle="star", sound="twinkle")
    talk(158.8, 165.0, [H("Which subject do you like the most in school?"), 161.9, ln(43), 162.9, H("English? Okay.")], cid="s3")
    sticker(said("English.", "start", 0.2)[1], "FAVOURITE: ENGLISH", color="purple", size=90, doodle="book", sound="twinkle")
    wipe("s4")
    talk(268.0, 283.3, [H("Do you like going to school? What do you do at school?"), 272.1, ln(67), 275.1,
                        H("If they ask you to write one page, you write two pages? What do you write?"), 277.1, ln(69), 281.5, H("Maths, okay.")], cid="s4")
    sticker(said("I write two pages.", "end", -0.4)[1], "OVERACHIEVER", color="yellow", size=104, doodle="pencil", sound="point", dur=3.0)
    wipe("s5")
    # pitch turns: H 365.1-367.4 "forgot school?", Y 367.6-372.8 daycare, H 373.1-381.8, Y 382.2-383.4 "Eat lunch."
    talk(365.0, 383.7, [ln(85), 367.5, ln(86), 373.0, H("You like playing in the daycare? Okay. What else do you do at school?"), 382.1, ln(88)], cid="s5", snap=False)
    sticker(said("Eat lunch.", "start", 0.2)[1], "PRIORITIES", color="orange", size=104, doodle="bowl", sound="bonk", dur=2.8)
    wipe("s6")
    talk(957.3, 982.0, [H("What else have you learned on your own, from YouTube or watching things around you?"), 969.7, ln(200), 971.7, ln(201),
                        973.7, ln(202), 975.7, ln(203)], cid="s6")
    a0, a1 = 973.7, 975.7
    ph = [p for p in phrases(a0 - 0.3, a1 + 0.3)]
    v0 = ph[0][0] if ph else a0
    v1 = ph[-1][1] if ph else a1
    times = [v0 + (v1 - v0) * k / 5 for k in range(5)]
    x, y = place(v0, 1000, 220, ("tc", "tr", "tl"))
    g("vowels", [SRC, round(v0, 2)], (v1 - v0) + 2.4, x=x, y=y, at=[int(round(rel(v0, t) * 30)) for t in times])
    for k, t in enumerate(times):
        s(f"{MINE}/mar{k + 1}.wav", [SRC, round(t, 2)], -16)
    music.append({"file": f"{MUS}/Pixel Peeker Polka - faster.mp3", "start": {"clip": "s1", "t": 0}, "end": [SRC, 981.5], "rel": -26, "duck": 0.5})


# =========================== 3. CARTOONS AND COLOURS ===========================
def colours():
    chapter("CARTOONS AND COLOURS", "Dora, Peppa and a rainbow", ["rainbow", "butterfly", "tree", "snowman", "carrot"])
    talk(192.9, 196.5, [H("What is your favourite cartoon?"), 195.4, ln(51)], cid="cc1", snap=False)
    talk(227.1, 259.2, [ln(57), 229.2, ln(58), 237.1, ln(59), 239.8, ln(60), 249.9, ln(61), 254.3, ln(62), 255.3, ln(63), 256.3, H("Oh, good, good, good.")], cid="cc2")
    sticker(said("Map.", "start", 0.2)[1], "DON'T FORGET THE MAP!", color="yellow", size=84, sound="point")
    sticker(said("Peppa Pig.", "start", 0.3)[1], "PEPPA FAN CLUB", color="pink", size=96, doodle="heart", sound="twinkle")
    wipe("cc4")
    # the rainbow draws itself as she names the colours; then the new colour gets unlocked
    talk(314.5, 349.0, [ln(80), 317.5, Y("Red, orange..."), 319.5, H("Okay."), 322.4, Y("Red, orange, yellow, green,"), 326.5, H("Okay."),
                        327.4, Y("light green..."), 328.5, ln(82), 340.0, ln(83)], cid="cc4", tighten=0.9)
    cols = [322.5, 323.5, 324.5, 325.5, 327.5]
    starts = [onset(c - 0.2, c + 0.9) for c in cols]
    x, y = place(starts[0], 760, 420, ("tc",))
    g("rainbow", [SRC, round(starts[0], 2)], rel(starts[0], starts[-1]) + 3.0, x=1280 if abs(x - 1280) < 200 else x, y=500, r=330,
      at=[int(round(rel(starts[0], t) * 30)) for t in starts])
    for k, t in enumerate(starts):
        s(f"{MINE}/mar{k + 1}.wav", [SRC, round(t, 2)], -18)
    sticker(starts[-1] + 0.6, "NEW COLOUR UNLOCKED", color="mint", size=90, sound="unlock", dur=3.0, prefer=("tl", "tr", "ml"))
    sl = said("the audience is just sleeping", "start")
    g("crowd", sl, 5.6, wake=int(round(rel(sl[1], said("Tell them to clap", "start", 0.6)[1]) * 30)))
    s(f"{SFXD}/Crickets.mp3", sl, -22, dur=2.0)
    s(f"{MINE}/applause.wav", said("Tell them to clap", "start", 0.6), -16)
    music.append({"file": f"{MUS}/Merry Go.mp3", "start": {"clip": "cc1", "t": 0}, "end": [SRC, 348.5], "rel": -26, "duck": 0.5})


# =========================== 4. THE LITTLE CREATOR ===========================
def creator():
    chapter("THE LITTLE CREATOR", "Vlogs, ChatGPT and gravity", ["phone", "star", "book", "apple", "music"])
    talk(619.6, 664.5, [H("Who taught you to record videos for Instagram? You do vlogs, right? How?"), 627.6, ln(131), 628.6, ln(132), 630.6, ln(133),
                        632.6, ln(134), 645.6, ln(135), 648.6, ln(136), 650.6, ln(137), 657.6, ln(138)], cid="r2")
    sticker(said("I learned it myself.", "start", 0.3)[1], "SELF-TAUGHT", color="yellow", size=100, doodle="star", sound="point")
    sticker(said("Grandma never wears a chudidhar", "end", 0.2)[1], "GRANDPA: AI ARTIST", color="purple", size=96, doodle="phone", sound="point", dur=3.2)
    talk(687.5, 707.3, [H("Tell me, dear, what else does ChatGPT do?"), 690.6, ln(142), 699.2, ln(143), 701.2, ln(144), 705.2,
                        H("It tells stories? Okay. Have you used ChatGPT? On whose phone?")], cid="r3")
    sticker(said("If we ask it any question", "end", -0.3)[1], "ASK ME ANYTHING", color="sky", size=96, sound="twinkle")
    sticker(said("tells lots of stories", "start", 0.5)[1], "STORY TIME", color="pink", size=96, doodle="book", sound="twinkle")
    talk(732.1, 747.8, [H("Okay, what else have you learned? What did you learn from your dad?"), 737.1, ln(151), 740.1, ln(152), 743.1, ln(153),
                        745.1, H("Meaning? Alright, gravity.")], cid="r5")
    t = said("Gravity.", "start", 0.2, after=742.0)[1]
    x, y = place(t, 300, 300, ("tc", "tr", "tl"))
    g("doodle", [SRC, round(t, 2)], 2.6, name="apple", x=x, y=y + 120, size=260, anim="fall")
    s(f"{ANIME}/Funny Fall.mp3", [SRC, round(t, 2)], -19)
    sticker(t + 0.8, "NEWTON WHO?", color="red", size=104, sound="bonk", dur=2.6, prefer=("tl", "tr", "ml"))
    music.append({"file": f"{MUS}/Quirky Dog.mp3", "start": {"clip": "r2", "t": 0}, "end": [SRC, 747.5], "rel": -26, "duck": 0.5})


# =========================== 5. CHEF YAZHU ===========================
def chef():
    chapter("CHEF YAZHU", "Cake and banana pancakes", ["chefhat", "cake", "pancake", "oven", "egg"])
    talk(800.6, 895.75, [ln(169), 805.6, ln(170), 816.6, ln(171), 818.6, ln(172), 819.6, ln(173), 844.8, ln(174), 848.8, ln(175), 852.8, ln(176), 854.8, ln(177),
                         874.8, ln(178), 876.8, 880.8, ln(179), 882.8, ln(180), 888.0, ln(181), 892.0, ln(182), 894.0, ln(183)], cid="f3",
         cams=[[800.6, "two"], [816.5, "yc"], [844.7, "hc"], [848.7, "yc"], [882.7, "two"], [893.9, "yc"]], fade_out=0.12)
    talk(907.95, 957.5, [ln(190), 917.4, ln(191), 919.4, ln(192), 923.4, ln(193), 927.4, ln(194),
                         929.4, ln(195), 935.4, ln(196), 937.4, ln(197), 951.4, ln(198)], cid="f4", snap=False, fade_in=0.1,
         cams=[[907.95, "hc"], [917.3, "yc"], [951.3, "two"]])
    sticker(819.0, "CHEF YAZHU", color="pink", size=100, doodle="chefhat", sound="twinkle", prefer=("tl", "ml"))
    st = [(819.6, "3 portions of butter"), (822.6, "Some sugar, then mix"), (828.6, "Two eggs, mix"), (837.6, "A little vanilla"),
          (856.8, "Butter paper in the tin"), (874.8, "Into the pan"), (888.0, "Into the oven!")]
    t0 = 818.8
    g("recipe", [SRC, t0], rel(t0, 892.0), title="YAZHU'S CAKE", doodle="cake", color="pink", x=2120, y=150, w=760,
      steps=[{"text": tx, "at": int(round(rel(t0, t) * 30))} for t, tx in st])
    for t, _ in st:
        s(f"{MINE}/boop.wav", [SRC, t], -22)
    s(f"{SFXD}/ding.mp3", [SRC, 888.3], -16)
    pc = [(929.6, "Banana + some oats"), (937.6, "One egg"), (941.6, "A little sugar"), (945.6, "Mix it"), (947.6, "Pour like a dosa"), (949.6, "Ready!")]
    t0 = 929.0
    g("recipe", [SRC, t0], rel(t0, 953.0), title="BANANA PANCAKE", doodle="pancake", color="purple", x=2120, y=150, w=760,
      steps=[{"text": tx, "at": int(round(rel(t0, t) * 30))} for t, tx in pc])
    for t, _ in pc:
        s(f"{MINE}/boop.wav", [SRC, t], -22)
    sticker(said("Take note everyone", "start", 0.5)[1], "TRY IT AT HOME!", color="yellow", size=96, doodle="pancake", sound="point")
    music.append({"file": f"{MUS}/Monkeys Spinning Monkeys.mp3", "start": {"clip": "f3", "t": 0}, "end": [SRC, 957.0], "rel": -27, "duck": 0.5})


# =========================== 6. DR. YAZHU ===========================
def doctor():
    chapter("DR. YAZHU", "Pretend play", ["stetho", "heart", "star", "balloon", "music"])
    talk(1002.75, 1075.7, [ln(207), 1009.7, ln(208), 1014.2, ln(209), 1020.0, ln(210), 1028.0, ln(211),
                         1032.8, ln(212), 1038.8, ln(213), 1046.8, ln(214), 1059.8, ln(215), 1063.8, ln(216), 1067.8, ln(217), 1069.8, H("And if it doesn't get better, \"Come back and see me,\" right?"),
                         1073.4, H("You didn't talk like a doctor at all!")], cid="d1", fade_out=0.2, fade_in=0.1)
    sticker(said("Like a doctor, okay", "start", 0.4)[1], "OPD OPEN", color="mint", size=104, doodle="stetho", sound="twinkle")
    sticker(said("You'll get better", "start", 0.4)[1], "DIAGNOSIS: CUTE", color="pink", size=96, doodle="heart", sound="twinkle")
    sticker(said("You didn't talk like a doctor at all", "end", -0.3)[1], "DOCTOR? HMM...", color="yellow", size=96, sound="q")
    music.append({"file": f"{MUS}/Scheming Weasel faster.mp3", "start": {"clip": "d1", "t": 0}, "end": [SRC, 1075.4], "rel": -27, "duck": 0.5})


# =========================== 7. VILLAGE FUN ===========================
def village():
    chapter("VILLAGE FUN", "Grandparents, mud and Trichy", ["house", "mud", "hand", "sun", "tree"])
    talk(501.35, 534.6, [ln(107), 506.6, ln(108), 509.6, ln(109), 516.6, ln(110), 517.6, ln(111), 522.6, ln(112), 523.6, ln(113),
                        526.6, ln(114), 527.6, ln(115)], cid="v1", snap=False, fade_in=0.1)
    doodle(said("Hi grandpa.", "start", 0.1)[1], "hand", 260, "wave", 2.6, ("tc", "tr"), sound=f"{ANIME}/Cute Appearance 1.mp3")
    sticker(said("Hi grandpa.", "start", 0.4)[1], "HI GRANDPA! HI GRANDMA!", color="pink", size=84, sound=None, prefer=("tl", "ml"))
    wipe("v2")
    talk(534.5, 594.0, [ln(116), 542.7, ln(117), 547.0, ln(118), 552.9, ln(119), 555.6, ln(120), 561.0, ln(121), 566.0, ln(122), 568.0, ln(123),
                        578.0, ln(124), 580.0, ln(125), 585.0, ln(126), 588.0, H("Oh, your akka is there? Do you two play together? Okay.")], cid="v2")
    bleep_voiced(541.22, 541.88, stamp=False)
    bleep_voiced(542.76, 544.26)
    bleep_voiced(551.62, 552.18, stamp=False)
    bleep_voiced(552.88, 553.74, stamp=False)
    for b in VILLAGE_EXTRA:  # "Do you like (village) or Trichy?": placed from word times
        bleep_voiced(b[0], b[1], stamp=False)
    sticker(said("I play in the mud", "start", 0.6)[1], "MUD PARTY", color="orange", size=104, doodle="mud", sound="bonk")
    sticker(said("I like going to school.", "start", 0.4, after=560)[1], "PLOT TWIST", color="purple", size=110, sound="q", dur=2.8)
    sticker(said("My akka is in Trichy.", "start", 0.4)[1], "AKKA IN TRICHY", color="pink", size=96, doodle="heart", sound="twinkle")
    music.append({"file": f"{MUS}/Life of Riley.mp3", "start": {"clip": "v1", "t": 0}, "end": [SRC, 593.5], "rel": -27, "duck": 0.5})


VILLAGE_EXTRA = [(575.25, 576.05)]  # "Do you like (village) or Trichy?" (word times, two passes agree)


# =========================== 8. PETS ===========================
def pets():
    chapter("PETS", "Dogs, puppies and cats", ["dog", "cat", "paw", "heart", "paw"])
    talk(1179.0, 1218.0, [ln(237), 1187.1, ln(238), 1188.1, ln(239), 1190.1, ln(240), 1193.1, ln(241), 1196.1, ln(242), 1199.1, ln(243),
                          1208.1, ln(244), 1211.3, ln(245)], cid="p1")
    doodle(said("Dog.", "start", 0.15)[1], "dog", 280, "bob", 2.6, sound=f"{ANIME}/Cute Appearance 1.mp3", db=-19)
    sticker(said("They came back again.", "start", 0.4)[1], "PUPPY LOVE", color="pink", size=100, doodle="paw", sound="twinkle")
    doodle(said("I like cats.", "start", 0.15)[1], "cat", 280, "bob", 2.6)
    music.append({"file": f"{MUS}/Wholesome.mp3", "start": {"clip": "p1", "t": 0}, "end": [SRC, 1217.5], "rel": -26, "duck": 0.5})


# =========================== 9. FUTURE CEO ===========================
def ceo():
    chapter("FUTURE CEO", "Dad's office, birthdays and night checks", ["crown", "star", "bag", "cake", "balloon"])
    talk(1233.8, 1266.7, [H("What do you want to become in the future?"), 1239.55, ln(247), 1241.6, ln(248), 1245.6, ln(249), 1248.6, ln(250), 1261.6, ln(251),
                          1262.6, H("Study, and work really hard, okay?")], cid="e1", snap=False, fade_out=0.12)
    # pitch turns: H 1286.2-1297.6 ("(secret) bro, this is the bag..." then "Alright, how did your last birthday go?"); the bag part is cut
    talk(1289.1, 1325.35, [H("Alright, how did your last birthday go? We were all there. How was it?"), 1297.6, ln(257), 1298.6, ln(258), 1299.6, ln(259),
                           1301.0, ln(260), 1306.2, ln(261), 1308.8, H("Hmm okay."), 1311.1, ln(263), 1314.4, ln(264), 1319.7, ln(265), 1324.3, H("Oh, the first surprise!")],
         cid="e1b", snap=False, fade_in=0.1, fade_out=0.15)
    t = said("I want to become the CEO", "start", 0.6, after=1230)[1]
    x, y = place(t, 640, 320, ("tc", "tr", "tl"))
    g("nameplate", [SRC, round(t, 2)], 3.4, text="YAZHU", sub="CEO", x=x, y=y + 60)
    s(f"{ANIME}/Funny Bonk.mp3", [SRC, round(t + 0.33, 2)], -20)
    s(f"{MINE}/unlock.wav", [SRC, round(t + 0.6, 2)], -19)
    sticker(said("Study.", "start", 0.2, after=1260)[1], "CEO IN TRAINING", color="purple", size=96, doodle="book", sound="point")
    sticker(said("I still have many more birthdays", "end", -0.3, after=1290)[1], "FACTS", color="yellow", size=120, doodle="cake", sound="point")
    sticker(said("the first surprise", "start", 0.4)[1], "SURPRISE!", color="pink", size=104, doodle="balloon", sound="twinkle")
    talk(1334.5, 1340.6, [H("Where is your dad's office? Right here!")], cid="e2")
    talk(1359.8, 1365.3, [H("Look here: my name is Durai. Okay, remember that.")], cid="e3", snap=False, cams=[[1359.8, "hc"]])
    talk(1369.8, 1372.0, [H("What's my name?"), 1371.0, Y("Durai.")], cid="e4", snap=False, cams=[[1369.8, "two"]])
    sticker(1371.2, "CORRECT!", color="mint", size=104, sound="unlock", dur=2.0)
    talk(1384.1, 1400.0, [ln(281), 1387.1, ln(282), 1388.1, ln(283), 1391.1, ln(284), 1393.1, ln(285), 1396.1, H("You just come to take a look?")], cid="e5")
    sticker(said("Even at night, I come here", "start", 0.6)[1], "CEO MODE: NIGHT INSPECTION", color="purple", size=84, doodle="crown", sound="point", dur=3.2)
    music.append({"file": f"{MUS}/Hep Cats.mp3", "start": {"clip": "e1", "t": 0}, "end": [SRC, 1399.5], "rel": -27, "duck": 0.5})


# =========================== 10. MESSAGE AND SONG ===========================
def song():
    chapter("A SONG FOR YOU", "A message and Pachai Mayil Vaaganane", ["feather", "music", "heart", "star", "feather"])
    talk(1441.0, 1494.0, [H("Can you dance? We've never seen you dance."), 1447.1, ln(295), 1449.1, ln(296), 1458.1, ln(297), 1460.1, ln(298), 1462.1, ln(299),
                          1465.1, ln(300), 1473.7, ln(301), 1474.7, ln(302), 1489.7, ln(303), 1491.7, H("Sing it at the end, okay.")], cid="g1")
    sticker(said("Watch on YouTube.", "start", 0.2, after=1440)[1], "WATCH ON YOUTUBE!", color="red", size=100, sound="point")
    sticker(said("I know two Murugan songs", "start", 0.5)[1], "TWO SONGS!", color="purple", size=100, doodle="music", sound="twinkle")
    sticker(said("Watch on YouTube.", "start", 0.2, after=1470)[1], "SUBSCRIBE FIRST!", color="red", size=100, sound="bonk")
    talk(1620.3, 1629.4, [Y("Hi, everyone watching this video, eat healthy and stay healthy.")], cid="g3", cams=[[1620.3, "yc"]])
    talk(1634.4, 1639.7, [Y("Follow Yaazhini Talks."), 1636.5, H("Take care."), 1638.5, Y("Take care.")], cid="g4", cams=[[1634.4, "yt"]])
    sticker(said("eat healthy and stay healthy", "end", -0.2)[1], "EAT HEALTHY, STAY HEALTHY", color="mint", size=84, doodle="apple", sound="twinkle", dur=3.0)
    music.append({"file": f"{MUS}/Heartwarming.mp3", "start": {"clip": "g1", "t": 0}, "end": {"clip": "g4", "t": 5.0}, "rel": -26, "duck": 0.5})
    # the song: her voice only, peacock feathers swaying at the lower corners
    talk(1642.4, 1698.15, [ln(336), 1650.5, S(337), 1657.5, S(338), 1665.5, S(339), 1673.5, S(340), 1677.5, ln(341), 1679.5, S(342), 1685.5, S(343),
                          1692.5, S(344)], cid="g5", tighten=0, align=False, cams=[[1642.4, "two"], [1650.4, "yc"], [1665.4, "yt"], [1677.4, "two"],
                                                                                         [1681.0, "yc"]], fade_out=0.35)
    # the chorus repeat (1698.2-1713.5) is cut: the song ends at the pause after its first chorus
    g("feathers", [SRC, 1650.4], rel(1650.4, 1698.1))
    talk(1734.4, 1752.4, [ln(354), 1738.5, ln(355), ln(356), 1740.5, ln(357), ln(358), 1743.5, ln(359), 1747.5, ln(360), 1749.5, ln(361), ln(362)], cid="g7")
    for snip, text, col_, dd in (("If you liked this song, like it...", "LIKE", "pink", "heart"), ("Share it.", "SHARE", "purple", "star"), ("Subscribe.", "SUBSCRIBE", "red", "music")):
        try:
            sticker(said(snip, "start", 0.2, after=1734)[1], text, color=col_, size=110, doodle=dd, sound="twinkle", dur=2.2)
        except SystemExit:
            pass
    music.append({"file": f"{MUS}/Carefree.mp3", "start": {"clip": "g7", "t": 0}, "end": {"clip": "g7", "t": 17.5}, "rel": -26, "duck": 0.5})


# =========================== BLOOPERS ===========================
def bloopers():
    card("bl_card", 2.2)
    g("chapter", {"clip": "bl_card", "t": 0}, 2.2, kicker="OOPS!", title="BLOOPERS", sub="The bits that didn't make it", doodles=["star", "heart", "zzz", "balloon", "music"])
    s(f"{SFXD}/Rewind Sound Effect.mp3", {"clip": "bl_card", "t": 0}, -20, dur=0.8)
    bl = [(68.3, 81.0, [ln(15), 72.3, ln(16), 75.3, ln(17), 78.3, ln(18), 79.2, H("Then talk happily, okay?")]),
          (216.1, 227.2, [ln(54), 221.2, ln(55), 222.3, ln(56)]),
          (415.3, 431.4, [ln(93), 427.3, ln(94), 429.4, H("Look how I'm sitting. Sit happily like that.")]),
          (1726.4, 1734.4, [ln(351), 1729.4, ln(352), 1731.5, ln(353)]),
          (1752.4, 1758.6, [ln(363), 1755.5, ln(364), 1756.5, H("Alright, go ahead.")])]
    for k, (a, b, lines) in enumerate(bl):
        if k in (1, 3):  # tight cut: "why aren't you talking" and the second "look there" are dropped
            continue
        talk(a, b, lines, cid=f"bl{k}", tighten=0, fade_in=0.15, fade_out=0.3)
        g("badge", {"clip": f"bl{k}", "t": 0.1}, (b - a) - 0.4, text="OOPS!", color="purple", corner="tr")
        s(f"{SFXD}/Tape Rewind Sound Effect.mp3", {"clip": f"bl{k}", "t": 0}, -22, dur=0.6)
    sticker(said("I keep smiling.", "start", 0.3)[1], "STILL SMILING", color="pink", size=100, doodle="heart", sound="twinkle")
    sticker(said("I'm going upstairs.", "start", 0.3)[1], "BYE, I'M OFF!", color="yellow", size=100, sound="point")
    music.append({"file": f"{MUS}/Fluffing a Duck.mp3", "start": {"clip": "bl_card", "t": 0}, "end": {"clip": "bl4", "t": 6.0}, "rel": -24, "duck": 0.45})


def build():
    school()
    colours()
    creator()
    chef()
    doctor()
    village()
    ceo()
    song()
    bloopers()
