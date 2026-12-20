"""Flat, clean title treatments for endgame-v1 (no bevel/chrome).

  credits : Cinzel Black, wide tracking, white with soft glow + thin gold rules (Endgame end-title feel)
  poster  : Anton, tall white caps, red offset shadow (MCU poster feel)
  hero    : Syncopate Bold flat white, red small line, soft glow
"""
import pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONTS = pathlib.Path(__file__).resolve().parents[2] / "fonts"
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

def text_layer(text, f, fill, track=0, pad=40):
    w = int(sum(f.getlength(c) for c in text) + track * max(0, len(text) - 1)) + pad * 2
    asc, desc = f.getmetrics()
    h = asc + desc + pad * 2
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x = pad
    for c in text:
        d.text((x, pad), c, font=f, fill=fill); x += f.getlength(c) + track
    return im

def glow(layer, color, radius, strength=1.0):
    a = layer.split()[3].filter(ImageFilter.GaussianBlur(radius))
    a = a.point(lambda v: min(255, int(v * strength)))
    g = Image.new("RGBA", layer.size, color + (0,)); g.putalpha(a)
    return g

def stack(layers, gap=0):
    w = max(l.width for l in layers); h = sum(l.height for l in layers) + gap * (len(layers) - 1)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0)); y = 0
    for l in layers:
        out.alpha_composite(l, ((w - l.width) // 2, y)); y += l.height + gap
    return out

def title(style, small, big):
    """returns (small_line_img, big_line_img) as separate RGBA layers (animated independently)"""
    if style == "credits":
        fs, fb = font("Cinzel-Variable.ttf", 46, 700), font("Cinzel-Variable.ttf", 128, 900)
        s = text_layer(small, fs, (232, 200, 130, 255), track=14)
        b = text_layer(big, fb, (255, 255, 255, 255), track=10)
        bg = Image.new("RGBA", b.size, (0, 0, 0, 0))
        bg.alpha_composite(glow(b, (190, 210, 255), 18, 1.6)); bg.alpha_composite(b)
        # thin gold rules above/below the big word
        d = ImageDraw.Draw(bg); w = bg.width
        for yy in (26, bg.height - 26):
            d.line([(w * 0.18, yy), (w * 0.82, yy)], fill=(222, 186, 110, 230), width=3)
        return s, bg
    if style == "poster":
        fs, fb = font("Anton-Regular.ttf", 64), font("Anton-Regular.ttf", 190)
        s = text_layer(small, fs, (255, 255, 255, 255), track=6)
        b = text_layer(big, fb, (255, 255, 255, 255), track=4)
        sh = text_layer(big, fb, (205, 24, 34, 255), track=4)
        out = Image.new("RGBA", (b.width + 12, b.height + 12), (0, 0, 0, 0))
        out.alpha_composite(sh, (12, 12)); out.alpha_composite(b, (0, 0))
        return s, out
    if style == "hero":
        fs, fb = font("Syncopate-Bold.ttf", 40), font("Syncopate-Bold.ttf", 104)
        s = text_layer(small, fs, (235, 40, 48, 255), track=8)
        b = text_layer(big, fb, (255, 255, 255, 255), track=6)
        out = Image.new("RGBA", b.size, (0, 0, 0, 0))
        out.alpha_composite(glow(b, (255, 60, 60), 22, 1.3)); out.alpha_composite(b)
        return s, out
    raise ValueError(style)
