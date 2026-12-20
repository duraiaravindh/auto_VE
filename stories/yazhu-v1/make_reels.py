"""Vertical Instagram Reels (1080x1920) from Talks with Yazhu Ep 1, one story each (user's picks, 2026-12-13).

Each Reel re-runs that chapter's build from make_rest.py in vertical mode (yazhulib.VERT): the same cuts, subtitles,
stickers, sounds, music and bleeps as the approved episode, cut from the 4K original. Then only the Reel's source
windows are kept and the graphics are laid out for the tall frame:
  - Yazhu's answers: full-screen close-ups of her; Durai's lines: her panel stacked over his (caption on the seam).
  - Stickers, doodles, the recipe card and the title sit in the space above her head, so the camera is held on her
    close-up while one is on screen.
  - A notebook-paper title tag (show name + Reel title) opens each Reel. No chapter cards, no bloopers, no emojis.

python stories/yazhu-v1/make_reels.py <key>        writes stories/yazhu-v1/work/reels/<key>.json
keys: chatgpt ceo cake youtube doctor pancakes birthdays song
"""
import json
import os
import sys

sys.path.insert(0, "stories/yazhu-v1")
import yazhulib as Y  # noqa: E402

Y.VERT = True
Y.Y_CYCLE[:] = ["yc", "yt"]  # her lines on her own close-ups (no two-shot / wide cycle)
import make_rest  # noqa: E402
from yazhulib import SRC, ANIME, MINE, clips, gfx, sfx, music, boosts, bleeps  # noqa: E402

KEY = sys.argv[1]


def start_of(snippet, after=None):
    return Y.snap_in(Y.find(snippet, after)["s"] - 0.1, 0.8)


REELS = {
    # key: (n, chapter build, windows (source seconds) as a function, title, title doodle, Yazhu's x in her close-up, drop stickers)
    "chatgpt": (1, make_rest.creator, lambda: [(start_of("We saw your reel"), 664.5), (687.5, 705.1)], "GRANDPA'S CHATGPT TRICK", "phone", 0.5, ()),
    "ceo": (2, make_rest.ceo, lambda: [(1233.8, 1266.7), (1334.5, 1400.0)], "FUTURE CEO", "crown", 0.5, ()),
    "cake": (3, make_rest.chef, lambda: [(start_of("I heard you know a cake recipe"), 895.75)], "CHEF YAZHU'S CAKE", "cake", 0.62, ("CHEF YAZHU",)),
    "youtube": (4, make_rest.song, lambda: [(1441.0, 1494.0)], "CAN YOU DANCE?", "music", 0.5, ()),
    "doctor": (5, make_rest.doctor, lambda: [(1002.75, 1075.7)], "DR. YAZHU", "stetho", 0.5, ()),
    "pancakes": (6, make_rest.chef, lambda: [(907.95, 957.5)], "BANANA PANCAKES", "pancake", 0.62, ()),
    "birthdays": (7, make_rest.ceo, lambda: [(1289.1, 1325.35)], "MANY MORE BIRTHDAYS", "cake", 0.5, ()),
    "song": (8, make_rest.song, lambda: [(1642.4, 1698.15), (1734.4, 1752.4)], "PACHAI MAYIL VAAGANANE", "feather", 0.5, ()),
}
N, BUILD, WINDOWS, TITLE, TDOODLE, VFX, DROP = REELS[KEY]
Y.VFX = VFX
BUILD()
WIN = WINDOWS()


def move_sticker(text, t, dur=None):
    """Re-time a sticker (and its sound) that the Reel's ending would cut off."""
    for g in gfx:
        if g["kind"] == "sticker" and g["p"].get("text") == text:
            old = g["at"]
            g["at"] = [SRC, round(t, 2)]
            if dur:
                g["dur"] = dur
            for x in sfx:
                if x["at"] == old:
                    x["at"] = [SRC, round(t, 2)]


if KEY == "doctor":  # "DOCTOR? HMM..." on the last line, finished before the Reel ends
    move_sticker("DOCTOR? HMM...", Y.find("You didn't talk like a doctor at all")["s"] + 0.15, 2.0)
if KEY == "birthdays":  # "SURPRISE!" when her friend turns up, not on the very last words
    move_sticker("SURPRISE!", Y.find("She came right then")["s"] + 1.6)


def src_t(anchor):
    """Source second of an anchor, or None when it hangs on a clip that is not a source clip."""
    if isinstance(anchor, list):
        return anchor[1]
    c = next((c for c in clips if c["id"] == anchor["clip"]), None)
    return c["in"] + anchor.get("t", 0) if c and "in" in c else None


# ---- keep only the windows: clips trimmed to them, everything else filtered to what is on screen ----
kept = []
for c in clips:
    if "in" not in c:  # chapter cards
        continue
    for a, b in WIN:
        s, e = max(c["in"], a), min(c["out"], b)
        if e - s < 0.3:
            continue
        cams = c["cams"]
        cur = [k for k in cams if k[0] <= s + 1e-6][-1:] or cams[:1]
        seq = [[round(s, 3), cur[0][1]]] + [list(k) for k in cams if s + 0.3 < k[0] < e - 0.3]
        n = dict(c, cams=seq)
        if s > c["in"] + 0.01:
            n["in"], n["afade_in"] = round(s, 3), 0.08
        if e < c["out"] - 0.01:
            n["out"], n["afade_out"] = round(e, 3), 0.15
        kept.append(n)
kept.sort(key=lambda c: [k for k, w in enumerate(WIN) if w[0] - 0.01 <= c["in"] <= w[1]][0] * 1e5 + c["in"])
old_clips = list(clips)
clips[:] = kept


def inside(t):
    return t is not None and any(a - 0.05 <= t <= b + 0.05 for a, b in WIN) and any(c["in"] - 3.0 <= t <= c["out"] + 0.05 for c in clips)


def keep_anchor(x, key="at"):
    a = x[key]
    if isinstance(a, dict):
        return any(c["id"] == a["clip"] for c in clips)
    return inside(a[1])


# a dropped sticker's sound sits at the sticker's own anchor
mute_at = [g["at"] for g in gfx if g["kind"] == "sticker" and g["p"].get("text") in DROP]
gfx[:] = [g for g in gfx if g["kind"] not in ("chapter", "wipe", "badge") and keep_anchor(g) and g["p"].get("text") not in DROP]
sfx[:] = [x for x in sfx if keep_anchor(x) and x["at"] not in mute_at]
bleeps[:] = [b for b in bleeps if inside(src_t(b["start"]))]
boosts[:] = [b for b in boosts if inside(src_t(b["start"]))]

# music: the chapter's cue(s), cut to the Reel's span (one continuous cue across its windows)
cues = []
def old_t(anchor):
    """Source second of an anchor, read against the chapter's clips before trimming."""
    if isinstance(anchor, list):
        return anchor[1]
    c = next((c for c in old_clips if c["id"] == anchor["clip"]), None)
    return c["in"] + anchor.get("t", 0) if c and "in" in c else None


for m in music:
    s0, e0 = old_t(m["start"]), old_t(m["end"])
    if s0 is None or e0 is None:
        continue
    on = [(max(a, s0), min(b, e0)) for a, b in WIN if min(b, e0) - max(a, s0) > 1.0]
    if on:
        cues.append(dict(m, start=[SRC, round(on[0][0] + 0.01, 2)], end=[SRC, round(on[-1][1] - 0.01, 2)], fade_in=0.4, fade_out=1.0))
music[:] = cues

# ---- the Reel's title tag ----
first = clips[0]["id"]
TITLE_DUR = 3.4
gfx.insert(0, {"kind": "rtitle", "at": {"clip": first, "t": 0.15}, "dur": TITLE_DUR, "p": {"title": TITLE, "kicker": "TALKS WITH YAZHU", "doodle": TDOODLE}})
sfx.append({"file": f"{ANIME}/Cute Appearance 1.mp3", "at": {"clip": first, "t": 0.15}, "db": -18})
# a crayon wipe where the Reel jumps between windows
for c0, c1 in zip(clips, clips[1:]):
    if [w for w in WIN if w[0] - 0.01 <= c0["in"] <= w[1]] != [w for w in WIN if w[0] - 0.01 <= c1["in"] <= w[1]]:
        gfx.append({"kind": "wipe", "at": {"clip": c1["id"], "t": -0.35}, "dur": 0.7, "p": {"colors": ["#ff4f9a", "#ffd23f", "#8b5cf6"]}})
        sfx.append({"file": f"{ANIME}/Funny Whoosh.mp3", "at": {"clip": c1["id"], "t": -0.35}, "db": -21})

# ---- vertical layout ----
TOP = (540, 400)  # centre of the space above her head in a close-up
for g in gfx:
    p, k = g["p"], g["kind"]
    if k == "sticker":
        p.update(x=TOP[0], y=TOP[1], size=round(p["size"] * 0.66), tilt=-4)
    elif k == "doodle":
        p.update(x=860, y=600, size=round(p.get("size", 260) * 0.75))
    elif k == "nameplate":
        p.update(x=TOP[0], y=TOP[1] + 30, scale=0.78)
    elif k == "recipe":
        p.update(x=290, y=215, scale=0.56)
    elif k == "secret":
        p.update(x=540, y=300, scale=0.75)
    elif k == "rtitle":
        p.update(x=540, y=390)
    elif k == "feathers":
        p.update(spots=[[110, 1780, -20, 300], [260, 1840, -6, 230], [970, 1780, 20, 300], [820, 1840, 6, 230]])
# two graphics at the top at once: the later sticker drops below her face (above the captions)
tops = sorted([g for g in gfx if g["kind"] in ("sticker", "nameplate", "rtitle", "secret")], key=lambda g: src_t(g["at"]) or 0)
for g0, g1 in zip(tops, tops[1:]):
    t0, t1 = src_t(g0["at"]), src_t(g1["at"])
    if t0 is not None and t1 is not None and t1 < t0 + g0["dur"] - 0.2 and g1["kind"] == "sticker":
        g1["p"]["y"] = 1130
recipes = [(src_t(g["at"]), src_t(g["at"]) + g["dur"]) for g in gfx if g["kind"] == "recipe"]
for g in gfx:  # beside the recipe card (top left), stickers go top right, smaller
    if g["kind"] == "sticker" and any(a <= (src_t(g["at"]) or 0) <= b for a, b in recipes):
        g["p"].update(x=760, y=330, size=round(g["p"]["size"] * 0.8))

# ---- hold her close-up while a graphic sits at the top (stacked shots would put it over her head) ----
HOLD = ("sticker", "nameplate", "recipe", "rtitle", "secret", "doodle")
spans = []
for g in gfx:
    if g["kind"] in HOLD:
        t = src_t(g["at"])
        if t is not None:
            spans.append((t - 0.3, t + g["dur"] + 0.2))
for c in clips:
    cams, out = c["cams"], []
    bounds = sorted({c["in"], c["out"]} | {k[0] for k in cams} | {t for a, b in spans for t in (a, b) if c["in"] < t < c["out"]})
    for a, b in zip(bounds, bounds[1:]):
        cur = [k for k in cams if k[0] <= a + 1e-6][-1:] or cams[:1]
        cam = cur[0][1]
        if "+" in cam and any(s0 < b and s1 > a for s0, s1 in spans):
            cam = "HOLD"
        out.append([a, cam])
    merged = []
    for a, cam in out:  # HOLD runs become one close-up each; shots under 1.2 s join their neighbour
        if merged and merged[-1][1] == cam:
            continue
        merged.append([a, cam])
    clean = []
    for i, (a, cam) in enumerate(merged):
        b = merged[i + 1][0] if i + 1 < len(merged) else c["out"]
        if clean and b - a < 1.2:
            if cam == "HOLD":  # a held close-up is never dropped: the short shot before it is held instead
                clean[-1][1] = "HOLD"
            continue
        clean.append([a, cam])
    while len(clean) > 1 and clean[1][0] - c["in"] < 1.2:  # no flash of a shot at the very start of a clip
        clean.pop(0)
    clean[0][0] = c["in"]
    for i, (a, cam) in enumerate(clean):
        if cam == "HOLD":
            b = clean[i + 1][0] if i + 1 < len(clean) else c["out"]
            clean[i][1] = Y.cam_at("yc", a, b)
    c["cams"] = [[round(a, 3), cam] for a, cam in clean]

os.makedirs("stories/yazhu-v1/work/reels", exist_ok=True)
os.makedirs("5_exports/yazhu-v1/reels", exist_ok=True)
out_json = f"stories/yazhu-v1/work/reels/{KEY}.json"
Y.finish(out_json, f"5_exports/yazhu-v1/reels/yazhu_reel{N}_{KEY}.mp4", name="yazhu_reel",
         work=f"stories/yazhu-v1/work/reels/{KEY}", size=[1080, 1920], gfx_comp="YazhuReelGfx", sub_res=[1080, 1920],
         sub_style="Style: Sub,Baloo 2,68,&H00FFFFFF,&H00FFFFFF,&H1A4A1D2B,&H1A4A1D2B,1,0,0,0,100,100,0.5,0,3,14,0,2,70,70,480,1",
         sub_stack_tag="{\\an5\\pos(540,960)}")
E = json.load(open(out_json, encoding="utf-8"))
tot = sum(c["out"] - c["in"] for c in E["clips"])
print(KEY, "windows", [(round(a, 2), round(b, 2)) for a, b in WIN], "->", len(E["clips"]), "clips, about", round(tot, 1), "s")
