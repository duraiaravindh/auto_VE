"""Builds stories/trip-v1/trip.json (the edit for engine/longform.py): Vibe with DEE! - Vlog 2, the Trichy trip
(Kallanai + 90's Semiya ice). Run from the AI Video Editor folder:  python stories/trip-v1/make_trip.py

Plan approved by the user on 2026-11-25:
  hook (Semiya ice "2K, first time!") -> channel intro -> episode title -> the journey (silent bus/fields footage)
  -> Kallanai (take 1 to before its sign-off, then the best of take 2) -> the rest of Semiya ice -> its comment-question
  sign-off -> Malaikottai sunset -> bloopers -> end screen over the sunset.
Sources (all a 2160x1214 16:9 picture at y=1312 inside a 2160x3840 vertical frame, cropped out here):
  a = VID_20261124_224237_254 (no sound: bus, park, fields, river, sunset)
  b = VID_20261124_224352_622 (Kallanai)      c = VID_20261124_224443_430 (Semiya ice)
Times are source seconds. Subtitle words are the user's English translation; their timing comes from the speech
pauses, with cut points checked against English words timed by faster-whisper (Tamil itself transcribes badly).
Rules: plain English subtitles, no speaker names, no emojis, no sound-effect labels, no freeze-frames, no dark shading.
"""
import json
import wave

import numpy as np

SRC = {"a": "1_raw/VID_20261124_224237_254_bsl.mp4", "b": "1_raw/VID_20261124_224352_622_bsl.mp4", "c": "1_raw/VID_20261124_224443_430_bsl.mp4"}
CHANNEL = "2_broll/clean/VibeWithDee_channel_intro_1080.mp4"   # the user's intro, sparkle watermark removed
EPISODE = "2_broll/clean/VibeWithDee_mini_vlog_intro_trichy.mp4"
LIB = "2_broll/library"
FX = f"{LIB}/sound_effects/Sound Effects"
ANIME, MH, WH = f"{FX}/Anime SFX", f"{FX}/Mister Horse Free SFX", f"{FX}/Whooshes"
MUS = f"{LIB}/music_cc"
# 16:9 crops [x, y, width] of the vertical frame: the picture strip, one pixel in from its edges
ANG = {"wide": [1, 1312, 2158], "close": [270, 1388, 1620]}

clips, gfx, sfx, music, subs = [], [], [], [], []
_E = {}


def energy(src):
    if src not in _E:
        w = wave.open(f"stories/trip-v1/work/a16_{src}.wav")
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        hop = 800
        e = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) for i in range(0, len(x) - hop, hop)])
        _E[src] = 20 * np.log10(e + 1e-6)
    return _E[src]


def speech(src, a, b):
    d = energy(src)
    thr = np.percentile(d, 15) + 10
    i0, i1 = int(a / 0.05), int(b / 0.05)
    return d[i0:i1] > thr, a


def pauses(src, a, b, longer=0.8):
    on, _ = speech(src, a, b)
    out, i = [], 0
    while i < len(on):
        if not on[i]:
            j = i
            while j < len(on) and not on[j]:
                j += 1
            if (j - i) * 0.05 >= longer and i > 0 and j < len(on):
                out.append((a + i * 0.05, a + j * 0.05))
            i = j
        else:
            i += 1
    return out


def cut(src, a, b, cid, cams=None, tighten=True, mute=False, fade_in=None, fade_out=None):
    """A stretch of a take; long pauses inside it are shortened to about 0.4 s."""
    pieces = [(a, b)]
    if tighten and not mute:
        pieces, cur = [], a
        for p0, p1 in pauses(src, a, b):
            pieces.append((cur, p0 + 0.2))
            cur = p1 - 0.2
        pieces.append((cur, b))
    cams = cams or [[a, "wide"]]
    for k, (s, e) in enumerate(pieces):
        cam = [c for c in cams if c[0] <= s + 0.01][-1:] or cams[:1]
        inner = [c for c in cams if s + 0.4 < c[0] < e - 0.4]
        clip = {"id": cid if k == 0 else f"{cid}_{k}", "src": src, "in": round(s, 3), "out": round(e, 3), "cams": [[s] + cam[0][1:]] + inner}
        if mute:
            clip["mute"] = True
        if fade_in and k == 0:
            clip["afade_in"] = fade_in
        if fade_out and k == len(pieces) - 1:
            clip["afade_out"] = fade_out
        clips.append(clip)


def insert(path, dur, cid, rel=-4):
    clips.append({"id": cid, "insert": path, "dur": dur, "rel": rel})


def g(kind, at, dur, **p):
    gfx.append({"kind": kind, "at": at, "dur": dur, "p": p})


def s(file, at, db=-20, **kw):
    sfx.append({"file": file, "at": at, "db": db, **kw})


def m(file, start, end, rel=-21, **kw):
    music.append({"file": f"{MUS}/{file}.mp3", "start": start, "end": end, "rel": rel, **kw})


def block(src, a, b, lines):
    """Subtitles for a stretch: split it into spoken phrases at its pauses, give each line whole phrases in proportion
    to its length, so a line starts when speech starts and ends at a pause."""
    on, _ = speech(src, a, b)
    phrases, i = [], 0
    while i < len(on):
        if on[i]:
            j = i
            while j < len(on) and (on[j] or on[j:j + 6].any()):
                j += 1
            phrases.append((a + i * 0.05, a + j * 0.05))
            i = j
        else:
            i += 1
    if len(phrases) < len(lines):  # too few pauses: share the stretch by text length
        w = np.array([len(t) + 8 for t in lines], float)
        edges = a + np.concatenate([[0], np.cumsum(w) / w.sum()]) * (b - a)
        for k, t in enumerate(lines):
            subs.append({"src": src, "s": round(edges[k], 2), "e": round(edges[k + 1], 2), "who": "", "text": t})
        return
    talk = np.cumsum([p1 - p0 for p0, p1 in phrases])
    w = np.array([len(t) + 8 for t in lines], float)
    goal = np.cumsum(w)[:-1] / w.sum() * talk[-1]
    ends, last = [], -1
    for gk, gg in enumerate(goal):
        left = len(lines) - 1 - gk
        choices = list(range(last + 1, len(phrases) - left))
        best = min(choices, key=lambda p: abs(talk[p] - gg))
        ends.append(best)
        last = best
    bounds = [-1] + ends + [len(phrases) - 1]
    for k, t in enumerate(lines):
        p0, p1 = bounds[k] + 1, bounds[k + 1]
        subs.append({"src": src, "s": round(max(a, phrases[p0][0] - 0.1), 2), "e": round(min(b, phrases[p1][1] + 0.25), 2), "who": "", "text": t})


def said(snippet, where="end", dt=0.0):
    """[src, t] at the start, or the on-screen end, of the subtitle line holding snippet."""
    for ln in subs:
        if snippet.lower() in ln["text"].lower():
            end = min(ln["e"], ln["s"] + min(7.5, 1.6 + len(ln["text"]) / 13))
            return [ln["src"], round((end if where == "end" else ln["s"]) + dt, 2)]
    raise SystemExit(f"no subtitle line with {snippet!r}")


# ============ 1. HOOK: Semiya ice, "2K, first time!" ============
cut("c", 0.6, 17.5, "hook", cams=[[0.6, "wide"], [10.7, "close"], [13.2, "wide"]], fade_in=0.15, fade_out=0.25)
block("c", 0.6, 6.0, ["After so long... after so many years, we finally got Semiya Ice!"])
block("c", 6.0, 9.0, ["When was the last time we ate Semiya Ice?"])
block("c", 9.0, 10.5, ["First time..."])
block("c", 10.5, 15.6, ["Ooh, 2K! Arun anna, 2K - first time having Semiya Ice!"])
block("c", 15.6, 17.5, ["Is this your first time eating Semiya Ice?"])
g("tag", ["c", 9.1], 3.0, name="Raveena", y=860, x=60)
g("stamp", ["c", 11.3], 2.4, text="2K ALERT", side="left", y=140, size=110, tilt=-6)
s(f"{ANIME}/Surprise Pop.mp3", ["c", 11.3], -18)
m("Quirky Dog", {"clip": "hook", "t": 0}, ["c", 17.5], rel=-22, duck=0.5, fade_out=0.6)

# ============ 2-3. THE USER'S INTROS ============
insert(CHANNEL, 8.0, "intro_channel")  # the episode title comes after the journey, so the two intros don't run together
s(f"{WH}/Buildup Swoosh.mp3", {"clip": "intro_channel", "t": 0}, -20)

# ============ 4. THE JOURNEY (silent footage, under music) ============
cut("a", 2.0, 9.0, "road", mute=True)
cut("a", 46.6, 52.6, "fields", mute=True)  # open paddy with palms (36-46 is mostly roadside trees)
cut("a", 36.7, 41.2, "fields2", mute=True)
g("note", {"clip": "road", "t": 0.4}, 5.5, text="A family function in Trichy...")
g("note", {"clip": "fields", "t": 0.5}, 4.5, text="...and a little detour")
m("Carefree", {"clip": "road", "t": 0}, ["a", 41.2], rel=-12, duck=0.0, fade_in=0.4, fade_out=1.0)
insert(EPISODE, 10.0, "intro_episode")

# ============ 5. KALLANAI, take 1 ============
cut("b", 0.3, 64.3, "kallanai", fade_in=0.1)
# cut 64.3-76.0: the camera points at grey sky and water during "I wrapped up what I knew... let me say my bit" (filler)
cut("b", 76.0, 123.9, "kallanai2")
g("chapter", {"clip": "kallanai", "t": 0.3}, 3.2, n="01", title="Kallanai")
s(f"{WH}/Cinem Wave Swoosh.wav", {"clip": "kallanai", "t": 0.3}, -21)
g("tag", ["b", 1.9], 2.6, name="Durai", y=860, x=60)
g("tag", ["b", 2.7], 2.6, name="Arun", role="Elder brother", y=860, x=1600)
block("b", 0.3, 7.6, ["Hi! I'm Durai, and this is my brother Arun.", "So where have we come today? We came to Trichy for a family function."])
block("b", 7.6, 19.0, ["The function went great, thankfully.", "In the morning we went to the Samayapuram temple and had a wonderful darshan.",
                       "Now my brother, me and our whole family have come to Kallanai."])
block("b", 19.0, 37.0, ["Actually, Kallanai is a man-made dam built by Karikala Cholan.",
                        "My brother said, \"Hey, Kallanai is right here in Trichy, let's go, it'll be fun.\"",
                        "Now that we're here, there's water, and a lot more to see.", "So what you see right here is Kallanai."])
block("b", 37.0, 54.0, ["About 2,000 years ago, when the people of the Cauvery region suffered from floods,",
                        "Karikala Cholan built this dam with massive stones and mud.",
                        "Even today, it's one of the main reasons the Delta districts stay so fertile."])
block("b", 54.0, 64.3, ["This side is Kollidam.", "Okay, this is Kollidam?", "This is Kollidam, and that side is Cauvery. It's written on the boards too."])
block("b", 76.0, 100.0, ["We just came out with the family, and it's been fun all day.", "Only thing is, Trichy is blazing hot - didn't expect this at all!",
                         "It's raining in Chennai today, yet here in Trichy the sun is beating down.", "We were looking at all the things we saw as kids, at the shops...",
                         "Have you been here as a kid?", "No, never! I meant the little toy kitchen sets in the shops!"])
block("b", 100.0, 115.0, ["The dam is still well maintained and looks great.", "But despite the rain, the water hasn't come in yet - it's quite low.",
                          "Water doesn't come here just because it rains. It comes when the Cauvery is released from the dam upstream."])
block("b", 115.0, 123.9, ["As for how much I know... my brother knows way more than me!", "I don't know much!", "At least he shares it!"])
g("fact", said("Karikala Cholan built this dam", "start"), 6.0, top=50, head="KALLANAI", lines=["Built by Karikala Cholan", "About 2,000 years ago"])
s(f"{ANIME}/Discovery.mp3", said("Karikala Cholan built this dam", "start"), -22)
g("punch", said("blazing hot", "end", -0.3), 2.8, lead="Trichy in November:", text="BLAZING HOT", side="left", y=40, size=78, tilt=-2)
s(f"{ANIME}/sweat.mp3", said("blazing hot", "end", -0.3), -19)
g("stamp", said("toy kitchen sets", "end", -0.3), 2.4, text="PLOT TWIST", side="right", y=140, size=100, tilt=5)
s(f"{ANIME}/Awkward Pause 02.mp3", said("toy kitchen sets", "end", -0.3), -20)
s(f"{ANIME}/Cartoony Point.mp3", said("At least he shares", "end", -0.2), -21)
m("Wholesome", {"clip": "kallanai", "t": 0}, ["b", 123.9], rel=-23, duck=0.55, fade_in=1.0, fade_out=1.0)

# ============ 5b. KALLANAI, take 2 (walking) ============
cut("b", 136.4, 145.3, "walk", fade_in=0.15)
# cut 145.3-154.6: "I've been here many times / we came on his suggestion" repeats take 1
cut("b", 154.6, 192.9, "walk2")
block("b", 136.4, 145.3, ["Trichy has a lot of places like this.", "But this is my very first time in Trichy - it's all new to me."])
block("b", 154.6, 166.0, ["Mom, my sister and my aunt are on the way. My sister-in-law is sitting alone over there -",
                          "no idea what scolding we're both going to get!", "Plus we left her alone and walked off - big scolding waiting at home!"])
block("b", 166.0, 180.5, ["So if you ever come around Trichy with your family, do visit Kallanai.",
                          "Because it's man-made, Kallanai is still called one of the greatest dams in the world."])
block("b", 180.5, 192.9, ["It's an engineering marvel.", "Kallanai has another name - The Grand Anicut.",
                          "Come this way and you'll see the sign below Kallanai that says Grand Anicut."])
g("stamp", said("big scolding waiting", "end", -0.3), 2.6, text="SCOLDING LOADING...", side="left", y=120, size=84, tilt=-4)
s(f"{ANIME}/Epic Shock (Doom).mp3", said("big scolding waiting", "end", -0.3), -22)
g("punch", said("another name", "end", -0.5), 3.0, lead="Also known as", text="THE GRAND ANICUT", side="right", y=40, size=78, tilt=2)
s(f"{MH}/Rewards/Bells 1 Upward 02.wav", said("another name", "end", -0.5), -21)
m("Inspired", {"clip": "walk", "t": 0}, ["b", 192.9], rel=-23, duck=0.55, fade_in=1.0, fade_out=1.2)

# ============ 6. 90'S SEMIYA ICE ============
# cut 17.5-25.0: the camera points at a wall and the ground
cut("c", 25.0, 51.5, "semiya")
cut("c", 64.0, 157.4, "semiya2", fade_out=0.3)
g("chapter", {"clip": "semiya", "t": 0.2}, 3.2, n="02", title="90's Semiya Ice")
s(f"{WH}/Cinem Wave Swoosh.wav", {"clip": "semiya", "t": 0.2}, -21)
block("c", 25.0, 51.5, ["Do any of you remember this ice? This is the 90s Semiya Ice!", "Finding it nowadays is so rare, right?",
                        "Now it's all cones and Chocobars - back then, it was all Semiya Ice!", "Come, let's go down and talk."])
block("c", 64.0, 76.5, ["It's not always the expensive things that are hard to get.", "Sometimes even a 15-rupee ice cream like this is hard to find."])
block("c", 76.5, 106.5, ["There isn't a place we haven't searched for this Semiya Ice.",
                         "As kids, at village festivals, they'd shave ice blocks, put it in a glass and pour syrup over it.",
                         "That's the era this Semiya Ice comes from.", "I guess it was written in my fate to eat Semiya Ice in Trichy!",
                         "Honestly, I was so happy the moment I saw it!"])
block("c", 106.5, 122.0, ["Anna, when was the last time you ate Semiya Ice?", "At our village festival... I was around 15 then.",
                          "So my brother last had it 10+ years ago!", "I've had it whenever I visit our hometown."])
block("c", 122.0, 157.4, ["Have you had anything like Semiya Ice, or Paal Ice, and what else...", "Those packet ice pops!",
                          "Yes! The 1, 2, 10-rupee packet ice pops,", "and the festival ones with a stick in shaved ice and syrup poured on...",
                          "Ball... Ball Ice!", "If you've had any of these recently, tell us in the comments.",
                          "I'm Durai, and my brother Arun - we'll meet in another little memory. Bye!"])
g("fact", said("This is the 90s Semiya Ice", "start", 3.4), 5.5,  # after the chapter tag, which shares the top-left corner
    top=50, head="SEMIYA ICE", lines=["A vermicelli popsicle", "The 90s festival favourite"])
s(f"{ANIME}/Cute Appearance 1.mp3", said("This is the 90s Semiya Ice", "start", 3.4), -22)
g("punch", said("15-rupee ice cream", "end", -0.3), 3.0, lead="Price: 15 rupees", text="VALUE: PRICELESS", side="left", y=40, size=70, tilt=-2)
s(f"{MH}/Rewards/Bells 1 Upward 03.wav", said("15-rupee ice cream", "end", -0.3), -21)
g("stamp", said("written in my fate", "end", -0.3), 2.4, text="DESTINY", side="left", y=140, size=110, tilt=-5)
s(f"{ANIME}/Epic Twinkle.mp3", said("written in my fate", "end", -0.3), -21)
g("stamp", said("Ball Ice", "start", 0.2), 1.6, text="BALL ICE!", side="left", y=140, size=100, tilt=4)  # short, so it clears the comments line
s(f"{ANIME}/Funny Bonk.mp3", said("Ball Ice", "start", 0.2), -20)
g("punch", said("tell us in the comments", "start", 0.8), 4.0, lead="Your favourite childhood ice?", text="TELL US IN THE COMMENTS", side="left", y=40, size=66, tilt=0)
s(f"{ANIME}/Done Bell.mp3", said("tell us in the comments", "start", 0.8), -22)
m("Dreamer", {"clip": "semiya", "t": 0}, ["c", 106.5], rel=-22, duck=0.5, fade_in=1.0, fade_out=1.5)
m("Life of Riley", ["c", 106.5], ["c", 157.4], rel=-23, duck=0.5, fade_in=1.5, fade_out=0.8)

# ============ 7. MALAIKOTTAI SUNSET ============
# two clean stretches: the bus window pole crosses the shot about every 7 s (it is at 77, 84, 91, 98)
cut("a", 78.3, 83.6, "sunset", mute=True)
cut("a", 85.0, 90.5, "sunset2", mute=True)
g("note", {"clip": "sunset", "t": 0.5}, 9.5, text="Sunset over Malaikottai, Trichy")
m("Heartwarming", {"clip": "sunset", "t": 0}, {"clip": "sunset2", "t": 5.5}, rel=-10, duck=0.0, fade_in=1.0, fade_out=1.0)

# ============ 8. BLOOPERS ============
clips.append({"id": "bloop_card", "card": 1.6})
g("later", {"clip": "bloop_card", "t": 0}, 1.6, text="BLOOPERS", bg="#B3261E")
s(f"{FX}/../Tape Rewind Sound Effect.mp3", {"clip": "bloop_card", "t": 0}, -18, dur=1.6)
cut("b", 210.6, 234.6, "bloopers", tighten=False, fade_in=0.25, fade_out=0.4)
g("badge", {"clip": "bloopers", "t": 0}, 24.0, text="BLOOPERS")
block("b", 210.6, 222.0, ["Look, elephant! Hey, elephant! Look over there, there's an elephant!", "Okay... it's starting... okay, so hi!"])
block("b", 222.0, 234.6, ["Why are your eyes squinting?", "The sun is hitting right in my eyes...", "So this is the water... hey!"])
s(f"{ANIME}/Comical Duck Quack.mp3", said("there's an elephant", "end", -0.3), -21)
s(f"{ANIME}/Stupid Moment.mp3", said("sun is hitting", "end", -0.3), -21)
m("Run Amok", {"clip": "bloopers", "t": 0}, ["b", 234.6], rel=-21, duck=0.5, fade_out=0.6)

# ============ 9. END SCREEN over the sunset ============
cut("a", 88.0, 103.0, "endscreen", mute=True)
g("end", {"clip": "endscreen", "t": 0}, 15.0, title="VIBE WITH DEE!", left="Watch more vlogs", right="Subscribe")
m("Carefree", {"clip": "endscreen", "t": 0}, {"clip": "endscreen", "t": 15.0}, rel=-6, duck=0.0, fade_in=0.8, fade_out=2.0)

edit = {"name": "trip", "work": "stories/trip-v1/work", "out": "4_previews/trip-v1/vibe-with-dee-vlog2.mp4", "fps": 30, "size": [1920, 1080],
        "sources": SRC, "angles": {k: ANG for k in SRC}, "grade": "", "clips": clips, "gfx": gfx, "sfx": sfx, "music": music,
        "subs": subs, "sub_names": False,
        # background noise removed: ClearVoice, stretched to the take's exact length, plus 20% of the original sound
        "audio": {"b": "stories/trip-v1/work/noise/clean_b.wav", "c": "stories/trip-v1/work/noise/clean_c.wav"},
        "duck": 0.55, "gfx_comp": "TripGfx"}
txt = json.dumps(edit, ensure_ascii=False)
assert all(ord(ch) < 0x2190 for ch in txt), "emoji or symbol found"  # the user wants no emojis on screen
json.dump(edit, open("stories/trip-v1/trip.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
tot = sum(c.get("card", 0) or c.get("dur", 0) or (c["out"] - c["in"]) for c in clips)
print(len(clips), "clips,", len(gfx), "graphics,", len(sfx), "sounds,", len(music), "music cues,", len(subs), "subtitle lines; about",
      f"{int(tot // 60)}:{int(tot % 60):02d}")
