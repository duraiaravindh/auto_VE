"""Build the graphics layer (work/yazhu_ep/gfx.webm) for a re-cut by reusing an earlier render.

Items whose kind, length and props match an item of the old layer are cut out of old_gfx.webm; only the rest are
rendered in Remotion. Run after `longform.py <plan> gfx` has written remotion/src/yazhu_ep_gfx.json, and before `video`.

python stories/yazhu-v1/reuse_gfx.py <old_gfx.json> <old_gfx.webm> <bundle dir> [--skip-title-over N]
Chapter cards with titles longer than N letters (default 16) are always re-rendered: their sizing changed after
the old render.
"""
import json
import os
import subprocess
import sys

W = "stories/yazhu-v1/work"
T = f"{W}/yazhu_ep"
old_json, old_webm, bundle = sys.argv[1:4]
long_title = int(sys.argv[sys.argv.index("--skip-title-over") + 1]) if "--skip-title-over" in sys.argv else 16
P = f"{T}/gpieces"
os.makedirs(P, exist_ok=True)

old = json.load(open(old_json, encoding="utf-8"))
new = json.load(open("remotion/src/yazhu_ep_gfx.json", encoding="utf-8"))


def key(i):
    return json.dumps([i["kind"], i["frames"], i["p"]], sort_keys=True)


pool, off = {}, 0
for k, i in enumerate(old["items"]):
    if not (i["kind"] == "chapter" and len(i["p"].get("title", "")) > long_title):
        pool.setdefault(key(i), []).append(k)
    off += i["frames"]
offs = [0]
for i in old["items"]:
    offs.append(offs[-1] + i["frames"])

plan, need_old = [], set()
for i in new["items"]:
    ks = pool.get(key(i))
    if ks:
        plan.append(("old", ks[0]))
        need_old.add(ks[0])
    else:
        plan.append(("new", i))

# 1. split the old layer into one file per item (frame-exact: keyframes forced at every item start)
if not all(os.path.exists(f"{P}/o{k:03d}.webm") for k in need_old):
    times = ",".join(f"{o / 30:.6f}" for o in offs[1:-1])
    frames = ",".join(str(o) for o in offs[1:-1])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-c:v", "libvpx-vp9", "-i", old_webm, "-an", "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p",
                    "-crf", "18", "-b:v", "0", "-deadline", "good", "-cpu-used", "5", "-row-mt", "1", "-threads", "8",
                    "-force_key_frames", times, "-f", "segment", "-segment_frames", frames, "-reset_timestamps", "1",
                    f"{P}/o%03d.webm"], check=True)
    for k in range(len(old["items"])):
        if k not in need_old and os.path.exists(f"{P}/o{k:03d}.webm"):
            os.remove(f"{P}/o{k:03d}.webm")


def nframes(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v", "-show_entries", "stream=nb_read_packets",
                        "-of", "csv=p=0", path], capture_output=True, text=True)
    return int(r.stdout.strip() or 0)


for k in sorted(need_old):
    n = nframes(f"{P}/o{k:03d}.webm")
    assert n == old["items"][k]["frames"], (k, n, old["items"][k]["frames"])

# 2. render the items that changed, at their place in the new layer
noff, files = 0, []
for kind, x in plan:
    if kind == "old":
        files.append(f"o{x:03d}.webm")
        noff += old["items"][x]["frames"]
        continue
    out = f"{P}/n{noff:06d}.webm"
    if not os.path.exists(out):
        a, b = noff, noff + x["frames"] - 1
        r = subprocess.run(f'npx remotion render "{bundle}" YazhuGfx "../{out}.tmp.webm" --frames={a}-{b} --codec=vp9 --pixel-format=yuva420p '
                           f'--image-format=png --crf=18 --concurrency=6 --timeout=120000 --muted --log=error', shell=True, cwd="remotion")
        if r.returncode:
            sys.exit(f"render failed for {x['id']}")
        os.replace(f"{out}.tmp.webm", out)
        print("rendered", x["id"], x["kind"], x["frames"], flush=True)
    assert nframes(out) == x["frames"], (x["id"], nframes(out))
    files.append(f"n{noff:06d}.webm")
    noff += x["frames"]

# 3. join in the new order
with open(f"{P}/list.txt", "w") as f:
    for fn in files:
        f.write(f"file '{fn}'\n")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{P}/list.txt", "-c", "copy", f"{T}/gfx.webm"], check=True)
n = nframes(f"{T}/gfx.webm")
print("gfx.webm", n, "frames (want", new["frames"], ")")
assert n == new["frames"]
