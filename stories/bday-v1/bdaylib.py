"""Helpers for the HAPPY BIRTHDAY RAJINIKANTH SIR podcast edit (make_ep.py writes the edit for engine/longform.py).

Times are in each take's own seconds ("t1" = VID20261211003023, "t2" = VID20261211005050). Talk stretches are cut at
real pauses (snapped from rough Whisper-segment times), long silences inside them are tightened, subtitles come from
the user's English translation (SRT.TXT) timed to the spoken phrases, and the virtual camera follows the speaker of
each subtitle line (both mics are mixed into one mono track, so the speaker comes from the transcript, not the audio).
"""
import json
import re
import subprocess

import numpy as np

FILES = {"t1": "1_raw/VID20261211003023.mp4", "t2": "1_raw/VID20261211005050.mp4", "wall": "1_raw/Intro.mp4"}
POSTER_INTRO = "4_previews/bday-v1/bday_poster_intro.mp4"
ARUN_INTRO = "4_previews/bday-v1/bday_arun_intro.mp4"
LIB = "2_broll/library"
SFXD = f"{LIB}/sound_effects"
ANIME = f"{SFXD}/Sound Effects/Anime SFX"
WHOOSH = f"{SFXD}/Sound Effects/Whooshes"
HITS = f"{SFXD}/4 SFX/cinematic-hits-2025-02-19-18-27-16-utc"
MINE = "stories/bday-v1/work/sfx"  # original stings from make_audio.py sfx
MUS = f"{LIB}/music_cc"
CARDS = "stories/bday-v1/work/cards"  # chapter cards / end screen rendered as finished clips

# virtual cameras, in 4K source pixels [x, y, width] (16:9). Checked on stills of both takes.
def _k(d):
    return {k: [v[0] * 2, v[1] * 2, v[2] * 2] for k, v in d.items()}

ANGLES = {
    "t1": _k({"wide": [0, 0, 1920], "mid": [150, 110, 1700], "arun": [620, 160, 1100], "arun_t": [800, 150, 860], "durai": [80, 200, 1000]}),
    "t2": _k({"wide": [0, 0, 1920], "mid": [130, 100, 1700], "arun": [620, 180, 1100], "arun_t": [740, 80, 940], "durai": [0, 150, 1000]}),
    # poster wall (Intro.mp4 is a slow pan; a cutaway picks the moment the poster is in frame)
    "wall": _k({"full": [0, 0, 1920], "in": [160, 90, 1600]}),
}

clips, gfx, sfx, music, subs, boosts = [], [], [], [], [], []
_n = [0]
_E = {}


def energy(src):
    """Loudness in dB every 50 ms over the whole take (cached)."""
    if src not in _E:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", FILES[src], "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
        x = np.frombuffer(raw, np.float32)
        n = len(x) // 800
        e = 20 * np.log10(np.sqrt((x[: n * 800].reshape(n, 800) ** 2).mean(1)) + 1e-9)
        _E[src] = (e, np.percentile(e, 10) + 10)
    return _E[src]


def quiet_runs(src, a, b, longer=0.25):
    e, thr = energy(src)
    i0, i1 = max(0, int(a / 0.05)), min(len(e), int(b / 0.05))
    q = e[i0:i1] <= thr
    out, i = [], 0
    while i < len(q):
        if q[i]:
            j = i
            while j < len(q) and q[j]:
                j += 1
            if (j - i) * 0.05 >= longer:
                out.append(((i0 + i) * 0.05, (i0 + j) * 0.05))
            i = j
        else:
            i += 1
    return out


def snap_in(src, t, win=1.5):
    """A clean start near t: the end of the nearest pause, minus a breath."""
    runs = quiet_runs(src, t - win, t + win)
    if not runs:
        return round(t, 2)
    p = min(runs, key=lambda r: abs(r[1] - t))
    return round(max(p[0], p[1] - 0.15), 2)


def snap_out(src, t, win=1.5):
    """A clean end near t: the start of the nearest pause, plus a short tail."""
    runs = quiet_runs(src, t - win, t + win)
    if not runs:
        return round(t, 2)
    p = min(runs, key=lambda r: abs(r[0] - t))
    return round(min(p[1], p[0] + 0.22), 2)


# ---------------- subtitles ----------------
def split_text(text, limit=80):
    """A transcript line packed into subtitle pieces of at most ~limit characters, broken at sentences, then clauses."""
    text = re.sub(r"\s*—\s*", ", ", text).replace(",,", ",")
    for ab in ("A.R. ", "S.P. ", "vs. ", "Mr. "):  # abbreviations are not sentence ends
        text = text.replace(ab, ab[:-1] + "\u2060")
    small = []
    for a in re.split(r"(?<=[.!?;])\s+", text):
        a = a.strip()
        while len(a) > limit:
            cut = a.rfind(", ", 0, limit)
            if cut < limit * 0.35:
                cut = a.rfind(" ", 0, limit)
            small.append(a[:cut + 1].strip().rstrip(","))
            a = a[cut + 1:].strip()
        if a:
            small.append(a)
    out = []
    for a in small:
        if out and len(out[-1]) + 1 + len(a) <= limit:
            out[-1] += " " + a
        else:
            out.append(a)
    return [o.replace("\u2060", " ") for o in out]


def phrases(src, a, b):
    e, thr = energy(src)
    i0, i1 = int(a / 0.05), int(b / 0.05)
    on = e[i0:i1] > thr
    out, i = [], 0
    while i < len(on):
        if on[i]:
            j = i
            while j < len(on) and (on[j] or (j + 5 < len(on) and on[j:j + 5].any())):
                j += 1
            out.append((a + i * 0.05, a + j * 0.05))
            i = j
        else:
            i += 1
    return out


def block(src, a, b, lines):
    """Subtitle pieces timed to the speech between a and b: whole phrases are shared out in proportion to text length."""
    pieces = []
    for who, tx in lines:
        for p in split_text(tx):
            pieces.append((who, p))
    ph = phrases(src, a, b)
    if not ph or not pieces:
        return
    talk = np.cumsum([p1 - p0 for p0, p1 in ph])
    w = np.array([len(tx) + 6 for _, tx in pieces], float)
    goal = np.cumsum(w)[:-1] / w.sum() * talk[-1]
    if len(ph) >= len(pieces):
        ends, last = [], -1
        for gk, gg in enumerate(goal):
            left = len(pieces) - 1 - gk
            choices = list(range(last + 1, len(ph) - left))
            best = min(choices, key=lambda p: abs(talk[p] - gg))
            ends.append(best)
            last = best
        bounds = [-1] + ends + [len(ph) - 1]
        for k, (who, tx) in enumerate(pieces):
            p0, p1 = bounds[k] + 1, bounds[k + 1]
            subs.append({"src": src, "s": round(max(a, ph[p0][0] - 0.1), 2), "e": round(min(b, ph[p1][1] + 0.2), 2), "who": who, "text": tx})
        return
    # fewer phrases than pieces: share the voiced time out continuously
    vt = np.concatenate([np.arange(p0, p1, 0.05) for p0, p1 in ph])
    idx = (np.concatenate([[0], np.cumsum(w) / w.sum()]) * (len(vt) - 1)).round().astype(int)
    for k, (who, tx) in enumerate(pieces):
        subs.append({"src": src, "s": round(float(vt[idx[k]]), 2), "e": round(float(min(b, vt[idx[k + 1]] + 0.1)), 2), "who": who, "text": tx})


# ---------------- clips ----------------
ARUN_CYCLE = ["arun", "mid", "arun_t", "arun", "wide", "arun_t"]


def auto_cams(src, a, b, sub_from):
    """Camera follows the speaker of each subtitle line: the host on his close-up (short replies stay wide),
    Arun's long answers alternate close, medium, tight and wide every 7+ seconds at line starts."""
    cams, last_t, cyc = [], -99, [0]
    for ln in subs[sub_from:]:
        if ln["src"] != src or ln["s"] >= b or ln["e"] <= a:
            continue
        t = max(a, ln["s"] - 0.1)
        if ln["who"] == "H":
            cam = "durai" if ln["e"] - ln["s"] > 2.2 else "wide"
            if cams and cams[-1][1] in ("durai", "wide") and t - last_t < 6:
                continue
        else:
            if cams and cams[-1][1] not in ("durai",) and t - last_t < 7:
                continue
            cam = ARUN_CYCLE[cyc[0] % len(ARUN_CYCLE)]
            cyc[0] += 1
        if cams and cams[-1][1] == cam:
            continue
        cams.append([round(t, 2), cam])
        last_t = t
    if not cams or cams[0][0] > a + 0.05:
        cams.insert(0, [a, "wide"])
    cams[0][0] = a
    return cams


def talk(src, a, b, lines, cid=None, cams=None, over=None, tighten=0.7, snap=True, fade_in=None, fade_out=None, j=0.0):
    """One kept stretch of conversation: snapped to pauses, subtitles from `lines`, camera from the speakers.
    `over`: extra camera events [[t, cam], ...] merged in (punch-ins, poster cutaways "wall:full@12.3")."""
    if snap:
        a, b = snap_in(src, a), snap_out(src, b)
    n0 = len(subs)
    if lines:  # numbers inside `lines` are anchor times (rough Whisper times) where the next line starts
        groups, cur, t0 = [], [], a
        for x in lines:
            if isinstance(x, (int, float)):
                groups.append((t0, x, cur))
                cur, t0 = [], x
            else:
                cur.append(x)
        groups.append((t0, b, cur))
        for ga, gb, gl in groups:
            if gl:
                block(src, max(a, ga), min(b, gb), gl)
    cc = cams or auto_cams(src, a, b, n0)
    if over:  # given as [start, end] pairs of events: the automatic camera keeps out of each window
        ov = [list(x) for x in over]
        for k in range(0, len(ov), 2):
            t0, t1 = ov[k][0], ov[k + 1][0] if k + 1 < len(ov) else ov[k][0]
            cc = [c for c in cc if not (t0 - 0.6 < c[0] < t1 + 0.6) or c[0] <= a + 1e-6]
        cc = sorted(cc + ov, key=lambda x: x[0])
    pieces = [(a, b)]
    if tighten:
        pieces, cur = [], a
        for p0, p1 in quiet_runs(src, a, b, longer=tighten):
            if p0 - cur > 0.5:
                pieces.append((cur, p0 + 0.25))
                cur = p1 - 0.25
        pieces.append((cur, b))
    for k, (s, e) in enumerate(pieces):
        active = [c for c in cc if c[0] <= s + 1e-6][-1:] or cc[:1]
        inner = [c for c in cc if s + 0.4 < c[0] < e - 0.4]
        first = [s] + list(active[0][1:])
        if len(first) > 3:
            first = [s, first[3]]
        seq = [first] + [list(c) for c in inner]
        # a cutaway ("src:cam@t") carries its own source time: advance it by how far into the cutaway this piece starts
        if "@" in seq[0][1] and active[0][0] < s:
            nm, _, t0 = seq[0][1].partition("@")
            seq[0][1] = f"{nm}@{float(t0) + (s - active[0][0]):.3f}"
        _n[0] += 1
        clip = {"id": cid if (cid and k == 0) else f"k{_n[0]}", "src": src, "in": round(s, 3), "out": round(e, 3), "cams": seq}
        if j and k == 0:
            clip["j"] = j
        if fade_in and k == 0:
            clip["afade_in"] = fade_in
        if fade_out and k == len(pieces) - 1:
            clip["afade_out"] = fade_out
        clips.append(clip)
    return a, b


CH = []  # (title, sub) per chapter, numbered in order


def chapter(title, sub=None, cid=None):
    CH.append((title, sub))
    n = len(CH)
    insert(f"{CARDS}/ch{n:02d}.mp4", 2.3, cid or f"ch{n}", rel=-4)
    return n


def H(t):
    return ("H", t)


def A(t):
    return ("A", t)


def insert(path, dur, cid, rel=-3):
    clips.append({"id": cid, "insert": path, "dur": dur, "rel": rel})


def g(kind, anchor, dur, **p):
    gfx.append({"kind": kind, "at": anchor, "dur": dur, "p": p})


def s(file, anchor, db=-18, **kw):
    sfx.append({"file": file, "at": anchor, "db": db, **kw})


def find(snippet):
    for ln in subs:
        if snippet.lower() in ln["text"].lower():
            return ln
    raise SystemExit(f"no subtitle line with {snippet!r}")


def said(snippet, where="end", dt=0.0):
    """[src, t] where the subtitle line containing snippet starts, or where it leaves the screen."""
    ln = find(snippet)
    end = min(ln["e"], ln["s"] + min(7.5, 1.6 + len(ln["text"]) / 13))
    return [ln["src"], round((end if where == "end" else ln["s"]) + dt, 2)]


def slam(snippet, text, corner="tr", big=False, where="start", dt=0.6, dur=3.2, sub=None, size=110):
    at = said(snippet, where, dt)
    g("slam", at, dur, text=text, corner=corner, sub=sub, size=size)
    s(f"{MINE}/{'bigslam' if big else 'slam'}.wav", at, -14 if big else -17)
    return at


def stamp(snippet, text, corner="tl", where="end", dt=-0.3, dur=2.4, tilt=-6):
    at = said(snippet, where, dt)
    g("stamp", at, dur, text=text, corner=corner, tilt=tilt)
    s(f"{MINE}/stab.wav", at, -18)
    return at


def boost(anchor, secs, db=2.5):
    boosts.append({"start": anchor, "dur": secs, "db": db})


def _pin(anchor):
    """A [src, t] anchor moved onto the LAST kept clip holding that moment (the cold open reuses lines from later on,
    and a chapter's graphics belong in the chapter, not in the hook)."""
    if not isinstance(anchor, list):
        return anchor
    src, t = anchor
    hold = [c for c in clips if c.get("src") == src and "in" in c and c["in"] - 0.02 <= t <= c["out"] + 0.02]
    if not hold:
        return anchor
    c = hold[-1]
    return {"clip": c["id"], "t": round(max(0.0, t - c["in"]), 3)}


def finish(out_json, out_video, grade):
    for it in gfx + sfx:
        it["at"] = _pin(it["at"])
    for m in music + boosts:
        for k in ("start", "end"):
            if k in m:
                m[k] = _pin(m[k])
    emo = re.compile("[\U0001F000-\U0001FAFF☀-➿⬀-⯿️‍]")
    for it in gfx:
        it["p"] = {k: (emo.sub("", v).strip() if isinstance(v, str) else v) for k, v in it["p"].items() if v is not None}
    edit = {
        "name": "bday_ep", "work": "stories/bday-v1/work", "out": out_video, "fps": 30, "size": [2560, 1440],
        "fix_ts": ["t1", "t2", "wall"], "sources": FILES, "angles": ANGLES, "grade": grade,
        "clips": clips, "gfx": gfx, "sfx": sfx, "music": music, "subs": subs, "sub_names": False, "duck": 0.55, "boost": boosts,
        "gfx_comp": "BdayGfx",
        "voice_fx": "highpass=f=70,afftdn=nr=8:nf=-42,speechnorm=e=2:c=2:r=0.00003:l=1,"
                    "acompressor=threshold=-18dB:ratio=2:attack=15:release=250:makeup=1,alimiter=limit=0.94:attack=2:release=50",
        "sub_style": "Style: Sub,Poppins,58,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,1,0,0,0,100,100,0,0,1,3.6,1.8,2,150,150,38,1",
    }
    json.dump(edit, open(out_json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    tot = sum(c.get("dur", 0) or c.get("card", 0) or (c["out"] - c["in"]) for c in clips)
    print(len(clips), "clips,", len(gfx), "graphics,", len(sfx), "sounds,", len(music), "music cues,", len(subs), "subtitle pieces; about", round(tot / 60, 2), "min")
