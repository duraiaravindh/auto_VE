"""Talks with Yazhu, Ep 1 "the 6-year-old CEO" (yazhu-v1): writes stories/yazhu-v1/work/yazhu_ep.json for engine/longform.py.

Approved plan (2026-12-12, https://claude.ai/artifact/DtCCHEz6noCdhomgGbqeg2): one YouTube episode, regrouped by topic:
hook -> title -> welcome -> 1 Meet Yazhu ... 10 Message and song -> bloopers -> end card. Private names are bleeped
with a TOP SECRET stamp; the date-of-birth question and the office staff names are cut. Trichy is fine.
Times are take seconds (Whisper segments in work/loc.txt, words in work/words.txt); talk() snaps to real pauses.

python stories/yazhu-v1/make_ep.py [sample]     "sample" = hook, title, welcome, chapter 1, end card only
"""
import sys

sys.path.insert(0, "stories/yazhu-v1")
from yazhulib import *  # noqa

SAMPLE = "sample" in sys.argv


# =========================== HOOK + TITLE ===========================
def hook():
    """Four lines from later in the episode, cut hard with a crayon flash, then the show title with the jingle."""
    picks = [(1239.2, 1241.9, "I want to become the CEO of dad's office.", "yc"), (1446.9, 1449.3, "Watch on YouTube.", "yt"),
             (1299.3, 1301.9, "I still have many more birthdays to come.", "yc"), (272.0, 275.3, "At school, if they ask us to write one page, I write two pages.", "yt")]
    n0 = len(clips)
    for k, (a, b, text, cam) in enumerate(picks):
        a2, b2 = y_span(a)
        a2, b2 = round(a2 - 0.15, 2), round(b2 + 0.25, 2)
        talk(a2, b2, [Y(text)], cid=f"hook{k}", cams=[[a2, cam]], tighten=0, snap=False, fade_in=0.05, fade_out=0.12)
    hk = clips[n0:]
    del clips[n0:]
    clips[0:0] = hk
    total = sum(c["out"] - c["in"] for c in hk)
    g("badge", {"clip": "hook0", "t": 0.15}, total - 0.3, text="COMING UP", color="purple")
    for k in range(1, len(hk)):
        g("wipe", {"clip": hk[k]["id"], "t": -0.3}, 0.6, colors=["#ff4f9a", "#ffd23f", "#8b5cf6"])
        s(f"{ANIME}/Funny Whoosh.mp3", {"clip": hk[k]["id"], "t": -0.3}, -20)
    music.append({"file": f"{MUS}/Monkeys Spinning Monkeys.mp3", "start": {"clip": "hook0", "t": 0}, "end": {"clip": hk[-1]["id"], "t": hk[-1]["out"] - hk[-1]["in"]},
                  "rel": -21, "duck": 0.45, "fade_out": 0.3})
    # title card right after the hook
    clips.insert(len(hk), {"id": "title", "card": 4.6})
    g("title", {"clip": "title", "t": 0}, 4.6, top="Talks with", title="YAZHU", sub="A KIDS PODCAST")
    s(f"{MINE}/jingle.wav", {"clip": "title", "t": 0.05}, -9)
    s(f"{MH}/Approach/Swooshy Approach 01.wav", {"clip": "title", "t": 0}, -22)


# =========================== WELCOME ===========================
def welcome():
    talk(27.0, 36.3, [ln(7), 32.3, H("My little guest today is (secret) bro's daughter.")], cid="welcome", snap=False,
         cams=[[27.0, "hc"]], fade_in=0.1)
    bleep_voiced(34.98, 35.32)
    g("name", {"clip": "welcome", "t": 0.8}, 4.4, name="DURAI", role="HOST", color="purple", doodle="star", **dict(zip(("x", "y"), place(28.0, 900, 330, ("tr", "tc", "ml", "mr")))))
    s(f"{ANIME}/Cute Appearance 1.mp3", {"clip": "welcome", "t": 0.8}, -20)
    talk(38.2, 49.4, [ln(9), 47.3, ln(10)], cid="welcome2", cams=[[38.2, "two"], [47.2, "yc"]])
    at = said("Yaazhini Talks channel", "start")
    xy = place(at[1] + 0.3, 1200, 330, ("tl", "tc", "ml"))
    g("name", [SRC, at[1] + 0.2], 4.6, name="YAZHU", role="6 · CREATOR OF YAAZHINI TALKS", color="pink", doodle="heart", x=xy[0], y=xy[1])
    s(f"{ANIME}/Cute Appearance 1.mp3", [SRC, at[1] + 0.2], -19)
    music.append({"file": f"{MUS}/Carefree.mp3", "start": {"clip": "welcome", "t": 0}, "end": [SRC, 49.2], "rel": -25, "duck": 0.5})


# =========================== 1. MEET YAZHU ===========================
def meet():
    cid = chapter("MEET YAZHU", "Name, age and favourite things", ["heart", "apple", "idiyappam", "egg", "orange"])
    talk(81.1, 93.2, [H("What is your name?"), 82.3, ln(20), 84.3, ln(21), 87.3, ln(22), 90.7, H("Six years. Okay.")], cid="m1")
    sticker(said("Six years.", "start", 0.3)[1], "6 YEARS OLD", color="yellow", size=96, doodle="balloon", sound="twinkle")
    # tight cut (2026-12-13): the parents' names (all bleeped) and the apple question are dropped
    wipe("m4")
    talk(118.2, 143.0, [ln(30), 122.4, ln(31), 124.9, ln(32), 137.2, ln(33), 141.9, H("Pink and purple. Okay.")], cid="m4", snap=False)
    t = said("Idiyappam.", "start", 0.5)[1]
    sticker(t, "IDIYAPPAM GANG", color="yellow", size=104, doodle="idiyappam", sound="point", dur=3.0)
    t = said("Pink, purple.", "start", 0.3)[1]
    sticker(t, "PINK + PURPLE", color="pink", size=100, doodle="heart", sound="twinkle", dur=2.8)
    wipe("m6")
    talk(445.2, 464.4, [H("What is your favourite snack?"), 449.0, ln(97), 450.0, ln(98), 456.0, ln(99), 461.0, ln(100), 462.1, H("Egg? Okay.")], cid="m6")
    t = said("That's a fruit, right?", "start", 0.6)[1]
    sticker(t, "SNACK? IT'S A FRUIT.", color="orange", size=92, doodle="orange", sound="q", dur=3.0)
    t = said("Egg.", "start", 0.2)[1]
    sticker(t, "PROTEIN POWER", color="mint", size=92, doodle="egg", sound="twinkle", dur=2.6)
    music.append({"file": f"{MUS}/Fluffing a Duck.mp3", "start": {"clip": "m1", "t": 0}, "end": [SRC, 464.0], "rel": -25, "duck": 0.5})


def end_card():
    card("end", 7.0)
    g("end", {"clip": "end", "t": 0}, 7.0, title="THANK YOU YAZHU!", foot="See you in the next video!")
    s(f"{MINE}/jingle.wav", {"clip": "end", "t": 0.3}, -12)


if __name__ == "__main__":
    welcome()
    meet()
    if not SAMPLE:
        import make_rest  # chapters 2-10 and bloopers
        make_rest.build()
    end_card()
    hook()
    out = "5_exports/yazhu-v1/talks_with_yazhu_ep1" + ("_sample" if SAMPLE else "_tight") + ".mp4"  # tight cut 2026-12-13; full 22-min script in work/make_ep_full.py
    finish("stories/yazhu-v1/work/yazhu_dry.json" if "dry" in sys.argv else "stories/yazhu-v1/work/yazhu_ep.json", out)
    with open("stories/yazhu-v1/work/align.txt", "w", encoding="utf-8") as f:
        for r in ALIGN_LOG:
            f.write(f"{r[0]:8.1f} {r[1]} {('%.2f' % r[3]) if r[3] is not None else '  --  ':>8} {('%.2f' % r[4]) if r[4] is not None else '':>8}  {r[2]}\n")
