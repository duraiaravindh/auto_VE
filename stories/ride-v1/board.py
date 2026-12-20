"""Style board for ride-v1 (Highway night). usage: python board.py <out dir>"""
import sys, pathlib, subprocess
from PIL import Image, ImageOps, ImageDraw
import rgfx as R

ROOT = pathlib.Path(__file__).resolve().parents[2]
C1 = ROOT / "1_raw/VID_20261218_012712.mp4"
C2 = ROOT / "1_raw/VID_20261218_013302.mp4"
out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
W, H = 1080, 1920


def frame(src, t):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", str(src), "-frames:v", "1",
                          "-vf", f"scale={W}:{H}:in_color_matrix=bt709,format=rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
    im = Image.frombuffer("RGB", (W, H), raw, "raw", "RGB", 0, 1).convert("RGBA")
    top = ImageOps.mirror(im.crop((0, 0, W, H // 2))); im.paste(top, (0, 0))      # selfie half is mirrored
    return im


def put(cv, im, cx, cy):
    cv.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


P = []
# ---- Reel 1: RIDING = FLYING
cv = frame(C1, 30)
put(cv, R.road_sign([("RIDING", 96, 900), ("= FLYING", 96, 900)], arrow="up", tab="EXIT 01"), 540, 1240)
put(cv, R.hud("01:27 AM", 0.62), 290, 150)
P.append(("R1 hook sign + HUD", cv))

cv = frame(C1, 15)
put(cv, R.lower_line("ANNAANDHU VAANAM PAATHU", size=54), 540, 1180)
put(cv, R.lower_line("ROMBA NAAL AACHU", R.AMBER), 540, 1330)
P.append(("R1 key-word lines", cv))

cv = frame(C1, 51)
put(cv, R.quote_card("RIDING A BIKE", "IS LIKE FLYING", "MYSSKIN SIR, IN AN INTERVIEW"), 540, 1260)
P.append(("R1 quote card", cv))

cv = frame(C1, 81)
put(cv, R.gap_diagram(1.0), 540, 1260)
P.append(("R1 the gap diagram", cv))

cv = frame(C1, 93)
cv.alpha_composite(R.speed_lines(W, H, 0.4, region=(0, 0.5, 1, 1)))
put(cv, R.road_sign([("I AM FLYING", 104, 900)], arrow="up"), 540, 1230)
P.append(("R1 speed lines", cv))

cv = frame(C1, 117)
put(cv, R.road_sign([("NEXT EXIT", 54, 800), ("PART 2", 100, 900), ("LAST ONE HOME", 64, 900)], arrow="right", tab="EXIT 02"), 540, 1260)
P.append(("R1 end: next exit", cv))

# ---- Reel 2: LAST ONE HOME
cv = frame(C2, 9)
put(cv, R.road_sign([("THE BEST THING", 84, 900), ("IN MY LIFE", 84, 900)], tab="MY BIKE"), 540, 1230)
put(cv, R.hud("01:33 AM", 0.5), 290, 150)
P.append(("R2 hook sign", cv))

cv = frame(C2, 27)
put(cv, R.route_map(["START", "FRIEND 1", "FRIEND 2", "FRIEND 3", "MY HOME"], 0.72), 540, 1220)
put(cv, R.km_marker("LAST", "STOP"), 900, 1520)
P.append(("R2 drop-off route", cv))

cv = frame(C2, 33)
put(cv, R.lower_line("'REACH AANADHUM SOLLU'", size=50), 540, 1070)
put(cv, R.bubble("x", typing=True), 330, 1240)
put(cv, R.stamp("NO ONE", 110), 640, 1450)
P.append(("R2 no one", cv))

cv = frame(C2, 45)
put(cv, R.road_sign([("WITH ME", 96, 900), ("TILL THE END", 84, 900)], arrow="up"), 540, 1180)
cv.alpha_composite(R.headlight(W, H, 0.15, 0.5, 0.62))
P.append(("R2 warm lift + headlight", cv))

cv = frame(C2, 81)
put(cv, R.tickets(1.0), 540, 1160)
put(cv, R.stamp("THALAIVAN DHAAN ELLAAM", 64, R.AMBER, rot=-6), 540, 1420)
P.append(("R2 bus/train struck", cv))

cv = frame(C2, 100)
put(cv, R.road_sign([("UNGA BIKE", 90, 900), ("SENTIMENT ENNA?", 80, 900)], arrow="right", tab="COMMENT"), 540, 1200)
put(cv, R.lower_line("FOLLOW @EXPERIENCE_DURAI", size=40), 540, 1480)
P.append(("R2 end CTA", cv))

cv = frame(C1, 63)
cv.alpha_composite(R.lane_wipe(W, H, 0.45))
P.append(("transition: lane wipe", cv))

for i, (n, im) in enumerate(P):
    im.convert("RGB").save(out / f"p{i + 1:02d}.jpg", quality=90)
cols, tw, th = 5, 330, 587
rows = (len(P) + cols - 1) // cols
board = Image.new("RGB", (tw * cols, (th + 36) * rows), (10, 14, 22)); d = ImageDraw.Draw(board)
for i, (n, im) in enumerate(P):
    x, y = (i % cols) * tw, (i // cols) * (th + 36)
    board.paste(im.convert("RGB").resize((tw, th), Image.LANCZOS), (x, y + 36))
    d.text((x + 8, y + 9), n, fill=R.AMBER + (255,), font=R.ov(20, 800))
board.save(out / "board.jpg", quality=88)
print("ok", len(P))
