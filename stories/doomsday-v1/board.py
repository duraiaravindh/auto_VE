"""Style board for doomsday-v1: 8 panels on real frames (full-res panels + one board).
usage: python board.py <dir with frame pngs> <out dir>"""
import sys, pathlib, random
from PIL import Image, ImageOps, ImageDraw
import gfx as G

src, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
W, H = 1080, 1920


def load(n, flip):
    im = Image.open(src / f"{n}.png").convert("RGBA")
    if flip == "all": im = ImageOps.mirror(im)
    elif flip == "top":
        top = ImageOps.mirror(im.crop((0, 0, W, 960))); im.paste(top, (0, 0))
    return im


def put(cv, im, cx, cy):
    cv.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


def fit(im, maxw):
    if im.width <= maxw: return im
    return im.resize((maxw, int(im.height * maxw / im.width)), Image.LANCZOS)


panels = []

# 1 hook: SCRATCH YOUR WATCHES (watch shot)
cv = load("hook1", "all")
k = G.kicker("SCRATCH YOUR", 54); b = fit(G.slam("WATCHES", 250), 1000)
put(cv, k, 540, 1440); put(cv, b, 540, 1620)
panels.append(("1 hook slam", cv))

# 2 hook: WEAR YOUR DRESS (back reveal) + stripe band
cv = load("hook2", "all")
k = G.kicker("WEAR YOUR", 54); b = fit(G.slam("DRESS", 300), 1000)
put(cv, k, 540, 1370); put(cv, b, 540, 1560); put(cv, G.stripe_band(620), 540, 1730)
panels.append(("2 back reveal", cv))

# 3 hook: DRIVE YOUR CAR -> BIKE (split screen)
cv = load("hook3", "top")
k = G.kicker("DRIVE YOUR", 54)
car = G.strike(G.slam("CAR", 230), 1.0)
put(cv, k, 300, 1080); put(cv, car, 300, 1260)
put(cv, G.stamp("BIKE", 150, rot=-9), 760, 1240)
panels.append(("3 car > bike", cv))

# 4 title card over getting-ready shot
cv = load("ready", "all")
k = G.kicker("AVENGERS", 60, track=26)
b = fit(G.slam("DOOMSDAY", 220), 1000)
r = G.plate([("RELEASE DAY", G.anton(64), G.WHITE, 8)])
put(cv, k, 540, 1320); put(cv, b, 540, 1480); put(cv, G.stripe_band(560), 540, 1610); put(cv, r, 540, 1720)
panels.append(("4 title card", cv))

# 5 callout on the tee
cv = load("tee", "all")
pl = G.callout("THALAIVAN'S TEE", "CAPTAIN AMERICA")
G.draw_callout(cv, (560, 1380), pl, (90, 1600), 1.0, ring_r=95)
panels.append(("5 tee callout", cv))

# 6 ride: route map + TRAFFIC? CROSSED.
cv = load("road", "top")
put(cv, G.route_map(0.62), 540, 1130)
put(cv, G.stamp("TRAFFIC? CROSSED.", 92, bg=G.NAVY, rot=-5), 540, 1700)
panels.append(("6 ride route", cv))

# 7 theatre: hype title + gold visualiser
cv = load("theatre", None)
random.seed(3)
vals = [abs(random.gauss(0.45, 0.25)) for _ in range(36)]
put(cv, G.eq_bars([min(1, v) for v in vals], 900, 110), 540, 1500)
k = G.kicker("FIRST DAY FIRST SHOW", 46); b = fit(G.slam("THE HALL", 190), 980); b2 = fit(G.slam("WENT CRAZY", 190), 980)
put(cv, k, 540, 290); put(cv, b, 540, 440); put(cv, b2, 540, 620)
panels.append(("7 theatre hype", cv))

# 8 ending: rating card + poll card
cv = load("end1", "top")
put(cv, G.rating_card("THEATRE EXPERIENCE", "VERA LEVEL", 5), 540, 1200)
put(cv, G.rating_card("MOVIE", "PAKKA", 4.5), 540, 1600)
panels.append(("8a ratings", cv))

cv = load("end2", "top")
put(cv, G.poll_card("NEENGA PAATHEENGALA?", ["WATCHED IT", "NOT YET"], sel=0, sel_prog=1.0), 540, 1320)
put(cv, G.plate([("COMMENT PANNUNGA", G.anton(70), G.WHITE, 4), ("FOLLOW @EXPERIENCE_DURAI", G.cinzel(30, 800), G.GOLD, 6)]), 540, 1760)
panels.append(("8b poll + CTA", cv))

# light leak demo on panel 2 copy
cv = load("hook2", "all"); cv.alpha_composite(G.light_leak(W, H, 0.5))
panels.append(("transition: light leak", cv))

for i, (name, im) in enumerate(panels):
    im.convert("RGB").save(out / f"p{i+1:02d}.jpg", quality=90)

cols = 5; tw, th = 360, 640
rows = (len(panels) + cols - 1) // cols
board = Image.new("RGB", (tw * cols, (th + 40) * rows), (12, 14, 24)); d = ImageDraw.Draw(board)
for i, (name, im) in enumerate(panels):
    x, y = (i % cols) * tw, (i // cols) * (th + 40)
    board.paste(im.convert("RGB").resize((tw, th), Image.LANCZOS), (x, y + 40))
    d.text((x + 10, y + 12), name, fill=(236, 198, 118), font=G.mont(22))
board.save(out / "board.jpg", quality=88)
print("ok", len(panels))
