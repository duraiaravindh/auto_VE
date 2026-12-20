"""Quick low-res preview of the trimmed talking-head takes (check cuts only, not the final look)."""
import json, subprocess, pathlib
HERE = pathlib.Path(__file__).parent
ROOT = HERE.parents[1]
RAW = ROOT / "1_raw/Talking head-20261216T205920Z-1-001/Talking head"
OUT = ROOT / "4_previews/endgame-v1"; OUT.mkdir(parents=True, exist_ok=True)
cuts = json.loads((HERE / "cuts.json").read_text())

def render(roles, name, w, h):
    args, parts, k = [], [], 0
    for idx, role in enumerate(roles):
        c = cuts[role]
        args += ["-i", str(RAW / f"{c['file']}.mp4")]
        for a, b in c["keep"]:
            d = b - a
            parts.append(f"[{idx}:v]trim={a}:{b},setpts=PTS-STARTPTS,fps=30,scale={w}:{h}:force_original_aspect_ratio=decrease,"
                         f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1[v{k}];"
                         f"[{idx}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={d-0.04:.3f}:d=0.04[a{k}];")
            k += 1
    fc = "".join(parts) + "".join(f"[v{i}][a{i}]" for i in range(k)) + f"concat=n={k}:v=1:a=1[v][a]"
    dst = OUT / name
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-c:a", "aac", "-b:a", "160k", str(dst)], check=True)
    print(dst)

render(["doomsday_line", "intro_h", "m1_title", "m2_timeheist", "m3_thanos", "m4_portal", "m5_signatures", "end_h"],
       "trims_horizontal.mp4", 1280, 720)
render(["intro_v", "end_v"], "trims_vertical.mp4", 720, 1280)
