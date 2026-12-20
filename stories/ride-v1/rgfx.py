"""Highway-night graphics for ride-v1 (bike travel theme).

Green highway signs (Overpass), amber route lines, night-navy cards, a speedo HUD with a real clock,
lane-line wipes and headlight streaks. Every function returns an RGBA layer; build.py animates them.
No emojis anywhere: icons (pins, arrows, bus, train, bike) are drawn shapes.
"""
import math, pathlib
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONTS = pathlib.Path(__file__).resolve().parents[2] / "fonts"
GREEN = (0, 104, 72)
GREEN2 = (0, 82, 56)
WHITE = (255, 255, 255)
AMBER = (255, 182, 36)
YELLOW = (255, 206, 0)
NIGHT = (10, 18, 34)
NIGHT2 = (22, 36, 62)
RED = (232, 48, 48)
_fc = {}


def font(name, size, weight=None):
    k = (name, size, weight)
    if k not in _fc:
        f = ImageFont.truetype(str(FONTS / name), size)
        if weight:
            try: f.set_variation_by_axes([weight])
            except Exception: pass
        _fc[k] = f
    return _fc[k]


def ov(size, w=800): return font("Overpass-Variable.ttf", size, w)
def kalam(size): return font("KaushanScript-Regular.ttf", size)


def text_layer(text, f, fill, track=0, pad=24):
    w = int(sum(f.getlength(c) for c in text) + track * max(0, len(text) - 1)) + pad * 2
    asc, desc = f.getmetrics()
    im = Image.new("RGBA", (w, asc + desc + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im); x = pad
    for c in text:
        d.text((x, pad), c, font=f, fill=fill); x += f.getlength(c) + track
    return im


def tight(im):
    bb = im.getbbox(); return im.crop(bb) if bb else im


def glow(layer, color, radius, strength=1.0):
    a = layer.split()[3].filter(ImageFilter.GaussianBlur(radius)).point(lambda v: min(255, int(v * strength)))
    g = Image.new("RGBA", layer.size, color + (0,)); g.putalpha(a); return g


def shadow(layer, off=(0, 10), radius=14, alpha=170):
    pad = radius * 3
    out = Image.new("RGBA", (layer.width + pad * 2 + abs(off[0]), layer.height + pad * 2 + abs(off[1])), (0, 0, 0, 0))
    s = Image.new("RGBA", layer.size, (0, 0, 0, 0)); s.putalpha(layer.split()[3].point(lambda v: v * alpha // 255))
    out.alpha_composite(s, (pad + max(0, off[0]), pad + max(0, off[1])))
    out = out.filter(ImageFilter.GaussianBlur(radius)); out.alpha_composite(layer, (pad, pad))
    return out


# ---------------------------------------------------------------- icons
def arrow_up(d, cx, top, h, col, w=None):
    w = w or h * 0.8
    d.polygon([(cx, top), (cx + w / 2, top + h * 0.48), (cx + w * 0.17, top + h * 0.48), (cx + w * 0.17, top + h),
               (cx - w * 0.17, top + h), (cx - w * 0.17, top + h * 0.48), (cx - w / 2, top + h * 0.48)], fill=col)


def arrow_right(d, left, cy, w, col, h=None):
    h = h or w * 0.8
    d.polygon([(left + w, cy), (left + w * 0.52, cy - h / 2), (left + w * 0.52, cy - h * 0.17), (left, cy - h * 0.17),
               (left, cy + h * 0.17), (left + w * 0.52, cy + h * 0.17), (left + w * 0.52, cy + h / 2)], fill=col)


def pin(d, x, y, r, col, ring=WHITE):
    """map pin with its tip at (x, y)"""
    d.polygon([(x, y), (x - r * 0.82, y - r * 1.5), (x + r * 0.82, y - r * 1.5)], fill=col)
    d.ellipse((x - r, y - r * 2.6, x + r, y - r * 0.6), fill=col, outline=ring, width=max(2, int(r * 0.18)))
    d.ellipse((x - r * 0.38, y - r * 1.98, x + r * 0.38, y - r * 1.22), fill=ring)


def bike_icon(d, cx, cy, s, col, width=None):
    """simple motorbike line icon"""
    w = width or max(3, int(s * 0.09))
    r = s * 0.28
    d.ellipse((cx - s * 0.62 - r, cy - r, cx - s * 0.62 + r, cy + r), outline=col, width=w)
    d.ellipse((cx + s * 0.62 - r, cy - r, cx + s * 0.62 + r, cy + r), outline=col, width=w)
    d.line([(cx - s * 0.62, cy), (cx - s * 0.15, cy - s * 0.42), (cx + s * 0.3, cy - s * 0.42), (cx + s * 0.62, cy)], fill=col, width=w)
    d.line([(cx - s * 0.15, cy - s * 0.42), (cx + s * 0.05, cy)], fill=col, width=w)
    d.line([(cx + s * 0.3, cy - s * 0.42), (cx + s * 0.38, cy - s * 0.62), (cx + s * 0.55, cy - s * 0.64)], fill=col, width=w)


def bus_icon(d, cx, cy, s, col):
    w = max(3, int(s * 0.08))
    d.rounded_rectangle((cx - s * 0.55, cy - s * 0.5, cx + s * 0.55, cy + s * 0.38), s * 0.12, outline=col, width=w)
    d.line([(cx - s * 0.55, cy - s * 0.05), (cx + s * 0.55, cy - s * 0.05)], fill=col, width=w)
    for x in (-0.3, 0.3):
        d.ellipse((cx + x * s - s * 0.1, cy + s * 0.32, cx + x * s + s * 0.1, cy + s * 0.52), fill=col)


def train_icon(d, cx, cy, s, col):
    w = max(3, int(s * 0.08))
    d.rounded_rectangle((cx - s * 0.4, cy - s * 0.55, cx + s * 0.4, cy + s * 0.35), s * 0.22, outline=col, width=w)
    d.rectangle((cx - s * 0.25, cy - s * 0.38, cx + s * 0.25, cy - s * 0.08), outline=col, width=w)
    d.line([(cx - s * 0.3, cy + s * 0.35), (cx - s * 0.5, cy + s * 0.6)], fill=col, width=w)
    d.line([(cx + s * 0.3, cy + s * 0.35), (cx + s * 0.5, cy + s * 0.6)], fill=col, width=w)


# ---------------------------------------------------------------- signs
def road_sign(lines, w=None, arrow=None, tab=None, col=GREEN, pad=(54, 34)):
    """green highway sign. lines = [(text, size, weight)]. arrow: 'up' | 'right' | None. tab: small yellow 'EXIT' tab text."""
    ims = [tight(text_layer(t, ov(s, wt), WHITE + (255,), track=int(s * 0.02))) for t, s, wt in lines]
    gap = 18
    tw = max(i.width for i in ims); th = sum(i.height for i in ims) + gap * (len(ims) - 1)
    aw = int(th * 0.55) + 40 if arrow else 0
    W = w or tw + aw + pad[0] * 2
    H = th + pad[1] * 2
    top = 0
    if tab:
        t = tight(text_layer(tab, ov(34, 900), NIGHT + (255,), track=3))
        top = t.height + 26
    im = Image.new("RGBA", (W, H + top), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if tab:
        tw2 = t.width + 44
        d.rounded_rectangle((W - tw2 - 30, 0, W - 30, top + 20), 10, fill=YELLOW + (255,))
        im.alpha_composite(t, (W - tw2 - 30 + 22, 13))
    d.rounded_rectangle((0, top, W - 1, top + H - 1), 26, fill=col + (255,))
    d.rounded_rectangle((10, top + 10, W - 11, top + H - 11), 18, outline=WHITE + (255,), width=6)
    y = top + pad[1]
    for i in ims:
        x = (W - aw - i.width) // 2 if arrow else (W - i.width) // 2
        im.alpha_composite(i, (int(x), y)); y += i.height + gap
    if arrow == "up":
        arrow_up(d, W - pad[0] - aw / 2 + 10, top + pad[1], th, WHITE + (255,), w=th * 0.6)
    elif arrow == "right":
        arrow_right(d, W - pad[0] - aw + 20, top + H / 2, aw - 20, WHITE + (255,), h=th * 0.6)
    return shadow(im, (0, 12), 16, 170)


def km_marker(text, sub="KM"):
    """small white roadside milestone"""
    t = tight(text_layer(text, ov(56, 900), NIGHT + (255,)))
    s = tight(text_layer(sub, ov(26, 800), NIGHT + (255,), track=3))
    W = max(t.width, s.width) + 60; H = t.height + s.height + 70
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, W - 1, H - 1), W // 2 if W < H else 30, fill=WHITE + (255,))
    d.rectangle((0, 0, W - 1, H * 0.36), fill=YELLOW + (255,))
    d.rounded_rectangle((0, 0, W - 1, H - 1), 30, outline=NIGHT + (255,), width=4)
    im.alpha_composite(s, ((W - s.width) // 2, int(H * 0.12)))
    im.alpha_composite(t, ((W - t.width) // 2, int(H * 0.46)))
    return shadow(im, (0, 8), 10, 150)


# ---------------------------------------------------------------- HUD
def hud(clock="01:27 AM", needle=0.6, label="NIGHT RIDE"):
    """speedo arc (no fake numbers) + real clock + label, night-glass card"""
    W, H = 500, 210
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, W - 1, H - 1), 26, fill=NIGHT + (190,), outline=(255, 255, 255, 60), width=2)
    cx, cy, r = 112, 128, 80
    d.arc((cx - r, cy - r, cx + r, cy + r), 150, 390, fill=(255, 255, 255, 70), width=12)
    end = 150 + 240 * needle
    d.arc((cx - r, cy - r, cx + r, cy + r), 150, end, fill=AMBER + (255,), width=12)
    for k in range(9):
        a = math.radians(150 + 30 * k)
        d.line([(cx + (r - 22) * math.cos(a), cy + (r - 22) * math.sin(a)), (cx + (r - 32) * math.cos(a), cy + (r - 32) * math.sin(a))], fill=(255, 255, 255, 160), width=3)
    a = math.radians(end)
    d.line([(cx, cy), (cx + (r - 14) * math.cos(a), cy + (r - 14) * math.sin(a))], fill=RED + (255,), width=6)
    d.ellipse((cx - 11, cy - 11, cx + 11, cy + 11), fill=WHITE + (255,))
    bike_icon(d, cx, cy + 52, 34, (255, 255, 255, 200), width=3)
    t = tight(text_layer(clock, ov(54, 900), WHITE + (255,)))
    l = tight(text_layer(label, ov(26, 800), AMBER + (255,), track=4))
    im.alpha_composite(l, (214, 52)); im.alpha_composite(t, (212, 96))
    return shadow(im, (0, 8), 12, 140)


# ---------------------------------------------------------------- route map
def route_map(stops, prog, w=920, h=470, title="DROP-OFF ROUTE", seed=3):
    """night map: faint street grid, amber route through stops; prog 0..1 travels; passed stops turn green.
    stops = list of labels; last one is HOME."""
    import random
    rnd = random.Random(seed)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 28, fill=NIGHT + (235,), outline=(255, 255, 255, 70), width=2)
    for k in range(9):      # street grid
        x = 40 + k * (w - 80) / 8 + rnd.uniform(-12, 12)
        d.line([(x, 70), (x + rnd.uniform(-30, 30), h - 20)], fill=(255, 255, 255, 22), width=3)
    for k in range(5):
        y = 90 + k * (h - 110) / 4 + rnd.uniform(-8, 8)
        d.line([(20, y), (w - 20, y + rnd.uniform(-20, 20))], fill=(255, 255, 255, 22), width=3)
    tl = tight(text_layer(title, ov(30, 900), AMBER + (255,), track=5))
    im.alpha_composite(tl, (34, 24))
    n = len(stops)
    pts = []
    for i in range(101):
        t = i / 100
        pts.append((70 + (w - 140) * t, h * 0.58 + math.sin(t * math.pi * 2.6 + 0.4) * h * 0.16))
    for i in range(0, 100, 3):
        d.line([pts[i], pts[i + 1]], fill=(255, 255, 255, 90), width=6)
    k = max(0, min(100, int(prog * 100)))
    if k > 0:
        d.line(pts[:k + 1], fill=AMBER + (255,), width=10, joint="curve")
    sp = [int(round(j * 100 / (n - 1))) for j in range(n)] if n > 1 else [100]
    for j, (lab, idx) in enumerate(zip(stops, sp)):
        x, y = pts[idx]
        last = j == n - 1
        passed = k >= idx
        col = (RED if last else (GREEN if passed else (120, 130, 150)))
        if j == 0:
            d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=WHITE + (255,), outline=AMBER + (255,), width=5)
        else:
            pin(d, x, y, 22 if last else 17, col + (255,))
        t = tight(text_layer(lab, ov(28 if not last else 32, 900), (WHITE if (passed or last) else (170, 178, 195)) + (255,), track=2))
        ly = y + 22 if j % 2 == 0 else y - (64 if j else 0) - t.height
        if j == 0: ly = y + 26
        im.alpha_composite(t, (int(min(w - t.width - 16, max(16, x - t.width / 2))), int(ly)))
    bx, by = pts[k]
    d.ellipse((bx - 24, by - 24, bx + 24, by + 24), fill=AMBER + (255,), outline=WHITE + (255,), width=4)
    bike_icon(d, bx, by + 4, 22, NIGHT + (255,), width=3)
    return shadow(im, (0, 10), 14, 150)


# ---------------------------------------------------------------- quote, bubble, tickets, gap diagram
def quote_card(line1, line2, who):
    """night card: big white quote, amber rule, small credit"""
    a = tight(text_layer(line1, ov(78, 900), WHITE + (255,)))
    b = tight(text_layer(line2, ov(78, 900), AMBER + (255,)))
    c = tight(text_layer(who, ov(30, 700), (210, 216, 230, 255), track=4))
    q = tight(text_layer("“", ov(200, 900), AMBER + (255,)))
    W = max(a.width, b.width, c.width) + 140; H = a.height + b.height + c.height + 150 + 60
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, W - 1, H - 1), 28, fill=NIGHT + (232,), outline=(255, 255, 255, 60), width=2)
    q = q.resize((q.width * 2 // 3, q.height * 2 // 3), Image.LANCZOS)
    im.alpha_composite(q, (22, 16))
    y = 48 + q.height // 2
    im.alpha_composite(a, ((W - a.width) // 2, y)); y += a.height + 16
    im.alpha_composite(b, ((W - b.width) // 2, y)); y += b.height + 28
    d.line([(W / 2 - 60, y), (W / 2 + 60, y)], fill=AMBER + (255,), width=4); y += 22
    im.alpha_composite(c, ((W - c.width) // 2, y))
    return shadow(im, (0, 12), 16, 160)


def bubble(text, who="", typing=False, w=760):
    """grey chat bubble (text only), optional 'typing' dots"""
    f = ov(46, 700)
    body = tight(text_layer(text, f, NIGHT + (255,)))
    if body.width > w - 80:
        body = body.resize((w - 80, int(body.height * (w - 80) / body.width)), Image.LANCZOS)
    hdr = tight(text_layer(who, ov(26, 800), (90, 100, 120, 255), track=3)) if who else None
    if typing: w = 300
    H = (60 if typing else body.height) + 70 + (hdr.height + 12 if hdr else 0)
    im = Image.new("RGBA", (w, H + 26), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, H), 36, fill=(236, 239, 244, 250))
    d.polygon([(46, H - 4), (30, H + 24), (90, H - 4)], fill=(236, 239, 244, 250))
    y = 30
    if hdr: im.alpha_composite(hdr, (40, y)); y += hdr.height + 12
    if typing:
        for k in range(3):
            d.ellipse((40 + k * 44, y + 8, 68 + k * 44, y + 36), fill=(150, 158, 175, 255))
    else:
        im.alpha_composite(body, (40, y))
    return shadow(im, (0, 10), 14, 140)


def tickets(struck=1.0, stamp_txt="THALAIVAN IRUKKAN"):
    """bus + train tickets with red strike and a stamp"""
    W, H = 900, 330
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k, (lab, icon) in enumerate((("BUS", bus_icon), ("TRAIN", train_icon))):
        x0 = 30 + k * 440; y0 = 40
        d.rounded_rectangle((x0, y0, x0 + 400, y0 + 220), 20, fill=(246, 236, 210, 255))
        for yy in range(y0 + 20, y0 + 210, 22):          # perforation
            d.ellipse((x0 + 292, yy, x0 + 300, yy + 8), fill=(200, 188, 160, 255))
        icon(d, x0 + 150, y0 + 96, 110, NIGHT + (255,))
        t = tight(text_layer(lab, ov(44, 900), NIGHT + (255,), track=4))
        im.alpha_composite(t, (int(x0 + 150 - t.width / 2), y0 + 160))
        t2 = tight(text_layer("TICKET", ov(22, 800), (120, 110, 90, 255), track=4))
        im.alpha_composite(t2.rotate(90, expand=True), (x0 + 330, y0 + 60))
        if struck > 0:
            e = min(1.0, struck * 2 - k * 0.5) if struck < 1 else 1.0
            if e > 0:
                d.line([(x0 + 20, y0 + 200), (x0 + 20 + 360 * e, y0 + 200 - 180 * e)], fill=RED + (255,), width=16)
    return shadow(im, (0, 10), 14, 150)


def stamp(text, size=86, col=RED, rot=-8):
    t = tight(text_layer(text, ov(size, 900), col + (255,), track=4))
    W, H = t.width + 70, t.height + 50
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, W - 1, H - 1), 14, outline=col + (255,), width=9)
    d.rounded_rectangle((14, 14, W - 15, H - 15), 8, outline=col + (200,), width=3)
    im.alpha_composite(t, (35, 25))
    return im.rotate(rot, Image.BICUBIC, expand=True)


def gap_diagram(prog=1.0, w=860, h=360):
    """side view: road line, tyre, the gap between road and feet, labelled"""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 28, fill=NIGHT + (225,), outline=(255, 255, 255, 60), width=2)
    gy = h - 70
    for x in range(30, w - 30, 70):           # road dashes
        d.line([(x, gy), (x + 40, gy)], fill=(255, 255, 255, 140), width=6)
    d.line([(30, gy + 10), (w - 30, gy + 10)], fill=(255, 255, 255, 60), width=3)
    bike_icon(d, w * 0.3, gy - 46, 120, (255, 255, 255, 230), width=7)
    fy = gy - 46 - 120 * 0.55            # feet level (approx foot peg)
    e = max(0.0, min(1.0, prog))
    x = w * 0.5
    top = fy; bot = gy
    d.line([(x, bot), (x, bot - (bot - top) * e)], fill=AMBER + (255,), width=6)
    if e > 0.95:
        d.polygon([(x, top - 6), (x - 14, top + 18), (x + 14, top + 18)], fill=AMBER + (255,))
        d.polygon([(x, bot + 6), (x - 14, bot - 18), (x + 14, bot - 18)], fill=AMBER + (255,))
        t = tight(text_layer("THE GAP", ov(54, 900), WHITE + (255,), track=3))
        t2 = tight(text_layer("WHERE WE FLY", ov(40, 900), AMBER + (255,), track=3))
        im.alpha_composite(t, (int(x + 34), int((top + bot) / 2 - t.height - 4)))
        im.alpha_composite(t2, (int(x + 34), int((top + bot) / 2 + 6)))
    return shadow(im, (0, 10), 14, 150)


def lower_line(text, col=WHITE, size=64, accent=AMBER):
    """key-word line on a night plate with an amber lane-dash underline"""
    t = tight(text_layer(text, ov(size, 900), col + (255,), track=2))
    W, H = t.width + 80, t.height + 64
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, W - 1, H - 1), 18, fill=NIGHT + (220,))
    im.alpha_composite(t, (40, 22))
    for x in range(40, W - 40, 46):
        d.line([(x, H - 16), (x + 26, H - 16)], fill=accent + (255,), width=6)
    return shadow(im, (0, 8), 12, 140)


# ---------------------------------------------------------------- transitions
def lane_wipe(W, H, t, col=WHITE):
    """diagonal lane dashes sweep across (t 0..1), with a dark asphalt band carrying them"""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    band = W * 1.1
    cx = -band + (W + 2 * band) * t
    poly = [(cx - band / 2, H + 200), (cx + band / 2, H + 200), (cx + band / 2 + 500, -200), (cx - band / 2 + 500, -200)]
    d.polygon(poly, fill=(26, 28, 32, 255))
    for k in range(-6, 14):
        y = H - k * 210 + (t * 600) % 210
        x = cx + (H - y) * (500 / (H + 400))
        d.polygon([(x - 18, y), (x + 18, y), (x + 18 + 40, y - 110), (x - 18 + 40, y - 110)], fill=col + (255,))
    for s in (-1, 1):
        x0 = cx + s * band / 2
        d.line([(x0, H + 200), (x0 + 500, -200)], fill=YELLOW + (255,), width=16)
    return im


def headlight(W, H, t, x=0.5, y=0.55):
    """headlight flare: bright bloom + horizontal streak, t 0..1 peaks mid"""
    a = 0.5 * math.sin(math.pi * max(0, min(1, t)))
    sm = Image.new("RGBA", (W // 6, H // 6), (0, 0, 0, 0)); d = ImageDraw.Draw(sm)
    cx, cy = sm.width * x, sm.height * y
    for r, col, al in ((sm.width * 0.9, (255, 200, 120), 70), (sm.width * 0.45, (255, 236, 200), 150), (sm.width * 0.18, (255, 255, 255), 230)):
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col + (int(al * a),))
    d.rectangle((0, cy - 3, sm.width, cy + 3), fill=(255, 240, 210, int(200 * a)))
    return sm.filter(ImageFilter.GaussianBlur(10)).resize((W, H), Image.BILINEAR)


def speed_lines(W, H, t, seed=0, n=40, region=(0, 0, 1, 1)):
    import random
    rnd = random.Random(seed)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = region[0] * W, region[1] * H, region[2] * W, region[3] * H
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    for k in range(n):
        ang = rnd.uniform(0, 2 * math.pi); r0 = rnd.uniform(0.25, 0.6) * W
        ph = (t * 2.2 + rnd.random()) % 1
        ra = r0 + ph * W * 0.5; rb = ra + rnd.uniform(60, 180)
        al = int(160 * math.sin(math.pi * ph))
        d.line([(cx + ra * math.cos(ang), cy + ra * math.sin(ang)), (cx + rb * math.cos(ang), cy + rb * math.sin(ang))],
               fill=(255, 255, 255, al), width=rnd.choice((3, 4, 5)))
    return im
