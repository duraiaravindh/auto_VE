"""Captain America theme graphics for doomsday-v1 (navy / red / white / gold).

Every function returns an RGBA layer (or draws on one) so build.py can animate
position, scale and alpha per frame. No emojis anywhere: stars are drawn polygons.
"""
import math, pathlib
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONTS = pathlib.Path(__file__).resolve().parents[2] / "fonts"
NAVY = (14, 26, 70)
NAVY2 = (28, 48, 118)
RED = (206, 24, 42)
WHITE = (255, 255, 255)
GOLD = (236, 198, 118)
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


def anton(size): return font("Anton-Regular.ttf", size)
def cinzel(size, w=800): return font("Cinzel-Variable.ttf", size, w)
def mont(size): return font("Montserrat-ExtraBold.ttf", size)


def text_layer(text, f, fill, track=0, pad=30, stroke=0, stroke_fill=None):
    w = int(sum(f.getlength(c) for c in text) + track * max(0, len(text) - 1)) + pad * 2 + stroke * 2
    asc, desc = f.getmetrics()
    h = asc + desc + pad * 2 + stroke * 2
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x = pad + stroke
    for c in text:
        d.text((x, pad + stroke), c, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
        x += f.getlength(c) + track
    return im


def tight(im):
    bb = im.getbbox()
    return im.crop(bb) if bb else im


def glow(layer, color, radius, strength=1.0):
    a = layer.split()[3].filter(ImageFilter.GaussianBlur(radius))
    a = a.point(lambda v: min(255, int(v * strength)))
    g = Image.new("RGBA", layer.size, color + (0,)); g.putalpha(a)
    return g


def shadow(layer, off=(0, 10), radius=14, alpha=170):
    pad = radius * 3
    out = Image.new("RGBA", (layer.width + pad * 2 + abs(off[0]), layer.height + pad * 2 + abs(off[1])), (0, 0, 0, 0))
    a = layer.split()[3].point(lambda v: v * alpha // 255)
    s = Image.new("RGBA", layer.size, (0, 0, 0, 0)); s.putalpha(a)
    out.alpha_composite(s, (pad + max(0, off[0]), pad + max(0, off[1])))
    out = out.filter(ImageFilter.GaussianBlur(radius))
    out.alpha_composite(layer, (pad, pad))
    return out


def star_pts(cx, cy, r, inner=0.42, rot=-90):
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * inner
        a = math.radians(rot + i * 36)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


# ---------------------------------------------------------------- big slam words
def slam(text, size=230, fill=WHITE, shadow_col=RED, off=12, outline=NAVY):
    """Anton caps, white, navy outline, red offset block shadow (poster feel)."""
    f = anton(size)
    b = text_layer(text, f, fill + (255,), track=4, stroke=7, stroke_fill=outline + (255,))
    s = text_layer(text, f, shadow_col + (255,), track=4, stroke=7, stroke_fill=shadow_col + (255,))
    out = Image.new("RGBA", (b.width + off, b.height + off), (0, 0, 0, 0))
    out.alpha_composite(s, (off, off)); out.alpha_composite(b, (0, 0))
    return shadow(tight(out), (0, 12), 16, 150)


def kicker(text, size=46, col=GOLD, track=12, ribbon=True):
    """Cinzel gold tracked line on a navy ribbon (red end tabs) so it reads on bright frames."""
    t = tight(text_layer(text, cinzel(size, 800), col + (255,), track=track))
    if not ribbon:
        out = Image.new("RGBA", (t.width + 40, t.height + 40), (0, 0, 0, 0))
        out.alpha_composite(glow(t, (0, 0, 0), 10, 2.2), (0, 0)); out.alpha_composite(t, (20, 20))
        return tight(out)
    px, py = int(size * 0.9), int(size * 0.42)
    W, H = t.width + px * 2, t.height + py * 2
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((14, 0, W - 15, H - 1), fill=NAVY + (240,))
    d.rectangle((0, 0, 9, H - 1), fill=RED + (255,)); d.rectangle((W - 10, 0, W - 1, H - 1), fill=RED + (255,))
    im.alpha_composite(t, (px, py))
    return shadow(im, (0, 8), 12, 130)


def stripe_band(w, h=26):
    """red-white-red thin stripes used under titles."""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    sh = h // 5
    for i in range(5):
        d.rectangle((0, i * sh, w, (i + 1) * sh - 1), fill=(RED if i % 2 == 0 else WHITE) + (255,))
    return im


def strike(word_img, prog=1.0, col=RED, th=22):
    """red slash across a word, drawn left to right by prog 0..1."""
    im = word_img.copy(); d = ImageDraw.Draw(im)
    w, h = im.size
    x0, y0, x1, y1 = w * 0.04, h * 0.62, w * 0.96, h * 0.40
    xe = x0 + (x1 - x0) * prog; ye = y0 + (y1 - y0) * prog
    if prog > 0:
        d.line([(x0, y0), (xe, ye)], fill=col + (255,), width=th)
    return im


def stamp(text, size=120, fg=WHITE, bg=RED, rot=-8, border=WHITE):
    f = anton(size)
    t = text_layer(text, f, fg + (255,), track=6, pad=0)
    t = tight(t)
    pw, ph = 46, 26
    im = Image.new("RGBA", (t.width + pw * 2, t.height + ph * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), 18, fill=bg + (255,))
    d.rounded_rectangle((9, 9, im.width - 10, im.height - 10), 12, outline=border + (255,), width=5)
    im.alpha_composite(t, (pw, ph))
    im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    return shadow(im, (0, 10), 14, 160)


# ---------------------------------------------------------------- plates
def plate(lines, w=None, accent=RED, pad=(40, 26)):
    """navy plate with red left bar; lines = [(text, font, colour)]"""
    ims = [tight(text_layer(t, f, c + (255,), track=tr)) for t, f, c, tr in lines]
    gap = 14
    iw = max(i.width for i in ims); ih = sum(i.height for i in ims) + gap * (len(ims) - 1)
    W = w or iw + pad[0] * 2 + 16
    H = ih + pad[1] * 2
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, W - 1, H - 1), 16, fill=NAVY + (235,))
    d.rounded_rectangle((0, 0, 16, H - 1), 8, fill=accent + (255,))
    y = pad[1]
    for i in ims:
        im.alpha_composite(i, (16 + pad[0], y)); y += i.height + gap
    return shadow(im, (0, 10), 14, 140)


def callout(label, sub=None):
    """label plate only; ring + leader line are drawn live in draw_callout()."""
    lines = [(label, anton(78), WHITE, 3)]
    if sub: lines.append((sub, cinzel(30, 800), GOLD, 8))
    return plate(lines)


def draw_callout(cv, pt, plate_img, plate_xy, prog, ring_r=70):
    """prog 0..1: ring grows (0-.35), leader draws (.25-.6), plate slides (.5-1)."""
    d = ImageDraw.Draw(cv)
    e = lambda a, b: max(0.0, min(1.0, (prog - a) / (b - a)))
    r = ring_r * (1 - (1 - e(0, .35)) ** 3)
    if r > 2:
        for k, col, wd in ((0, WHITE, 8), (14, RED, 6)):
            rr = r - k
            if rr > 2:
                d.ellipse((pt[0] - rr, pt[1] - rr, pt[0] + rr, pt[1] + rr), outline=col + (255,), width=wd)
    px, py = plate_xy
    ax, ay = px + plate_img.width * 0.5, py + plate_img.height * 0.5
    # elbow: from ring edge, horizontal then to plate
    ang = math.atan2(ay - pt[1], ax - pt[0])
    sx, sy = pt[0] + ring_r * math.cos(ang), pt[1] + ring_r * math.sin(ang)
    mx, my = sx + (ax - sx) * 0.55, sy + (ay - sy) * 0.95
    t = e(.25, .6)
    if t > 0:
        segs = [(sx, sy, mx, my), (mx, my, ax, ay)]
        L = [math.hypot(c - a, dd - b) for a, b, c, dd in segs]; tot = sum(L); left = tot * t
        for (a, b, c, dd), l in zip(segs, L):
            if left <= 0: break
            f = min(1, left / l); d.line([(a, b), (a + (c - a) * f, b + (dd - b) * f)], fill=WHITE + (255,), width=7)
            left -= l
    t = e(.5, 1)
    if t > 0:
        ee = 1 - (1 - t) ** 3
        im = plate_img
        if t < 1:
            a = im.split()[3].point(lambda v: int(v * t)); im = im.copy(); im.putalpha(a)
        cv.alpha_composite(im, (int(px + (1 - ee) * 60), int(py)))


def stars_row(n_on, n=5, r=34, gap=14, on=GOLD, off=(255, 255, 255)):
    W = n * (2 * r) + (n - 1) * gap + 8
    im = Image.new("RGBA", (W, 2 * r + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i in range(n):
        cx = 4 + r + i * (2 * r + gap); cy = 4 + r
        fill = on if i < n_on else None
        frac = n_on - i
        if 0 < frac < 1:  # partial star: draw outline + clipped fill
            m = Image.new("L", im.size, 0); ImageDraw.Draw(m).polygon(star_pts(cx, cy, r), fill=255)
            clip = Image.new("L", im.size, 0); ImageDraw.Draw(clip).rectangle((cx - r, 0, cx - r + 2 * r * frac, im.height), fill=255)
            from PIL import ImageChops
            g = Image.new("RGBA", im.size, on + (255,)); g.putalpha(ImageChops.multiply(m, clip)); im.alpha_composite(g)
            fill = None
        if fill: d.polygon(star_pts(cx, cy, r), fill=fill + (255,))
        d.polygon(star_pts(cx, cy, r), outline=(on if i < n_on else off) + (255,), width=4)
    return im


def rating_card(title, verdict, n_stars):
    """navy card: small gold title, big white verdict, star row."""
    t = tight(text_layer(title, cinzel(34, 800), GOLD + (255,), track=8))
    v = tight(text_layer(verdict, anton(120), WHITE + (255,), track=4))
    s = stars_row(n_stars)
    W = max(t.width, v.width, s.width) + 100; gap = 22
    H = t.height + v.height + s.height + gap * 2 + 70
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, W - 1, H - 1), 22, fill=NAVY + (240,))
    d.rounded_rectangle((0, 0, W - 1, 14), 7, fill=RED + (255,))
    d.rounded_rectangle((6, 6, W - 7, H - 7), 18, outline=(255, 255, 255, 90), width=2)
    y = 38
    for l in (t, v, s):
        im.alpha_composite(l, ((W - l.width) // 2, y)); y += l.height + gap
    return shadow(im, (0, 12), 16, 160)


def poll_card(q, opts, sel=None, sel_prog=0.0, w=820):
    """IG-poll style card. No fake vote numbers: options with radio rings only."""
    qi = tight(text_layer(q, anton(96), NAVY + (255,), track=3))
    if qi.width > w - 90:
        qi = qi.resize((w - 90, int(qi.height * (w - 90) / qi.width)), Image.LANCZOS)
    rows = []
    for o in opts:
        rows.append(tight(text_layer(o, anton(64), NAVY + (255,), track=3)))
    rh = 118; gap = 22
    H = 60 + qi.height + 40 + len(opts) * rh + (len(opts) - 1) * gap + 50
    im = Image.new("RGBA", (w, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, H - 1), 34, fill=WHITE + (250,))
    d.rounded_rectangle((0, 0, w - 1, 22), 11, fill=RED + (255,))
    im.alpha_composite(qi, ((w - qi.width) // 2, 60))
    y = 60 + qi.height + 40
    for i, r in enumerate(rows):
        x0, x1 = 50, w - 50
        d.rounded_rectangle((x0, y, x1, y + rh), rh // 2, fill=(232, 236, 246, 255))
        if sel == i and sel_prog > 0:
            xe = x0 + (x1 - x0) * sel_prog
            d.rounded_rectangle((x0, y, max(x0 + rh, xe), y + rh), rh // 2, fill=NAVY2 + (255,))
        cx, cy = x0 + 64, y + rh // 2
        d.ellipse((cx - 26, cy - 26, cx + 26, cy + 26), outline=(RED if sel == i else NAVY) + (255,), width=7)
        if sel == i and sel_prog > 0.3:
            d.ellipse((cx - 13, cy - 13, cx + 13, cy + 13), fill=RED + (255,))
        rr = tight(text_layer(opts[i], anton(64), NAVY + (255,), track=3))
        tx, ty = cx + 56, cy - rr.height // 2
        im.alpha_composite(rr, (tx, ty))
        if sel == i and sel_prog > 0:      # white text where the fill has reached
            xe = x0 + (x1 - x0) * sel_prog
            rw = tight(text_layer(opts[i], anton(64), WHITE + (255,), track=3))
            cut = int(max(0, min(rw.width, xe - tx)))
            if cut > 0: im.alpha_composite(rw.crop((0, 0, cut, rw.height)), (tx, ty))
        y += rh + gap
    return shadow(im, (0, 16), 20, 170)


def route_map(prog, w=860, h=250, label_a="HOME", label_b="THEATRE"):
    """animated route line HOME -> THEATRE; prog 0..1 moves the bike dot."""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 26, fill=NAVY + (225,))
    pts = []
    x0, x1 = 90, w - 90; yb = h * 0.56
    for i in range(101):
        t = i / 100; pts.append((x0 + (x1 - x0) * t, yb + math.sin(t * math.pi * 2.2) * 34))
    # dashed path
    for i in range(0, 100, 4):
        d.line([pts[i], pts[i + 2]], fill=(255, 255, 255, 150), width=6)
    k = int(prog * 100)
    if k > 0:
        d.line(pts[:k + 1], fill=GOLD + (255,), width=10, joint="curve")
    for (x, y), lab in ((pts[0], label_a), (pts[-1], label_b)):
        d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=WHITE + (255,), outline=RED + (255,), width=6)
        t = tight(text_layer(lab, anton(40), WHITE + (255,), track=4))
        im.alpha_composite(t, (int(x - t.width / 2), int(y + 34)))
    bx, by = pts[k]
    d.polygon(star_pts(bx, by, 30), fill=RED + (255,), outline=WHITE + (255,), width=4)
    return shadow(im, (0, 10), 14, 140)


def light_leak(W, H, t, seed=0):
    """warm/red light leak sweeping across, t 0..1 (alpha peaks mid)."""
    im = Image.new("RGBA", (W // 8, H // 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    a = math.sin(math.pi * max(0, min(1, t)))
    cx = (-0.2 + 1.4 * t) * im.width
    for r, col, al in ((im.width * 0.9, (255, 120, 60), 60), (im.width * 0.5, (255, 210, 150), 80), (im.width * 0.7, (220, 30, 50), 45)):
        d.ellipse((cx - r, im.height * 0.3 - r * 1.6, cx + r, im.height * 0.3 + r * 1.6), fill=col + (int(al * a),))
    return im.filter(ImageFilter.GaussianBlur(18)).resize((W, H), Image.BILINEAR)


def eq_bars(vals, w=900, hmax=120, col=GOLD):
    """mirrored gold visualiser bars from vals 0..1"""
    n = len(vals); bw = w / n
    im = Image.new("RGBA", (w, hmax * 2 + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cy = hmax + 4
    for i, v in enumerate(vals):
        hh = max(3, v * hmax); x = i * bw
        d.rounded_rectangle((x + bw * 0.2, cy - hh, x + bw * 0.8, cy + hh), int(bw * 0.3), fill=col + (230,))
    g = glow(im, GOLD, 8, 1.0); g.alpha_composite(im)
    return g
