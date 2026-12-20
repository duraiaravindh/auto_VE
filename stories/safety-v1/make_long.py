"""Writes stories/safety-v1/plan_long.json for engine/reel5_build.py (composition ViewfinderWide.tsx, id SafetyLong, 2560x1440).

YouTube long version of "Creative risk, not life risk": the whole conversation in 12 chapters, same rules as the Reel:
general awareness, nobody blamed, the incident not named. Cut: the news clip, setup chatter, the Margazhi schedule and
wedding dates, the Kerala specifics, "photographer missing / drowning", the boat-driver part, "body recovered after
two days", the end laugh (no bloopers) and the channel intro. Raw-take seconds throughout; subtitle text is the user's
English transcript, shortened into lines and timed from work/timing_long.txt (Whisper translate windows) and the pauses.

python stories/safety-v1/make_long.py   ->  plan_long.json + work/safetylong_music.wav (the music bed)
"""
import json
import statistics
import subprocess

RAW = "1_raw/VID20261214222711.mp4"
B = "2_broll/photo_broll.mp4"
MUS = "2_broll/library/music_cc"
M = "2_broll/library/sound_effects/Sound Effects/Mister Horse Free SFX"
SHUTTER, ROLL = f"{M}/Click/Camera Shutter Click 01.wav", f"{M}/Click/Camera Roll Click 01.wav"
SWOOSH, BOOM = f"{M}/Swoosh/Swoosh 01 - 03.wav", f"{M}/Boom/Soft/Soft Cinematic Boom 03.wav"
PAUSES = json.load(open("stories/safety-v1/work/pauses.json"))["pauses"]
FPS = 30

# ---- faces (left = Aravindh, right = Arun) ----------------------------------------------------------------------
rows = [json.loads(l) for l in open("stories/safety-v1/work/faces_1fps.jsonl", encoding="utf-8") if l.startswith("{")]
FACES = []
for r in rows:
    fs = sorted([f for f in r["faces"] if f[2] > 40], key=lambda f: f[0])
    FACES.append((fs[0], fs[-1]) if len(fs) >= 2 else (None, None))


def face(who, a, b):
    k = 1 if who == "arun" else 0
    pts = [FACES[i][k] for i in range(int(a), min(int(b) + 1, len(FACES))) if FACES[i][k]]
    if not pts:
        pts = [FACES[i][k] for i in range(int(a) - 8, min(int(b) + 9, len(FACES))) if FACES[i][k]]
    return round(statistics.median((f[0] + f[2] / 2) / 1280 for f in pts), 4), round(statistics.median((f[1] + f[3] / 2) / 720 for f in pts), 4)


# ---- the cut ------------------------------------------------------------------------------------------------------
# v2: cold open leads with the near miss (the wave, the groom catching her), then "1000 photos / only one life".
# v2 trims repeats (word timings + loudness checked): "that becomes a big problem", "rather than photos, Reels",
# "that's what's right / not allowed? don't shoot" (kept once), "got 10 photos? fine", the ch5 "creative field ->
# risky field" recap, the second "1000 photos, 100 clients" list, the first "spoiled their day", "that's my opinion",
# the 11 s "do something new, present, document" detour, the second "if not today, tomorrow", two closing gaps.
COLD = [[578.85, 590.9], [490.12, 492.9], [512.5, 514.66]]
PARTS = [
    [97.6, 109.42],    # Aravindh: do they really take that much risk? have you seen this?
    [191.9, 200.0],    # Arun: many incidents like this, one or two a year
    [205.35, 235.27],  # creative field turned risky / Aravindh / enthusiasm, passion
    [239.0, 245.93],   # competition, something for a Reel
    [251.05, 310.5],   # adventurous .. clients .. safety analysis .. don't shoot where not allowed
    [314.75, 320.6],   # or shoot when they allow it
    [344.47, 367.96],  # awareness: we forget, control the excitement, patiently
    [371.76, 378.15],  # 10 good photos is enough; that's the mindset
    [388.3, 504.76],   # responsibility .. the rule .. if you're not there, nothing can be done
    [512.48, 528.9],   # your life is only one .. couples end up in trouble
    [533.0, 602.06],   # trying something new spoils their day .. special day .. near miss .. a life can't be given back
    [606.0, 689.1],    # how I shoot .. the bigger cost
    [711.8, 722.1],    # 90% are passionate and dedicated
    [733.0, 743.0],    # that passion should never become a life risk
    [745.0, 772.4],    # another client, safely .. safety 100% first .. Aravindh's close
    [773.05, 777.1],
    [777.65, 779.5],
]
TAIL = 12.0

CHAPTERS = [  # n, title, raw start (the card sits over the first ~2 s of the chapter, voice and subtitles running)
    (1, "The question", 97.6),
    (2, "A creative field turned risky", 191.9),
    (3, "Why it happens", 225.66),
    (4, "Safety analysis", 267.0),
    (5, "Awareness", 344.47),
    (6, "The photographer's responsibility", 388.3),
    (7, "The rule", 471.3),
    (8, "Their special day", 517.1),
    (9, "A near miss", 555.37),
    (10, "How I shoot", 606.0),
    (11, "The bigger cost", 648.8),
    (12, "Safety first", 711.8),
]
CARD = 2.0


# ---- subtitles ----------------------------------------------------------------------------------------------------
def snap(t, r=0.6):
    """move a line boundary to the middle of the nearest pause within r seconds"""
    best = min(PAUSES, key=lambda p: abs((p[0] + p[1]) / 2 - t))
    m = (best[0] + best[1]) / 2
    return round(m, 2) if abs(m - t) <= r else t


def block(a, b, *lines, who="arun"):
    """lines spread over [a, b] by length (speech time only), inner boundaries snapped to pauses"""
    n = sum(len(l) for l in lines)
    out, t = [], a
    for i, l in enumerate(lines):
        e = b if i == len(lines) - 1 else snap(a + (b - a) * sum(len(x) for x in lines[:i + 1]) / n)
        out.append([round(t, 2), round(e, 2), l, who])
        t = e
    return out


AR = "aravindh"
SUBS = [
    *[[f"c{a}", f"c{b}", t, w] for a, b, t, w in block(578.85, 590.9, "The wave hit. By a narrow miss, the girl would have been swept away.",
                                                    "Just in time, the groom caught hold of her.", "Otherwise, it would have become a *life risk*.")],
    ["c490.12", "c492.9", "If you're alive, you can take *1000 more photos*.", "arun"],
    ["c512.5", "c514.66", "But your life is *only one*.", "arun"],
    # 1 the question
    [97.6, 100.4, "Do they really take *that much risk*?", AR],
    [100.4, 104.6, "Every year I see one or two news items like this.", AR],
    [105.29, 109.42, "As a photographer, have you seen something like this?", AR],
    # 2 a creative field turned risky
    *block(191.9, 200.0, "If you look at it, many incidents like this happen.", "At least *one or two a year*."),
    [205.35, 209.46, "So, as far as photography is concerned,", "arun"],
    [209.46, 213.9, "this is a *creative field*, right?", "arun"],
    [213.9, 218.6, "But a creative field has turned into a *risky field*.", "arun"],
    [219.53, 222.7, "It really has changed.", AR],
    [222.7, 225.6, "But taking that much risk, to the extent of dying...", AR],
    # 3 why it happens
    [225.66, 230.5, "The first thing is the photographer's *enthusiasm*.", "arun"],
    [230.5, 235.27, "Too much enthusiasm. *Extreme passion*.", "arun"],
    [239.0, 243.3, "Another is *business competition*, always doing something new,", "arun"],
    [243.3, 246.0, "something just for a *Reel*.", "arun"],
    *block(251.0, 263.3, "Then they think they should do something *adventurous*,", "so photographers attempt something different like that."),
    [263.5, 266.8, "So that is one of the *biggest reasons*.", "arun"],
    # 4 safety analysis
    *block(266.8, 274.0, "Then, look at the clients.", "The client doesn't know about this work."),
    *block(274.0, 284.2, "If we choose a location, how much safety is there?", "Whether it's a street, or even a studio,"),
    [284.2, 286.3, "we must do a *safety analysis*.", "arun"],
    *block(286.3, 294.2, "We do night shoots or early morning shoots.", "Mostly where the *crowd is very low*."),
    *block(294.2, 300.05, "So do a safety analysis.", "It's especially good for the *couple*."),
    [300.05, 306.1, "And we carry all our gear, so it's good for us too.", "arun"],
    [306.1, 308.0, "Sometimes, certain places won't allow it.", "arun"],
    [308.0, 310.5, "Don't shoot where it's *not allowed*.", "arun"],
    [314.75, 320.6, "Or shoot wherever and whenever they allow it.", "arun"],
    # 5 awareness
    [344.47, 347.6, "Once we start working, we *forget*.", "arun"],
    [347.6, 349.97, "We forget *where we are*.", "arun"],
    [349.97, 356.53, "When we see a location like that, a photographer gets *excited*.", "arun"],
    [356.53, 359.99, "But we have to *control* that excitement.", "arun"],
    [359.99, 364.64, "In locations like this, be *100% safe*.", "arun"],
    [364.64, 367.96, "No rush. Shoot *patiently*.", "arun"],
    [371.76, 375.52, "*10 good photos* is enough.", "arun"],
    [375.52, 378.15, "That's the mindset we need.", "arun"],
    # 6 the photographer's responsibility
    *block(388.3, 405.43, "Now, when a client comes to us, the client doesn't know.", "For them, this isn't day-to-day work. For us, it is.",
           "We go to different locations, we meet different clients and people.", "So from *experience*, we know what is risky and what isn't."),
    *block(405.43, 417.4, "Doing that *risk analysis* is also our job.", "The client has a part, but the photographer has a *responsibility* too."),
    [417.4, 419.43, "Yes, I understand, brother.", AR],
    [419.43, 424.06, "Then, clients will ask for things.", "arun"],
    [424.06, 430.06, "But whether to do it, the photographer must *explain* to the client.", "arun"],
    [430.06, 432.06, "After that, it's their final decision.", "arun"],
    *block(432.06, 442.06, "If a client comes for a photoshoot, 100% genuinely,", "they are coming because they *trust* me."),
    [442.06, 447.0, "I must definitely *guarantee* their safety.", "arun"],
    [447.0, 453.0, "So we do all the preparations accordingly.", "arun"],
    *block(453.0, 465.0, "However good a photo you might get by going there,", "however superb or awesome the frame,"),
    [465.0, 471.3, "there's *no necessity* to take a life risk for it.", "arun"],
    # 7 the rule
    [471.3, 477.14, "That's very important. What I tell photographers is this:", "arun"],
    [477.14, 479.0, "Take *creative risks*.", "arun"],
    [479.0, 483.0, "Test many shots. Experiment. Do whatever you want.", "arun"],
    [483.0, 489.58, "But don't take *life risks*. Don't take physical risks.", "arun"],
    [489.58, 493.0, "Because if you're alive, you can take *1000 more photos*.", "arun"],
    [493.0, 497.0, "You can take lakhs of photos, tell lakhs of stories.", "arun"],
    [497.0, 502.1, "You can meet 1000 more clients, go to many locations.", "arun"],
    [502.1, 504.76, "But if you're not there, *nothing* can be done.", "arun"],
    [512.48, 514.66, "But your life is *only one*.", "arun"],
    [514.66, 517.0, "So that's what we must keep safe.", "arun"],
    # 8 their special day
    *block(517.1, 528.9, "And sometimes, as in some past incidents, the couple ends up in trouble.",
           "Boats have capsized and caused problems for couples."),
    [533.0, 541.76, "Trying something new, we end up *spoiling their day*.", "arun"],
    *block(541.76, 554.9, "For them, that special day comes *only once*.", "As much as we think about presenting it beautifully,",
           "we must think equally about presenting it *safely*."),
    # 9 a near miss
    *block(555.37, 567.0, "Many times when we shoot at the beach, waves crash in.", "Once, I was shooting here in Thiruvanmiyur."),
    *block(567.0, 574.0, "Nearby, another couple was shooting with another team.", "I saw this in person. A wave came crashing in."),
    [574.0, 579.0, "It was around a full moon or new moon, when waves are stronger.", "arun"],
    *block(579.0, 589.3, "The wave hit. By a narrow miss, the girl would have been swept away.", "Just in time, the groom caught hold of her."),
    *block(589.3, 593.86, "Otherwise, it would have become a *life risk*.", "If not this, another set of photos."),
    [593.86, 596.6, "If not today, *tomorrow*. It's not going anywhere.", "arun"],
    [596.6, 602.06, "But if a life is lost, *nobody can give it back*.", "arun"],
    # 10 how I shoot
    [606.0, 612.0, "When I look at all this... I've done shoots like this too. But is it 100% safe?", "arun"],
    [612.0, 615.0, "As much as possible, I shoot in *setups*.", "arun"],
    [615.0, 622.0, "In a studio, or even recently at a location, it was a setup.", "arun"],
    [622.0, 631.0, "That way, the risk is very, very low. Life risk is *very low*.", "arun"],
    [631.0, 637.0, "Even then, I personally check if it's *safe for the couple*.", "arun"],
    [637.0, 642.0, "So that's the point. We are in a creative field.", "arun"],
    [642.0, 648.8, "There should be *no physical risk*. Only *creative risk*.", "arun"],
    # 11 the bigger cost
    [648.8, 655.0, "If we try things like this, even what we have gets ruined.", "arun"],
    [655.0, 660.0, "Tomorrow, clients will say, “We don't want a pre-wedding shoot.”", "arun"],
    [660.0, 664.0, "“Keep the wedding shoot simple.” And the business gets ruined.", "arun"],
    [664.0, 668.0, "Business gets ruined, and *life* gets ruined too.", "arun"],
    [668.0, 670.42, "So many families depend on this.", "arun"],
    [670.42, 673.0, "Your family depends on you.", "arun"],
    [673.0, 675.35, "You are the *only one* for your family.", "arun"],
    [675.35, 681.6, "So always keep that in mind when you do photoshoots.", "arun"],
    [681.6, 683.82, "Okay, brother.", AR],
    [683.82, 689.1, "This isn't just from this incident. This is what I *follow*.", "arun"],
    # 12 safety first
    *block(711.8, 722.1, "Genuinely, almost all photographers, 90% of them,", "are very *passionate* and very *dedicated*."),
    [733.0, 743.0, "So that passion and dedication should never become a *life risk* for you.", "arun"],
    [745.0, 749.84, "You can try it with another client. But it must be done *safely*.", "arun"],
    [749.84, 752.1, "Safety is *100% first*.", "arun"],
    [752.1, 755.2, "The photographer's life or the couple's life,", "arun"],
    [755.2, 758.05, "everyone has *only one life*.", "arun"],
    [758.05, 762.05, "So we must handle that safely.", "arun"],
    [762.05, 766.37, "Only then will it be good, and business will be good too.", "arun"],
    [766.37, 768.05, "Nobody will have any fear.", "arun"],
    [768.05, 770.3, "Correct, I understand, brother.", AR],
    [770.3, 777.1, "So, share this video with your *photographer friends*.", AR],
    [777.1, 779.5, "Take care. Bye.", AR],
]
for s in SUBS:
    assert len(s[2].replace("*", "")) <= 80, s


def raw(t):
    return float(t[1:]) if isinstance(t, str) else t


# ---- overlays (drawn in a panel on the free side of a close Arun shot) ---------------------------------------------
def head(a, b, lines, kicker=None):
    return {"type": "head", "start": a, "end": b, "y": 250, "w": 760, "side": "right", **({"kicker": kicker} if kicker else {}), "lines": lines}


OVERLAYS = [
    {"type": "hook", "start": "c578.85", "end": "c514.66", "y": 120, "text": "photographers, watch this"},
    {"type": "count", "start": "c490.12", "end": "c514.66", "y": 250, "side": "right", "instant": True, "from": 1000, "countAt": "c512.6", "countDur": 1.0,
     "label1": "PHOTOS", "label2": "LIFE", "kicker1": "if you're alive", "kicker2": "but only one"},
    {"type": "tag", "start": 100.6, "end": 105.0, "name": "Aravindh", "role": "asks", "y": 250, "x": 1500},
    {"type": "tag", "start": 192.3, "end": 197.2, "name": "Arun", "role": "photographer", "y": 250, "x": 1720},
    head(209.6, 216.4, [["a creative field", 209.8, "mid"], ["turned risky.", 214.0, "accent"]], "photography"),
    {"type": "focus", "x": 420, "start": 227.8, "end": 260.0, "y": 270, "kicker": "what pushes us",
     "items": [["enthusiasm", 228.0], ["extreme passion", 232.6], ["competition", 240.2], ["“for the reel”", 244.0], ["something adventurous", 252.5]]},
    {"type": "focus", "x": 420, "start": 274.3, "end": 300.0, "y": 270, "kicker": "before the shoot",
     "items": [["check the location", 275.0], ["safety analysis", 284.3], ["night or early morning", 286.6], ["low crowd", 290.6]]},
    head(308.2, 320.5, [["Don't shoot.", 309.4, "accent"]], "not allowed?"),
    head(356.6, 359.95, [["Control", 356.7, "big"], ["the excitement.", 357.3, "italic"]]),
    head(364.8, 367.9, [["Shoot patiently.", 365.0, "mid"]], "no rush"),
    {"type": "frames", "start": 371.8, "end": 375.5, "y": 230, "side": "right", "fillAt": 371.95, "fillDur": 1.3, "wordAt": 373.6, "kicker": "shot count", "word": "enough."},
    head(394.3, 405.3, [["We know", 395.0, "mid"], ["from experience.", 395.6, "italic"]], "the client doesn't know"),
    head(409.5, 417.3, [["is our job.", 409.8, "accent"]], "risk analysis"),
    head(441.5, 446.9, [["Guarantee", 442.3, "big"], ["their safety.", 442.8, "italic"]], "they come trusting you"),
    head(464.6, 471.2, [["No life risk.", 465.3, "accent"]], "however awesome the frame"),
    {"type": "versus", "start": 477.2, "end": 489.5, "y": 240, "x": 190, "scale": 0.85, "tickAt": 477.6, "rightAt": 483.3, "crossAt": 484.1},
    head(512.6, 514.66, [["only one.", 512.75, "accent"]], "your life is"),
    head(533.3, 541.6, [["their day.", 533.9, "accent"]], "don't spoil"),
    head(546.3, 554.4, [["Beautifully.", 547.0, "mid"], ["Safely.", 550.5, "accent"]], "their special day"),
    head(574.1, 579.0, [["stronger waves.", 574.6, "mid"]], "full moon, new moon"),
    head(589.5, 593.8, [["a life risk.", 589.9, "accent"]], "otherwise"),
    head(594.0, 602.0, [["tomorrow.", 594.3, "big"], ["A life can't be given back.", 597.4, "italic"]], "if not today"),
    {"type": "focus", "x": 420, "start": 611.6, "end": 637.0, "y": 270, "kicker": "how I shoot",
     "items": [["setups", 612.5], ["studio", 616.0], ["low risk", 622.5], ["check it's safe", 631.5]]},
    head(642.1, 648.6, [["No physical risk.", 642.3, "mid"], ["Only creative risk.", 643.8, "accent"]]),
    head(655.2, 663.8, [["“No pre-wedding shoot.”", 655.5, "italic"]], "clients will say"),
    head(664.1, 669.9, [["the business,", 664.4, "mid"], ["and a life.", 666.2, "accent"]], "one risk can ruin"),
    head(670.5, 675.2, [["your family", 670.6, "mid"], ["depends on you.", 671.2, "accent"]], "remember"),
    head(715.3, 722.05, [["passionate.", 716.0, "mid"], ["dedicated.", 718.5, "accent"]], "90% of photographers are"),
    head(734.3, 742.2, [["never become", 735.0, "mid"], ["a life risk.", 736.0, "accent"]], "let that passion"),
    head(750.1, 755.15, [["Safety", 750.2, "big"], ["100% first.", 750.9, "accent"]]),
    {"type": "focus", "x": 420, "start": 758.1, "end": 768.0, "y": 270, "kicker": "remember",  # the recap
     "items": [["do a safety analysis", 758.3], ["control the excitement", 761.0], ["no life risk", 763.6]]},
]
# chapter 1 has the title card, so its label sits in the frame
OVERLAYS.append({"type": "chapter", "start": 100.7, "end": 104.5, "n": "01", "text": "the question"})

# ---- scenes ---------------------------------------------------------------------------------------------------------
SCENES = [{"type": "title", "start": 97.6, "end": 100.6, "kicker": "a conversation on photoshoot safety", "title": "Creative risk, not life risk.",
           "line": "A photographer on shooting safely", "credit": "Arun, photographer  ·  with Aravindh", "subs": True}]
for n, title, t in CHAPTERS[1:]:
    SCENES.append({"type": "chapter", "start": t, "end": round(t + CARD, 2), "n": f"{n:02d}", "title": title, "subs": True})
BROLL = [
    {"name": "safety_wave", "file": B, "from": 10.0, "seconds": 1.44, "size": "1080:1920", "vf": "setpts=1.45*PTS,minterpolate=fps=30:mi_mode=mci"},
    {"name": "safety_lake", "file": B, "from": 0.2, "seconds": 1.83, "size": "1080:1920"},
    {"name": "safety_shoot", "file": B, "from": 5.95, "seconds": 3.67, "size": "1080:1920"},
    {"name": "safety_camera", "file": B, "from": 15.95, "seconds": 2.66, "size": "1080:1920", "vf": "setpts=1.8*PTS,minterpolate=fps=30:mi_mode=mci"},
    {"name": "safety_sunset", "file": B, "from": 28.2, "seconds": 2.77, "size": "1080:1920", "vf": "setpts=4.2*PTS,minterpolate=fps=30:mi_mode=mci"},
]
SCENES.append({"type": "broll", "clip": "safety_wave", "start": "c579.0", "end": "c580.4", "subs": True, "label": "illustration"})
for clip, a in [("safety_wave", 217.1), ("safety_shoot", 346.47), ("safety_lake", 350.0), ("safety_camera", 502.1), ("safety_wave", 572.5), ("safety_sunset", 755.2)]:
    sec = next(c["seconds"] for c in BROLL if c["name"] == clip)
    SCENES.append({"type": "broll", "clip": clip, "start": a, "end": round(a + sec - 0.04, 2), "subs": True, "label": "illustration"})
SCENES.append({"type": "end", "start": 779.35, "end": 779.5, "kicker": "a gentle reminder", "title": "Safety first.",
               "line": "Creative risk, yes. Life risk, never.", "share": "Share this with a photographer friend.",
               "handle": "@experience_durai", "credit": "Arun, photographer  ·  with Aravindh"})

# ---- shots: cut at line starts, every ~5-9 s; a close Arun frame (panel on the right) whenever a graphic is up ------
WIDE_CX, WIDE_CY = 0.47, 0.40


def framing(kind, a, b):
    if kind == "wide":
        return {"layout": "wide", "cx": WIDE_CX, "cy": WIDE_CY, "zoom": 1.0, "fy": 0.42}
    if kind == "two":
        return {"layout": "wide", "cx": WIDE_CX, "cy": WIDE_CY, "zoom": 1.18, "fy": 0.42}
    who = "aravindh" if kind == "aravindh" else "arun"
    cx, cy = face(who, a, b)
    zoom = {"arun": 1.66, "arunT": 1.95, "aravindh": 1.62}[kind]
    if who == "arun":  # Arun at 38% across (panel on the right); lean right -> zoom in just enough, never past 2.0 (sharpness)
        zoom = round(min(max(zoom, 0.62 / (1 - cx) + (0.15 if kind == "arunT" else 0)), 2.0), 3)
    return {"layout": "single", "cx": cx, "cy": cy, "zoom": zoom, "fx": 0.62 if who == "aravindh" else 0.38, "fy": 0.42}


def in_part(t):
    return any(a <= t < b for a, b in PARTS)


starts = sorted({raw(s[0]) for s in SUBS if not isinstance(s[0], str)} | {o["start"] for o in OVERLAYS if not isinstance(o["start"], str)}
                | {o["end"] for o in OVERLAYS if not isinstance(o["end"], str) and in_part(o["end"] + 0.05)}
                | {a for a, b in PARTS} | {s["end"] for s in SCENES if s["type"] in ("chapter", "title") and in_part(s["end"])})
SPEAKER = [(raw(s[0]), raw(s[1]), s[3]) for s in SUBS if not isinstance(s[0], str)]


def speaker(t):
    for a, b, w in SPEAKER:
        if a - 0.05 <= t < b:
            return w
    return "arun"


def graphic(t):
    return any(o["type"] != "chapter" and not isinstance(o["start"], str) and o["start"] - 0.05 <= t < o["end"] for o in OVERLAYS)


def card(t):
    return any(s["start"] - 0.05 <= t < s["end"] - 0.05 for s in SCENES if s["type"] in ("chapter", "title", "broll") and not isinstance(s["start"], str))


def push(at, a, b):
    """the near miss: one slow push-in on Arun, no cuts, music dipped underneath"""
    f = framing("arun", a, b)
    return {"at": at, **f, "zoomTo": round(min(f["zoom"] + 0.25, 2.05), 3)}


NEAR = (579.0, 589.3)
SHOTS = [
    push("c578.85", 579, 590),
    {"at": "c490.12", **framing("arun", 490, 493), "shutter": True},
    {"at": "c512.5", **framing("arunT", 512, 515), "zoomTo": 2.08, "focus": True},
]
CHAP_T = {t for _, _, t in CHAPTERS}
last_t, last_kind, cycle = -99, None, 0
ARUN_CYCLE = ["wide", "arun", "two", "arunT", "wide", "arun"]
for i, t in enumerate(starts):
    if abs(t - NEAR[0]) < 0.01:
        SHOTS.append(push(t, *NEAR))
        last_t, last_kind = t, "arun"
        continue
    if NEAR[0] < t < NEAR[1]:
        continue
    nxt = starts[i + 1] if i + 1 < len(starts) else t + 8
    end = next((b for a, b in PARTS if a <= t < b), t + 8)
    need = "aravindh" if speaker(t) == AR else ("arun" if graphic(t) else None)
    jump = t in {a for a, b in PARTS}
    turn = (need == "aravindh") != (last_kind == "aravindh")
    if not jump and not turn and t - last_t < 4.5 and not (graphic(t) and last_kind not in ("arun", "arunT", "aravindh")):
        continue
    if need == "aravindh":
        kind = "aravindh" if last_kind != "aravindh" else "wide"
    elif need == "arun":
        kind = "arunT" if last_kind == "arun" else "arun"
    else:
        kind = ARUN_CYCLE[cycle % len(ARUN_CYCLE)]
        cycle += 1
        if kind == last_kind:
            kind = ARUN_CYCLE[cycle % len(ARUN_CYCLE)]
            cycle += 1
    if card(t) and not jump:
        continue
    shot = {"at": t, **framing(kind, t, min(nxt + 3, end))}
    if t in CHAP_T or any(abs(t - s["end"]) < 0.01 for s in SCENES if s["type"] == "chapter"):
        shot["shutter"] = True
    SHOTS.append(shot)
    last_t, last_kind = t, kind

# a shot shorter than 1.5 s hands its start to the next shot (keeps forced cuts at graphics and part starts)
i = sum(isinstance(x["at"], str) for x in SHOTS)
while i < len(SHOTS) - 1:
    if SHOTS[i + 1]["at"] - SHOTS[i]["at"] < 1.5:
        SHOTS[i + 1]["at"] = SHOTS[i]["at"]
        SHOTS[i + 1]["shutter"] = SHOTS[i + 1].get("shutter") or SHOTS[i].get("shutter")
        del SHOTS[i]
    else:
        i += 1

# ---- sound ----------------------------------------------------------------------------------------------------------
SFX = [{"at": "c512.6", "file": BOOM, "db": -16}, {"at": "c513.6", "file": SHUTTER, "db": -15}]
for n, title, t in CHAPTERS:
    SFX.append({"at": t, "file": SHUTTER, "db": -14})
for s in SCENES:
    if s["type"] == "broll":
        SFX.append({"at": s["start"], "file": SWOOSH, "db": -23})
for o in OVERLAYS:
    if o["type"] == "focus":
        SFX += [{"at": it[1], "file": SHUTTER, "db": -21} for it in o["items"]]
    if o["type"] == "head" and o["lines"][-1][2] == "accent":
        SFX.append({"at": o["lines"][-1][1], "file": SHUTTER, "db": -20})
SFX += [{"at": 371.95, "file": ROLL, "db": -18}, {"at": 373.6, "file": SHUTTER, "db": -17}, {"at": 477.6, "file": SHUTTER, "db": -18},
        {"at": 484.1, "file": BOOM, "db": -20}, {"at": 512.75, "file": BOOM, "db": -18}, {"at": "end", "file": SHUTTER, "db": -15}]

# output time of a raw time (same rule as the builder) for the music changes
ALL = [(a, b, True) for a, b in COLD] + [(a, b, False) for a, b in PARTS]


def out(t, cold=False):
    o = 0
    for a, b, c in ALL:
        if c == cold and a <= t <= b:
            return o + t - a
        o += b - a
    raise SystemExit(t)


TOTAL = sum(b - a for a, b, _ in ALL) + TAIL
# calm piano bed, one track per stretch with 3 s crossfades: Gymnopedie -> Dreamer (ch5) -> Touching Moments (ch8) -> Inspired (ch12)
TRACKS = [("Gymnopedie No 1.mp3", 0.0), ("Dreamer.mp3", out(344.47)), ("Touching Moments Two - Higher.mp3", out(517.1)), ("Inspired.mp3", out(711.8))]
inputs, chain = [], []
for i, (f, t0) in enumerate(TRACKS):
    t1 = TRACKS[i + 1][1] + 3 if i + 1 < len(TRACKS) else TOTAL + 1
    dur = t1 - t0
    inputs += ["-i", f"{MUS}/{f}"]
    chain.append(f"[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{dur:.3f},asetpts=PTS-STARTPTS,"
                 f"afade=t=in:d={0.2 if i == 0 else 3}{f',afade=t=out:st={dur - 3:.3f}:d=3' if i + 1 < len(TRACKS) else ''},adelay={int(t0 * 1000)}:all=1[m{i}]")
filt = ";".join(chain) + ";" + "".join(f"[m{i}]" for i in range(len(TRACKS))) + f"amix=inputs={len(TRACKS)}:normalize=0,atrim=0:{TOTAL:.3f}[out]"
BED = "stories/safety-v1/work/safetylong_music.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", filt, "-map", "[out]", BED], check=True)

plan = {
    "name": "safetylong", "raw": RAW, "work": "stories/safety-v1/work", "hflip": False, "fix_ts": True, "declick": True,
    "src_filter": "zscale=t=linear:npl=400,format=gbrpf32le,zscale=p=bt709,tonemap=mobius,zscale=t=bt709:m=bt709:r=tv,format=yuv420p",
    "frame_size": [3200, 1800], "jpeg_q": 3,
    "cold": COLD, "parts": PARTS, "tail": TAIL,
    "shots": SHOTS, "scenes": SCENES, "overlays": OVERLAYS, "subs": [s[:3] for s in SUBS], "broll": BROLL,
    "music": {"file": BED, "rel": -19, "duck": 0.4, "start": "c578.85"},
    "quiet": [[512.48, 514.6], [579.0, 589.3]],
    "sfx": SFX,
}
json.dump(plan, open("stories/safety-v1/plan_long.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"plan_long: {TOTAL:.1f}s ({TOTAL / 60:.2f} min); {len(SHOTS)} shots, {len(OVERLAYS)} overlays, {len(SUBS)} subs, {len(SCENES)} scenes")
print("chapters:", "  ".join(f"{n}:{int((out(t)) // 60)}:{int(out(t) % 60):02d}" for n, _, t in CHAPTERS))
