"""Take 2 of the podcast (chapters 6-17, 1:30 AM), the cold open and the bloopers. Called by make_ep.py with "t2".
Rough times are Whisper segment starts in VID20261211005050 (work/loc2.txt); talk() snaps every cut to a real pause."""
from bdaylib import *  # noqa
from script_lines import T1, T2
WALL = {"throne": 0.2, "thalapathi": 12.0, "maestro": 14.2, "kamal": 19.0, "rahman": 28.0}  # Intro.mp4 seconds


def cutaway(t, poster, secs=2.6, back="arun"):
    """Camera events for a poster-wall cutaway at take-2 time t (the voice carries on)."""
    return [[round(t, 2), f"wall:full@{WALL[poster]}"], [round(t + secs, 2), back]]


def label(anchor, text, secs=2.6):
    g("slam", anchor, secs, text=text, corner="tl", size=96, flash=False, fire=False)
    s(f"{WHOOSH}/Smooth Woosh.wav", anchor, -20)


def chapters_6_to_8():
    # --- 6. Can a movie change your life?
    chapter("CAN A MOVIE CHANGE YOUR LIFE?", "Rajini and Ilaiyaraaja")
    t6 = T2[6][1].replace("So, as we were saying... ", "")
    talk("t2", 18.0, 178.5, [H(t6), 38.0, T2[7], 48.0, T2[8], 74.0, T2[9], 82.0, T2[10], 102.0, T2[11], 123.0, T2[12], 143.0, T2[13],
                             162.0, T2[14], 166.0, T2[15]], cid="c6", over=cutaway(139.0, "maestro"))
    label(["t2", 139.2], "ILAIYARAAJA")
    music.append({"file": f"{MUS}/Touching Moments Two - Higher.mp3", "start": ["t2", 82.5], "end": ["t2", 178.0], "rel": -26})
    slam("He gives us that energy", "HE GIVES US THAT ENERGY", corner="tr", dt=0.5)

    # --- 7. The Arunachalam kid
    chapter("THE ARUNACHALAM KID", "Bharath Theatre, Washermanpet")
    talk("t2", 178.5, 399.5, [T2[16], 187.0, T2[17], 203.0, T2[18], 218.0, T2[19], 231.0, T2[20], 244.0, T2[21], 272.0, T2[22], 286.0, T2[23],
                              305.0, T2[24], 322.0, T2[25], 329.0, T2[26], 338.0, T2[27], 376.0, T2[28], 388.0, T2[29], 393.0, T2[30], 395.0, T2[31], T2[32]],
         cid="c7", over=[[272.0, "arun", "push", "arun_t"], [300.0, "arun_t"]])
    slam("first movie I remember watching consciously", "ARUNACHALAM", corner="tr", sub="BHARATH THEATRE · WASHERMANPET · THE 90s", size=110)
    stamp("20 to 25 lamps", "20-25 OIL LAMPS", corner="tl", where="start", dt=1.2)
    slam("Baba varraaru", "BABA VARRAARU, LIGHT ELLAM PODUNGADA", corner="tr", big=True, size=80, dur=3.6)
    music.append({"file": f"{MUS}/Heartwarming.mp3", "start": ["t2", 244.5], "end": ["t2", 388.0], "rel": -24})

    # --- 8. Unforgettable Rajini moments: the Baashha re-release and the Infosys hall
    chapter("UNFORGETTABLE RAJINI MOMENTS", "A re-release and an interview hall")
    talk("t2", 402.0, 411.8, [H("Okay, next question: as a Thalaivar fan, what is your most unforgettable moment?")], cid="c8",
         cams=[[402.0, "durai"]])
    talk("t2", 430.8, 729.6, [T2[35], 451.8, T2[36], 471.4, T2[37], 490.4, T2[38], 510.0, T2[39], 521.6, T2[40], 537.6, T2[41], 552.2, T2[42],
                              580.8, T2[43], 603.8, T2[44], 616.8, T2[45], 634.8, T2[46], 656.8, T2[47], 678.8, T2[48], T2[49]],
         cid="c8b", over=[[616.8, "arun", "push", "arun_t"], [634.0, "arun_t"]])
    slam("they re-released Baashha", "BAASHHA · RE-RELEASE", corner="tr", sub="4:30 PM SHOW · RUNNING FROM TIDEL PARK", size=100)
    stamp("he is a hardcore Kamal fan", "A KAMAL FAN!", corner="tl", tilt=5)
    s(f"{ANIME}/Funny Whoosh.mp3", said("We literally ran all the way", "start", 0.4), -19)
    music.append({"file": f"{MUS}/Run Amok.mp3", "start": said("We literally ran all the way", "start"), "end": said("That was a great Rajini moment", "end"), "rel": -24, "duck": 0.45})
    # the Infosys hall: tension bed, then silence + heartbeat, then the name lands
    name = said("His name was Rajinikanth", "start")
    music.append({"file": f"{MUS}/Investigations.mp3", "start": said("I went for an Infosys interview", "start"), "end": [name[0], name[1] - 0.6], "rel": -23, "fade_out": 0.5})
    s(f"{MINE}/heartbeat.wav", [name[0], name[1] - 1.9], -16)
    s(f"{MINE}/swell.wav", [name[0], name[1] - 1.5], -18)
    g("slam", [name[0], name[1] + 1.6], 3.6, text="RAJINIKANTH", corner="tr", size=150)
    s(f"{MINE}/bigslam.wav", [name[0], name[1] + 1.6], -13)
    stamp("pin-drop silence", "PIN-DROP SILENCE", corner="tl", where="start", dt=1.5)
    boost(said("pin-drop silence", "start"), 4.0, 1.5)
    slam("that name carries so much power", "THAT NAME CARRIES POWER", corner="tr", dt=0.8)

    # --- 9. The best intro ever: Petta
    chapter("THE BEST INTRO EVER", "Petta")
    talk("t2", 729.6, 832.6, [T2[50], 733.8, T2[51], 753.8, T2[52], 779.8, T2[53], 800.8, T2[54], 816.8, T2[55]], cid="c9")
    slam("Karthik Subbaraj gave in Petta", "PETTA", corner="tr", sub="SHADOWS · LOW ANGLES · ONE EYE · SILHOUETTES", size=150)
    stamp("nearly 18 minutes", "18 MINUTES OF INTRO", corner="tl", where="start", dt=1.0)
    music.append({"file": f"{MINE}/massbed.wav", "start": said("Karthik Subbaraj gave in Petta", "start"), "end": said("Petta's intro is always special", "end", 1.0), "rel": -25, "duck": 0.5})

    # --- 10. 50 years at the top
    chapter("50 YEARS AT THE TOP", "Consistency")
    kp = [A('If I have to say one without thinking: "Kashtapadama edhuvume kidaikadhu. Kashtapadama kidaikiradhu ennaikume nilaikaadhu."'),
          A("Nothing comes without hard work. Whatever comes without hard work never lasts."),
          A("You only understand the true value of something when you work hard for it.")]
    talk("t2", 832.6, 914.6, [T2[56], 852.8, T2[57], 884.8, T2[58], 894.8] + kp + [907.8, T2[60], 910.8, T2[61]], cid="c10")
    slam("What that represents is consistency", "CONSISTENCY", corner="tr", sub="GRADUAL GROWTH, NOT SPIKES", size=130)
    slam("Kashtapadama edhuvume", "KASHTAPADAMA EDHUVUME KIDAIKADHU", corner="tl", big=True, size=84, dur=4.5, sub="NOTHING COMES WITHOUT HARD WORK")
    music.append({"file": f"{MUS}/Inspired.mp3", "start": ["t2", 833.0], "end": ["t2", 884.0], "rel": -26})

    # --- 11. Rajini the villain
    chapter("RAJINI THE VILLAIN", "Only Rajini against Rajini")
    talk("t2", 914.6, 1063.6, [T2[62], 920.8, T2[63], 933.8, T2[64], 936.0, T2[65], 951.8, T2[66], 967.8, T2[67], 986.8, T2[68], 1015.8, T2[69],
                               1019.8, T2[70], 1032.8, T2[71], 1048.8, T2[72], 1054.8, T2[73]], cid="c11",
         over=cutaway(1040.5, "throne", 2.4))
    label(["t2", 1040.7], "MANKATHA")
    red = said("the red chip is inserted", "start", 0.6)
    g("flash", red, 0.4, color="#ff1a00", peak=0.55)
    s(f"{ANIME}/Dark Gleam.mp3", red, -17)
    slam("only Rajini can be the villain opposite Rajini", "ONLY RAJINI VS RAJINI", corner="tl", big=True, dt=0.6)
    music.append({"file": f"{MUS}/Hidden Agenda.mp3", "start": ["t2", 936.5], "end": ["t2", 1015.0], "rel": -25})

    # --- 12. Rajini vs Kamal
    chapter("RAJINI VS KAMAL", "Never let either one down")
    talk("t2", 1063.6, 1322.6, [T2[74], 1093.8, T2[75], 1105.8, T2[76], 1127.8, T2[77], 1147.8, T2[78], T2[79], 1161.8, T2[80], 1173.8, T2[81], T2[82],
                                1188.8, T2[83], 1216.8, T2[84], 1240.8, T2[85], 1262.8, T2[86], 1288.8, T2[87], 1312.8, T2[88]], cid="c12",
         over=cutaway(1166.5, "kamal", 3.0))
    label(["t2", 1166.7], "RAJINI & KAMAL")
    slam("I'll always say Rajini vs. Kamal", "RAJINI VS KAMAL", corner="tr", sub="NEVER KAMAL VS RAJINI", size=130)
    s(f"{ANIME}/Cartoony Point.mp3", said("I'll always say Rajini vs. Kamal", "end", -0.2), -20)
    iron = said("Iron Man vs. Captain America", "end", -0.3)
    s(f"{ANIME}/Comical Question Mark.mp3", iron, -19)
    boost(iron, 2.5, 2.0)
    slam("Both of them are equal", "BOTH OF THEM ARE EQUAL", corner="tl", dt=0.4)
    music.append({"file": f"{MUS}/Dreamer.mp3", "start": ["t2", 1262.8], "end": ["t2", 1322.0], "rel": -26})

    # --- 13. Raana Dreams
    chapter("RAANA DREAMS", "Ra for Rajini, Na for Naan")
    talk("t2", 1322.6, 1478.6, [T2[89], 1346.8, T2[90], 1366.8, T2[91], 1386.8, T2[92], 1402.8, T2[93], 1418.8, T2[94], 1434.8, T2[95], 1458.8, T2[96],
                                1470.8, H("Not bad, bro! My guess was spot on.")], cid="c13",
         over=cutaway(1424.0, "rahman", 2.8))
    label(["t2", 1424.2], "A.R. RAHMAN")
    slam('"Ra" stood for Rajini', "RA = RAJINI · NA = NAAN", corner="tr", dt=1.2, size=110)
    slam('That\'s how "Raana Dreams" came together', "RAANA DREAMS", corner="tl", big=True, sub="PHOTOGRAPHY", size=130)
    music.append({"file": f"{MUS}/Wholesome.mp3", "start": ["t2", 1366.8], "end": ["t2", 1478.0], "rel": -25})

    # --- 14. The power of the name
    chapter("THE POWER OF THE NAME", "Just Rajini")
    talk("t2", 1478.6, 1712.6, [H("Okay, final question: how does it feel to you as a fan seeing the younger generation celebrate Thalaivar alongside older fans?"),
                                1490.8, T2[98], 1522.8, T2[99], 1534.8, T2[100], 1562.8, T2[101], 1589.8, T2[102], 1605.8, T2[103], 1615.8, T2[104],
                                1631.8, T2[105], 1654.8, T2[106], 1670.8, T2[107], 1696.8, T2[108], 1708.8, T2[109], T2[110]], cid="c14")
    stamp("just don't hurt anyone's favorite hero", "DON'T HURT ANYONE'S HERO", corner="tl", where="start", dt=1.0)
    slam("the real power is in the name", "THE POWER IS IN THE NAME", corner="tr", big=True, dt=0.8)
    slam('the title "Superstar" is like the footwear', "SUPERSTAR IS JUST THE FOOTWEAR", corner="tl", sub="HE IS STILL RAJINI", dt=0.8, size=96)
    s(f"{ANIME}/Funny Bonk.mp3", said("I'll change how I address him", "end", -0.4), -20)

    # --- 15. Rapid fire
    chapter("RAPID FIRE", "This or that, no thinking")
    talk("t2", 1712.6, 2046.6, [T2[111], 1734.8, T2[112], 1740.8, T2[113], 1742.8, T2[114], 1760.8, T2[115], 1764.8, T2[116], 1792.8, T2[117],
                                1814.8, T2[118], 1830.8, T2[119], 1866.8, T2[120], 1874.8, T2[121], 1878.8, T2[122], 1882.8, T2[123], 1910.8, T2[124],
                                1934.8, T2[125], 1942.8, T2[126], 1964.8, T2[127], 1974.8, T2[128], 1992.8, T2[129], 2000.8, T2[130], 2020.8, T2[131],
                                2030.8, T2[132]], cid="c15")
    def rapid(q, ans, a, b, choice, n):
        t0, t1 = said(q, "end", -1.8), said(ans, "start", 0.3)
        t0 = [t0[0], min(t0[1], t1[1] - 1.5)]
        g("rapid", t0, max(3.0, t1[1] - t0[1] + 2.2), a=a, b=b, pick=int(round((t1[1] - t0[1]) * 30)), choice=choice, n=n)
        s(f"{SFXD}/Clock Ticking Sound Effect.mp3", t0, -24, dur=max(0.5, t1[1] - t0[1]))
        s(f"{MINE}/slam.wav", t1, -18)
    rapid("Baashha or Padayappa?", "Actually, Padayappa", "BAASHHA", "PADAYAPPA", 1, 1)
    rapid("Thalapathy or Annamalai?", "Always, always Thalapathy", "THALAPATHY", "ANNAMALAI", 0, 2)
    rapid("Kabali or Kaala?", "Kaala. Why Kaala?", "KABALI", "KAALA", 1, 3)
    rapid("Thalaivar's style or Thalaivar's acting?", "stylish acting!", "STYLE", "ACTING", 2, 4)
    g("rapid", said("one word to describe Rajini", "start", -0.2), 3.0, a="ONE WORD", n=5)
    slam('"Rajini." Just "Rajini."', "RAJINI", corner="tr", big=True, size=170, dt=0.4)
    music.append({"file": f"{MINE}/massbed.wav", "start": ["t2", 1713.0], "end": ["t2", 1776.0], "rel": -26, "duck": 0.5})
    music.append({"file": f"{MINE}/massbed.wav", "from": 20, "start": ["t2", 1866.0], "end": ["t2", 1882.0], "rel": -26, "duck": 0.5})
    music.append({"file": f"{MINE}/massbed.wav", "from": 40, "start": ["t2", 2020.5], "end": ["t2", 2046.0], "rel": -25, "duck": 0.5})

    # --- 16. If he met Thalaivar
    chapter("IF HE MET THALAIVAR", "Five minutes with him")
    tl = [A('And if I get to take a photo of him, all I would say is: "Thalaiva, naan unga fan."'), A("Thalaiva, I am your fan. That says everything about our bond."),
          A("And you are also one of the reasons I'm on this path today.")]
    talk("t2", 2046.6, 2166.6, [T2[133], 2056.8, T2[134], 2082.8, T2[135], 2096.8, T2[136], 2110.8, T2[137], 2126.8, T2[138], 2132.8] + tl, cid="c16",
         over=[[2132.8, "arun", "push", "arun_t"], [2150.0, "arun_t"]])
    snap_at = said("naan unga fan", "start", 0.2)
    g("flash", snap_at, 0.3, color="#ffffff", peak=0.7)
    s(f"{ANIME}/Hollow Hit 01.mp3", snap_at, -24)
    slam("naan unga fan", "THALAIVA, NAAN UNGA FAN", corner="tl", big=True, size=110, dt=1.0, dur=4.0)
    music.append({"file": f"{MUS}/Touching Moments Two - Higher.mp3", "start": ["t2", 2083.0], "end": ["t2", 2166.0], "rel": -24})

    # --- 17. Happy birthday, Thalaiva
    chapter("HAPPY BIRTHDAY THALAIVA", "From a fan")
    fin = [A("Happy birthday, Thalaiva!"), A('As I always say, "Being your greatest fan is my biggest blessing of life."'), A("Thank you so much, Thalaiva.")]
    talk("t2", 2166.6, 2278.6, [T2[140], T2[141], 2174.8, T2[142], 2188.8, T2[143], 2202.8, T2[144], 2222.8, T2[145], 2238.8, T2[146], 2262.8] + fin, cid="c17")
    slam("Being your greatest fan", "BEING YOUR GREATEST FAN IS MY BIGGEST BLESSING", corner="tr", big=True, size=84, dt=0.8, dur=5.0)
    music.append({"file": f"{MUS}/Heartwarming.mp3", "start": ["t2", 2167.0], "end": ["t2", 2222.0], "rel": -24})
    music.append({"file": f"{MINE}/massbed.wav", "start": ["t2", 2222.8], "end": ["t2", 2278.5], "rel": -22, "duck": 0.5})

    # --- 1:30 AM, unplanned (no card: it runs straight on)
    talk("t2", 2278.6, 2359.9, [T2[148], 2290.8, T2[149], 2302.8, T2[150], 2326.8, T2[151], T2[152]], cid="late", fade_out=0.4)
    stamp("almost 1:30 AM", "1:30 AM", corner="tl", where="start", dt=1.0)
    music.append({"file": f"{MUS}/Wholesome.mp3", "start": ["t2", 2279.0], "end": ["t2", 2359.1], "rel": -25})


def hook():
    """Cold open: four lines from later in the episode, hard cuts on hits, then the poster intro."""
    n0 = len(clips)
    picks = [("t1", "Everything starts with Rajini", None, 2.6, "arun_t"), ("t2", "only Rajini can be the villain opposite Rajini", None, None, "arun_t"),
             ("t2", "His name was Rajinikanth", None, 5.6, "arun_t"),
             ("t2", "Being your greatest fan", None, None, "arun_t")]
    for k, (src, a_snip, b_snip, secs, cam) in enumerate(picks):
        la = find(a_snip)
        lb = find(b_snip) if b_snip else la
        a0 = la["s"]
        b0 = (la["s"] + secs) if secs else lb["e"]
        if b_snip:  # keep only up to the end of the "froze" sentence
            b0 = lb["s"] + 4.2
        talk(src, a0, b0, None, cid=f"hook{k}", cams=[[snap_in(src, a0, 0.6), cam]], tighten=0, fade_out=0.15)
    hk = clips[n0:]
    del clips[n0:]
    clips[0:0] = hk
    g("badge", {"clip": "hook0", "t": 0.2}, sum(c["out"] - c["in"] for c in hk) - 0.4, text="COMING UP", corner="tl")
    for k in range(len(hk)):
        cid = hk[k]["id"]
        g("flash", {"clip": cid, "t": 0}, 0.25, peak=0.75)
        s(f"{MINE}/slam.wav" if k < len(hk) - 1 else f"{MINE}/bigslam.wav", {"clip": cid, "t": 0}, -16)
    music.append({"file": f"{MINE}/massbed.wav", "from": 8, "start": {"clip": "hook0", "t": 0}, "end": {"clip": hk[-1]["id"], "t": hk[-1]["out"] - hk[-1]["in"]},
                  "rel": -20, "duck": 0.35, "fade_out": 0.3})
    # the poster intro follows the hook directly
    i = len(hk)
    clips.insert(i, {"id": "poster_intro", "insert": "4_previews/bday-v1/bday_poster_intro.mp4", "dur": 15.0, "rel": 1})


def bloopers():
    insert(f"{CARDS}/bloopers.mp4", 1.8, "bl_card", rel=-6)
    bl = [("t1", 0.0, 7.2, T1[0:3]), ("t1", 8.0, 25.5, T1[3:7]), ("t1", 699.0, 714.5, [T1[56]]), ("t2", 0.0, 17.8, T2[0:6])]
    for k, (src, a, b, lines) in enumerate(bl):
        talk(src, a, b, lines, cid=f"bl{k}", cams=[[a, "wide"]], snap=k not in (0, 3), tighten=0, fade_in=0.2, fade_out=0.4)
        g("badge", {"clip": f"bl{k}", "t": 0.1}, (b - a) - 0.3, text="BLOOPERS", corner="tr")
        s(f"{SFXD}/Rewind Sound Effect.mp3", {"clip": f"bl{k}", "t": 0}, -22, dur=0.7)
    stamp("50 GB left", "50 GB LEFT", corner="tl", where="start", dt=0.8)
    stamp("Carols are coming", "CAROLS INCOMING", corner="tl", where="start", dt=0.5)
    s(f"{ANIME}/Awkward Moment.mp3", said("Carols are coming", "start", 0.5), -20)
    music.append({"file": f"{MUS}/Run Amok.mp3", "start": {"clip": "bl_card", "t": 0}, "end": {"clip": "bl3", "t": 17.5}, "rel": -22, "duck": 0.45})
    insert(f"{CARDS}/end.mp4", 7.0, "end_card", rel=-4)


def build():
    chapters_6_to_8()
    bloopers()
    hook()
