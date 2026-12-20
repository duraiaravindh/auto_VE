"""Doctor's appointment Reel (doom-v1): Durai in a hood, "the doctor's appointment the whole world was waiting for...
the doctor I mentioned" -> Doctor Doom (Avengers: Doomsday). Green Doom theme.

Take: 1_raw/VID20261216061421.mp4 (best of three: cleanest hood, "ulagame" line, look-up grin at the end).
Its audio plays continuously from raw R0; trailer shots (2_broll/doomsday.mp4, user-supplied) cover the silent stretches.

  python stories/doom-v1/make_doom.py frames   -> remotion/public/seq/doom/%05d.jpg (1080x1920)
  python stories/doom-v1/make_doom.py audio    -> stories/doom-v1/work/doom_mix.wav
  python stories/doom-v1/make_doom.py data     -> remotion/src/doom.json
"""
import json, os, shutil, subprocess, sys
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RAW = os.path.join(ROOT, "1_raw", "VID20261216061421.mp4")
TRAILER = os.path.join(ROOT, "2_broll", "doomsday.mp4")
SEQ = os.path.join(ROOT, "remotion", "public", "seq", "doom")
WORK = os.path.join(os.path.dirname(__file__), "work")
SFX = os.path.join(ROOT, "2_broll", "library", "sound_effects", "Sound Effects")
MUSIC = os.path.join(ROOT, "2_broll", "library", "music_cc", "Five Armies.mp3")
FPS = 30
R0 = 9.2                      # raw second shown at output 0
FRAMES = 552                  # 18.4 s
EXTRACT = 562                 # take frames decoded from R0 (to raw 27.93)
PIC = "crop=1280:532:0:94"    # trailer picture without letterbox (logo, date line, copyright strip)

# output segments (seconds). durai = the take at raw R0+t (or from `raw` if given: silent footage, no lip sync); broll = trailer shot [src, src_end], square crop at x
SEGS = [
    dict(kind="durai", start=0.00, end=7.80, z0=1.00, z1=1.07),
    dict(kind="broll", start=7.80, end=8.88, src=127.47, x=374, label="THE CLINIC"),
    dict(kind="broll", start=8.88, end=10.10, src=120.65, x=374, label="THE CHAMBER"),
    dict(kind="broll", start=10.10, end=11.70, src=108.50, x=400, label="THE WAITING ROOM"),
    dict(kind="broll", start=11.70, end=12.42, src=133.20, x=274, label=""),
    dict(kind="durai", start=12.42, end=14.60, z0=1.12, z1=1.15),
    dict(kind="reveal", start=14.60, end=16.00, src=134.49, src_end=135.16, x=374),
    # ending: still under the hood (unused silent raw 18.7-21.1). The take's real ending (head lift, full face,
    # hand to the phone) is never shown: the user does not want their face visible.
    dict(kind="durai", start=16.00, end=FRAMES / FPS, raw=18.70, z0=1.04, z1=1.10),
]
SUBS = [  # user's English (transcript, take 3); timed to the speech in raw (12.0-14.6, 15.8-16.9, 22.8-23.7)
    dict(start=2.75, end=4.15, text="The doctor's appointment that the whole world"),
    dict(start=4.15, end=5.55, text="has been waiting for a long time..."),
    dict(start=6.55, end=7.80, text="...I got it too."),
    dict(start=13.55, end=14.60, text="The doctor I mentioned."),
]


def run(cmd):
    subprocess.run(cmd, check=True)


def frames():
    tmp = os.path.join(WORK, "frames")
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(os.path.join(tmp, "durai"))
    # the take: OnePlus bunched DTS -> ignore DTS; real PTS are a steady 29.67 fps, so fps=30 converts by time
    # (one repeated frame every ~3 s) and lip sync stays exact. Mirrored camera -> hflip.
    run(["ffmpeg", "-v", "error", "-y", "-fflags", "+igndts", "-ss", f"{R0:.3f}", "-i", RAW, "-vf",
         "fps=30,hflip,scale=1080:1920:flags=lanczos", "-frames:v", str(EXTRACT), "-q:v", "2",
         os.path.join(tmp, "durai", "%05d.jpg")])
    shutil.rmtree(SEQ, ignore_errors=True)
    os.makedirs(SEQ)
    for s in SEGS:
        if s["kind"] != "durai":
            continue
        a, b = round(s["start"] * FPS), round(s["end"] * FPS)
        off = round((s.get("raw", R0 + s["start"]) - R0) * FPS) - a
        for f in range(a, b):
            shutil.copy(os.path.join(tmp, "durai", f"{f + off + 1:05d}.jpg"), os.path.join(SEQ, f"{f + 1:05d}.jpg"))
    for i, s in enumerate(SEGS):
        if s["kind"] == "durai":
            continue
        a, b = round(s["start"] * FPS), round(s["end"] * FPS)
        n = b - a
        d = os.path.join(tmp, f"b{i}")
        os.makedirs(d)
        slow = s["kind"] == "reveal"
        dur = (s["src_end"] - s["src"]) if slow else n / FPS + 0.05
        # square 1080 panel over a blurred, green-tinted fill of the same shot
        fc = (f"[0:v]{PIC},{'' if slow else 'fps=30,'}split[a][b];"
              f"[a]scale=-2:1920:flags=bicubic,crop=1080:1920,boxblur=40:2,eq=brightness=-0.12,"
              f"colorchannelmixer=rr=0.55:gg=1.0:bb=0.6[bg];"
              f"[b]crop=532:532:{s['x']}:0,scale=1080:1080:flags=lanczos,unsharp=5:5:0.7[fg];[bg][fg]overlay=0:420")
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s['src']:.3f}", "-t", f"{dur:.3f}", "-i", TRAILER,
             "-filter_complex", fc, "-q:v", "2", os.path.join(d, "%05d.jpg")])
        got = sorted(os.listdir(d))
        for k in range(n):
            j = min(len(got) - 1, int(k * len(got) / n)) if slow else min(len(got) - 1, k)
            shutil.copy(os.path.join(d, got[j]), os.path.join(SEQ, f"{a + k + 1:05d}.jpg"))
    shutil.rmtree(tmp, ignore_errors=True)
    print("frames", len(os.listdir(SEQ)))


def lufs(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(r.split("Integrated loudness:")[1].split("I:")[1].split("LUFS")[0])


def audio():
    os.makedirs(WORK, exist_ok=True)
    dur = FRAMES / FPS
    voice = os.path.join(WORK, "voice.wav")
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{R0:.3f}", "-t", f"{dur:.3f}", "-i", RAW, "-vn", "-ac", "2", "-ar", "48000",
         "-af", "highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,afade=t=out:st=15.9:d=0.3", voice])
    vg = -14 - lufs(voice)
    # music: Five Armies (Kevin MacLeod, CC-BY) from 6.2 s so its big entrance (14 s) lands on the montage (7.8)
    mus = os.path.join(WORK, "music_raw.wav")
    run(["ffmpeg", "-v", "error", "-y", "-ss", "6.2", "-t", f"{dur:.3f}", "-i", MUSIC, "-ac", "2", "-ar", "48000", mus])
    ml = lufs(mus)
    base = -18 - ml   # music on its own at about -18 LUFS; ducked 11 dB under the voice
    duck = [(2.70, 5.60), (6.50, 7.45), (13.45, 14.55)]
    def env(t):
        g = base
        for a, b in duck:
            if a - 0.25 <= t <= b + 0.25:
                k = min(1, (t - (a - 0.25)) / 0.25, ((b + 0.25) - t) / 0.25)
                g = base - 11 * max(0, k)
        if t < 2.7:
            g -= 3
        if t > dur - 0.9:
            g -= 40 * (t - (dur - 0.9)) / 0.9
        return g
    m = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", mus, "-f", "f32le", "-"], capture_output=True).stdout, np.float32).reshape(-1, 2)
    t = np.arange(len(m)) / 48000
    gains = np.array([10 ** (env(x) / 20) for x in np.arange(0, dur + 0.02, 0.01)])
    g = np.interp(t, np.arange(len(gains)) * 0.01, gains)[:, None]
    musg = os.path.join(WORK, "music.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", "48000", "-ac", "2", "-i", "-", musg],
                   input=(m * g).astype(np.float32).tobytes(), check=True)
    # sound effects: (output second, file, gain dB)
    fx = [
        (7.42, "Mister Horse Free SFX/Boom/Medium/Medium Cinematic Boom 03.wav", -4),   # CONFIRMED
        (8.58, "Whooshes/Slice Woosh.wav", -2),
        (9.80, "Whooshes/Slice Woosh.wav", -2),
        (11.40, "Whooshes/Slice Woosh.wav", -2),
        (12.12, "Whooshes/Transition Woosh.mp3", -6),
        (12.05, "Mister Horse Free SFX/Approach/Sci-fi Approach 01.wav", -10),         # rises into the reveal
        (14.50, "Mister Horse Free SFX/Boom/Medium/Medium Sci-fi Boom 01.wav", 0),      # DR. DOOM
        (16.22, "Mister Horse Free SFX/Boom/Soft/Soft Cinematic Boom 01.wav", -6),       # end line
    ]
    ins = ["-i", voice, "-i", musg]
    for _, f, _ in fx:
        ins += ["-i", os.path.join(SFX, f)]
    fc = f"[0:a]volume={vg:.2f}dB[v];[1:a]anull[m];"
    for k, (t, _, g) in enumerate(fx):
        fc += f"[{k + 2}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={g}dB,adelay={int(t * 1000)}|{int(t * 1000)}[s{k}];"
    fc += "[v][m]" + "".join(f"[s{k}]" for k in range(len(fx))) + f"amix=inputs={len(fx) + 2}:normalize=0:duration=first,atrim=0:{dur:.3f}[mix]"
    pre = os.path.join(WORK, "pre.wav")
    run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", fc, "-map", "[mix]", pre])
    # final: -14 LUFS, true peak under -1.5
    g = -14 - lufs(pre)
    out = os.path.join(WORK, "doom_mix.wav")
    run(["ffmpeg", "-v", "error", "-y", "-i", pre, "-af", f"volume={g:.2f}dB,alimiter=limit=0.8:attack=2:release=60:level=false", "-ar", "48000", out])
    print("voice gain", round(vg, 1), "music base", round(base, 1), "final", round(lufs(out), 1))


def data():
    d = dict(frames=FRAMES, seq="doom", segs=SEGS, subs=SUBS,
             status=dict(start=0.35, confirm=7.47, end=7.80),
             reveal=dict(start=14.60, end=16.00, text="DR. DOOM"),
             outro=dict(start=16.30, line1="THE DOCTOR", line2="WILL SEE YOU NOW.", small="AVENGERS: DOOMSDAY  ·  IN CINEMAS"))
    with open(os.path.join(ROOT, "remotion", "src", "doom.json"), "w", encoding="utf-8") as fh:
        json.dump(d, fh, indent=1)
    print("data ok")


if __name__ == "__main__":
    for step in sys.argv[1:] or ["frames", "audio", "data"]:
        {"frames": frames, "audio": audio, "data": data}[step]()
