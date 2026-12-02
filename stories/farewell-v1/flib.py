"""Shared helpers for the farewell parts (Vibe with DEE!, Suresh's farewell). Run the part scripts from the AI Video
Editor folder, e.g.  python stories/farewell-v1/make_part1.py

Sources: a = take 1 (setup, lights off at about 6:10), b = take 2 (the surprise), c = take 3 (the circle),
d = take 4 (the long chat). All 3840x2160 OnePlus 4K with bunched DTS (fix_ts).
Subtitles come from the user's transcript (farewell.txt, English column): each transcript row is split into short
lines, and the lines are timed inside the row by the speech pauses (Tamil-English defeats Whisper).
Take 4's transcript times run long (53:27 for a 47:48 file); D() maps them to file seconds using anchors_d.json
(transcript second -> file second pairs) when present, else a straight scale.
Rules: plain English subtitles, no names, no emojis, no sound labels, no freeze-frames, no dark shading,
captions in the top corners away from faces, CC-BY music only.
"""
import json
import os
import re
import wave

import numpy as np

HERE = "stories/farewell-v1"
WORK = f"{HERE}/work"
SRC = {"a": "1_raw/VID20261120182625.mp4", "b": "1_raw/VID20261120183609.mp4", "c": "1_raw/VID20261120184517.mp4", "d": "1_raw/VID20261120190105.mp4"}
LEN = {"a": 488.2, "b": 484.4, "c": 862.6, "d": 2867.5}
CHANNEL = "2_broll/clean/VibeWithDee_channel_intro_1080.mp4"
LIB = "2_broll/library"
FX = f"{LIB}/sound_effects/Sound Effects"
ANIME, MH, WH = f"{FX}/Anime SFX", f"{FX}/Mister Horse Free SFX", f"{FX}/Whooshes"
MUS = f"{LIB}/music_cc"
ANG = {"wide": [0, 0, 3840], "mid": [480, 0, 2880]}

clips, gfx, sfx, music, subs, boost = [], [], [], [], [], []
_E = {}


# ---------- transcript ----------
def _rows():
    rows, key, prev = {}, None, None
    order = iter("abcd")
    for ln in open("farewell.txt", encoding="utf-8"):
        if ln.startswith("**VID"):
            key, prev = next(order), None
            rows[key] = []
            continue
        m = re.match(r"\|\s*\*\*(\d+):(\d+)\*\*\s*\|[^|]*\|(.*)\|\s*$", ln)
        if not m:
            continue
        t = int(m.group(1)) * 60 + int(m.group(2))
        if prev is not None and t < prev:  # the time restarts: next take (takes 3 and 4 have no header)
            key = next(order)
            rows[key] = []
        rows[key].append([t, m.group(3).strip()])
        prev = t
    out = {}
    for k, r in rows.items():
        out[k] = [(t, r[i + 1][0] if i + 1 < len(r) else None, txt) for i, (t, txt) in enumerate(r)]
    return out


ROWS = _rows()
# "e" is take 4 again, for a cold open that reuses a moment also in the main story (anchors then stay unambiguous)
SRC["e"], LEN["e"], ROWS["e"] = SRC["d"], LEN["d"], ROWS["d"]
_ANCH = json.load(open(f"{WORK}/anchors_d.json")) if os.path.exists(f"{WORK}/anchors_d.json") else [[0, 0], [3240, 2867.5]]


def D(t):
    """Take 4: transcript seconds -> file seconds."""
    a = np.array(_ANCH, float)
    return float(np.interp(t, a[:, 0], a[:, 1]))


def T(src, t):
    return D(t) if src in ("d", "e") else float(t)


def lines_of(text, most=62):
    """A transcript row as subtitle lines: sentences, short ones joined, long ones split at a comma or a space."""
    parts = [p.strip() for p in re.split(r"(?<=[.?!])\s+", text.strip()) if p.strip()]
    out = []
    for p in parts:
        while len(p) > most + 20:
            cut = p.rfind(", ", 0, most + 8)
            cut = cut + 1 if cut > 25 else p.rfind(" ", 0, most)
            out.append(p[:cut].strip())
            p = p[cut:].strip()
        if out and len(out[-1]) + len(p) + 1 <= most and not out[-1].endswith("..."):
            out[-1] += " " + p
        else:
            out.append(p)
    return out


# ---------- sound analysis ----------
def energy(src):
    src = "d" if src == "e" else src
    if src not in _E:
        w = wave.open(f"{WORK}/a16_{src}.wav")
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        hop = 800
        m = len(x) // hop
        _E[src] = 20 * np.log10(np.sqrt((x[:m * hop].reshape(m, hop) ** 2).mean(1)) + 1e-6)
    return _E[src]


def speech(src, a, b):
    d = energy(src)
    thr = np.percentile(d, 15) + 10
    return d[int(a / 0.05):int(b / 0.05)] > thr


def pauses(src, a, b, longer=0.6):
    on = speech(src, a, b)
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


# ---------- edit building ----------
def cut(src, a, b, cid, cam="wide", tighten=True, mute=False, fade_in=None, fade_out=None, vf=None):
    """A stretch of a take; long pauses inside it are shortened to about 0.4 s."""
    pieces = [(a, b)]
    if tighten and not mute:
        pieces, cur = [], a
        for p0, p1 in pauses(src, a, b):
            pieces.append((cur, p0 + 0.15))
            cur = p1 - 0.15
        pieces.append((cur, b))
    for k, (s0, e0) in enumerate(pieces):
        clip = {"id": cid if k == 0 else f"{cid}_{k}", "src": src, "in": round(s0, 3), "out": round(e0, 3), "cams": [[round(s0, 3), cam]]}
        if mute:
            clip["mute"] = True
        if vf:
            clip["vf"] = vf
        if fade_in and k == 0:
            clip["afade_in"] = fade_in
        if fade_out and k == len(pieces) - 1:
            clip["afade_out"] = fade_out
        clips.append(clip)


def block(src, a, b, lines):
    """Subtitles for a stretch: whole spoken phrases per line, in proportion to the line's length."""
    on = speech(src, a, b)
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
    w = np.array([len(t) + 8 for t in lines], float)
    if len(phrases) < len(lines):
        edges = a + np.concatenate([[0], np.cumsum(w) / w.sum()]) * (b - a)
        for k, t in enumerate(lines):
            subs.append({"src": src, "s": round(edges[k], 2), "e": round(edges[k + 1], 2), "who": "", "text": t})
        return
    talk = np.cumsum([p1 - p0 for p0, p1 in phrases])
    goal = np.cumsum(w)[:-1] / w.sum() * talk[-1]
    ends, last = [], -1
    for gk, gg in enumerate(goal):
        left = len(lines) - 1 - gk
        best = min(range(last + 1, len(phrases) - left), key=lambda p: abs(talk[p] - gg))
        ends.append(best)
        last = best
    bounds = [-1] + ends + [len(phrases) - 1]
    for k, t in enumerate(lines):
        p0, p1 = bounds[k] + 1, bounds[k + 1]
        subs.append({"src": src, "s": round(max(a, phrases[p0][0] - 0.1), 2), "e": round(min(b, phrases[p1][1] + 0.25), 2), "who": "", "text": t})


def keep(src, t0, t1, cid, fix=None, **kw):
    """Transcript rows t0..t1 (transcript seconds; row starts) of a take, with their subtitles.
    fix = {row_start: "replacement English"} for single rows the user corrects."""
    a, b = T(src, t0), T(src, t1)
    cut(src, a, b, cid, **kw)
    for rs, re_, txt in ROWS[src]:
        if t0 <= rs < t1:
            s0, e0 = T(src, rs), T(src, min(re_ if re_ is not None else t1, t1))
            txt = (fix or {}).get(rs, txt)
            if txt:
                block(src, max(a, s0), min(b, e0), lines_of(txt))


def insert(path, dur, cid, rel=-4):
    clips.append({"id": cid, "insert": path, "dur": dur, "rel": rel})


def card(dur, cid):
    clips.append({"id": cid, "card": dur})


def g(kind, at, dur, **p):
    gfx.append({"kind": kind, "at": at, "dur": dur, "p": p})


def s(file, at, db=-20, **kw):
    sfx.append({"file": file, "at": at, "db": db, **kw})


def m(file, start, end, rel=-21, **kw):
    music.append({"file": f"{MUS}/{file}.mp3", "start": start, "end": end, "rel": rel, **kw})


def lift(start, end, db=2.5):
    boost.append({"start": start, "end": end, "db": db})


def at(src, t, dt=0.0):
    """An anchor at transcript second t of a take."""
    return [src, round(T(src, t) + dt, 2)]


def said(snippet, where="end", dt=0.0, src=None):
    """[src, t] at the start, or the on-screen end, of the subtitle line holding snippet (optionally only in src)."""
    for ln in subs:
        if snippet.lower() in ln["text"].lower() and (src is None or ln["src"] == src):
            end = min(ln["e"], ln["s"] + min(7.5, 1.6 + len(ln["text"]) / 13))
            return [ln["src"], round((end if where == "end" else ln["s"]) + dt, 2)]
    import difflib
    near = difflib.get_close_matches(snippet.lower(), [ln["text"].lower() for ln in subs], n=3, cutoff=0.3)
    raise SystemExit(f"no subtitle line with {snippet!r}; closest: {near}")


# voices: a light noise reducer, a soft gate that lowers chatter in the gaps (at most -8 dB), and only 1.3x lift for far
# voices (2x lifted the room's crosstalk too: "too much noise, unclear audio", 2026-11-28)
VOICE_FX = ("highpass=f=90,lowpass=f=12000,afftdn=nr=8:nf=-40:tn=1,agate=threshold=0.012:ratio=2:range=0.4:attack=8:release=350,"
            "speechnorm=e=1.3:c=1.6:r=0.00003:l=1,acompressor=threshold=-18dB:ratio=2:attack=15:release=250:makeup=1,"
            "alimiter=limit=0.94:attack=2:release=50")


def finish(name, comp):
    pf = f"{WORK}/place_{name}.json"  # graphic spots chosen off faces by place_gfx.py
    if os.path.exists(pf):
        for i, p in json.load(open(pf)).items():
            gg = gfx[int(i)] if int(i) < len(gfx) else None
            if gg and p.pop("key") == f"{gg['kind']}|{gg['p'].get('text') or gg['p'].get('name') or gg['p'].get('title')}":
                gg["p"].update(p)  # a stale spot (the plan changed since) is skipped
    used = sorted({c["src"] for c in clips if "src" in c})
    edit = {"name": name, "work": WORK, "out": f"4_previews/farewell-v1/{name}.mp4", "fps": 30, "size": [2560, 1440],
            "sources": {k: SRC[k] for k in used}, "angles": {k: ANG for k in used}, "fix_ts": used, "deglitch": used, "grade": "",
            "clips": clips, "gfx": gfx, "sfx": sfx, "music": music, "boost": boost, "subs": subs, "sub_names": False,
            "duck": 0.55, "gfx_comp": comp, "voice_fx": VOICE_FX}
    txt = json.dumps(edit, ensure_ascii=False)
    bad = [ch for ch in set(txt) if ord(ch) >= 0x2190]
    assert not bad, f"emoji or symbol found: {bad}"
    json.dump(edit, open(f"{HERE}/{name}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    tot = sum(c.get("card", 0) or c.get("dur", 0) or (c["out"] - c["in"]) for c in clips)
    print(len(clips), "clips,", len(gfx), "graphics,", len(sfx), "sounds,", len(music), "music cues,", len(subs), "subtitle lines; about",
          f"{int(tot // 60)}:{int(tot % 60):02d}")
