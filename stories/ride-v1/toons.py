"""ride-v1 cartoon scenes for the road half (1080x960 panels), drawn in code: flat colours, ink outlines, gentle motion.

Every scene is  fn(t, D, pt) -> RGBA 1080x960  where t = seconds into the scene, D = its length, pt = seconds
into the scene when the gold punch line lands (scenes can react to it). Drawn at 2x and reduced for clean edges.
The top-right band (y < 260) is left as plain sky: the caption block sits there.
"""
import math, random
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

PW, PH, S = 1080, 960, 2
ROOT = Path(__file__).resolve().parents[2]
MONT = str(ROOT / "fonts/Montserrat-ExtraBold.ttf")
SEGOE = "C:/Windows/Fonts/seguisb.ttf"

INK = (16, 20, 34)
CREAM = (252, 243, 222)
GOLD = (246, 201, 21)
ORANGE = (242, 132, 54)
RED = (226, 64, 64)
TEAL = (42, 170, 170)
WHITE = (255, 255, 255)
SKIN = (176, 120, 82)
JACKET = (40, 42, 52)
JEANS = (48, 60, 96)
ROAD = (52, 56, 70)
BIKE_RED = (200, 46, 52)


# ------------------------------------------------------------------ easing
def clamp(x): return max(0.0, min(1.0, x))
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def back(x):
    x = clamp(x); c = 1.7
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def seg(t, a, b): return ease((t - a) / max(1e-6, b - a))


@lru_cache(None)
def font(path, size): return ImageFont.truetype(path, int(size))


@lru_cache(None)
def _grad(stops):
    y = np.linspace(0, 1, PH * S)
    pos = [p for p, _ in stops]; cols = np.array([c for _, c in stops], float)
    col = np.stack([np.interp(y, pos, cols[:, k]) for k in range(3)], 1)
    arr = np.repeat(col[:, None, :], PW * S, 1).astype(np.uint8)
    return Image.fromarray(arr, "RGB").convert("RGBA")


def grad(*stops): return _grad(tuple((p, tuple(c)) for p, c in stops)).copy()


class Cv:
    """drawing surface in 1x coordinates, stored at 2x"""
    def __init__(s, bg=None):
        s.im = bg if isinstance(bg, Image.Image) else Image.new("RGBA", (PW * S, PH * S), (0, 0, 0, 0) if bg is None else tuple(bg) + (255,))
        s.d = ImageDraw.Draw(s.im)

    def _p(s, pts): return [(x * S, y * S) for x, y in pts]

    def poly(s, pts, fill, ol=INK, w=5):
        s.d.polygon(s._p(pts), fill=fill)
        if ol: s.line(list(pts) + [pts[0]], ol, w)

    def circ(s, x, y, r, fill, ol=INK, w=5):
        if r <= 0: return
        if ol: s.d.ellipse([(x - r - w / 2) * S, (y - r - w / 2) * S, (x + r + w / 2) * S, (y + r + w / 2) * S], fill=ol)
        s.d.ellipse([(x - r + (w / 2 if ol else 0)) * S, (y - r + (w / 2 if ol else 0)) * S,
                     (x + r - (w / 2 if ol else 0)) * S, (y + r - (w / 2 if ol else 0)) * S], fill=fill)

    def ell(s, box, fill, ol=INK, w=5):
        x0, y0, x1, y1 = box
        if ol: s.d.ellipse([(x0 - w / 2) * S, (y0 - w / 2) * S, (x1 + w / 2) * S, (y1 + w / 2) * S], fill=ol)
        s.d.ellipse([x0 * S, y0 * S, x1 * S, y1 * S], fill=fill)

    def rect(s, box, fill, ol=INK, w=5, r=0):
        x0, y0, x1, y1 = box
        if ol: s.d.rounded_rectangle([(x0 - w / 2) * S, (y0 - w / 2) * S, (x1 + w / 2) * S, (y1 + w / 2) * S], (r + w / 2) * S, fill=ol)
        s.d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], r * S, fill=fill)

    def line(s, pts, fill, w, cap=True):
        w = max(1.0, w)
        s.d.line(s._p(pts), fill=fill, width=int(round(w * S)), joint="curve")
        if cap:
            for x, y in (pts[0], pts[-1]):
                s.d.ellipse([(x - w / 2) * S, (y - w / 2) * S, (x + w / 2) * S, (y + w / 2) * S], fill=fill)

    def limb(s, pts, fill, w, ol=INK, ow=4):
        if ol: s.line(pts, ol, w + 2 * ow)
        s.line(pts, fill, w)

    def text(s, x, y, txt, size, fill, anchor="mm", path=MONT, stroke=0, sfill=INK):
        s.d.text((x * S, y * S), txt, font=font(path, size * S), fill=fill, anchor=anchor,
                 stroke_width=int(stroke * S), stroke_fill=sfill)

    def over(s, other, alpha=1.0):
        im = other.im
        if alpha < 1.0:
            a = im.getchannel("A").point(lambda v: int(v * alpha)); im = im.copy(); im.putalpha(a)
        s.im.alpha_composite(im)

    def out(s): return s.im.reduce(S)


def layer(): return Cv(None)


# ------------------------------------------------------------------ shared pieces
def night_sky(top=(10, 16, 40), bot=(44, 58, 118), h=1.0):
    return Cv(grad((0, top), (h, bot), (1, bot)))


def stars(c, t, seed=1, n=24, y1=520, x0=20, x1=PW - 20, skip_box=None):
    rng = random.Random(seed)
    for i in range(n):
        x, y = rng.uniform(x0, x1), rng.uniform(16, y1)
        ph, base = rng.uniform(0, 6.3), rng.uniform(1.8, 3.6)
        if skip_box and skip_box[0] < x < skip_box[2] and skip_box[1] < y < skip_box[3]: continue
        r = base * (0.7 + 0.4 * math.sin(t * 2.4 + ph))
        c.circ(x, y, r, (255, 246, 214), None)
        if base > 3.2:
            c.line([(x - r * 3, y), (x + r * 3, y)], (255, 246, 214), 1.6, cap=False)
            c.line([(x, y - r * 3), (x, y + r * 3)], (255, 246, 214), 1.6, cap=False)


def moon(c, x, y, r):
    g = layer(); g.circ(x, y, r * 1.9, (255, 240, 200, 26), None); g.circ(x, y, r * 1.4, (255, 240, 200, 40), None); c.over(g)
    c.circ(x, y, r, CREAM, None)
    c.circ(x - r * 0.3, y - r * 0.2, r * 0.22, (236, 222, 192), None)
    c.circ(x + r * 0.35, y + r * 0.3, r * 0.15, (236, 222, 192), None)
    c.circ(x + r * 0.1, y - r * 0.45, r * 0.1, (236, 222, 192), None)


def shooting_star(c, t, t0, x0, y0, x1, y1, dur=0.7):
    p = (t - t0) / dur
    if not 0 <= p <= 1: return
    hx, hy = x0 + (x1 - x0) * p, y0 + (y1 - y0) * p
    tx, ty = x0 + (x1 - x0) * max(0, p - 0.35), y0 + (y1 - y0) * max(0, p - 0.35)
    g = layer(); a = int(255 * math.sin(math.pi * p))
    g.line([(tx, ty), (hx, hy)], (255, 240, 200, a // 2), 4)
    g.circ(hx, hy, 5, (255, 250, 230, a), None)
    c.over(g)


def cloud(c, x, y, s, col=CREAM, ol=INK):
    parts = [(0, 0, 58), (55, -30, 70), (120, -6, 56), (170, 12, 40), (-48, 14, 40)]
    for dx, dy, r in parts: c.circ(x + dx * s, y + dy * s, r * s + 5, ol, None)
    c.rect((x - 80 * s, y + 4 * s, x + 205 * s, y + 52 * s + 2.5), ol, None, r=26 * s)
    for dx, dy, r in parts: c.circ(x + dx * s, y + dy * s, r * s, col, None)
    c.rect((x - 78 * s, y + 6 * s, x + 202 * s, y + 50 * s), col, None, r=24 * s)


def teardrop(cx, cy, ang, L, wd, n=14):
    ca, sa = math.cos(ang), math.sin(ang)
    left, right = [], []
    for i in range(n + 1):
        u = i / n; half = wd * (math.sin(math.pi * u) ** 0.7) * (1 - 0.35 * u)
        px, py = cx + ca * L * u, cy + sa * L * u
        left.append((px - sa * half, py + ca * half)); right.append((px + sa * half, py - ca * half))
    return left + right[::-1]


def wheel(c, cx, cy, R, ang, k):
    c.circ(cx, cy, R, (30, 32, 40), INK, 5 * k)
    c.circ(cx, cy, R * 0.64, (158, 164, 178), INK, 3 * k)
    c.circ(cx, cy, R * 0.52, (58, 62, 76), None)
    for j in range(5):
        a = ang + j * 2 * math.pi / 5
        c.line([(cx, cy), (cx + math.cos(a) * R * 0.5, cy + math.sin(a) * R * 0.5)], (176, 182, 196), 4 * k)
    c.circ(cx, cy, R * 0.15, (210, 214, 222), INK, 3 * k)


def helmet(c, hx, hy, r, tilt=0.0, k=1.0):
    """white full-face helmet facing right; tilt > 0 looks up"""
    c.circ(hx, hy, r, (246, 246, 242), INK, 5 * k)
    rot = -tilt * 0.55
    vis = [(hx + math.cos(a + rot) * r * 0.97, hy + math.sin(a + rot) * r * 0.97) for a in np.linspace(-0.55, 0.62, 10)]
    inner = [(hx + r * 0.18 * math.cos(rot) + math.cos(a + rot) * r * 0.5, hy + r * 0.18 * math.sin(rot) + math.sin(a + rot) * r * 0.5)
             for a in np.linspace(0.62, -0.55, 10)]
    c.poly(vis + inner, (26, 28, 38), INK, 3 * k)
    c.line([(hx + math.cos(a + rot) * r * 0.8, hy + math.sin(a + rot) * r * 0.8) for a in np.linspace(-2.6, -1.3, 8)], RED, 6 * k, cap=False)


def bike(c, x, y, k=1.0, t=0.0, body=BIKE_RED, rider=True, look_up=0.0, eyes=False, smile=True, wings=0.0,
         spin=9.0, beam=False, pupil=(1, 0)):
    """side-view cartoon motorbike facing right; (x, y) = ground point under the middle"""
    P = lambda px, py: (x + px * k, y + py * k)
    R = 52 * k; ang = t * spin
    if beam:
        g = layer(); hx, hy = P(118, -112)
        g.poly([(hx, hy - 8 * k), (hx + 420 * k, hy - 90 * k), (hx + 420 * k, hy + 70 * k), (hx, hy + 8 * k)], (255, 226, 140, 46), None)
        c.over(g)
    if wings > 0:
        flap = math.sin(t * 7.0) * 0.28
        rx, ry = P(-62, -128) if rider else P(-50, -100)
        for i in range(4):
            a = math.radians(-152 + i * 15) + flap * (1 - i * 0.15)
            c.poly(teardrop(rx, ry, a, (170 - i * 26) * k * wings, 30 * k * wings), WHITE, INK, 4 * k)
    c.line([P(-60, -40), P(-150, -56)], (120, 126, 140), 13 * k)           # exhaust
    c.line([P(-60, -40), P(-150, -56)], INK, 3 * k, cap=False)
    wheel(c, *P(-110, -52), R, ang, k); wheel(c, *P(110, -52), R, ang, k)
    c.line([P(98, -122), P(110, -52)], (150, 156, 170), 11 * k)           # fork
    c.line([P(-110, -52), P(-30, -60)], (90, 94, 108), 10 * k)            # swing arm
    c.rect((*P(-44, -78), *P(28, -34)), (66, 70, 84), INK, 4 * k, r=10 * k)  # engine
    c.poly([P(-150, -92), P(-102, -100), P(-96, -84), P(-146, -80)], body, INK, 4 * k)       # tail
    c.poly([P(-104, -90), P(96, -110), P(102, -94), P(-94, -72)], body, INK, 4 * k)          # frame
    c.poly([P(-112, -96), P(-14, -104), P(-12, -92), P(-104, -84)], (34, 34, 42), INK, 4 * k)  # seat
    c.poly([P(-14, -100), P(16, -128), P(76, -124), P(94, -100)], body, INK, 4 * k)          # tank
    c.line([P(84, -128), P(66, -156)], (120, 126, 140), 8 * k)              # handlebar
    if not eyes:
        c.circ(*P(116, -112), 15 * k, (255, 236, 170), INK, 4 * k)
    if rider:
        Hp, Sh, Kn, Ft = P(-52, -104), P(-2, -180), P(22, -112), P(-8, -52)
        G = P(66, -154)
        c.limb([Hp, Kn, Ft], JEANS, 28 * k, ow=4 * k)
        c.rect((Ft[0] - 6 * k, Ft[1] - 10 * k, Ft[0] + 26 * k, Ft[1] + 6 * k), (30, 30, 36), INK, 3 * k, r=5 * k)
        c.limb([Hp, Sh], JACKET, 44 * k, ow=4 * k)
        c.line([P(-26, -118), P(6, -170)], (78, 92, 220), 14 * k)              # the blue tee showing
        c.limb([Sh, P(38, -150), G], JACKET, 20 * k, ow=4 * k)
        c.circ(*G, 9 * k, (30, 30, 36), INK, 3 * k)
        hx, hy = P(20 - look_up * 8, -214 - look_up * 4)
        helmet(c, hx, hy, 31 * k, look_up, k)
    if eyes:
        for ex, ey, er in ((96, -122, 15), (118, -116, 17)):
            c.circ(*P(ex, ey), er * k, WHITE, INK, 4 * k)
            c.circ(*P(ex + 6 * pupil[0], ey + 5 * pupil[1]), er * 0.48 * k, INK, None)
            c.circ(*P(ex + 6 * pupil[0] + 3, ey + 5 * pupil[1] - 4), er * 0.16 * k, WHITE, None)
        if smile:
            c.line([P(92 + 22 * math.cos(a), -98 + 9 * math.sin(a)) for a in np.linspace(0.3, 2.6, 9)], INK, 4 * k, cap=True)


def person(c, x, y, k=1.0, shirt=TEAL, head_down=0.0, phone=False, t=0.0, hair=(26, 22, 24)):
    """standing person, front-ish; (x, y) = feet"""
    P = lambda px, py: (x + px * k, y + py * k)
    c.limb([P(-12, 0), P(-12, -80)], JEANS, 20 * k, ow=3 * k)
    c.limb([P(12, 0), P(12, -80)], JEANS, 20 * k, ow=3 * k)
    c.rect((*P(-30, -170), *P(30, -76)), shirt, INK, 4 * k, r=16 * k)
    hx, hy = P(head_down * 6, -200 + head_down * 14)
    if phone:
        c.limb([P(-24, -150), P(-8, -118), P(0, -132)], shirt, 14 * k, ow=3 * k)
        c.limb([P(24, -150), P(10, -118), P(4, -132)], shirt, 14 * k, ow=3 * k)
        g = layer(); g.circ(hx, hy + 10 * k, 46 * k, (120, 230, 255, 46), None); c.over(g)
    c.circ(hx, hy, 26 * k, SKIN, INK, 4 * k)
    c.d.chord([(hx - 27 * k) * S, (hy - 28 * k) * S, (hx + 27 * k) * S, (hy + 20 * k) * S], 180, 360, fill=hair)
    if head_down > 0.5:
        c.line([(hx - 9 * k, hy + 8 * k), (hx - 3 * k, hy + 9 * k)], INK, 3 * k); c.line([(hx + 3 * k, hy + 9 * k), (hx + 9 * k, hy + 8 * k)], INK, 3 * k)
    else:
        c.circ(hx - 9 * k, hy + 2 * k, 3.4 * k, INK, None); c.circ(hx + 9 * k, hy + 2 * k, 3.4 * k, INK, None)
    if phone:
        c.rect((*P(-6, -146), *P(16, -120)), (20, 24, 34), INK, 2 * k, r=3 * k)
        c.rect((*P(-3, -143), *P(13, -123)), (150, 236, 255), None, r=2 * k)


def house(c, x, y, w, h, wall, roof, lit=0.0, k=1.0):
    """front-view house icon; (x, y) = bottom centre"""
    c.rect((x - w / 2, y - h, x + w / 2, y), wall, INK, 4 * k)
    c.poly([(x - w / 2 - 12 * k, y - h), (x, y - h - h * 0.62), (x + w / 2 + 12 * k, y - h)], roof, INK, 4 * k)
    wc = tuple(int(a + (b - a) * lit) for a, b in zip((44, 50, 70), GOLD))
    c.rect((x - w * 0.3, y - h * 0.72, x - w * 0.06, y - h * 0.44), wc, INK, 3 * k)
    c.rect((x + w * 0.06, y - h * 0.72, x + w * 0.3, y - h * 0.44), wc, INK, 3 * k)
    c.rect((x - w * 0.1, y - h * 0.34, x + w * 0.1, y), (90, 60, 50), INK, 3 * k)
    if lit > 0:
        g = layer(); g.circ(x, y - h * 0.58, w * 0.7, GOLD + (int(50 * lit),), None); c.over(g)


def city(c, t, y, seed=3, speed=0.0, col=(26, 32, 60), lit=0.35, h=(120, 300)):
    rng = random.Random(seed); x = -((t * speed) % 1400)
    blocks = []
    while x < PW + 200:
        w, hh = rng.uniform(80, 170), rng.uniform(*h); blocks.append((x, w, hh)); x += w + rng.uniform(0, 14)
    for bx, w, hh in blocks:
        c.rect((bx, y - hh, bx + w, y + 4), col, None)
        r2 = random.Random(int(bx * 7 + hh))
        for wy in range(int(y - hh + 18), int(y - 14), 30):
            for wx in range(int(bx + 14), int(bx + w - 18), 26):
                if r2.random() < lit: c.rect((wx, wy, wx + 11, wy + 14), (250, 214, 120), None)


def road_side(c, t, y0=800, speed=520.0, lamps=True, lamp_col=(255, 220, 140)):
    c.rect((0, y0, PW, PH), ROAD, None)
    c.rect((0, y0 - 6, PW, y0 + 2), (90, 96, 116), None)
    off = (t * speed) % 160
    for x in np.arange(-off, PW + 160, 160):
        c.rect((x, y0 + 74, x + 80, y0 + 84), (230, 230, 220), None)
    if lamps:
        off2 = (t * speed * 0.9) % 520
        for x in np.arange(PW + 200 - off2, -300, -520):
            c.line([(x, y0), (x, y0 - 300)], (70, 76, 96), 8, cap=False)
            c.line([(x, y0 - 300), (x + 50, y0 - 310)], (70, 76, 96), 8)
            g = layer(); g.poly([(x + 44, y0 - 306), (x - 50, y0), (x + 150, y0)], lamp_col + (34,), None); c.over(g)
            c.circ(x + 50, y0 - 304, 9, lamp_col, None)


def speed_lines(c, t, n=7, y0=500, y1=860, x0=60, x1=420, seed=5):
    rng = random.Random(seed)
    for i in range(n):
        y = rng.uniform(y0, y1); L = rng.uniform(60, 160); sp = rng.uniform(900, 1400)
        x = x1 - ((t * sp + rng.uniform(0, 600)) % (x1 - x0 + L))
        c.line([(x, y), (x + L, y)], (230, 236, 255), 4)


def heart_path(cx, cy, s, u=1.0, n=120):
    pts = []
    for i in range(int(n * u) + 1):
        a = math.pi * 2 * i / n
        hx = 16 * math.sin(a) ** 3
        hy = -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))
        pts.append((cx + hx * s, cy + hy * s))
    return pts


def rays(c, t, cx, cy, n=14, col=GOLD, a=30, spin=0.25):
    g = layer()
    for i in range(n):
        a0 = t * spin + i * 2 * math.pi / n
        g.poly([(cx, cy), (cx + math.cos(a0) * 1500, cy + math.sin(a0) * 1500),
                (cx + math.cos(a0 + math.pi / n) * 1500, cy + math.sin(a0 + math.pi / n) * 1500)], col + (a,), None)
    c.over(g)


def crown(c, x, y, s):
    pts = [(-60, 0), (-66, -62), (-34, -30), (0, -76), (34, -30), (66, -62), (60, 0)]
    c.poly([(x + a * s, y + b * s) for a, b in pts], GOLD, INK, 5)
    for gx, col in ((-30, RED), (0, TEAL), (30, RED)):
        c.circ(x + gx * s, y - 16 * s, 8 * s, col, INK, 3)
    for gx, gy in ((-66, -62), (0, -76), (66, -62)):
        c.circ(x + gx * s, y + gy * s, 8 * s, GOLD, INK, 3)


def sepia(im, amt):
    if amt <= 0: return im
    L = im.convert("L"); sep = ImageOps.colorize(L, (46, 30, 16), (252, 234, 200)).convert("RGBA")
    return Image.blend(im, sep, clamp(amt))


# ================================================================== SKY REEL
def beach(t, D, pt):
    c = night_sky((8, 14, 38), (40, 56, 116), 0.58)
    stars(c, t, seed=2, n=30, y1=520)
    moon(c, 190, 190, 62)
    shooting_star(c, t, 1.6, 900, 300, 560, 420)
    # sea
    c.rect((0, 560, PW, 760), (22, 40, 88), None)
    for j, yy in enumerate(range(580, 760, 34)):
        pts = [(x, yy + 6 * math.sin(x / 70 + t * 1.6 + j)) for x in range(0, PW + 20, 20)]
        c.line(pts, (64, 96, 168), 3, cap=False)
    g = layer()
    for j in range(7):
        w = 70 - j * 7; yy = 576 + j * 24; xo = 8 * math.sin(t * 2 + j)
        g.rect((190 - w + xo, yy, 190 + w + xo, yy + 6), (255, 236, 180, 90), None, r=3)
    c.over(g)
    # sand
    c.poly([(0, 760), (PW, 730), (PW, PH), (0, PH)], (156, 132, 96), None)
    c.line([(0, 760), (PW, 730)], (196, 170, 126), 6, cap=False)
    for xx in range(0, PW, 110):
        c.circ(xx + 30, 860 + (xx % 3) * 20, 4, (130, 108, 78), None)
    # parked bike
    bike(c, 860, 900, 0.72, 0, rider=False)
    # the rider sitting on the sand, back view, looking up
    up = seg(t, 0.2, 1.4)
    x, y = 470, 880
    c.ell((x - 92, y - 30, x + 92, y + 14), (40, 42, 52), INK, 4)
    c.rect((x - 54, y - 150, x + 54, y - 10), JACKET, INK, 5, r=30)
    c.limb([(x - 52, y - 110), (x - 96, y - 40), (x - 110, y - 4)], JACKET, 22)
    c.limb([(x + 52, y - 110), (x + 96, y - 40), (x + 110, y - 4)], JACKET, 22)
    hy = y - 178 - 10 * up
    c.circ(x, hy, 40, (246, 246, 242), INK, 5)
    c.line([(x - 30, hy - 20), (x + 30, hy - 20)], RED, 6)
    return c.out()


def terrace(t, D, pt):
    c = night_sky((10, 16, 42), (52, 60, 120), 0.6)
    stars(c, t, seed=4, n=26, y1=470)
    moon(c, 150, 150, 46)
    # constellation drawn while staring up
    pts = [(420, 330), (520, 290), (610, 340), (700, 300), (780, 380), (650, 420)]
    u = seg(t, 0.6, 2.6) * (len(pts) - 1)
    for i in range(len(pts) - 1):
        if u > i:
            f = min(1.0, u - i); a, b = pts[i], pts[i + 1]
            e = (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
            n = max(2, int(math.dist(a, e) / 16))
            for j in range(n):
                q = j / n; c.circ(a[0] + (e[0] - a[0]) * q, a[1] + (e[1] - a[1]) * q, 2.4, GOLD, None)
    for i, (px, py) in enumerate(pts):
        if u >= i - 0.2: c.circ(px, py, 6.5, (255, 244, 200), None)
    # water tank + parapet + floor
    c.rect((60, 470, 250, 640), (34, 34, 38), INK, 5, r=30)
    c.rect((84, 450, 226, 476), (34, 34, 38), INK, 5, r=10)
    for yy in (520, 580): c.line([(64, yy), (246, yy)], (60, 60, 66), 4, cap=False)
    c.rect((-10, 600, PW + 10, 660), (150, 120, 104), INK, 5)
    c.poly([(0, 660), (PW, 660), (PW, PH), (0, PH)], (112, 92, 82), None)
    for xx in range(-200, PW + 200, 120):
        c.line([(xx, 660), (xx + (xx - PW / 2) * 0.6, PH)], (96, 78, 70), 3, cap=False)
    # mat (paai) + kid lying looking up
    c.poly([(240, 760), (900, 760), (950, 900), (190, 900)], (206, 70, 60), INK, 5)
    for i in range(1, 7):
        f = i / 7; c.line([(240 + 660 * f - 0, 760), (190 + 760 * f, 900)], (240, 214, 170), 6, cap=False)
    c.ell((260, 770, 400, 830), CREAM, INK, 4)                                  # pillow
    c.rect((390, 790, 860, 880), (70, 92, 160), INK, 5, r=40)                   # blanket
    for xx in range(430, 860, 60): c.line([(xx, 794), (xx, 876)], (90, 114, 186), 6, cap=False)
    c.circ(345, 800, 44, SKIN, INK, 5)
    c.d.chord([(345 - 46) * S, (800 - 46) * S, (345 + 46) * S, (800 + 46) * S], 100, 260, fill=(26, 22, 24))
    c.circ(352, 784, 5, INK, None); c.circ(372, 790, 5, INK, None)
    c.line([(356 + 10 * math.cos(a), 812 + 5 * math.sin(a)) for a in np.linspace(0.3, 2.8, 7)], INK, 3)
    im = c.out()
    # "those days are gone": fade to a sepia polaroid
    g = seg(t, pt, pt + 0.9)
    if g <= 0: return im
    im = sepia(im, g)
    sc = 1 - 0.24 * g
    small = im.resize((int(PW * sc), int(PH * sc)), Image.LANCZOS)
    pad = int(26 * g); bottom = int(90 * g)
    frame = Image.new("RGBA", (small.width + 2 * pad, small.height + pad + bottom), (250, 248, 240, 255))
    frame.paste(small, (pad, pad))
    frame = frame.rotate(-4 * g, Image.BICUBIC, expand=True)
    bg = Image.new("RGBA", (PW, PH), (18, 16, 22, 255))
    bg.alpha_composite(frame, ((PW - frame.width) // 2, (PH - frame.height) // 2 + int(60 * g)))
    return bg


def phones(t, D, pt):
    c = night_sky((10, 16, 42), (46, 54, 108), 0.7)
    stars(c, t, seed=8, n=22, y1=360)
    moon(c, 140, 140, 40)
    city(c, 0, 640, seed=6, col=(30, 36, 66), lit=0.3, h=(140, 330))
    c.rect((0, 640, PW, PH), (60, 62, 78), None)
    c.rect((0, 636, PW, 646), (96, 100, 120), None)
    cols = [TEAL, ORANGE, (120, 96, 200), RED, (90, 170, 90)]
    for i, xx in enumerate([160, 400, 640, 880]):
        bob = 3 * math.sin(t * 2 + i)
        person(c, xx, 920 + bob, 1.6, cols[i], head_down=1.0, phone=True, t=t)
    return c.out()


def calendar(t, D, pt):
    c = Cv(grad((0, (24, 26, 58)), (1, (54, 44, 96))))
    stars(c, t, seed=11, n=14, y1=280)
    # clock spinning fast
    cx, cy, r = 230, 620, 130
    c.circ(cx, cy, r, CREAM, INK, 7)
    for i in range(12):
        a = i * math.pi / 6; c.line([(cx + math.cos(a) * r * 0.8, cy + math.sin(a) * r * 0.8), (cx + math.cos(a) * r * 0.92, cy + math.sin(a) * r * 0.92)], INK, 5)
    am = t * 9; ah = t * 0.75
    c.line([(cx, cy), (cx + math.cos(am - math.pi / 2) * r * 0.75, cy + math.sin(am - math.pi / 2) * r * 0.75)], INK, 7)
    c.line([(cx, cy), (cx + math.cos(ah - math.pi / 2) * r * 0.5, cy + math.sin(ah - math.pi / 2) * r * 0.5)], RED, 10)
    c.circ(cx, cy, 10, INK, None)
    # calendar pages flipping
    months = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
    rate = 5.0; k = int(t * rate); f = (t * rate) % 1
    x0, y0, x1, y1 = 500, 330, 900, 860
    c.rect((x0, y0, x1, y1), (240, 236, 226), INK, 7, r=18)
    def page(i, sq=1.0):
        h = (y1 - y0) * sq
        c.rect((x0, y0, x1, y0 + h), WHITE, INK, 6, r=18)
        c.rect((x0, y0, x1, y0 + min(h, 120)), RED, INK, 6, r=18)
        if sq > 0.5:
            c.text((x0 + x1) / 2, y0 + 62, months[i % 12], 64, WHITE)
            c.text((x0 + x1) / 2, y0 + 300, str((i * 7) % 28 + 1), 210, INK)
    page(k + 1)
    page(k, 1 - ease(f))
    for xx in (560, 640, 760, 840): c.rect((xx - 8, y0 - 26, xx + 8, y0 + 14), (120, 126, 140), INK, 4, r=6)
    return c.out()


def ride_up(t, D, pt):
    c = night_sky((8, 14, 40), (50, 62, 124), 0.82)
    stars(c, t, seed=13, n=30, y1=560)
    moon(c, 170, 170, 58)
    shooting_star(c, t, 0.9, 380, 260, 60, 380)
    city(c, t, 800, seed=9, speed=40, col=(30, 36, 70), lit=0.25, h=(80, 200))
    road_side(c, t, 800, speed=520)
    bike(c, 540, 910, 1.5, t, look_up=seg(t, 0.1, 0.8), beam=True)
    return c.out()


# ================================================================== FLY REEL
def fly_clouds(t, D, pt):
    c = Cv(grad((0, (16, 20, 60)), (0.6, (70, 60, 140)), (1, (200, 120, 130))))
    stars(c, t, seed=21, n=18, y1=380)
    moon(c, 160, 160, 50)
    for i, (y, s, sp) in enumerate([(840, 1.2, 60), (720, 0.8, 30), (900, 1.5, 110)]):
        off = (t * sp + i * 300) % (PW + 600)
        for k in range(3):
            cloud(c, PW + 200 - off + k * 520 - 520, y, s, (244, 236, 246) if i != 1 else (200, 190, 222))
    yb = 640 + 14 * math.sin(t * 2.2)
    speed_lines(c, t, n=8, y0=460, y1=700, x0=40, x1=380)
    bike(c, 600, yb, 1.15, t, wings=1.0, beam=False)
    return c.out()


def takeoff(t, D, pt):
    c = night_sky((10, 14, 46), (60, 66, 140), 0.8)
    stars(c, t, seed=23, n=24, y1=520)
    moon(c, 150, 150, 46)
    road_side(c, t, 820, speed=700)
    lift = back((t - 0.5) / 1.2)
    wings = clamp((t - 0.35) / 0.6)
    speed_lines(c, t, n=9, y0=480, y1=820, x0=40, x1=420)
    gy = 920 - 300 * lift
    if lift > 0.05:
        g = layer(); g.ell((440, 900, 700, 930), (0, 0, 0, int(80 * (1 - lift * 0.6))), None); c.over(g)
    bike(c, 580, gy, 1.12, t, wings=wings)
    return c.out()


def gap(t, D, pt):
    c = Cv(grad((0, (16, 22, 50)), (1, (34, 44, 90))))
    stars(c, t, seed=31, n=12, y1=260)
    y0 = 860
    c.rect((0, y0, PW, PH), ROAD, None)
    off = (t * 600) % 180
    for x in np.arange(-off, PW + 180, 180): c.rect((x, y0 + 40, x + 90, y0 + 50), (230, 230, 220), None)
    k = 2.4; bx = 560
    bike(c, bx, y0, k, t)
    fy = y0 - 52 * k + 6 * k          # boot sole
    gx = bx + 36 * k                  # between the boot and the front wheel
    glow = 0.35 + 0.65 * seg(t, pt - 0.2, pt + 0.4)
    pul = 0.8 + 0.2 * math.sin(t * 5)
    g = layer(); g.rect((bx - 30 * k, fy + 4, bx + 50 * k, y0 - 4), GOLD + (int(80 * glow * pul),), None, r=12); c.over(g)
    u = seg(t, 0.4, 1.2)
    if u > 0:
        ye = fy + (y0 - fy) * u
        c.line([(gx, fy), (gx, ye)], GOLD, 9)
        for yy in (fy, ye):
            c.line([(gx - 18, yy), (gx + 18, yy)], GOLD, 9)
    a = seg(t, 1.1, 1.6)
    if a > 0:
        g = layer(); g.rect((gx - 150, y0 + 18, gx + 150, y0 + 82), (0, 0, 0, int(210 * a)), None, r=10)
        g.text(gx, y0 + 50, "THIS GAP", 44, GOLD + (int(255 * a),)); c.over(g)
    return c.out()


def heart(t, D, pt, eyes=False, label=None):
    c = Cv(grad((0, (34, 18, 44)), (1, (70, 30, 60))))
    stars(c, t, seed=41, n=14, y1=300)
    cx, cy = 540, 560
    beat = 1 + 0.035 * max(0, math.sin(t * 7)) * seg(t, 1.4, 1.6)
    u = seg(t, 0.15, 1.4)
    if u >= 0.999:
        g = layer(); g.poly(heart_path(cx, cy, 22 * beat), RED + (60,), None); c.over(g)
    pts = heart_path(cx, cy, 22 * beat, u)
    if len(pts) > 1:
        c.line(pts, INK, 30); c.line(pts, RED, 20)
    bike(c, cx + 20, 800, 1.25, t, spin=4, eyes=eyes, rider=not eyes)
    return c.out()


def heart_eyes(t, D, pt): return heart(t, D, pt, eyes=True)


# ================================================================== HOME REEL
def best(t, D, pt):
    c = Cv(grad((0, (14, 20, 54)), (1, (40, 50, 110))))
    rays(c, t, 560, 640, n=16, a=26)
    g = layer(); g.poly([(470, -10), (650, -10), (860, 900), (260, 900)], (255, 240, 190, 30), None); c.over(g)
    c.rect((300, 820, 820, 960), (232, 226, 214), INK, 6, r=10)
    c.rect((300, 820, 820, 852), GOLD, INK, 6, r=10)
    c.text(560, 905, "#1", 64, INK)
    pop = back(t / 0.5)
    bike(c, 560, 822 - 30 * (1 - pop), 1.3, t, spin=0, eyes=True, rider=False, body=BIKE_RED)
    return c.out()


ROUTE = [(80, 340), (320, 340), (320, 580), (560, 580), (560, 340), (800, 340), (800, 820), (930, 820)]
# friend houses: (x, base y, roof colour, route vertex after which they are dropped)
DROPS = [(200, 530, ORANGE, 2), (440, 540, TEAL, 3), (680, 470, (120, 96, 200), 5)]


def _route_pos(u):
    L = [math.dist(ROUTE[i], ROUTE[i + 1]) for i in range(len(ROUTE) - 1)]; d = u * sum(L)
    pts = [ROUTE[0]]
    for i, l in enumerate(L):
        if d <= l:
            a, b = ROUTE[i], ROUTE[i + 1]; f = d / l
            pts.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)); return pts, i
        d -= l; pts.append(ROUTE[i + 1])
    return pts, len(L)


def route(t, D, pt):
    c = Cv((30, 36, 58))
    for gx in range(80, PW, 240): c.rect((gx - 22, 0, gx + 22, PH), (52, 58, 80), None)
    for gy in range(100, PH, 240): c.rect((0, gy - 22, PW, gy + 22), (52, 58, 80), None)
    for gx in range(80, PW, 240):
        for gy in range(10, PH, 40): c.rect((gx - 2, gy, gx + 2, gy + 18), (88, 94, 118), None)
    # tea stall where the gang meets
    c.rect((130, 262, 250, 318), (120, 80, 60), INK, 4); c.rect((120, 236, 260, 264), RED, INK, 4)
    for i in range(4): c.line([(134 + i * 36, 236), (134 + i * 36, 264)], CREAM, 6, cap=False)
    c.text(190, 292, "TEA", 26, CREAM)
    u = seg(t, 0.4, D - 0.5)
    pts, seg_i = _route_pos(u)
    for x, y, col, vi in DROPS:
        passed = seg_i >= vi
        house(c, x, y, 90, 70, (200, 190, 170), col, 1.0 if passed else 0.0)
        if passed: c.circ(x + 62, y - 20, 16, col, INK, 4)
    done = u >= 0.995
    house(c, 920, 790, 110, 86, (220, 210, 190), GOLD, 1.0 if done else 0.0)
    c.text(920, 640, "HOME", 34, GOLD, stroke=4)
    c.line(pts, GOLD, 10)
    hx, hy = pts[-1]
    c.circ(hx, hy, 22, GOLD, INK, 5); c.circ(hx, hy, 8, INK, None)
    return c.out()


def far(t, D, pt):
    c = Cv((26, 32, 54))
    stars(c, t, seed=51, n=10, y1=240)
    # the gang's houses, bunched on the left
    for i, (x, y) in enumerate([(120, 560), (210, 600), (130, 680), (240, 700)]):
        house(c, x, y, 70, 54, (200, 190, 170), [ORANGE, TEAL, (120, 96, 200), RED][i], 1.0, 0.8)
    u = seg(t, 0.1, 1.6)
    pts = [(300, 660)]
    for i in range(1, 60):
        f = i / 59
        pts.append((300 + 620 * f, 660 + 160 * math.sin(f * math.pi * 1.6) * (1 - f) + 180 * f))
    n = max(2, int(len(pts) * u))
    for i in range(0, n - 1, 2): c.line([pts[i], pts[i + 1]], GOLD, 8)
    hx, hy = pts[n - 1]
    c.circ(hx, hy, 16, GOLD, INK, 4)
    a = seg(t, 1.4, 1.9)
    house(c, 960, 880, 100, 80, (220, 210, 190), GOLD, a)
    if a > 0:
        g = layer(); g.text(960, 720, "MY HOME", 34, GOLD + (int(255 * a),), stroke=4); c.over(g)
    return c.out()


def lonely(t, D, pt):
    c = Cv(grad((0, (6, 8, 22)), (1, (20, 24, 46))))
    stars(c, t, seed=61, n=18, y1=520)
    city(c, 0, 800, seed=12, col=(18, 22, 40), lit=0.0, h=(80, 220))
    c.rect((0, 800, PW, PH), (36, 38, 50), None)
    lx = 600
    g = layer(); g.poly([(lx + 44, 470), (lx - 170, PH), (lx + 260, PH)], (255, 214, 140, 40), None); c.over(g)
    c.line([(lx, 800), (lx, 470)], (70, 76, 96), 10, cap=False)
    c.line([(lx, 470), (lx + 50, 462)], (70, 76, 96), 10)
    c.circ(lx + 52, 466, 11, (255, 222, 150), None)
    x = -150 + (PW + 300) * (t / max(D, 0.1)) * 0.75
    bike(c, x, 910, 1.15, t, spin=5)
    return c.out()


def phone_empty(t, D, pt):
    c = Cv(grad((0, (10, 12, 26)), (1, (24, 26, 48))))
    x0, y0, x1, y1 = 300, 170, 780, 1010
    c.rect((x0, y0, x1, y1), (20, 22, 30), INK, 8, r=56)
    sc = Cv(grad((0, (40, 46, 92)), (1, (18, 20, 44))))
    c.im.paste(sc.im.crop((x0 * S + 36, y0 * S + 36, x1 * S - 36, y1 * S)), (x0 * S + 18, y0 * S + 18))
    c.rect((470, y0 + 22, 610, y0 + 46), (12, 12, 18), None, r=12)
    c.text(540, 330, "1:32", 120, WHITE, path=SEGOE)
    c.text(540, 412, "Friday, 19 December", 30, (210, 214, 230), path=SEGOE)
    # the message nobody sends: an imagined, dashed bubble that never arrives
    a = seg(t, 0.4, 1.0) * (1 - seg(t, 3.0, 3.6))
    if a > 0:
        g = layer(); bx0, by0, bx1, by1 = 340, 500, 740, 610
        g.rect((bx0, by0, bx1, by1), (255, 255, 255, int(40 * a)), None, r=22)
        for i in range(0, 400, 22):
            g.line([(bx0 + 20 + i, by0), (bx0 + 30 + i, by0)], (255, 255, 255, int(200 * a)), 3, cap=False) if bx0 + 30 + i < bx1 - 20 else None
            g.line([(bx0 + 20 + i, by1), (bx0 + 30 + i, by1)], (255, 255, 255, int(200 * a)), 3, cap=False) if bx0 + 30 + i < bx1 - 20 else None
        g.text(540, 538, "Reached safe?", 34, (255, 255, 255, int(230 * a)), path=SEGOE)
        g.text(540, 580, "Text me when you reach.", 26, (220, 224, 240, int(200 * a)), path=SEGOE)
        c.over(g)
    b = seg(t, 3.5, 4.1)
    if b > 0:
        g = layer(); g.text(540, 560, "No new messages", 38, (236, 238, 246, int(255 * b)), path=SEGOE); c.over(g)
    im = c.out()
    d = seg(t, pt, pt + 0.6)
    if d > 0: im = Image.blend(im, Image.new("RGBA", im.size, (0, 0, 0, 255)), 0.35 * d)
    return im


def rides_with(t, D, pt):
    c = Cv(grad((0, (14, 18, 52)), (0.55, (60, 58, 120)), (0.8, (236, 140, 96)), (1, (236, 140, 96))))
    stars(c, t, seed=71, n=18, y1=360)
    g = layer(); g.circ(220, 800, 170, (255, 200, 120, 70), None); g.circ(220, 800, 110, (255, 214, 140, 120), None); c.over(g)
    city(c, t, 800, seed=14, speed=50, col=(34, 34, 72), lit=0.2, h=(90, 220))
    road_side(c, t, 800, speed=560, lamps=False)
    speed_lines(c, t, n=6, y0=560, y1=780, x0=40, x1=300)
    bike(c, 580, 910, 1.4, t, eyes=True, rider=True, beam=True)
    h = back((t - pt) / 0.5)
    if h > 0:
        c.poly(heart_path(700, 420 - 20 * h, 4.6 * h), RED, INK, 4)
    return c.out()


def bus_x(t, D, pt):
    c = night_sky((14, 18, 46), (46, 54, 104), 0.8)
    stars(c, t, seed=81, n=14, y1=280)
    city(c, 0, 760, seed=16, col=(30, 36, 66), lit=0.3, h=(100, 240))
    c.rect((0, 760, PW, PH), ROAD, None)
    bx = 1180 - 260 * ease(t / 1.2) - 20 * t
    # crowded bus
    c.rect((bx - 560, 430, bx, 840), (52, 120, 190), INK, 6, r=26)
    c.rect((bx - 560, 760, bx, 800), (230, 200, 80), INK, 5)
    for i in range(6):
        wx = bx - 530 + i * 86
        c.rect((wx, 470, wx + 70, 590), (180, 220, 240), INK, 4, r=8)
        for j in range(3):
            c.circ(wx + 14 + j * 22, 560 - (j % 2) * 18, 14, SKIN, INK, 3)
    c.circ(bx - 450, 850, 46, (30, 32, 40), INK, 5); c.circ(bx - 120, 850, 46, (30, 32, 40), INK, 5)
    c.rect((bx - 60, 620, bx - 8, 760), (40, 80, 130), INK, 4)
    # one person squeezed out of the door
    c.circ(bx - 34, 610, 18, SKIN, INK, 3)
    # big red X
    s = back((t - 1.1) / 0.35)
    if s > 0:
        L = 300 * (1.3 - 0.3 * s)
        cx, cy = 520, 620
        for sg in (1, -1):
            c.line([(cx - L, cy - L * sg * 0.8), (cx + L, cy + L * sg * 0.8)], INK, 74)
            c.line([(cx - L, cy - L * sg * 0.8), (cx + L, cy + L * sg * 0.8)], RED, 56)
    # the bike zips past
    if t > 1.8:
        bike(c, -200 + (t - 1.8) * 900, 930, 0.9, t, eyes=True, rider=True)
    return c.out()


def train_trip(t, D, pt):
    c = Cv(grad((0, (20, 22, 60)), (0.7, (110, 80, 130)), (1, (110, 80, 130))))
    stars(c, t, seed=91, n=14, y1=300)
    c.poly([(0, 720), (200, 560), (420, 700), (640, 520), (900, 690), (PW, 600), (PW, PH), (0, PH)], (46, 50, 90), None)
    c.rect((0, 820, PW, PH), (40, 44, 70), None)
    c.rect((0, 812, PW, 822), (140, 140, 160), None)
    for x in range(0, PW, 40): c.rect((x, 822, x + 14, 836), (90, 76, 66), None)
    tx = -900 + t * 420
    for i in range(4):
        x0 = tx + i * 300
        c.rect((x0, 640, x0 + 280, 800), (40, 140, 110) if i else (220, 180, 60), INK, 5, r=14)
        for w in range(3): c.rect((x0 + 24 + w * 84, 672, x0 + 84 + w * 84, 726), (255, 226, 150), INK, 3, r=6)
        c.circ(x0 + 60, 806, 20, (30, 32, 40), INK, 4); c.circ(x0 + 220, 806, 20, (30, 32, 40), INK, 4)
    a = seg(t, 0.6, 1.1)
    if a > 0:
        g = layer()
        g.rect((620, 380, 1020, 470), (0, 0, 0, int(200 * a)), None, r=12)
        g.text(820, 425, "LONG TRIPS ONLY", 40, GOLD + (int(255 * a),))
        c.over(g)
    return c.out()


def king(t, D, pt):
    c = Cv(grad((0, (20, 16, 50)), (1, (60, 40, 100))))
    rays(c, t, 560, 600, n=18, a=30, spin=0.3)
    c.rect((300, 840, 820, 960), (232, 226, 214), INK, 6, r=10)
    bike(c, 560, 842, 1.35, t, spin=0, eyes=True, rider=False)
    drop = back((t - 0.2) / 0.5)
    if drop > 0:
        crown(c, 700, 628 - 300 * (1 - drop), 1.05)
    return c.out()


SCENES = {f.__name__: f for f in [beach, terrace, phones, calendar, ride_up, fly_clouds, takeoff, gap, heart, heart_eyes,
                                   best, route, far, lonely, phone_empty, rides_with, bus_x, train_trip, king]}
