"""Same-Face Trick Reel: the little girl explains ChatGPT voice mode and how to keep the same face
(1_raw/video003.mp4, 576x1024, ~30 fps). Companion to stories/aiclass-v1 (video002), with a different look:
coquette "girl's diary" graphics in remotion/src/DiaryClass.tsx (composition SameFace).

Run from the AI Video Editor folder, in order:
    python stories/sameface-v1/build.py plan     # cut, angles, subtitles, cues -> remotion/src/sameface.json
    python stories/sameface-v1/build.py video    # angle-switched picture, 1080x1920 30 fps -> work/base.mp4
    python stories/sameface-v1/build.py audio    # cleaned voice + music + sound effects, -14 LUFS -> work/mix.wav
    (in remotion) npx remotion render <bundle> SameFace ../stories/sameface-v1/work/gfx --sequence --image-format=png
    python stories/sameface-v1/build.py final [tag]   # -> 4_previews/sameface-v1/sameface-<tag>.mp4

All times are SOURCE seconds. Words: the user's pasted transcript (Source 2), in English.
Timing: speech map of 3_subtitles/audio/video003_voice.wav + pitch track (her voice high, the man's low).
Faces: work/faces.json; she is mostly in profile, so most frames have no detection and the default centre is used.
"""
import json
import os
import statistics
import subprocess
import sys

RAW = "1_raw/video003.mp4"
WORK = "stories/sameface-v1/work"
VOICE = "3_subtitles/audio/video003_voice.wav"
OUT_DIR = "4_previews/sameface-v1"
FPS = 30
SW, SH = 576, 1024
W, H = 1080, 1920
SFX = "2_broll/library/sound_effects"
ANIME = f"{SFX}/Sound Effects/Anime SFX"
MH = f"{SFX}/Sound Effects/Mister Horse Free SFX"
MUSIC = "2_broll/library/music_cc/Merry Go.mp3"
TAG = sys.argv[2] if len(sys.argv) > 2 else "v1"

# ---------------------------------------------------------------- the cut
KEEP = [
    (0.35, 8.45),     # Man: what can we talk about? / Call button, press it and it talks / Man: what will it say?
    (9.55, 25.00),    # red colour, white colour, same way; talk anything, ask anything / Man: what did you ask last?
    (26.35, 39.75),   # only the face must stay the same / Man: as a prompt? / otherwise a different face
    (40.90, 56.25),   # Man: what kind? / someone else's face / guardrail / what else? / nothing else, that's all
]

# ---------------------------------------------------------------- angles (source start, wide|close, zoom from, to)
SHOTS = [
    (0.35, "wide", 1.00, 1.04),
    (5.70, "close", 1.15, 1.15),
    (9.55, "wide", 1.00, 1.05),
    (14.35, "close", 1.15, 1.15),
    (19.40, "wide", 1.04, 1.08),
    (23.40, "wide", 1.00, 1.00),
    (26.35, "close", 1.14, 1.18),
    (32.30, "wide", 1.00, 1.00),
    (33.75, "close", 1.16, 1.16),
    (37.90, "wide", 1.00, 1.06),
    (40.90, "close", 1.12, 1.12),
    (43.45, "wide", 1.00, 1.04),
    (46.30, "close", 1.15, 1.15),
    (48.90, "wide", 1.00, 1.05),
    (53.25, "close", 1.15, 1.20),
]

# ---------------------------------------------------------------- subtitles (source a, b, text, style); **x** = key word
SUBS = [
    (0.45, 1.40, "What all can we talk about?", "off"),
    (2.55, 5.30, "Like this, there's a button called **Call**, right...", ""),
    (5.70, 7.40, "Press it, and it starts **talking**.", ""),
    (7.55, 8.40, "What will it say?", "off"),
    (9.75, 11.75, "Now you give it something, right?", ""),
    (12.45, 14.05, "Like that, one in **red** colour,", ""),
    (14.35, 18.80, "in **white** colour... as you give it, it comes out the **same way**.", ""),
    (19.40, 22.95, "Huh? You can **talk about anything**, **ask anything**. Okay?", ""),
    (23.40, 24.70, "What did you ask last?", "off"),
    (26.55, 29.45, "Lastly, that face... **only the face**...", ""),
    (29.75, 31.55, "you have to say it must be the **same face**.", ""),
    (32.30, 33.45, "Mm, as a prompt?", "off"),
    (33.75, 36.05, "Yes, tell it to keep the **same face**.", ""),
    (36.40, 37.90, "Only then it shows the **same face**.", ""),
    (37.95, 39.60, "Otherwise, it shows a **different face**!", ""),
    (41.10, 42.40, "Different face means what kind?", "off"),
    (43.45, 45.95, "Different face means it shows **someone else's** face.", ""),
    (46.30, 48.25, "Oh, so we have to set a **guardrail**?", "off"),
    (48.30, 48.85, "Mm.", ""),
    (48.90, 52.05, "Say it must be the same face. What else should we say when prompting?", "off"),
    (53.25, 55.00, "**Nothing else.** Just tell it, it just does it.", ""),
    (55.05, 56.20, "That's all.", ""),
]

# ---------------------------------------------------------------- graphic cues (source time, kind, params)
GFX = [
    (0.40, "title", {}),
    (2.90, "call", {}),
    (3.40, "tap", {}),
    (6.00, "talk", {}),
    (9.80, "orb", {}),
    (12.60, "orb_red", {}),
    (14.60, "orb_white", {}),
    (17.20, "pulse", {}),
    (19.60, "anything", {}),
    (21.30, "ask", {}),
    (22.40, "sticker", {"text": "OKAY?", "dur": 1.2}),
    (26.60, "tip", {"quote": "Keep the SAME FACE"}),
    (30.40, "highlight", {}),
    (32.45, "stamp", {"text": "PROMPT"}),
    (34.10, "pulse", {}),
    (36.45, "compare", {}),
    (38.25, "other", {}),
    (44.20, "shake", {}),
    (44.60, "sticker", {"text": "NOT ME!", "dur": 1.6}),
    (46.50, "guard", {}),
    (47.40, "stamp", {"text": "GUARDRAIL"}),
    (48.35, "sticker", {"text": "SHE KNOWS!", "dur": 1.8}),
    (53.30, "recipe", {}),
    (53.60, "item", {"n": 0}),
    (54.05, "item", {"n": 1}),
    (54.50, "item", {"n": 2}),
    (55.10, "bye", {}),
]

# ---------------------------------------------------------------- sound cues (source time, file, dB)
SND = [
    (2.90, f"{MH}/Pop/Hollow Pop 02.wav", -18),
    (3.40, f"{MH}/Pop/Small Pop 03.wav", -16),
    (6.00, f"{ANIME}/Cute Appearance 1.mp3", -22),
    (9.80, f"{ANIME}/Dream Bubble.mp3", -23),
    (12.60, f"{MH}/Pop/Small Pop 04.wav", -18),
    (14.60, f"{MH}/Pop/Small Pop 06.wav", -18),
    (19.60, f"{MH}/Pop/Echoing Pop 02.wav", -19),
    (21.30, f"{MH}/Pop/Echoing Pop 03.wav", -19),
    (22.40, f"{MH}/Pop/Small Pop 02.wav", -18),
    (26.60, f"{ANIME}/Epic Twinkle.mp3", -22),
    (30.40, f"{ANIME}/Cartoony Point.mp3", -22),
    (32.45, f"{SFX}/Stamp Fail Sound Effect.mp3", -24),
    (36.45, f"{MH}/Pop/Hollow Pop 02.wav", -18),
    (38.25, f"{ANIME}/Comical Question Mark.mp3", -21),
    (44.20, f"{ANIME}/Awkward Spring Pluck.mp3", -20),
    (46.50, f"{MH}/Pop/Hollow Pop 04.wav", -19),
    (47.40, f"{SFX}/Stamp Fail Sound Effect.mp3", -22),
    (48.35, f"{MH}/Rewards/Classic Game Reward 01.wav", -22),
    (53.30, f"{ANIME}/Funny Whoosh.mp3", -23),
    (53.60, f"{MH}/Pop/Small Pop 01.wav", -18),
    (54.05, f"{MH}/Pop/Small Pop 03.wav", -18),
    (54.50, f"{MH}/Pop/Small Pop 05.wav", -18),
    (55.10, f"{ANIME}/Done Bell.mp3", -20),
]


# ---------------------------------------------------------------- timeline
def segments():
    """Shots on the output frame grid. Each shot: source start, frames, output start frame, angle."""
    out, t = [], 0
    for a, b in KEEP:
        n = round((b - a) * FPS)
        inner = sorted([s for s in SHOTS if a - 0.01 <= s[0] < b - 0.01], key=lambda s: s[0])
        cuts = [round((s[0] - a) * FPS) for s in inner] + [n]
        for k, s in enumerate(inner):
            f0, f1 = max(0, cuts[k]), cuts[k + 1]
            out.append({"a": a + f0 / FPS, "n": f1 - f0, "at": t + f0, "angle": s[1], "z0": s[2], "z1": s[3]})
        t += n
    return out


def total_frames():
    s = segments()[-1]
    return s["at"] + s["n"]


def to_out(src):
    segs = segments()
    for s in segs:
        b = s["a"] + s["n"] / FPS
        if s["a"] - 0.001 <= src <= b + 0.001:
            return s["at"] / FPS + (src - s["a"])
        if src < s["a"]:
            return s["at"] / FPS
    return total_frames() / FPS


def girl_face(a, b):
    """Median face centre/size over [a, b] in source pixels; she is mostly in profile, so fall back to her usual spot."""
    rows = json.load(open(f"{WORK}/faces.json"))
    pts = []
    for r in rows:
        if not (a <= r["t"] <= b):
            continue
        faces = [f for f in r["faces"] if f[2] >= 120]
        if faces:
            f = max(faces, key=lambda f: f[2])
            pts.append((f[0] + f[2] / 2, f[1] + f[3] / 2, f[2]))
    if not pts:
        return (270, 420, 390)
    return tuple(statistics.median(p[i] for p in pts) for i in range(3))


def run(*cmd):
    subprocess.run([str(c) for c in cmd], check=True)


# ---------------------------------------------------------------- steps
def plan():
    subs = []
    for a, b, text, style in SUBS:
        subs.append({"a": round(to_out(a), 3), "b": round(to_out(b), 3), "text": text, "style": style})
    for i in range(len(subs) - 1):
        subs[i]["b"] = min(subs[i]["b"], subs[i + 1]["a"] - 0.02)
    gfx = []
    for t, k, p in GFX:
        q = dict(p)
        if "end" in q:
            q["end"] = round(to_out(q["end"]), 3)
        gfx.append({"t": round(to_out(t), 3), "kind": k, **q})
    data = {"frames": total_frames(), "fps": FPS, "subs": subs, "gfx": gfx,
            "cuts": [round(s["at"] / FPS, 3) for s in segments()[1:]]}
    with open("remotion/src/sameface.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print("plan:", total_frames(), "frames,", round(total_frames() / FPS, 2), "s,", len(subs), "subs,", len(gfx), "cues,",
          len(segments()), "shots")


def video():
    parts = []
    for i, s in enumerate(segments()):
        b = s["a"] + s["n"] / FPS
        cx, cy, fw = girl_face(s["a"] - 0.3, b + 0.3)
        # crop centre in source px: wide = frame centre; close = her face, placed a little above the middle
        if s["angle"] == "wide":
            ccx, ccy = SW / 2, SH / 2
        else:
            ccx, ccy = cx, cy + 0.02 * SH
        U = 2  # work on a 2x lanczos upscale so slow zooms move in half-pixel steps
        n = s["n"]
        z = f"({s['z0']}+({s['z1']}-{s['z0']})*on/{max(1, n - 1)})"
        zp = (f"zoompan=z='{z}':x='max(0,min(iw-iw/zoom,{ccx * U:.1f}-iw/zoom/2))':"
              f"y='max(0,min(ih-ih/zoom,{ccy * U:.1f}-ih/zoom/2))':d=1:s={W}x{H}:fps={FPS}")
        pre = max(0.0, s["a"] - 2)
        p = f"{WORK}/shot{i:02d}.mp4"
        run("ffmpeg", "-v", "error", "-y", "-ss", f"{pre:.3f}", "-i", RAW, "-map", "0:v:0",
            "-vf", f"fps={FPS},trim=start={s['a'] - pre:.4f},setpts=PTS-STARTPTS,scale={SW * U}:{SH * U}:flags=lanczos,"
                   f"{zp},cas=strength=0.35,format=yuv420p",
            "-frames:v", n, "-c:v", "libx264", "-crf", "14", "-preset", "medium",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-an", p)
        parts.append(p)
        print("shot", i, s["angle"], n, "frames, face", [round(v) for v in (cx, cy, fw)])
    with open(f"{WORK}/shots.txt", "w") as f:
        f.writelines(f"file '{os.path.basename(p)}'\n" for p in parts)
    run("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{WORK}/shots.txt", "-c", "copy", f"{WORK}/base.mp4")
    for p in parts:
        os.remove(p)
    print("video ->", f"{WORK}/base.mp4")


def audio():
    segs = segments()
    total = total_frames() / FPS
    chains, labels = [], []
    # voice: one piece per KEEP stretch (shots inside a stretch are continuous), 12 ms fades at the joins
    k = 0
    for a, b in KEEP:
        n = round((b - a) * FPS)
        d = n / FPS
        chains.append(f"[0:a]atrim=start={a:.4f}:duration={d:.4f},asetpts=PTS-STARTPTS,"
                      f"afade=t=in:d=0.012,afade=t=out:st={d - 0.012:.4f}:d=0.012[v{k}]")
        labels.append(f"[v{k}]")
        k += 1
    chains.append("".join(labels) + f"concat=n={k}:v=0:a=1,aformat=sample_rates=48000:channel_layouts=stereo[voice]")
    run("ffmpeg", "-v", "error", "-y", "-i", VOICE, "-filter_complex", ";".join(chains), "-map", "[voice]",
        "-c:a", "pcm_s24le", f"{WORK}/voice_cut.wav")
    ins = ["-i", f"{WORK}/voice_cut.wav", "-stream_loop", "-1", "-i", MUSIC]
    graph = [f"[1:a]atrim=duration={total:.3f},volume=-22dB,afade=t=in:d=0.6,afade=t=out:st={total - 1.5:.3f}:d=1.5,"
             f"aformat=sample_rates=48000:channel_layouts=stereo[mus]",
             "[0:a]asplit=2[vo][key]",
             "[mus][key]sidechaincompress=threshold=0.05:ratio=3:attack=40:release=400:makeup=1[bed]"]
    mix = ["[vo]", "[bed]"]
    j = 2
    for t, path, gain in sorted(SND):
        o = to_out(t)
        if o < 1.0:
            continue
        ins += ["-i", path]
        ms = int(o * 1000)
        graph.append(f"[{j}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={gain}dB,adelay={ms}|{ms}[s{j}]")
        mix.append(f"[s{j}]")
        j += 1
    graph.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first,atrim=duration={total:.3f}[mix]")
    run("ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(graph), "-map", "[mix]", "-c:a", "pcm_s24le",
        f"{WORK}/mix_raw.wav")
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", f"{WORK}/mix_raw.wav", "-af",
                          "loudnorm=I=-14:TP=-1.2:LRA=11:print_format=json", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    m = json.loads(err[err.rindex("{"):err.rindex("}") + 1])
    run("ffmpeg", "-v", "error", "-y", "-i", f"{WORK}/mix_raw.wav", "-af",
        f"loudnorm=I=-14:TP=-1.2:LRA=11:linear=true:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
        f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']},aresample=48000",
        "-c:a", "pcm_s24le", f"{WORK}/mix.wav")
    print("audio ->", f"{WORK}/mix.wav")


def final():
    os.makedirs(OUT_DIR, exist_ok=True)
    dest = f"{OUT_DIR}/sameface-{TAG}.mp4"
    run("ffmpeg", "-v", "error", "-y", "-i", f"{WORK}/base.mp4",
        "-framerate", FPS, "-start_number", 0, "-i", f"{WORK}/gfx/element-%04d.png", "-i", f"{WORK}/mix.wav",
        "-filter_complex", "[0:v][1:v]overlay=0:0:format=auto,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv[v];[2:a]alimiter=limit=0.75:level=false:attack=2:release=60,aresample=48000[a]",
        "-map", "[v]", "-map", "[a]", "-frames:v", total_frames(), "-c:v", "libx264", "-crf", "16", "-preset", "medium",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
        "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", dest)
    print("final ->", dest)


if __name__ == "__main__":
    {"plan": plan, "video": video, "audio": audio, "final": final}[sys.argv[1]]()
