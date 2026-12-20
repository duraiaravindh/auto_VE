"""Helpers for "Talks with Yazhu" Ep 1 (make_ep.py writes the edit for engine/longform.py).

One take, "y" = 1_raw/VID20261205120735.mp4 (4K HLG, OnePlus timestamps). Talk stretches are cut at real pauses
(snapped from rough Whisper-segment times), long silences inside are tightened, subtitles come from the user's
English translation (lines.py) timed to the spoken phrases, and the virtual camera follows the speaker of each line.
The tripod was moved several times and Yazhu moves a lot, so every camera is computed from the face track
(work/faces.jsonl, one detection per keyframe, ~1.1 s) for that shot: Yazhu is the left face, Durai the right.
Private names are bleeped (engine "bleep") with a small TOP SECRET stamp.
"""
import json
import os
import re
import subprocess

import numpy as np

SRC = "y"
FILES = {"y": "1_raw/VID20261205120735.mp4"}
AUDIO = "1_raw/VID20261205120735_audio.m4a"  # same audio, quicker to read than the 4K file
LIB = "2_broll/library"
SFXD = f"{LIB}/sound_effects"
ANIME = f"{SFXD}/Sound Effects/Anime SFX"
MH = f"{SFXD}/Sound Effects/Mister Horse Free SFX"
MINE = "stories/yazhu-v1/work/sfx"
MUS = f"{LIB}/music_cc"
SW, SH = 3840, 2160

ANGLES = {"y": {"wide": [0, 0, SW]}}
clips, gfx, sfx, music, subs, boosts, bleeps = [], [], [], [], [], [], []
_n = [0]
_E = {}


# ---------------- face track -> cameras ----------------
def _load_faces():
    """[(t, yazhu_box|None, durai_box|None)] in 4K pixels; boxes [cx, cy, size]."""
    cache = "stories/yazhu-v1/work/keyframes.txt"
    if not os.path.exists(cache):
        kt = [float(x.split(",")[0]) for x in subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "v", "-skip_frame", "nokey", "-show_entries", "frame=pts_time", "-of", "csv=p=0", FILES[SRC]],
            capture_output=True, text=True, check=True).stdout.split() if x.strip(",")]
        open(cache, "w").write("\n".join(map(str, kt)))
    kt = [float(x) for x in open(cache).read().split()]
    rows = [json.loads(ln) for ln in open("stories/yazhu-v1/work/faces.jsonl", encoding="utf-8") if ln.startswith("{")]
    out = []
    for r in rows:
        i = int(r["file"][1:6]) - 1
        if i >= len(kt):
            continue
        fs = [[(x + w / 2) * 4, (y + h / 2) * 4, w * 4] for x, y, w, h in r["faces"] if w * 4 >= 120]
        out.append([kt[i], fs])
    # assign: two faces -> left Yazhu, right Durai; one face -> nearer to the running position of each
    py, pd = [900, 900], [2700, 700]
    res = []
    for t, fs in out:
        fs = sorted(fs, key=lambda b: -b[2])[:2]
        y = d = None
        if len(fs) == 2:
            a, b = sorted(fs, key=lambda b: b[0])
            if b[0] - a[0] > 500:
                y, d = a, b
        elif len(fs) == 1:
            b = fs[0]
            dy, dd = abs(b[0] - py[0]), abs(b[0] - pd[0])
            if dy < dd:
                y = b
            else:
                d = b
        if y:
            py = y[:2]
        if d:
            pd = d[:2]
        res.append((t, y, d))
    return res


FACES = None


def faces_in(a, b, who):
    """Median face [cx, cy, size] of Yazhu ('Y') or Durai ('H') over [a, b], widening the window if none were seen."""
    global FACES
    if FACES is None:
        FACES = _load_faces()
    k = 1 if who == "Y" else 2
    for pad in (0.6, 3, 8, 20, 60):
        got = [f[k] for f in FACES if a - pad <= f[0] <= b + pad and f[k]]
        if len(got) >= 1:
            g = np.array(got)
            return np.median(g, 0).tolist()
    return [900, 900, 300] if who == "Y" else [2700, 700, 300]


def _crop(cx, cy, w, fx=0.5, fy=0.40):
    """A 16:9 crop [x, y, w] of width w with the point (cx, cy) at (fx, fy) of the frame, kept inside the source."""
    w = min(SW, int(w))
    h = w * 9 / 16
    x = min(max(0, cx - fx * w), SW - w)
    y = min(max(0, cy - fy * h), SH - h)
    return [int(x), int(y), w]


# Vertical Reels (make_reels.py sets VERT): Yazhu's close-ups fill the 9:16 frame; Durai is always shown stacked
# under her (both faces sit high in the 4K frame, so a full-height crop of him would put his head under the app's
# top bar). VFX moves her face sideways in the frame (e.g. right, to leave room for the recipe card).
VERT = False
VFX = 0.5


def _vbox(cx, cy, w, h, fx, fy):
    x = min(max(0, cx - fx * w), SW - w)
    y = min(max(0, cy - fy * h), SH - h)
    return [int(x), int(y), int(w), int(h)]


def cam_at_v(kind, a, b):
    tag = f"{int(a * 10)}"
    if kind in ("yc", "yt"):
        fy = faces_in(a, b, "Y")
        w = 1215 if kind == "yc" else 1000  # yc: full height; yt: a little closer (x1.08)
        name = f"v{kind}{tag}"
        ANGLES[SRC][name] = _vbox(fy[0], fy[1], w, w * 16 / 9, VFX, 0.42)
        return name
    # two / hc / wide: Yazhu's panel over Durai's, each 1080x960 (crops of 9:8)
    fy, fd = faces_in(a, b, "Y"), faces_in(a, b, "H")
    ANGLES[SRC][f"sy{tag}"] = _vbox(fy[0], fy[1], 1350, 1200, 0.5, 0.5)
    ANGLES[SRC][f"sd{tag}"] = _vbox(fd[0], fd[1], 1350, 1200, 0.5, 0.42)
    return f"sy{tag}+sd{tag}"


def cam_at(kind, a, b):
    """Name of an angle computed for the shot [a, b]: yc / yt (Yazhu close / tight), hc (Durai close), two (both), wide."""
    if VERT:
        return cam_at_v(kind, a, b)
    if kind == "wide":
        return "wide"
    if kind == "two":
        fy, fd = faces_in(a, b, "Y"), faces_in(a, b, "H")
        span = fd[0] - fy[0]
        w = max(2900, min(SW, span + 1500))
        box = _crop((fy[0] + fd[0]) / 2, (fy[1] + fd[1]) / 2, w, 0.5, 0.42)
    elif kind in ("yc", "yt"):
        fy = faces_in(a, b, "Y")
        w = 2300 if kind == "yc" else 1900
        box = _crop(fy[0], fy[1], w, 0.44, 0.40)
    else:  # hc
        fd = faces_in(a, b, "H")
        box = _crop(fd[0], fd[1], 2300, 0.56, 0.40)
    name = f"{kind}{int(a * 10)}"
    ANGLES[SRC][name] = box
    return name


# ---------------- audio energy, pauses ----------------
def energy(src=SRC):
    if src not in _E:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", AUDIO, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
        x = np.frombuffer(raw, np.float32)
        n = len(x) // 800
        e = 20 * np.log10(np.sqrt((x[: n * 800].reshape(n, 800) ** 2).mean(1)) + 1e-9)
        _E[src] = (e, np.percentile(e, 10) + 10)
    return _E[src]


def quiet_runs(a, b, longer=0.25, src=SRC):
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


def snap_in(t, win=1.5):
    runs = quiet_runs(t - win, t + win)
    if not runs:
        return round(t, 2)
    p = min(runs, key=lambda r: abs(r[1] - t))
    return round(max(p[0], p[1] - 0.15), 2)


def snap_out(t, win=1.5):
    runs = quiet_runs(t - win, t + win)
    if not runs:
        return round(t, 2)
    p = min(runs, key=lambda r: abs(r[0] - t))
    return round(min(p[1], p[0] + 0.22), 2)


def phrases(a, b, src=SRC):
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


# ---------------- subtitles ----------------
def split_text(text, limit=70):
    text = re.sub(r"\s*—\s*", ", ", text).replace(",,", ",")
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
    return out


def block(a, b, lines):
    """Subtitle pieces timed to the speech between a and b: whole phrases shared out in proportion to text length."""
    pieces = []
    for who, tx in lines:
        for p in tx.split("\n") if who == "S" else split_text(tx):
            pieces.append((who, p))
    ph = phrases(a, b)
    if not ph or not pieces:
        return
    talk_t = np.cumsum([p1 - p0 for p0, p1 in ph])
    w = np.array([len(tx) + 6 for _, tx in pieces], float)
    goal = np.cumsum(w)[:-1] / w.sum() * talk_t[-1]
    if len(ph) >= len(pieces):
        ends, last = [], -1
        for gk, gg in enumerate(goal):
            left = len(pieces) - 1 - gk
            choices = list(range(last + 1, len(ph) - left))
            best = min(choices, key=lambda p: abs(talk_t[p] - gg))
            ends.append(best)
            last = best
        bounds = [-1] + ends + [len(ph) - 1]
        for k, (who, tx) in enumerate(pieces):
            p0, p1 = bounds[k] + 1, bounds[k + 1]
            subs.append({"src": SRC, "s": round(max(a, ph[p0][0] - 0.1), 2), "e": round(min(b, ph[p1][1] + 0.2), 2), "who": who, "text": tx})
        return
    vt = np.concatenate([np.arange(p0, p1, 0.05) for p0, p1 in ph])
    idx = (np.concatenate([[0], np.cumsum(w) / w.sum()]) * (len(vt) - 1)).round().astype(int)
    for k, (who, tx) in enumerate(pieces):
        subs.append({"src": SRC, "s": round(float(vt[idx[k]]), 2), "e": round(float(min(b, vt[idx[k + 1]] + 0.1)), 2), "who": who, "text": tx})


# ---------------- clips and cameras ----------------
Y_CYCLE = ["yc", "two", "yt", "yc", "wide", "yt"]


def auto_cams(a, b, sub_from):
    """Camera follows the speaker: Durai's longer lines on his close-up, short ones stay on the two-shot; Yazhu's
    answers on her close-ups (cycling close / two-shot / tight / wide). No shot shorter than ~2.4 s."""
    ev, cyc = [], [0]
    for ln in subs[sub_from:]:
        if ln["s"] >= b or ln["e"] <= a:
            continue
        t = max(a, ln["s"] - 0.15)
        if ev and t - ev[-1][0] < 2.4:
            continue
        if ln["who"] == "H":
            kind = "hc" if ln["e"] - ln["s"] > 2.6 else "two"
        elif ln["who"] in ("Y", "S"):
            kind = Y_CYCLE[cyc[0] % len(Y_CYCLE)]
            cyc[0] += 1
        else:
            kind = "two"
        if ev and ev[-1][1] == kind:
            continue
        ev.append([round(t, 2), kind])
    if not ev or ev[0][0] > a + 0.05:
        ev.insert(0, [a, "two"])
    ev[0][0] = a
    # each event gets its own crop from the faces over its own shot
    out = []
    for k, (t, kind) in enumerate(ev):
        t1 = ev[k + 1][0] if k + 1 < len(ev) else b
        out.append([t, cam_at(kind, t, t1)])
    return out


def fixed(a, b, kinds):
    """Camera events from [[t, kind], ...] with crops computed per shot (kinds as in cam_at)."""
    out = []
    for k, (t, kind) in enumerate(kinds):
        t1 = kinds[k + 1][0] if k + 1 < len(kinds) else b
        out.append([t, cam_at(kind, t, t1)])
    return out


def talk(a, b, lines, cid=None, cams=None, tighten=0.7, snap=True, fade_in=None, fade_out=None, j=0.0, align=True):
    """One kept stretch: snapped to pauses, subtitles from `lines` (numbers inside are anchor times where the next
    lines start), camera from the speakers (or `cams` = [[t, kind], ...]). Returns (a, b) as snapped."""
    if snap:
        a, b = snap_in(a), snap_out(b)
    n0 = len(subs)
    if lines and align:
        block_aligned(a, b, lines)
    elif lines:  # continuous singing: lines timed from their anchors (no pauses to align to)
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
                block(max(a, ga), min(b, gb), gl)
    cc = fixed(a, b, cams) if cams else auto_cams(a, b, n0)
    pieces = [(a, b)]
    if tighten:
        pieces, cur = [], a
        for p0, p1 in quiet_runs(a, b, longer=tighten):
            if p0 - cur > 0.5:
                pieces.append((cur, p0 + 0.25))
                cur = p1 - 0.25
        pieces.append((cur, b))
    for k, (s, e) in enumerate(pieces):
        active = [c for c in cc if c[0] <= s + 1e-6][-1:] or cc[:1]
        inner = [c for c in cc if s + 0.4 < c[0] < e - 0.4]
        seq = [[s, active[0][1]]] + [list(c) for c in inner]
        _n[0] += 1
        clip = {"id": cid if (cid and k == 0) else f"k{_n[0]}", "src": SRC, "in": round(s, 3), "out": round(e, 3), "cams": seq}
        if j and k == 0:
            clip["j"] = j
        if fade_in and k == 0:
            clip["afade_in"] = fade_in
        if fade_out and k == len(pieces) - 1:
            clip["afade_out"] = fade_out
        clips.append(clip)
    return a, b


def card(cid, secs):
    clips.append({"id": cid, "card": secs})


def g(kind, anchor, dur, **p):
    gfx.append({"kind": kind, "at": anchor, "dur": dur, "p": p})


def s(file, anchor, db=-18, **kw):
    sfx.append({"file": file, "at": anchor, "db": db, **kw})


def find(snippet, after=None):
    for ln in subs:
        if snippet.lower() in ln["text"].lower() and (after is None or ln["s"] >= after):
            return ln
    raise SystemExit(f"no subtitle line with {snippet!r}")


def said(snippet, where="end", dt=0.0, after=None):
    """[src, t] where the subtitle line containing snippet starts, or where it leaves the screen."""
    ln = find(snippet, after)
    end = min(ln["e"], ln["s"] + min(7.5, 1.6 + len(ln["text"]) / 13))
    return [SRC, round((end if where == "end" else ln["s"]) + dt, 2)]


def boost(anchor, secs, db=2.5):
    boosts.append({"start": anchor, "dur": secs, "db": db})


def bleep(t0, t1, x=1280, y=230):
    """Bleep a private word at source [t0, t1] and show a TOP SECRET stamp."""
    bleeps.append({"start": [SRC, round(t0, 2)], "end": [SRC, round(t1, 2)], "hz": 1000, "db": -6})
    g("secret", [SRC, round(t0 - 0.1, 2)], max(1.2, t1 - t0 + 0.8), x=x, y=y, tilt=-7)


def _pin(anchor):
    """A [src, t] anchor moved onto the LAST kept clip holding that moment (the hook reuses lines from later)."""
    if not isinstance(anchor, list):
        return anchor
    src, t = anchor
    hold = [c for c in clips if c.get("src") == src and "in" in c and c["in"] - 0.02 <= t <= c["out"] + 0.02]
    if not hold:  # inside a removed pause or just past a cut: the end of the kept clip just before it
        before = [c for c in clips if c.get("src") == src and "in" in c and c["out"] < t and t - c["out"] < 8]
        if not before:
            return anchor
        c = max(before, key=lambda c: c["out"])
        return {"clip": c["id"], "t": round(c["out"] - c["in"] - 0.05, 3)}
    c = hold[-1]
    return {"clip": c["id"], "t": round(max(0.0, t - c["in"]), 3)}


GRADE = ("setparams=range=tv:color_primaries=bt2020:color_trc=arib-std-b67:colorspace=bt2020nc,zscale=t=linear:npl=400,format=gbrpf32le,"
         "zscale=p=bt709,tonemap=mobius:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,hqdn3d=1.5:1.5:4:4")


def finish(out_json, out_video, name="yazhu_ep", **extra):
    for it in gfx + sfx:
        it["at"] = _pin(it["at"])
    for m in music + boosts + bleeps:
        for k in ("start", "end"):
            if k in m:
                m[k] = _pin(m[k])
    emo = re.compile("[\U0001F000-\U0001FAFF☀-➿⬀-⯿️‍]")
    for it in gfx:
        it["p"] = {k: (emo.sub("", v).strip() if isinstance(v, str) else v) for k, v in it["p"].items() if v is not None}
    edit = {
        "name": name, "work": "stories/yazhu-v1/work", "out": out_video, "fps": 30, "size": [2560, 1440],
        "fix_ts": [SRC], "sources": FILES, "angles": ANGLES, "grade": GRADE,
        "clips": clips, "gfx": gfx, "sfx": sfx, "music": music, "subs": subs, "sub_names": False, "duck": 0.5, "boost": boosts, "bleep": bleeps,
        "gfx_comp": "YazhuGfx",
        "voice_fx": "highpass=f=70,afftdn=nr=6:nf=-50,speechnorm=e=3:c=3:r=0.00003:l=1,"
                    "acompressor=threshold=-18dB:ratio=2:attack=15:release=250:makeup=1,alimiter=limit=0.94:attack=2:release=50",
        "sub_style": "Style: Sub,Baloo 2,86,&H00FFFFFF,&H00FFFFFF,&H004A1D2B,&H704A1D2B,1,0,0,0,100,100,0.5,0,1,5.5,2.5,2,150,150,34,1",
    }
    edit.update(extra)
    json.dump(edit, open(out_json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    tot = sum(c.get("dur", 0) or c.get("card", 0) or (c["out"] - c["in"]) for c in clips)
    print(len(clips), "clips,", len(gfx), "graphics,", len(sfx), "sounds,", len(music), "music cues,", len(subs), "subtitle pieces,",
          len(bleeps), "bleeps; about", round(tot / 60, 2), "min")


# ---------------- graphics placement (away from faces) ----------------
def _crop_at(t):
    """The [x, y, w] crop on screen at source time t (last kept clip holding it)."""
    hold = [c for c in clips if c.get("src") == SRC and "in" in c and c["in"] - 0.02 <= t <= c["out"] + 0.02]
    if not hold:
        return [0, 0, SW]
    cams = hold[-1]["cams"]
    cur = [c for c in cams if c[0] <= t + 1e-6][-1:] or cams[:1]
    return ANGLES[SRC][cur[0][1]]


def _faces_at(t):
    global FACES
    if FACES is None:
        FACES = _load_faces()
    near = min(FACES, key=lambda f: abs(f[0] - t))
    out = []
    for k in (1, 2):
        b = near[k] or faces_in(t - 2, t + 2, "Y" if k == 1 else "H")
        out.append(b)
    return out


SPOTS = {"tl": (0.0, 190), "tc": (0.5, 190), "tr": (1.0, 190), "ml": (0.0, 620), "mr": (1.0, 620)}


def place(t, w=760, h=240, prefer=("tc", "tl", "tr", "ml", "mr")):
    """(x, y) centre on the 2560x1440 screen for a graphic w x h shown at source time t, clear of both faces."""
    if VERT:  # make_reels.py lays the graphics out for the vertical frame itself
        return 540, 400
    x0, y0, cw = _crop_at(t)
    k = 2560 / cw
    boxes = []
    for cx, cy, sz in _faces_at(t):
        X, Y, S = (cx - x0) * k, (cy - y0) * k, sz * k
        boxes.append((X - S * 1.0, Y - S * 1.6, X + S * 1.0, Y + S * 1.0))  # head with hair (detections stop at the brows)
    best, best_gap = None, -1e9
    for name in prefer:
        fx, cy = SPOTS[name]
        cx = 70 + w / 2 + fx * (2560 - 140 - w)
        r = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
        gap = min(max(b[0] - r[2], r[0] - b[2], b[1] - r[3], r[1] - b[3]) for b in boxes)
        if gap > 30:
            return int(cx), int(cy)
        if gap > best_gap:
            best, best_gap = (int(cx), int(cy)), gap
    return best


def sticker(t, text, color="pink", size=100, dur=2.6, doodle=None, sub=None, sound="pop", db=-17, tilt=None, prefer=None):
    """A meme sticker at source time t, placed clear of faces, with its sound."""
    w = len(text) * size * 0.62 + size * 1.3
    x, y = place(t, w, size * 1.6, prefer or ("tc", "tl", "tr", "ml", "mr"))
    g("sticker", [SRC, round(t, 2)], dur, text=text, color=color, size=size, x=x, y=y, doodle=doodle, sub=sub, tilt=tilt if tilt is not None else (-5 if x < 1280 else 5))
    snd = {"pop": f"{MH}/Pop/Hollow Pop 03.wav", "boop": f"{MINE}/boop.wav", "unlock": f"{MINE}/unlock.wav", "point": f"{ANIME}/Cartoony Point.mp3",
           "twinkle": f"{ANIME}/Cute Appearance 1.mp3", "bonk": f"{ANIME}/Funny Bonk.mp3", "q": f"{ANIME}/Comical Question Mark.mp3"}.get(sound, sound)
    if snd:
        s(snd, [SRC, round(t, 2)], db)


def doodle(t, name, size=260, anim="draw", dur=2.6, prefer=("tc", "tl", "tr", "ml", "mr"), sound="boop", db=-20):
    x, y = place(t, size, size, prefer)
    g("doodle", [SRC, round(t, 2)], dur, name=name, x=x, y=y, size=size, anim=anim)
    if sound:
        s(f"{MINE}/boop.wav" if sound == "boop" else sound, [SRC, round(t, 2)], db)


def wipe(cid, dur=0.7):
    """A crayon scribble wipe centred on the start of clip cid."""
    g("wipe", {"clip": cid, "t": -dur / 2}, dur)
    s(f"{ANIME}/Funny Whoosh.mp3", {"clip": cid, "t": -dur / 2}, -21)


# ---------------- transcript lines, bleeps, chapters ----------------
from lines import L  # noqa: E402


def H(t):
    return ("H", t)


def Y(t):
    return ("Y", t)


def ln(i, text=None):
    who, t = L[i]
    return (who, (text or t).replace("[beep]", "(secret)"))


def bleep_voiced(a, b, x=None, y=None, stamp=True):
    """Bleep the voiced phrases between a and b (a private name), with one TOP SECRET stamp."""
    ph = [(max(a, p0), min(b, p1)) for p0, p1 in phrases(a - 0.2, b + 0.2) if p1 > a and p0 < b]
    if not ph:
        ph = [(a, b)]
    t0, t1 = ph[0][0] - 0.04, ph[-1][1] + 0.04
    bleeps.append({"start": [SRC, round(t0, 2)], "end": [SRC, round(t1, 2)], "hz": 1000, "db": -8})
    if stamp:
        px, py = (x, y) if x else place(t0, 560, 140, ("tc", "tl", "tr"))
        g("secret", [SRC, round(t0, 2)], max(1.3, t1 - t0 + 0.9), x=px, y=py, tilt=-7)


CH = []


def chapter(title, sub, doodles):
    CH.append(title)
    n = len(CH)
    cid = f"ch{n}"
    card(cid, 2.6)
    g("chapter", {"clip": cid, "t": 0}, 2.6, n=n, title=title, sub=sub, doodles=doodles)
    s(f"{MH}/Approach/Swooshy Approach 02.wav", {"clip": cid, "t": 0}, -20)
    s(f"{MINE}/chime.wav", {"clip": cid, "t": 0.35}, -17)
    return cid




# ---------------- speaker turns from pitch, lines aligned to them ----------------
_P = {}


def _pitch():
    if not _P:
        d = np.load("stories/yazhu-v1/work/pitch.npz")
        _P.update(f0=d["f0"], db=d["db"], hop=float(d["hop"]))
        _P["thr"] = float(np.percentile(d["db"], 10) + 10)
    return _P


def turns(a, b, split_y=220.0):
    """Speech turns between a and b: [(s, e, 'H' | 'Y' | '?')]. Speech = energy runs (gaps under 0.25 s filled);
    each run is split where the voice pitch changes between adult (Durai) and child (Yazhu) for at least 0.3 s."""
    P = _pitch()
    h = P["hop"]
    i0, i1 = max(0, int(a / h)), min(len(P["db"]), int(b / h))
    sp = P["db"][i0:i1] > P["thr"]
    f0 = P["f0"][i0:i1]
    # fill short gaps
    k, n = 0, len(sp)
    while k < n:
        if not sp[k]:
            j = k
            while j < n and not sp[j]:
                j += 1
            if 0 < k and j < n and (j - k) * h < 0.25:
                sp[k:j] = True
            k = j
        else:
            k += 1
    out = []
    k = 0
    while k < n:
        if not sp[k]:
            k += 1
            continue
        j = k
        while j < n and sp[j]:
            j += 1
        if (j - k) * h >= 0.15:
            seg = f0[k:j]
            L_ = len(seg)
            w = max(1, int(0.15 / h))
            cls = np.full(L_, -1)
            for q in range(L_):  # smoothed pitch: median of the voiced frames within +-0.15 s
                win = seg[max(0, q - w):q + w + 1]
                win = win[~np.isnan(win)]
                if len(win) >= 3:
                    cls[q] = 1 if np.median(win) > split_y else 0
            last = -1
            for q in range(L_):
                if cls[q] >= 0:
                    last = cls[q]
                elif last >= 0:
                    cls[q] = last
            first = next((v for v in cls if v >= 0), -1)
            cls = np.where(cls < 0, first, cls)
            pieces, q = [], 0
            while q < L_:
                r = q
                while r < L_ and cls[r] == cls[q]:
                    r += 1
                pieces.append([q, r])
                q = r
            merged = []
            for p0, p1 in pieces:  # pieces under 0.3 s join the previous one
                if merged and (p1 - p0) * h < 0.3:
                    merged[-1][1] = p1
                else:
                    merged.append([p0, p1])
            if len(merged) > 1 and (merged[0][1] - merged[0][0]) * h < 0.3:
                merged[1][0] = merged[0][0]
                merged.pop(0)
            for q0, q1 in merged:
                v = seg[q0:q1]
                v = v[~np.isnan(v)]
                lb = "?" if len(v) < 12 else ("Y" if np.median(v) > split_y else "H")
                out.append([round(a + (k + q0) * h, 2), round(a + (k + q1) * h, 2), lb])
        k = j
    return out


ALIGN_LOG = []


def align_lines(a, b, items):
    """items: [(rough_t, who, text)] in order. Returns [(item, s, e) or (item, None, None)]: each line placed on the
    turn(s) where its speaker actually talks, in order (dynamic programming over the speech turns between a and b)."""
    T = turns(a, b)
    n, m = len(items), len(T)
    SKIP, MISS, BIG = 1.4, 5.0, 4.0

    def mis(i, j):
        who = items[i][1]
        who = "Y" if who == "S" else who
        if T[j][2] == "?" or who not in ("H", "Y"):
            return 0.6
        return 0.0 if T[j][2] == who else BIG

    def tcost(i, j):  # the rough times run early, so a line usually starts after its rough time
        d = T[j][0] - items[i][0]
        return 0.05 * abs(d) + (0.0 if -1.0 <= d <= 6.0 else (abs(d) - (1.0 if d < 0 else 6.0)) * 0.8)

    def scost(i, j):  # starting a line on a sound with no clear voice is a poor match
        return 2.0 if T[j][2] == "?" else mis(i, j)

    INF = 1e18
    # state: (i, j, started) -> cost; back pointers
    dp = {}
    bp = {}
    dp[(0, 0, 0)] = 0.0
    for i in range(n + 1):
        for j in range(m + 1):
            for st in (0, 1):
                c = dp.get((i, j, st))
                if c is None:
                    continue

                def go(key, cost, how):
                    if cost < dp.get(key, INF):
                        dp[key] = cost
                        bp[key] = ((i, j, st), how)
                if i == n:
                    if j < m:
                        go((i, j + 1, 0), c + SKIP, "skip")
                    continue
                if st == 0:
                    if j < m:
                        go((i, j + 1, 0), c + SKIP, "skip")
                        go((i, j + 1, 1), c + scost(i, j) + tcost(i, j), "start")
                    go((i + 1, j, 0), c + MISS, "miss")
                else:
                    if j < m:
                        gap = T[j][0] - T[j - 1][1]
                        late = T[j][0] - (items[i + 1][0] + 1.5) if i + 1 < n and items[i + 1][0] > items[i][0] else -1
                        go((i, j + 1, 1), c + mis(i, j) * 1.2 + (0.0 if gap < 1.8 else (gap - 1.8) * 1.5) + (0.0 if late < 0 else 1.0 + 0.5 * late), "extend")
                    go((i + 1, j, 0), c, "end")
    key = (n, m, 0)
    span = {}
    while key in bp:
        prev, how = bp[key]
        pi, pj, _ = prev
        if how in ("start", "extend"):
            s0, e0 = span.get(pi, (None, None))
            span[pi] = (T[pj][0], e0 if e0 is not None else T[pj][1])
        key = prev
    out = []
    for i, it in enumerate(items):
        s0, e0 = span.get(i, (None, None))
        out.append((it, s0, e0))
        ALIGN_LOG.append((round(it[0], 1), it[1], it[2][:60], s0, e0))
    return out


def block_aligned(a, b, lines):
    """lines: talk()'s list (numbers = rough times where the next lines start). Each line is placed on its real turn,
    then split into subtitle pieces over that turn's voiced phrases."""
    items, t0 = [], a
    for x in lines:
        if isinstance(x, (int, float)):
            t0 = x
        else:
            items.append((t0, x[0], x[1]))
    for (rt, who, text), s0, e0 in align_lines(a, b, items):
        if s0 is None:
            continue
        block(max(a, s0 - 0.12), min(b, e0 + 0.15), [(who, text)])


def y_span(rough, who="Y", before=2.0, after=6.0):
    """(start, end) of the first run of `who`'s speech that starts within [rough - before, rough + after]."""
    T = turns(rough - before - 1, rough + after + 12)
    run = None
    for s0, e0, w in T:
        if run is None:
            if w == who and rough - before <= s0 <= rough + after:
                run = [s0, e0]
        else:
            if w == who and s0 - run[1] < 0.8:
                run[1] = e0
            elif w == "?" and s0 - run[1] < 0.5:
                continue
            else:
                break
    return tuple(run) if run else (rough, rough + 2.5)
