"""Shared helpers for the Koottanchoru Ep 1 edits (make_part2.py; make_part1.py has its own copy of the same code).

Authoring is in Video Project 8 time (p1..p4 = its 5-minute parts, as the timestamps were checked) and lunch002 time
(l2). finish() moves every clip, graphic, sound and subtitle to the same moment in the 4K original recording
(work/map4k_vp.json) and writes the edit for engine/longform.py. Clips with src "k4" are already in 4K-original time.
"""
import json
import re
import subprocess

import numpy as np

VPF = "1_raw/Video Project 8 (1).mp4"
L2F = "1_raw/lunch002.mp4"
K4F = "C:/Users/durai/Downloads/VID20261117130320.mp4"
INTRO = "2_broll/clean/Office_friends_lunch_video_intro_aa932015_1080p.mp4"  # sparkle watermark removed
FILES = {"p1": (VPF, 0), "p2": (VPF, 300), "p3": (VPF, 600), "p4": (VPF, 900), "l2": (L2F, 0), "k4": (K4F, 0)}
LIB = "2_broll/library"
SFX = f"{LIB}/sound_effects"
ANIME = f"{SFX}/Sound Effects/Anime SFX"
MH = f"{SFX}/Sound Effects/Mister Horse Free SFX"
WHOOSH = f"{SFX}/Sound Effects/Whooshes"
MUS = f"{LIB}/music_cc"

# virtual cameras: [x, y, width] of 16:9 crops of the 1920x1080 Video Project 8 frame (doubled for the 4K original)
ROOM = {"wide": [0, 0, 1920], "left": [0, 150, 1280], "right": [640, 110, 1280], "center": [360, 110, 1280], "durai": [340, 60, 1240],
        "thamarai": [60, 170, 1240], "suresh": [680, 40, 1240], "prathap": [680, 80, 1240], "z_durai": [365, 110, 1200], "z_suresh": [700, 70, 1200],
        "food": [520, 520, 1100], "sruthi": [0, 120, 1200], "sathish": [720, 0, 1200]}
L2 = {"wide": [0, 0, 1920], "left": [0, 180, 1280], "right": [640, 150, 1280], "center": [360, 130, 1280], "durai": [480, 110, 1240], "arul": [160, 170, 1240]}

clips, gfx, sfx, music, subs, boosts = [], [], [], [], [], []
_n = [0]


def energy(src, a, b):
    f, off = FILES[src]
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a + off), "-t", str(b - a), "-i", f, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True).stdout
    x = np.frombuffer(raw, np.float32)
    return np.array([20 * np.log10(np.sqrt(np.mean(x[i:i + 800] ** 2)) + 1e-9) for i in range(0, len(x) - 800, 800)])


def pauses(src, a, b, longer=0.6):
    e = energy(src, a, b)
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


def cut(src, a, b, cams, tighten=False, cid=None, j=0.0, mute=False, fade_out=None, fade_in=None):
    pieces = [(a, b)]
    if tighten:
        pieces, cur = [], a
        for p0, p1 in pauses(src, a, b):
            pieces.append((cur, p0 + 0.15))
            cur = p1 - 0.15
        pieces.append((cur, b))
    for k, (s, e) in enumerate(pieces):
        active = [c for c in cams if c[0] <= s][-1:] or cams[:1]
        inner = [c for c in cams if s < c[0] < e - 0.4]  # no camera change in the last 0.4 s of a piece
        cc = [[s] + active[0][1:]] + inner
        if len(cc[0]) > 3 and active and active[0][0] < s:  # a push that began earlier holds its end framing
            cc[0] = [s, cc[0][3]]
        while len(cc) > 1 and cc[1][0] - s < 0.4:  # a switch right after the cut would flash for a few frames
            cc = [[s] + cc[1][1:]] + cc[2:]
        _n[0] += 1
        clip = {"id": cid if (cid and k == 0) else f"c{_n[0]}", "src": src, "in": round(s, 3), "out": round(e, 3), "cams": cc}
        if j and k == 0:
            clip["j"] = j
        if mute:
            clip["mute"] = True
        if fade_out and k == len(pieces) - 1:
            clip["afade_out"] = fade_out
        if fade_in and k == 0:
            clip["afade_in"] = fade_in
        clips.append(clip)


def lapse(src, a, b, cam, speed, cid):
    clips.append({"id": cid, "src": src, "in": a, "out": b, "cam": cam, "speed": speed})


def card(secs, cid):
    clips.append({"id": cid, "card": secs})


def g(kind, anchor, dur, **p):
    gfx.append({"kind": kind, "at": anchor, "dur": dur, "p": p})


def s(file, anchor, db=-18, **kw):
    sfx.append({"file": file, "at": anchor, "db": db, **kw})


try:  # per-line timing corrections measured against the spoken words: {text: [start shift, end shift]} in seconds
    SUB_FIX = json.load(open("stories/lunch-v1/sub_fix.json", encoding="utf-8"))
except FileNotFoundError:
    SUB_FIX = {}


def _fixed(ln):
    ds, de = SUB_FIX.get(ln["text"], (0, 0))
    ln["s"], ln["e"] = round(ln["s"] + ds, 2), round(ln["e"] + de, 2)
    return ln


def block(src, a, b, lines):
    """Subtitles timed to the speech: the stretch is split into spoken phrases at its pauses, and each line is
    given whole phrases (in proportion to its length), so every line starts when speech starts and ends at a pause.
    sub_fix.json then moves any line whose start or end was measured off against the spoken words."""
    n0 = len(subs)
    _block(src, a, b, lines)
    for ln in subs[n0:]:
        _fixed(ln)


def _block(src, a, b, lines):
    e = energy(src, a, b)
    on = e > np.percentile(e, 12) + 9
    phrases, i = [], 0
    while i < len(on):
        if on[i]:
            j = i
            while j < len(on) and (on[j] or (j + 5 < len(on) and on[j:j + 5].any())):
                j += 1
            phrases.append((a + i * 0.05, a + j * 0.05))
            i = j
        else:
            i += 1
    if not phrases:
        return
    talk = np.cumsum([p1 - p0 for p0, p1 in phrases])
    w = np.array([len(tx) + 8 for _, tx in lines], float)
    goal = np.cumsum(w)[:-1] / w.sum() * talk[-1]
    ends, last = [], -1
    for gk, gg in enumerate(goal):
        left = len(lines) - 1 - gk
        choices = [p for p in range(last + 1, len(phrases) - left)]
        if not choices:
            break
        best = min(choices, key=lambda p: abs(talk[p] - gg))
        ends.append(best)
        last = best
    if len(ends) == len(lines) - 1:
        bounds = [-1] + ends + [len(phrases) - 1]
        for k, (who, tx) in enumerate(lines):
            p0, p1 = bounds[k] + 1, bounds[k + 1]
            s0 = max(a, phrases[p0][0] - 0.12)
            s1 = min(b, phrases[p1][1] + 0.25)
            subs.append({"src": src, "s": round(s0, 2), "e": round(s1, 2), "who": who, "text": tx})
        return
    t = a + np.nonzero(on)[0] * 0.05
    idx = (np.concatenate([[0], np.cumsum(w) / w.sum()]) * (len(t) - 1)).round().astype(int)
    for k, (who, tx) in enumerate(lines):
        s0, s1 = t[idx[k]], (t[-1] + 0.3 if k == len(lines) - 1 else t[idx[k + 1]] + 0.05)
        subs.append({"src": src, "s": round(float(s0), 2), "e": round(float(min(s1, b)), 2), "who": who, "text": tx})


def bloopers_open(cid):
    """Title card of the bloopers segment (the user asked for bloopers at the end, as a separate segment)."""
    card(1.6, cid)
    g("later", {"clip": cid, "t": 0}, 1.6, text="BLOOPERS 🎬", bg="#B3261E")
    s(f"{SFX}/Tape Rewind Sound Effect.mp3", {"clip": cid, "t": 0}, -17, dur=1.6)


def blooper(src, a, b, cid, cams=None, lines=None, stamp=None):
    """One outtake: a rewind blip in, the BLOOPERS badge on, its sound faded at both ends, plain subtitles."""
    cut(src, a, b, cams or [[a, "wide"]], cid=cid, fade_in=0.25, fade_out=0.4)
    s(f"{SFX}/Rewind Sound Effect.mp3", {"clip": cid, "t": 0}, -22, dur=0.7)
    g("badge", {"clip": cid, "t": 0}, b - a, text="BLOOPERS 🎬")
    if stamp:
        g("stamp", {"clip": cid, "t": stamp[0]}, 2.4, text=stamp[1], y=220, size=100, tilt=-5)
    if lines:
        block(src, a, b, lines)


def said(snippet, where="end", dt=0.0):
    """[src, t] at the start or end of the first subtitle line containing snippet (call after the block() lines)."""
    for ln in subs:
        if snippet.lower() in ln["text"].lower():
            # the line leaves the screen after its reading time (engine sub_hold), so a stamp on its end lands then
            end = min(ln["e"], ln["s"] + min(7.5, 1.6 + len(ln["text"]) / 13))
            return [ln["src"], round((end if where == "end" else ln["s"]) + dt, 2)]
    raise SystemExit(f"no subtitle line with {snippet!r}")


def boost(anchor, secs, db=2.5):
    """Lift the room sound for a moment (a big laugh) by a few dB."""
    boosts.append({"start": anchor, "dur": secs, "db": db})


def laugh(snippet, emoji="😂", fx=None, fx_db=-20, lift=2.5, secs=3.0, n=9, side="right", dt=-0.2):
    """A big laugh after a line: reactions float up the side, an optional comic sound lands, and the laugh is lifted."""
    a = said(snippet, "end", dt)
    g("float", a, secs, text=emoji, n=n, side=side)
    if fx:
        s(fx, a, fx_db)
    if lift:
        boost(a, secs, lift)
    return a


# ---------------- moving everything onto the 4K original ----------------
MAP = json.load(open("stories/lunch-v1/work/map4k_vp.json"))  # [[vp_from, vp_to, offset]]


def vpt(key, t):
    return t + FILES[key][1]


def piece_of(v):
    for k, (a, b, d) in enumerate(MAP):
        if a <= v < b:
            return k
    return len(MAP) - 1


def k4(key, t):
    if key in ("l2", "k4"):
        return key, t
    v = vpt(key, t)
    return "k4", round(v + MAP[piece_of(v)][2], 3)


def split_vp(key, a, b):
    va, vb, out = vpt(key, a), vpt(key, b), []
    while va < vb - 0.02:
        k = piece_of(va)
        end = min(vb, MAP[k][1])
        out.append((round(va + MAP[k][2], 3), round(end + MAP[k][2], 3), va, end))
        va = end
    keep = [p for p in out if p[3] - p[2] >= 0.4]
    return keep or out


def cam_to_k4(key, name):
    base, _, alt = name.partition("@")
    return f"{base}@{k4(key, float(alt))[1]}" if alt else base


def finish(name, out_json, out_video, grade, duck=0.6):
    global clips, subs
    new_clips = []
    for c in clips:
        key = c.get("src")
        if key is None or key in ("l2", "k4"):
            new_clips.append(c)
            continue
        if "speed" in c:
            new_clips.append({**c, "src": "k4", "in": k4(key, c["in"])[1], "out": k4(key, c["out"])[1]})
            continue
        parts = split_vp(key, c["in"], c["out"])
        for i, (s4, e4, va, vb) in enumerate(parts):
            cams = [[vpt(key, t)] + rest for t, *rest in c["cams"]]
            active = [x for x in cams if x[0] <= va + 1e-6][-1:] or cams[:1]
            first = list(active[0])
            if len(first) > 3 and first[0] < va - 1e-6:
                first = [va, first[3]]
            inner = [x for x in cams if va + 1e-6 < x[0] < vb - 0.4]
            while inner and inner[0][0] - va < 0.4:
                first = [va] + inner.pop(0)[1:]
            cc = [[s4] + first[1:]] + [[round(x[0] - va + s4, 3)] + x[1:] for x in inner]
            cc = [[t] + [cam_to_k4(key, r) if isinstance(r, str) and "@" in r else r for r in rest] for t, *rest in cc]
            nc = {**c, "id": c["id"] if i == 0 else f"{c['id']}_k{i}", "src": "k4", "in": s4, "out": e4, "cams": cc}
            if i > 0:
                nc.pop("j", None)
                nc.pop("afade_in", None)
            if i < len(parts) - 1:
                nc.pop("afade_out", None)
            new_clips.append(nc)
    clips[:] = new_clips
    # The user doesn't want emojis on screen: no floating reactions, and no emoji inside any caption, card or menu.
    emo = re.compile("[\U0001F000-\U0001FAFF☀-➿⬀-⯿️‍←-⇿⌀-⏿]")
    def clean(v):
        if isinstance(v, str):
            return re.sub(r"\s{2,}", " ", emo.sub("", v)).strip()
        if isinstance(v, list):
            return [clean(x) for x in v]
        if isinstance(v, dict):
            return {k: clean(x) for k, x in v.items()}
        return v
    gfx[:] = [{**g, "p": {k: clean(v) for k, v in g.get("p", {}).items() if k != "marks"}} for g in gfx if g["kind"] != "float"]
    for item in gfx + sfx:
        if isinstance(item["at"], list) and item["at"][0] not in ("l2", "k4"):
            item["at"] = list(k4(item["at"][0], item["at"][1]))
    for m in music + boosts:
        for key in ("start", "end"):
            if key in m and isinstance(m[key], list) and m[key][0] not in ("l2", "k4"):
                m[key] = list(k4(m[key][0], m[key][1]))
    new_subs = []
    for ln in subs:
        if ln["src"] in ("l2", "k4"):
            new_subs.append(ln)
            continue
        for s4, e4, va, vb in split_vp(ln["src"], ln["s"], ln["e"]):
            new_subs.append({**ln, "src": "k4", "s": s4, "e": e4})
    subs[:] = new_subs
    angles = {"k4": {k: [v[0] * 2, v[1] * 2, v[2] * 2] for k, v in ROOM.items()}, "l2": L2}
    edit = {
        "name": name, "work": "stories/lunch-v1/work", "out": out_video, "fps": 30,
        "fix_ts": ["k4"], "size": [2560, 1440], "sources": {"k4": K4F, "l2": L2F}, "angles": angles, "grade": grade,
        "clips": clips, "gfx": gfx, "sfx": sfx, "music": music, "subs": subs, "sub_names": False, "duck": duck,
        "boost": boosts,
    }
    json.dump(edit, open(out_json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    tot = sum(c.get("card", 0) or c.get("dur", 0) or (c["out"] - c["in"]) / c.get("speed", 1) for c in clips)
    print(len(clips), "clips,", len(gfx), "graphics,", len(sfx), "sounds,", len(music), "music cues,", len(subs), "subtitle lines; about", round(tot / 60, 2), "min")
