"""Re-render only some one-minute chunks of a finished LEAN episode and splice them into the exported file.

LEAN "final" deletes the picture segments as it goes, so a late fix (graphics that sat at the wrong time) would mean
re-rendering every segment. Instead: render only the segments that touch the chosen chunks, build those chunks with the
engine's own final code, cut the exported file at the chunk boundaries (each chunk starts on a keyframe), swap the
chunks in and add the current audio.m4a.

  LEAN=1 CRF=20 FCRF=20 python stories/bday-v1/patch_chunks.py <plan.json> 4,6,35,45
"""
import json
import os
import re
import subprocess
import sys

PLAN, ONLY = sys.argv[1], [int(x) for x in sys.argv[2].split(",")]
sys.argv = ["longform.py", PLAN]
src = open("engine/longform.py", encoding="utf-8").read().split("\nif __name__")[0]
ns = {"__name__": "lf"}
exec(compile(src, "longform", "exec"), ns)
TMP, FPS, TOTAL, FF = ns["TMP"], ns["FPS"], ns["TOTAL"], ns["FF"]
STEP = int(os.environ.get("CHUNK_S", "60")) * FPS
DEST = ns["E"]["out"].replace(".mp4", f"{ns['TAG']}.mp4")
assert os.path.exists(DEST), DEST

# 1. list every segment the plan would make (nothing rendered), with its length
calls, planned = {}, {}
real_enc, real_sp, real_frames = ns["enc"], ns["subprocess"], ns["_frames"]


def rec_enc(out, extra_in, vf, n, **k):
    calls[out] = ("enc", (out, extra_in, vf, n), k)
    planned[os.path.basename(out)] = n


class FakeSP:
    def run(self, cmd, **k):
        if "lavfi" in cmd:  # a plain card segment
            calls[cmd[-1]] = ("run", cmd, k)
            planned[os.path.basename(cmd[-1])] = int(cmd[cmd.index("-frames:v") + 1])
        return real_sp.CompletedProcess(cmd, 0, "", "")


ns["enc"], ns["subprocess"] = rec_enc, FakeSP()
ns["_frames"] = lambda p: planned.get(os.path.basename(p), -1)
ns["video"]()
ns["subprocess"] = real_sp
order = [ln.strip()[6:-1] for ln in open(f"{TMP}/list.txt") if ln.strip()]
at = [0]
for nm in order:
    at.append(at[-1] + planned[nm])
assert at[-1] == TOTAL, (at[-1], TOTAL)

# 2. render the segments those chunks need
need = set()
for c in ONLY:
    f0, f1 = c * STEP, min(TOTAL, (c + 1) * STEP)
    need |= {i for i in range(len(order)) if at[i] < f1 and at[i + 1] > f0}
for i in sorted(need):
    out = f"{TMP}/{order[i]}"
    kind, args, k = calls[out]
    if os.path.exists(out) and real_frames(out) == planned[order[i]]:
        continue
    print("segment", order[i], planned[order[i]], flush=True)
    real_enc(*args, **k) if kind == "enc" else real_sp.run(args, **k)

# 3. the engine's own chunk code, limited to these chunks, without the join
fsrc = re.search(r"\ndef final\(\):.*?(?=\n\n\nif __name__|\Z)", src, re.S).group(0)
fsrc = fsrc.replace("for c, f0 in enumerate(range(0, TOTAL, step)):", f"for c, f0 in [(c, c * step) for c in {ONLY!r}]:")
fsrc = fsrc[:fsrc.index('    with open(f"{TMP}/final_list.txt"')] + "    return parts\n"
fsrc = fsrc.replace("def final():", "def final_some():")
exec(compile(fsrc, "final_some", "exec"), ns)
ns["_frames"] = lambda p: planned[os.path.basename(p)] if os.path.basename(p) in planned else real_frames(p)
new = ns["final_some"]()

# 4. cut the exported picture at chunk boundaries, swap the new chunks in, add the current sound
cut = f"{TMP}/old"
os.makedirs(cut, exist_ok=True)
n_chunks = -(-TOTAL // STEP)
times = ",".join(str(c * STEP) for c in range(1, n_chunks))  # by frame number: -segment_times came out 51 frames off
subprocess.run([FF, "-v", "error", "-y", "-i", DEST, "-map", "0:v", "-c", "copy", "-f", "segment", "-segment_frames", times,
                "-reset_timestamps", "1", f"{cut}/p%02d.mp4"], check=True)
fr = lambda p: int(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets",
                                   "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip())
parts = []
for c in range(n_chunks):
    want = min(TOTAL, (c + 1) * STEP) - c * STEP
    p = f"{TMP}/final_c{c:02d}.mp4" if c in ONLY else f"{cut}/p{c:02d}.mp4"
    got = fr(p)
    if got != want:
        raise SystemExit(f"chunk {c}: {p} has {got} frames, want {want}")
    parts.append(os.path.abspath(p).replace("\\", "/"))
with open(f"{TMP}/patch_list.txt", "w") as f:
    f.writelines(f"file '{p}'\n" for p in parts)
tmp_out = DEST.replace(".mp4", "_patched.mp4")
subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{TMP}/patch_list.txt", "-i", f"{TMP}/audio.m4a",
                "-map", "0:v", "-map", "1:a", "-c", "copy", "-t", f"{TOTAL / FPS:.3f}", "-movflags", "+faststart", tmp_out], check=True)
assert fr(tmp_out) == TOTAL, "patched file frame count"
os.replace(tmp_out, DEST)
for p in parts:
    if "/old/" in p or "final_c" in p:
        os.remove(p)
os.rmdir(cut)
print("patched", ONLY, "->", DEST)
