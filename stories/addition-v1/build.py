"""Maths class Reels: a little girl teaches subtraction and addition (1_raw/Addition subraction raw.mov, iPhone HLG).
Two Reels from one take (user, 2026-12-01: "split addition as one video and subtraction as another"):
    sub  -> 4_previews/addition-v1/subtraction-<tag>.mp4   (Remotion composition MathsSub)
    add  -> 4_previews/addition-v1/addition-<tag>.mp4      (Remotion composition MathsAdd)

Run from the AI Video Editor folder, for V = sub or add, in order:
    python stories/addition-v1/build.py plan V    # cut, subtitles, graphic cues -> remotion/src/maths_V.json
    python stories/addition-v1/build.py video V   # graded, cut picture (HLG -> BT.709, 30 fps) -> work/base_V.mp4
    python stories/addition-v1/build.py audio V   # cleaned voice + music + sound effects, -14 LUFS -> work/mix_V.wav
    (in remotion) npx remotion render <bundle> MathsSub|MathsAdd ../stories/addition-v1/work/gfx_V --sequence --image-format=png
    python stories/addition-v1/build.py final V [tag]   # overlays the graphics and adds the sound

Every time below is a SOURCE time (seconds in the raw take). Words are the user's transcript, in English.
Timings come from the speech map of work/addition_voice.wav plus Whisper word anchors (work/whisper_words.json).
"""
import json
import os
import subprocess
import sys

ROOT = os.getcwd()
RAW = "1_raw/Addition subraction raw.mov"
WORK = "stories/addition-v1/work"
VOICE = f"{WORK}/addition_voice.wav"
OUT_DIR = "4_previews/addition-v1"
FPS = 30
SFX = "2_broll/library/sound_effects"
ANIME = f"{SFX}/Sound Effects/Anime SFX"
MH = f"{SFX}/Sound Effects/Mister Horse Free SFX"
MUSIC = "2_broll/library/music_cc/Carefree.mp3"
HDR = ("zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=400,format=gbrpf32le,zscale=p=bt709,"
       "tonemap=tonemap=mobius:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p")

# ---------------------------------------------------------------- the cuts (source seconds)
OPEN = [
    (89.90, 97.35),    # Dad: teach everyone something you know / Do you know subtraction and addition?
    (98.95, 100.85),   # Subtraction, addition!
]
BYE = [(187.75, 191.45)]  # Okay! See you in the next video. Bye!
KEEPS = {
    "sub": OPEN + [
        (102.25, 137.65),  # the whole subtraction lesson
        (179.30, 186.10),  # Subtraction is counting them separately. Okay?
    ] + BYE,
    "add": OPEN + [
        (139.45, 146.25),  # Now, how addition works... here 5
        (147.80, 162.75),  # here 10... here 2 / 5 lines, 2 lines / after drawing... uhh
        (163.75, 171.50),  # count them all together, put it in the box. That's it!
        (173.90, 179.40),  # So, addition is counting everything together.
        (185.10, 186.10),  # Okay?
    ] + BYE,
}
V = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] in KEEPS else "sub"
TAG = sys.argv[3] if len(sys.argv) > 3 else "v1"
KEEP = KEEPS[V]
NAME = {"sub": "subtraction", "add": "addition"}[V]
COMP = {"sub": "MathsSub", "add": "MathsAdd"}[V]

# ---------------------------------------------------------------- subtitles (source a, b, text, style)
# **word** = highlighted key word. style "off" = an off-camera voice (Dad), set in italics.
SUBS = [
    (90.05, 92.10, "Teach everyone something you know!", "off"),
    (94.70, 97.25, "Do you know **subtraction** and **addition**?", ""),
    (99.10, 100.80, "**Subtraction**, **addition**!", ""),
    (102.40, 104.55, "Here's how it works...", ""),
    (105.70, 108.70, "First, say a box has **4**...", ""),
    (109.00, 111.70, "...and there's a **1** below it.", ""),
    (112.05, 113.65, "A box has **4**, right?", ""),
    (114.10, 116.60, "Next to it, draw **4 lines**.", ""),
    (117.00, 119.85, "After that, there's a **1** here...", ""),
    (120.35, 122.20, "the 1... there's a **1**, right?", ""),
    (122.40, 124.40, "**Strike out** that 1.", ""),
    (124.70, 127.05, "**Strike out** one from the 4.", ""),
    (127.10, 129.85, "Then, whatever is **left**...", ""),
    (129.95, 131.60, "...that is **subtraction**!", ""),
    (131.80, 135.30, "Put it in the **box** down here.", ""),
    (135.70, 137.60, "That's it! That is **subtraction**.", ""),
    (139.60, 142.40, "Now, how **addition** works...", ""),
    (143.10, 146.20, "Now, here **5**...", ""),
    (147.85, 149.40, "here **10**...", ""),
    (149.95, 152.10, "...here **2**, let's say.", ""),
    (152.30, 154.45, "So, **5 lines** here,", ""),
    (154.50, 157.15, "and **2 lines** here.", ""),
    (157.80, 161.75, "After drawing them, what you do is...", ""),
    (162.20, 162.75, "uhh...", ""),
    (163.80, 167.30, "Count them all **together**,", ""),
    (167.30, 170.15, "and put how many there are in this **box**.", ""),
    (170.15, 171.50, "That's it!", ""),
    (174.00, 176.85, "So, **addition** is...", ""),
    (176.85, 179.40, "counting everything **together**.", ""),
    (179.42, 182.05, "**Subtraction** is...", ""),
    (182.05, 185.10, "counting them **separately**.", ""),
    (185.20, 186.10, "Okay?", ""),
    (187.85, 188.60, "Okay!", ""),
    (188.75, 191.40, "See you in the next video. **Bye!**", ""),
]

# ---------------------------------------------------------------- graphic cues (source time, kind, params)
GFX = [
    # ---- subtraction board
    (102.40, "board", {"mode": "sub"}),
    (107.00, "box", {"row": 0, "value": "4"}),
    (109.45, "box", {"row": 1, "value": "1"}),
    (110.30, "answer_slot", {}),
    (112.65, "pulse", {"row": 0}),
    (115.25, "lines", {"row": 0, "n": 4, "gap": 0.28}),
    (118.50, "pulse", {"row": 1}),
    (120.00, "pulse", {"row": 1}),
    (122.80, "arrow", {}),
    (123.75, "strike", {"index": 3}),
    (126.25, "pulse_line", {"index": 3}),
    (128.80, "count", {"from": 0, "n": 3, "gap": 0.32}),
    (130.45, "header_flash", {}),
    (134.35, "answer", {"value": "3"}),
    (135.85, "equation", {"text": "4 − 1 = 3"}),
    (137.60, "board_off", {}),
    # ---- addition board
    (139.55, "board", {"mode": "add"}),
    (145.35, "box", {"row": 0, "value": "5"}),
    (148.35, "box", {"row": 1, "value": "10"}),
    (150.20, "fix", {"row": 1, "value": "2"}),
    (151.10, "answer_slot", {}),
    (153.90, "lines", {"row": 0, "n": 5, "gap": 0.22}),
    (156.05, "lines", {"row": 1, "n": 2, "gap": 0.26}),
    (162.20, "hmm", {}),
    (164.80, "merge", {}),
    (165.90, "count", {"from": 0, "n": 7, "gap": 0.24}),
    (169.90, "answer", {"value": "7"}),
    (170.25, "equation", {"text": "5 + 2 = 7"}),
    (171.50, "board_off", {}),
    # ---- goodbye
    (188.80, "next", {}),
    (190.60, "bye", {}),
]

GFX_V = {
    "sub": [
        (89.95, "title_on", {"topics": ["sub"]}),
        (95.00, "title_pulse", {"which": "sub"}),
        (99.20, "title_pulse", {"which": "sub"}),
        (102.30, "title_off", {}),
        (179.35, "recap", {}),
        (179.50, "recap_row", {"which": "sub"}),
        (183.50, "recap_text", {"which": "sub"}),
        (185.25, "okay", {}),
        (186.10, "recap_off", {}),
    ],
    "add": [
        (89.95, "title_on", {"topics": ["add"]}),
        (95.85, "title_pulse", {"which": "add"}),
        (100.10, "title_pulse", {"which": "add"}),
        (100.84, "title_off", {}),
        (174.00, "recap", {}),
        (175.20, "recap_row", {"which": "add"}),
        (177.10, "recap_text", {"which": "add"}),
        (185.25, "okay", {}),
        (186.10, "recap_off", {}),
    ],
}

# ---------------------------------------------------------------- sound cues (source time, file, dB)
PENCIL, SCRATCH = f"{WORK}/sfx_pencil.wav", f"{WORK}/sfx_scratch.wav"
SND = [
    (102.40, f"{ANIME}/Funny Whoosh.mp3", -22),
    (107.00, f"{MH}/Pop/Hollow Pop 02.wav", -17),
    (109.45, f"{MH}/Pop/Hollow Pop 04.wav", -17),
    (122.80, f"{ANIME}/Cartoony Point.mp3", -22),
    (123.75, SCRATCH, -14),
    (134.35, f"{SFX}/ding.mp3", -18),
    (135.85, f"{MH}/Rewards/Classic Game Reward 01.wav", -22),
    (139.55, f"{ANIME}/Funny Whoosh.mp3", -22),
    (145.35, f"{MH}/Pop/Hollow Pop 02.wav", -17),
    (148.35, f"{MH}/Pop/Hollow Pop 04.wav", -17),
    (150.20, f"{ANIME}/Comical Question Mark.mp3", -21),
    (162.20, f"{ANIME}/Awkward Pause.mp3", -25),
    (164.80, f"{MH}/Swoosh/Swoosh 01 - 02.wav", -22),
    (169.90, f"{SFX}/ding.mp3", -18),
    (170.25, f"{MH}/Rewards/Classic Game Reward 02.wav", -22),
    (185.25, f"{ANIME}/Cute Appearance 1.mp3", -22),
    (190.60, f"{ANIME}/Done Bell.mp3", -20),
]
SND += {
    "sub": [(95.00, f"{MH}/Pop/Small Pop 03.wav", -18), (179.35, f"{ANIME}/Funny Whoosh.mp3", -22),
            (179.50, f"{MH}/Pop/Small Pop 05.wav", -18)],
    "add": [(95.85, f"{MH}/Pop/Small Pop 05.wav", -18), (174.00, f"{ANIME}/Funny Whoosh.mp3", -22),
            (175.20, f"{MH}/Pop/Small Pop 03.wav", -18)],
}[V]
for i in range(4):
    SND.append((115.25 + i * 0.28, PENCIL, -16))
for i in range(5):
    SND.append((153.90 + i * 0.22, PENCIL, -16))
for i in range(2):
    SND.append((156.05 + i * 0.26, PENCIL, -16))
for i in range(3):
    SND.append((128.80 + i * 0.32, f"{MH}/Pop/Small Pop 0{i + 1}.wav", -20))
for i in range(7):
    SND.append((165.90 + i * 0.24, f"{MH}/Pop/Small Pop 0{i + 1}.wav", -20))




def kept(t, slack=0.01):
    return any(a - slack <= t <= b + slack for a, b in KEEP)


GFX = sorted([g for g in GFX if kept(g[0])] + GFX_V[V], key=lambda g: g[0])
SND = [x for x in SND if kept(x[0])]
SUBS = [x for x in SUBS if kept(x[0]) and kept(min(x[1], x[0] + 0.3))]


# ---------------------------------------------------------------- timeline maths
def segments():
    """Each kept stretch snapped to whole output frames, so picture, sound and graphics share one clock."""
    out, t = [], 0
    for a, b in KEEP:
        n = round((b - a) * FPS)
        out.append({"a": a, "b": a + n / FPS, "n": n, "at": t})
        t += n
    return out


def to_out(src, snap="in"):
    """Source second -> output second. A time inside a cut gap moves to the next kept stretch ('in')."""
    segs = segments()
    for s in segs:
        if s["a"] - 0.001 <= src <= s["b"] + 0.001:
            return s["at"] / FPS + (src - s["a"])
        if src < s["a"]:
            return s["at"] / FPS
    return segs[-1]["at"] / FPS + segs[-1]["n"] / FPS


def total_frames():
    s = segments()[-1]
    return s["at"] + s["n"]


def run(*cmd):
    subprocess.run([str(c) for c in cmd], check=True)


# ---------------------------------------------------------------- steps
def plan():
    subs = []
    for a, b, text, style in SUBS:
        oa, ob = to_out(a), to_out(b)
        if ob - oa < 0.3:
            ob = oa + 0.6
        subs.append({"a": round(oa, 3), "b": round(ob, 3), "text": text, "style": style})
    for i in range(len(subs) - 1):  # never two lines on screen at once
        subs[i]["b"] = min(subs[i]["b"], subs[i + 1]["a"] - 0.02)
    gfx = [{"t": round(to_out(t), 3), "kind": k, **p} for t, k, p in GFX]
    cuts = [round(s["at"] / FPS, 3) for s in segments()[1:]]
    data = {"frames": total_frames(), "fps": FPS, "subs": subs, "gfx": gfx, "cuts": cuts}
    with open(f"remotion/src/maths_{V}.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print(f"plan {V}:", total_frames(), "frames,", round(total_frames() / FPS, 2), "s,", len(subs), "subs,", len(gfx), "cues")


def video():
    os.makedirs(WORK, exist_ok=True)
    parts = []
    for i, s in enumerate(segments()):
        p = f"{WORK}/seg_{V}{i:02d}.mp4"
        # 2 s of run-up before the seek point, then an exact trim, so the first frame is right
        pre = max(0.0, s["a"] - 2)
        run("ffmpeg", "-v", "error", "-y", "-ss", f"{pre:.3f}", "-i", RAW, "-map", "0:v:0",
            "-vf", f"{HDR},fps={FPS},trim=start={s['a'] - pre:.4f},setpts=PTS-STARTPTS",
            "-frames:v", s["n"], "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-pix_fmt", "yuv420p",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-an", p)
        parts.append(p)
        print("segment", i, s["n"], "frames")
    with open(f"{WORK}/segs_{V}.txt", "w") as f:
        f.writelines(f"file '{os.path.basename(p)}'\n" for p in parts)
    run("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{WORK}/segs_{V}.txt", "-c", "copy", f"{WORK}/base_{V}.mp4")
    for p in parts:
        os.remove(p)
    print("video ->", f"{WORK}/base_{V}.mp4")


def make_sfx():
    """Pencil tick and scribble-out, made from filtered noise (the library has neither)."""
    run("ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anoisesrc=color=pink:duration=0.16:amplitude=0.9:seed=3",
        "-af", "highpass=f=1800,lowpass=f=7000,afade=t=in:d=0.01,afade=t=out:st=0.06:d=0.1,aformat=channel_layouts=stereo",
        "-ar", "48000", PENCIL)
    run("ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anoisesrc=color=pink:duration=0.42:amplitude=0.9:seed=7",
        "-af", "highpass=f=1200,lowpass=f=6000,tremolo=f=14:d=0.85,afade=t=in:d=0.02,afade=t=out:st=0.3:d=0.12,"
               "aformat=channel_layouts=stereo", "-ar", "48000", SCRATCH)


def audio():
    make_sfx()
    segs = segments()
    total = total_frames() / FPS
    # 1) voice: the cleaned track cut on the same frame grid, 12 ms fades at every join so cuts don't click
    chains, labels = [], []
    for i, s in enumerate(segs):
        d = s["n"] / FPS
        chains.append(f"[0:a]atrim=start={s['a']:.4f}:duration={d:.4f},asetpts=PTS-STARTPTS,"
                      f"afade=t=in:d=0.012,afade=t=out:st={d - 0.012:.4f}:d=0.012[v{i}]")
        labels.append(f"[v{i}]")
    chains.append("".join(labels) + f"concat=n={len(segs)}:v=0:a=1,aformat=sample_rates=48000:channel_layouts=stereo[voice]")
    run("ffmpeg", "-v", "error", "-y", "-i", VOICE, "-filter_complex", ";".join(chains), "-map", "[voice]",
        "-c:a", "pcm_s24le", f"{WORK}/voice_cut_{V}.wav")
    # 2) music bed under the voice, ducked by the voice, plus every sound cue
    ins = ["-i", f"{WORK}/voice_cut_{V}.wav", "-stream_loop", "-1", "-i", MUSIC]
    graph = [f"[1:a]atrim=duration={total:.3f},volume=-21dB,afade=t=in:d=0.8,afade=t=out:st={total - 1.6:.3f}:d=1.6,"
             f"aformat=sample_rates=48000:channel_layouts=stereo[mus]",
             "[0:a]asplit=2[vo][key]",
             "[mus][key]sidechaincompress=threshold=0.05:ratio=3:attack=40:release=400:makeup=1[bed]"]
    mix = ["[vo]", "[bed]"]
    k = 2
    for t, path, gain in sorted(SND):
        o = to_out(t)
        if o < 1.0:  # no sound effects on the very first second
            continue
        ins += ["-i", path]
        ms = int(o * 1000)
        graph.append(f"[{k}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={gain}dB,adelay={ms}|{ms}[s{k}]")
        mix.append(f"[s{k}]")
        k += 1
    graph.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first,atrim=duration={total:.3f}[mix]")
    run("ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(graph), "-map", "[mix]", "-c:a", "pcm_s24le",
        f"{WORK}/mix_raw_{V}.wav")
    # 3) two-pass loudness to -14 LUFS, true peak -1
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", f"{WORK}/mix_raw_{V}.wav", "-af",
                          "loudnorm=I=-14:TP=-1.2:LRA=11:print_format=json", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    m = json.loads(err[err.rindex("{"):err.rindex("}") + 1])
    run("ffmpeg", "-v", "error", "-y", "-i", f"{WORK}/mix_raw_{V}.wav", "-af",
        f"loudnorm=I=-14:TP=-1.2:LRA=11:linear=true:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
        f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']},aresample=48000",
        "-c:a", "pcm_s24le", f"{WORK}/mix_{V}.wav")
    print("audio ->", f"{WORK}/mix_{V}.wav", "(measured", m["input_i"], "LUFS before levelling)")


def final():
    os.makedirs(OUT_DIR, exist_ok=True)
    dest = f"{OUT_DIR}/{NAME}-{TAG}.mp4"
    n = total_frames()
    run("ffmpeg", "-v", "error", "-y", "-i", f"{WORK}/base_{V}.mp4",
        "-framerate", FPS, "-start_number", 0, "-i", f"{WORK}/gfx_{V}/element-%04d.png", "-i", f"{WORK}/mix_{V}.wav",
        "-filter_complex", "[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v]",
        "-map", "[v]", "-map", "2:a", "-frames:v", n, "-c:v", "libx264", "-crf", "16", "-preset", "medium",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
        "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", dest)
    print("final ->", dest)


if __name__ == "__main__":
    {"plan": plan, "video": video, "audio": audio, "final": final}[sys.argv[1]]()
