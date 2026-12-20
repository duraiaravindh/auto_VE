"""Instagram teaser (9:16, 1080x1920) for the Rajini birthday podcast: Arun's five strongest lines, then an end card.

  python stories/bday-v1/make_teaser.py     cuts the vertical clips (graded, voice cleaned) into remotion/public/bday/teaser/
                                            and writes remotion/src/bday_teaser.json; then render the BdayTeaser composition.
Split screen: Durai (host) in the top half, Arun (guest) in the bottom half, each a window of the 4K take.
"""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(__file__))
import bdaylib as L  # noqa: E402

E = json.load(open("stories/bday-v1/work/bday_ep.json", encoding="utf-8"))
OUT = "remotion/public/bday/teaser"
FPS = 30
PW, PH = 1350, 1200  # each half: a 1350x1200 window of the 4K take -> 1080x960 (host on top, guest below)

# (take, start, end, Durai's face (x, y) in 4K, Arun's face (x, y) in 4K, subtitle lines as said, key word in gold)
CLIPS = [
    ("t2", 603.8, 606.6, (860, 820), (2280, 820), ["They called out his name.", "His name was Rajinikanth."], "RAJINIKANTH"),
    ("t2", 678.8, 683.5, (840, 800), (2340, 780), ["That name carries so much power!"], "POWER"),
    ("t1", 122.1, 127.5, (980, 780), (2440, 800), ["\"Everything starts with Rajini.\"", "That is my personal motto."], "RAJINI"),
    ("t2", 984.45, 986.42, (820, 780), (2400, 720), ["Only Rajini can be the villain", "opposite Rajini."], "VILLAIN"),
    ("t2", 2265.25, 2273.97, (1000, 860), (2440, 820), ["As I always say,", "\"Being your greatest fan", "is my biggest blessing of life.\""], "BLESSING"),
]


def win(face, fx, fy):
    """Crop origin for one half: the face at (fx, fy) of the window, kept inside the 4K frame."""
    x0 = round(face[0] - fx * PW)
    y0 = round(face[1] - fy * PH)
    return max(0, min(3840 - PW, x0)), max(0, min(2160 - PH, y0))


def cut(k, src, a, b, durai, arun):
    out = f"{OUT}/c{k}.mp4"
    n = round((b - a) * FPS)
    dx, dy = win(durai, 0.44, 0.52)  # host faces right: a little room on that side
    ax, ay = win(arun, 0.56, 0.45)   # guest faces left
    vf = (f"setpts=N/{FPS}/TB,split[a][b];[a]crop={PW}:{PH}:{dx}:{dy},scale=1080:960:flags=lanczos[t];"
          f"[b]crop={PW}:{PH}:{ax}:{ay},scale=1080:960:flags=lanczos[u];[t][u]vstack,unsharp=5:5:0.5:5:5:0,{E['grade']},format=yuv420p")
    af = f"{E['voice_fx']},afade=t=in:d=0.06,afade=t=out:st={b - a - 0.18:.2f}:d=0.18"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-fflags", "+igndts", "-ss", f"{a:.3f}", "-i", L.FILES[src], "-t", f"{b - a + 0.5:.3f}",
                    "-filter_complex", vf, "-fps_mode", "passthrough", "-frames:v", str(n), "-af", af, "-ar", "48000", "-ac", "2",
                    "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709",
                    "-color_trc", "bt709", "-c:a", "aac", "-b:a", "256k", "-t", f"{n / FPS:.3f}", out], check=True)
    return n


def timed(src, a, b, lines):
    """Each subtitle line's frames inside the clip, timed to the voiced phrases (shared out by text length)."""
    L.subs.clear()
    L.block(src, a, b, [("A", t) for t in lines])
    got = [s for s in L.subs]
    if len(got) != len(lines):  # block re-packs long lines; fall back to plain proportional timing
        tot = sum(len(t) for t in lines)
        t0, got = a, []
        for t in lines:
            d = (b - a) * len(t) / tot
            got.append({"s": t0, "e": t0 + d, "text": t})
            t0 += d
    return [{"from": max(0, round((s["s"] - a) * FPS)), "to": round((s["e"] - a) * FPS), "text": s["text"]} for s in got]


def main():
    os.makedirs(OUT, exist_ok=True)
    clips = []
    for k, (src, a, b, durai, arun, lines, key) in enumerate(CLIPS):
        a2, b2 = L.snap_in(src, a, 0.5), L.snap_out(src, b, 0.6)
        n = cut(k, src, a2, b2, durai, arun)
        clips.append({"src": f"bday/teaser/c{k}.mp4", "frames": n, "lines": timed(src, a2, b2, lines), "key": key})
        print("clip", k, src, a2, b2, n, "frames")
    for s in ("slam", "bigslam", "massbed", "swell"):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"stories/bday-v1/work/sfx/{s}.wav", f"{OUT}/{s}.wav"], check=True)
    END = 150
    data = {"clips": clips, "end": END, "frames": sum(c["frames"] for c in clips) + END}
    json.dump(data, open("remotion/src/bday_teaser.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("teaser", data["frames"], "frames =", round(data["frames"] / FPS, 1), "s")


if __name__ == "__main__":
    main()
