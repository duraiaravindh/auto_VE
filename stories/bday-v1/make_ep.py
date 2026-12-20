"""HAPPY BIRTHDAY RAJINIKANTH SIR, the podcast episode (bday-v1): writes stories/bday-v1/work/bday_ep.json for engine/longform.py.

Running order (user decisions 2026-12-11: keep every meaningful exchange like a real podcast, host name tag "Durai",
Arun's card with "Photographer · Raana Dreams Photography", bloopers at the end):
cold open -> poster intro -> welcome (Arun intro cut in on "my brother, Arun") -> 17 chapters -> 1:30 AM -> bloopers -> end.
Cut: setup chat, the take-1 first try at the "cinema changes lives" question (BTS / Annaatthe slip) and the carols,
the take-2 restart chatter and noise pause, host's Jailer-on-Prime aside, pure repeats.
"""
import sys

sys.path.insert(0, "stories/bday-v1")
from bdaylib import *  # noqa
from script_lines import T1, T2

GRADE = "setparams=range=tv:color_primaries=bt2020:color_trc=arib-std-b67:colorspace=bt2020nc,zscale=t=linear:npl=400,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,hqdn3d=1.5:1.5:4:4"
ANGLES["t1"]["art"] = [1400, 0, 1600]  # the Rajini pop-art frame above Arun (take 1)
ANGLES["t2"]["art"] = [1380, 0, 1600]

# =========================== COLD OPEN ===========================
# (filled from take 2 in part 2 below; the hook needs its anchors)

# =========================== TAKE 1 ===========================
def take1():
    # --- welcome; the Arun intro cuts in right after "that is my brother, Arun"
    talk("t1", 26.0, 46.1, [H("Hi guys, welcome to our channel. Today on our channel, it's a special day. This is our first video podcast."),
                            H("What we are going to talk about today is someone very special. Today is actually his birthday."),
                            H("A die-hard fan of his is here with me, and that is my brother, Arun.")], cid="welcome",
         cams=[[26.0, "durai"], [36.5, "mid"]])
    g("name", {"clip": "welcome", "t": 1.0}, 4.5, name="DURAI", role="HOST", side="left")
    insert("4_previews/bday-v1/bday_arun_intro.mp4", 256 / 30, "arun_intro", rel=-1)
    talk("t1", 46.1, 84.0, [H("You all already know my brother; the two of us already posted a video when we went to Trichy."),
                            T1[10], T1[11], T1[12]], cid="welcome2", cams=[[46.1, "wide"], [52.0, "durai"], [70.0, "mid"]])
    g("name", {"clip": "welcome2", "t": 0.6}, 5.0, name="ARUN", role="PHOTOGRAPHER · RAANA DREAMS PHOTOGRAPHY", side="right")
    talk("t1", 84.0, 90.1, [T1[13], T1[14], T1[15]], cams=[[84.0, "wide"]])

    # --- 1. Everything starts with Rajini
    chapter("EVERYTHING STARTS WITH RAJINI", "A fan's personal motto")
    talk("t1", 90.1, 191.0, [T1[16], 106.1, T1[17], 122.1, T1[18], 131.1, T1[19], 151.1, T1[20], 158.1, T1[21], 164.1, T1[22], 176.1, H("Seeing your craze is what made me think: why shouldn't we do this podcast with Arun bro?"),
                                         H("For as long as I've known you, you go to all of Thalaivar's movies on the first day, or within two to three days."),
                                         H("So, we started today specifically intending to interview a die-hard devotee of Thalaivar.")],
         cid="c1")
    slam("Everything starts with Rajini", "EVERYTHING STARTS WITH RAJINI", corner="tl", big=True, dt=0.4)
    at = said("look behind you", "start")
    clips_over("t1", at[1] - 0.2, "wide", "art", 3.0)

    # --- 2. Born in the Rajini wave
    chapter("BORN IN THE RAJINI WAVE", "Since when?")
    talk("t1", 191.0, 310.0, [H("So, let's get into it. My first question for you is: since when did you become a die-hard Thalaivar fan?")]
         + [207.1, T1[25], 214.1, T1[26], 237.1, T1[27], 259.1, T1[28], 272.1, T1[29], 285.1, T1[30], 300.1, T1[31]], cid="c2")
    stamp("peak, peak, peak", "PEAK x 4", corner="tl", where="end", dt=-0.5)
    slam("back-to-back industry hits", "BAASHHA · ANNAMALAI · PADAYAPPA · ARUNACHALAM", corner="tr", sub="BACK-TO-BACK INDUSTRY HITS", size=84, dur=4.0)

    # --- 3. FDFS: ten tickets each
    chapter("FIRST DAY FIRST SHOW", "Ten tickets each")
    talk("t1", 326.0, 418.5, [H("Next, tell me about your experience watching Thalaivar's movies First Day First Show in theatres."),
                              H("Getting those tickets is very difficult. How do you manage to get them? And watching two shows in a single day?")]
         + [345.1, T1[34], 358.1, T1[35], 370.1, T1[36], 387.1, T1[37], 403.1, T1[38]], cid="c3")
    stamp("we'll book around 10 tickets", "10 TICKETS", corner="tr", dt=-0.2)
    stamp("We never sell them in the black market", "NO BLACK MARKET", corner="tl", tilt=5)
    music.append({"file": f"{MUS}/Sneaky Snitch.mp3", "start": {"clip": "c3", "t": 0}, "end": said("Spending a little", "end", 1.0), "rel": -24, "duck": 0.5})

    # --- 4. Why Rajini? Because he is Rajini
    chapter("WHY RAJINI?", "Because he is Rajini")
    talk("t1", 418.5, 525.0, [T1[39], 426.1, T1[40], 449.1, T1[41], 472.1, T1[42], 487.1, T1[43], T1[44]], cid="c4")
    talk("t1", 543.0, 575.7, [T1[46], 553.7, T1[47]], cid="c4b")
    slam("simply because he is Rajini", "BECAUSE HE IS RAJINI", corner="tr", big=True, dt=0.8)
    slam("consistent for nearly 50 years", "50 YEARS. CONSISTENT.", corner="tl", dt=0.8)
    music.append({"file": f"{MUS}/Inspired.mp3", "start": said("positive thinking", "start"), "end": {"clip": "c4b", "t": 30}, "rel": -25})

    # --- 5. "I am a Rajini fan"
    chapter("I AM A RAJINI FAN", "Day one at the office")
    talk("t1", 575.7, 652.8, [T1[48], 587.7, T1[49], 605.4, T1[50], 622.6, T1[51], 638.8, T1[52]], cid="c5")
    slam("Because I make sure to register", "NAME. FATHER'S NAME. RAJINI FAN.", corner="tr", sub="IT INDUCTION · DAY 1 · 2013", size=84)
    s(f"{ANIME}/Cartoony Point.mp3", said("Because I make sure to register", "start", 0.6), -20)


def clips_over(src, t, cam0, cam1, secs):
    """A push from cam0 to cam1 at source time t inside whichever kept clip holds it, held for secs, then back."""
    for c in clips:
        if c.get("src") == src and "cams" in c and c["in"] <= t and t + secs < c["out"] - 0.4:
            before = [x for x in c["cams"] if x[0] <= t + 1e-6][-1]
            back = before[3] if len(before) > 3 else before[1]
            c["cams"] = sorted([x for x in c["cams"] if not (t - 0.4 < x[0] < t + secs + 0.4)] + [[round(t, 2), cam0, "push", cam1], [round(t + secs, 2), back]],
                               key=lambda x: x[0])
            return
    print("no room for a push at", src, t)


if __name__ == "__main__":
    take1()
    if "t2" in sys.argv:
        import make_ep2  # noqa: take 2 chapters, cold open, bloopers
        make_ep2.build()
    import json
    json.dump(CH, open("stories/bday-v1/work/chapters.json", "w"), indent=1)
    finish("stories/bday-v1/work/bday_ep.json", "5_exports/bday-v1/happy_birthday_rajinikanth_sir.mp4", GRADE)
