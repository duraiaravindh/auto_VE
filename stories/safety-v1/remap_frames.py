"""Rebuild remotion/public/seq/<name> for a new cut from the frames of an earlier cut of the same take, without
re-extracting from the 4K raw (every kept raw frame must already exist in the old seq).
python stories/safety-v1/remap_frames.py <old plan.json> <new plan.json>"""
import json, os, shutil, sys
FPS = 30
old, new = (json.load(open(p, encoding="utf-8")) for p in sys.argv[1:3])


def frames(plan):
    out = []  # output index -> raw frame
    for a, b in plan.get("cold", []) + plan["parts"]:
        out += list(range(round(a * FPS), round(b * FPS)))
    return out


old_f, new_f = frames(old), frames(new)
where = {}
for i, r in enumerate(old_f):
    where.setdefault(r, i)
src = [where.get(r) for r in new_f]
missing = [new_f[i] for i, s in enumerate(src) if s is None]
if missing:
    raise SystemExit(f"{len(missing)} raw frames not in the old seq, e.g. {missing[:5]}")
SEQ = f"remotion/public/seq/{old['name']}"
TMP = SEQ + "_new"
os.makedirs(TMP, exist_ok=True)
uses = {}
for s in src:
    uses[s] = uses.get(s, 0) + 1
for i, s in enumerate(src):  # copies first for frames used twice, then moves
    if uses[s] > 1:
        shutil.copyfile(f"{SEQ}/{s:05d}.jpg", f"{TMP}/{i:05d}.jpg")
for i, s in enumerate(src):
    if uses[s] == 1:
        os.replace(f"{SEQ}/{s:05d}.jpg", f"{TMP}/{i:05d}.jpg")
shutil.rmtree(SEQ)
os.rename(TMP, SEQ)
print("seq", len(src), "frames (", sum(1 for s in uses.values() if s > 1), "reused twice )")
