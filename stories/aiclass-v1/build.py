"""AI Class Reel: a little girl explains how to make an AI photo in ChatGPT (1_raw/video002.mp4, 576x1024, ~30 fps VFR).

Run from the AI Video Editor folder, in order:
    python stories/aiclass-v1/build.py plan     # cut, angles, subtitles, graphic cues -> remotion/src/aiclass.json
    python stories/aiclass-v1/build.py video    # angle-switched picture, 1080x1920 30 fps -> work/base.mp4
    python stories/aiclass-v1/build.py audio    # cleaned voice + music + sound effects, -14 LUFS -> work/mix.wav
    (in remotion) npx remotion render <bundle> AiClass ../stories/aiclass-v1/work/gfx --sequence --image-format=png
    python stories/aiclass-v1/build.py final [tag]   # -> 4_previews/aiclass-v1/aiclass-<tag>.mp4

All times below are SOURCE seconds. Words: the user's pasted transcript, in English, word for word in meaning.
Timing: speech map of 3_subtitles/audio/video002_voice.wav + a pitch track (her voice is high, the man's low).
Faces: work/faces.json (Windows detector, 4 fps). Boxes under 120 px are the pillow pattern, not faces.
"""
import json
import os
import statistics
import subprocess
import sys

RAW = "1_raw/video002.mp4"
WORK = "stories/aiclass-v1/work"
VOICE = "3_subtitles/audio/video002_voice.wav"
OUT_DIR = "4_previews/aiclass-v1"
FPS = 30
SW, SH = 576, 1024          # source size
W, H = 1080, 1920
SFX = "2_broll/library/sound_effects"
ANIME = f"{SFX}/Sound Effects/Anime SFX"
MH = f"{SFX}/Sound Effects/Mister Horse Free SFX"
MUSIC = "2_broll/library/music_cc/Monkeys Spinning Monkeys.mp3"
TAG = sys.argv[2] if len(sys.argv) > 2 else "v1"

# ---------------------------------------------------------------- the cut
KEEP = [
    (0.30, 7.00),    # Man: look at me and tell me / First, ChatGPT, plus button
    (8.65, 48.10),   # photos... my photo... WhatsApp-like button... red churidar... cube... 100, photo comes
    (48.80, 53.30),  # Man: what photo comes? / red churidar, the same way
    (54.40, 57.15),  # That's all / Man: how does ChatGPT make it?
    (58.45, 62.40),  # (beat) How it makes it... I don't know!
]

# ---------------------------------------------------------------- angles: (source start, "wide"|"close", zoom from, zoom to)
# Every shot keeps her in frame. Close shots frame her face; wide shows the whole picture. Max zoom 1.2.
SHOTS = [
    (0.30, "wide", 1.00, 1.03),
    (3.10, "close", 1.18, 1.18),
    (8.65, "wide", 1.00, 1.06),
    (14.50, "close", 1.16, 1.16),
    (19.30, "wide", 1.00, 1.04),
    (26.00, "close", 1.15, 1.15),
    (30.65, "wide", 1.00, 1.00),
    (33.05, "close", 1.15, 1.15),
    (37.50, "wide", 1.00, 1.07),
    (42.60, "close", 1.14, 1.18),
    (48.80, "wide", 1.00, 1.00),
    (50.45, "close", 1.15, 1.15),
    (54.40, "wide", 1.00, 1.04),
    (58.45, "close", 1.12, 1.20),
]

# ---------------------------------------------------------------- subtitles (source a, b, text, style); **x** = key word
SUBS = [
    (0.45, 2.90, "Now look at me and tell me how it works.", "off"),
    (3.10, 5.55, "First, as soon as you go into **ChatGPT**...", ""),
    (5.85, 7.00, "there's a **plus button**, right?", ""),
    (8.75, 11.80, "Press it, and lots of **photos** come up.", ""),
    (12.55, 13.95, "Those photos...", ""),
    (14.55, 18.60, "when they come, if there's a **photo of me**...", ""),
    (19.30, 22.30, "take that one... and in it,", ""),
    (22.70, 25.60, "there's something like **WhatsApp**.", ""),
    (26.05, 30.60, "Ah, press that **button**... and...", ""),
    (30.70, 32.55, "Tell me, tell me.", "off"),
    (33.10, 37.20, "Press it and say, \"Wear a **red churidar** like this.\"", ""),
    (37.55, 41.55, "Then something like a **cube** comes.", ""),
    (42.65, 45.40, "Huh? Time keeps running on it here.", ""),
    (45.60, 48.05, "When it reaches **100**, the photo comes!", ""),
    (48.85, 50.35, "What photo comes?", "off"),
    (50.50, 53.25, "In that **red churidar**, the same way!", ""),
    (54.45, 55.25, "That's all.", ""),
    (55.70, 57.10, "How does ChatGPT make it?", "off"),
    (59.15, 62.20, "How it makes it... **I don't know!**", ""),
]

# ---------------------------------------------------------------- graphic cues (source time, kind, params)
GFX = [
    (0.35, "title", {}),
    # the man is "the student": labels on their clothes in the opening wide shot, then a note on his shirt
    (0.55, "label", {"text": "TEACHER", "x": 870, "y": 1335, "bg": "pink", "dur": 2.45, "tilt": 4}),
    (0.85, "label", {"text": "STUDENT", "x": 250, "y": 1240, "bg": "lav", "dur": 2.15, "tilt": -4}),
    (10.20, "label", {"text": "STUDENT\nIS LEARNING...", "x": 215, "y": 1210, "bg": "yellow", "dur": 3.6, "size": 40, "tilt": -3}),
    (4.30, "step", {"n": 1, "title": "Open ChatGPT", "icon": "plus"}),
    (6.20, "press", {}),
    (9.00, "step", {"n": 2, "title": "Pick your photo", "icon": "grid"}),
    (16.40, "pick", {}),
    (22.90, "step", {"n": 3, "title": "Tap the button", "icon": "send"}),
    (23.40, "sticker", {"text": "LIKE WHATSAPP!", "dur": 2.2}),
    (26.60, "press", {}),
    (33.30, "step", {"n": 4, "title": "Say what you want", "icon": "chat", "type": "Wear a red churidar like this"}),
    (38.40, "step", {"n": 5, "title": "Wait for the cube", "icon": "cube"}),
    (43.20, "count", {"to": 100, "end": 46.60}),
    (47.00, "result", {}),
    (51.00, "pulse", {}),
    (54.45, "sticker", {"text": "THAT'S ALL!", "dur": 1.2}),
    (55.80, "question", {}),
    (59.90, "dontknow", {}),
]

# ---------------------------------------------------------------- sound cues (source time, file, dB)
TYPE = f"{WORK}/sfx_type.wav"
RISE = f"{WORK}/sfx_rise.wav"
SND = [
    (0.55, f"{MH}/Pop/Small Pop 03.wav", -20),
    (0.85, f"{MH}/Pop/Small Pop 05.wav", -20),
    (10.20, f"{ANIME}/Cartoon Tickle Sound Effect.mp3", -26),
    (4.30, f"{MH}/Pop/Hollow Pop 02.wav", -18),
    (6.20, f"{MH}/Pop/Small Pop 03.wav", -16),
    (9.00, f"{ANIME}/Cute Appearance 1.mp3", -22),
    (16.40, f"{MH}/Pop/Echoing Pop 02.wav", -18),
    (22.90, f"{MH}/Pop/Hollow Pop 04.wav", -18),
    (23.40, f"{ANIME}/Cartoony Point.mp3", -22),
    (26.60, f"{MH}/Pop/Small Pop 05.wav", -16),
    (33.30, f"{MH}/Pop/Hollow Pop 02.wav", -18),
    (33.80, TYPE, -20),
    (38.40, f"{ANIME}/Dream Bubble.mp3", -22),
    (43.20, RISE, -24),
    (46.60, f"{SFX}/ding.mp3", -17),
    (47.00, f"{MH}/Rewards/Classic Game Reward 01.wav", -21),
    (47.60, f"{ANIME}/Epic Twinkle.mp3", -22),
    (54.45, f"{MH}/Pop/Small Pop 02.wav", -18),
    (55.80, f"{ANIME}/Comical Question Mark.mp3", -22),
    (59.90, f"{ANIME}/Awkward Spring Pluck.mp3", -18),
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
    """Median face centre/size of the girl over [a, b] in source pixels. Before 23.5 s she is the right-hand face."""
    rows = json.load(open(f"{WORK}/faces.json"))
    pts = []
    for r in rows:
        if not (a <= r["t"] <= b):
            continue
        faces = [f for f in r["faces"] if f[2] >= 120]
        if r["t"] < 23.5:
            faces = [f for f in faces if f[0] + f[2] / 2 > 250]
        if faces:
            f = max(faces, key=lambda f: f[2])
            pts.append((f[0] + f[2] / 2, f[1] + f[3] / 2, f[2]))
    if not pts:
        return (300, 450, 360)
    return tuple(statistics.median(p[i] for p in pts) for i in range(3))


def run(*cmd):
    subprocess.run([str(c) for c in cmd], check=True)


def shot_centre(s):
    """Crop centre in source px for a shot (same rule as video())."""
    if s["angle"] == "wide":
        return SW / 2, SH / 2
    cx, cy, fw = girl_face(s["a"] - 0.3, s["a"] + s["n"] / FPS + 0.3)
    return cx, cy + 0.02 * SH


def man_track():
    """The man's face box over time (source px), 0-31 s: he is clipped by the left edge, so boxes start at x=0.
    Returns [(t, x, y, w, h)], smoothed. Before 23.4 s he is the left-hand face; 23.4-31 s only his edge shows."""
    rows = json.load(open(f"{WORK}/faces.json"))
    pts = []
    for r in rows:
        t = r["t"]
        if t > 31:
            break
        if t < 23.4:
            m = [f for f in r["faces"] if f[2] >= 80 and f[0] < 60]
        else:
            m = [f for f in r["faces"] if f[2] >= 80 and f[0] < 40 and f[1] < 300]
        if m:
            pts.append((t, *max(m, key=lambda f: f[3])))
    sm = []
    for i in range(len(pts)):
        win = pts[max(0, i - 1):i + 2]
        sm.append((pts[i][0], *[sum(p[k] for p in win) / len(win) for k in range(1, 5)]))
    return sm


def man_at(track, t):
    if not track or t < track[0][0] - 0.3 or t > track[-1][0] + 0.3:
        return None
    for (t0, *b0), (t1, *b1) in zip(track, track[1:]):
        if t0 <= t <= t1:
            if t1 - t0 > 1.2:  # no detection for a while: don't guess
                return None
            k = (t - t0) / (t1 - t0)
            return [b0[i] + (b1[i] - b0[i]) * k for i in range(4)]
    return list(track[0][1:]) if t < track[0][0] else list(track[-1][1:])


def man_mask():
    """Per output frame: [frame, x, y, d] of the avatar disc (output px) covering his face, anchored to the box's
    right edge so it covers the part that runs off the frame and never reaches the girl."""
    track, out = man_track(), []
    U = 2
    for s in segments():
        ccx, ccy = shot_centre(s)
        for on in range(s["n"]):
            t = s["a"] + on / FPS
            box = man_at(track, t)
            if box is None:
                continue
            x, y, w, h = box
            d = min(1.3 * max(w, h), 2.0 * w)
            cx, cy = x + w - d / 2 + 0.06 * d, y + h / 2
            z = s["z0"] + (s["z1"] - s["z0"]) * on / max(1, s["n"] - 1)
            vw, vh = SW * U / z, SH * U / z
            x0 = max(0, min(SW * U - vw, ccx * U - vw / 2))
            y0 = max(0, min(SH * U - vh, ccy * U - vh / 2))
            k = W / vw
            ox, oy, od = (cx * U - x0) * k, (cy * U - y0) * k, d * U * k
            if ox + od / 2 < 0 or oy + od / 2 < 0 or oy - od / 2 > H:
                continue
            out.append([s["at"] + on, round(ox), round(oy), round(od)])
    return out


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
    data = {"frames": total_frames(), "fps": FPS, "subs": subs, "gfx": gfx, "man": man_mask(),
            "cuts": [round(s["at"] / FPS, 3) for s in segments()[1:]]}
    with open("remotion/src/aiclass.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print("plan:", total_frames(), "frames,", round(total_frames() / FPS, 2), "s,", len(subs), "subs,", len(gfx), "cues,",
          len(segments()), "shots")


def video():
    parts = []
    for i, s in enumerate(segments()):
        b = s["a"] + s["n"] / FPS
        cx, cy, fw = girl_face(s["a"] - 0.3, b + 0.3)
        ccx, ccy = shot_centre(s)  # wide = frame centre; close = her face, a little above the middle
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


def make_sfx():
    # soft keyboard taps for the typed prompt, and a rising tone for the 0 -> 100 counter
    run("ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anoisesrc=color=white:duration=2.6:amplitude=0.7:seed=5",
        "-af", "highpass=f=2500,lowpass=f=8000,apulsator=hz=9:amount=1:mode=square,volume=0.8,afade=t=out:st=2.3:d=0.3,"
               "aformat=channel_layouts=stereo", "-ar", "48000", TYPE)
    run("ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "aevalsrc='0.35*sin(2*PI*(300*t+260*t*t))':d=3.4:s=48000",
        "-af", "afade=t=in:d=0.2,afade=t=out:st=3.1:d=0.3,aformat=channel_layouts=stereo", "-ar", "48000", RISE)


def audio():
    make_sfx()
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
    dest = f"{OUT_DIR}/aiclass-{TAG}.mp4"
    run("ffmpeg", "-v", "error", "-y", "-i", f"{WORK}/base.mp4",
        "-framerate", FPS, "-start_number", 0, "-i", f"{WORK}/gfx/element-%04d.png", "-i", f"{WORK}/mix.wav",
        "-filter_complex", "[0:v][1:v]overlay=0:0:format=auto,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv[v];[2:a]alimiter=limit=0.75:level=false:attack=2:release=60,aresample=48000[a]",
        "-map", "[v]", "-map", "[a]", "-frames:v", total_frames(), "-c:v", "libx264", "-crf", "16", "-preset", "medium",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
        "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", dest)
    print("final ->", dest)


if __name__ == "__main__":
    {"plan": plan, "video": video, "audio": audio, "final": final}[sys.argv[1]]()
