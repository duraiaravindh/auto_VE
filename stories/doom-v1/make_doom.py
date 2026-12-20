"""Doctor's appointment Reel (doom-v1, version 7): Durai under a hood books "the doctor's appointment the whole world
was waiting for" -> "naan sonna doctor" -> Doctor Doom (Avengers: Doomsday). Green Doom theme, ECG heart-monitor motif.

Uses the one take kept in 1_raw, VID20261216061459 (the user deleted the other two):
  25.3-27.1 evil laugh (cold open), 16.6-20.4 "romba naala wait panna doctor-oda appointment final-ah enakkum
  kidaichiruchu", 23.2-24.1 "naan sonna doctor", 6.0-8.4 silent hooded grin (ending). The face shows from ~29 s and the
  hand is at the hood at 3.5-5.5 s: neither is used.
Rules: the user's full face is never shown (hood down, mouth only); no take endings (hand to the phone).
Trailer shots (2_broll/doomsday.mp4, user-supplied): picture area only, no trailer audio, no actor faces.
Version 1 (one take, 18.4 s) is make_doom_v1.py.

  python stories/doom-v1/make_doom.py frames audio data
"""
import json, os, shutil, subprocess, sys
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
TAKES = {k: os.path.join(ROOT, "1_raw", f"VID20261216{k}.mp4") for k in ("061459",)}
TAKES["end"] = os.path.join(ROOT, "1_raw", "VID_20261215_182647_766_bsl.mp4")   # 3.9 s hooded grin, head rises (mirrored like the takes)
TRAILER = os.path.join(ROOT, "2_broll", "doomsday.mp4")
VERT = os.path.join(ROOT, "2_broll", "DOOM.mp4")   # user-supplied vertical Doom teaser (720x1280, 23.976 fps): full screen, no audio, no end logos
SEQ = os.path.join(ROOT, "remotion", "public", "seq", "doom")
WORK = os.path.join(os.path.dirname(__file__), "work")
SFX = os.path.join(ROOT, "2_broll", "library", "sound_effects", "Sound Effects")
MUSIC = os.path.join(ROOT, "2_broll", "library", "music_cc", "Five Armies.mp3")
FPS = 30
PIC = "crop=1280:532:0:94"    # trailer picture without letterbox (logo, date line, copyright strip)
MUSIC_AT = 7.96               # music second at output 0: its big entrance (14.26) lands on the montage (6.30)

# output segments (seconds). durai: take + raw start; broll: trailer src (+src_end for slow motion), square crop at x
SEGS = [
    dict(kind="durai", start=0.00, end=2.00, take="061459", raw=25.20, z0=1.10, z1=1.14, voice=True),   # evil laugh
    dict(kind="durai", start=2.00, end=6.30, take="061459", raw=16.40, z0=1.00, z1=1.07, voice=True),   # main line
    # after line 1 Doom is seen only from behind or headless (no mask); the face is saved for after line 2.
    # vid="vert": full-screen shot from the vertical teaser; otherwise a square panel from the 16:9 trailer
    dict(kind="broll", start=6.30, end=7.40, src=2.42, vid="vert", label=""),            # legs walking out of the fog
    dict(kind="broll", start=7.40, end=8.44, src=119.55, x=324, label=""),              # throne hall from behind
    dict(kind="broll", start=8.44, end=9.46, src=4.78, vid="vert", label=""),        # cloak + gauntlet, no head
    dict(kind="broll", start=9.46, end=11.02, src=109.55, x=380, label="", ramp=[0.9, 0.35]),  # back to camera, slow-mo
    dict(kind="broll", start=11.02, end=11.62, src=9.75, vid="vert", label=""),                    # boot steps down
    dict(kind="durai", start=11.62, end=13.12, take="061459", raw=22.90, z0=1.16, z1=1.18, voice=True), # naan sonna doctor
    dict(kind="broll", start=13.12, end=14.42, src=12.35, vid="vert", label="", push=True),        # he walks out of the fog: mask
    dict(kind="reveal", start=14.42, end=15.82, src=15.27, vid="vert"),                           # chest emblem, then the mask (15.62): DR. DOOM
    dict(kind="durai", start=15.82, end=19.72, take="end", raw=0.00, z0=1.00, z1=1.06, voice=False, glow=True),
]
FRAMES = round(SEGS[-1]["end"] * FPS)
SUBS = [  # the user's English from the transcript (Audio 1), timed to the speech
    dict(start=2.15, end=4.20, text="The doctor's appointment that I've been waiting for a long time..."),
    dict(start=4.20, end=6.30, text="...has finally been confirmed for me too."),
    dict(start=11.85, end=13.12, text="The doctor I mentioned."),
]
SPEECH = [(2.2, 6.05), (11.9, 12.85)]   # music ducks here
def _racing(t0=6.78, t1=11.55, i0=0.78, k=0.9, lo=0.3):
    out, t, i = [], t0, i0
    while t < t1:
        out.append(round(t, 3))
        t, i = t + i, max(lo, i * k)
    return out
# monitor beeps = drawn ECG spikes: calm under the line, racing through the montage (75 -> ~190 BPM), silence on
# "naan sonna doctor", a last two beats under the end card, then the flatline
ECG_BEEPS = [0.30, 1.25, 2.20, 3.15, 4.10, 5.05, 5.98, 6.10] + _racing() + [16.00, 16.80, 17.55, 18.25]
EYES = 16.32                  # Doom-green light ignites over Durai's eyes as his head comes up (burned into the frames)
FLATLINE = 18.90
ARRIVAL = dict(start=6.30, flip=12.72, end=13.12)   # "DOCTOR ARRIVING ..." over the Doom shots, flips to "HAS ARRIVED"


def run(cmd):
    subprocess.run(cmd, check=True)


def frames():
    tmp = os.path.join(WORK, "frames")
    shutil.rmtree(tmp, ignore_errors=True)
    shutil.rmtree(SEQ, ignore_errors=True)
    os.makedirs(SEQ)
    for i, s in enumerate(SEGS):
        a, b = round(s["start"] * FPS), round(s["end"] * FPS)
        n = b - a
        d = os.path.join(tmp, f"s{i}")
        os.makedirs(d)
        slow = (s["kind"] == "reveal" and "vid" not in s) or "ramp" in s
        if s.get("vid") == "vert":
            # full screen; 23.976 -> 30 fps by time (no slow motion: it would repeat frames)
            run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s['src']:.3f}", "-i", VERT, "-vf",
                 "fps=30,scale=1080:1920:flags=lanczos,unsharp=5:5:0.6", "-frames:v", str(n), "-q:v", "2", os.path.join(d, "%05d.jpg")])
        elif s["kind"] == "durai":
            # OnePlus bunched DTS -> ignore DTS; real PTS are a steady 29.67 fps, so fps=30 converts by time (lip sync
            # stays exact). Mirrored camera -> hflip.
            run(["ffmpeg", "-v", "error", "-y", "-fflags", "+igndts", "-ss", f"{s['raw']:.3f}", "-i", TAKES[s["take"]], "-vf",
                 ("fps=30," + ("hflip," if s.get("flip", True) else "") + "scale=1080:1920:flags=lanczos"), "-frames:v", str(n), "-q:v", "2", os.path.join(d, "%05d.jpg")])
        else:
            if "ramp" in s:   # speed ramps from ramp[0] to ramp[1] (source is 60 fps)
                sp = np.linspace(s["ramp"][0], s["ramp"][1], n)
                ts = np.concatenate([[0], np.cumsum(sp[:-1])]) / FPS
                dur = ts[-1] + 0.05
            else:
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
            if "ramp" in s:
                j = min(len(got) - 1, int(round(ts[k] * 60)))
            else:
                j = min(len(got) - 1, int(k * len(got) / n)) if slow else min(len(got) - 1, k)
            shutil.copy(os.path.join(d, got[j]), os.path.join(SEQ, f"{a + k + 1:05d}.jpg"))
    shutil.rmtree(tmp, ignore_errors=True)
    glow()
    print("frames", len(os.listdir(SEQ)), "of", FRAMES)


def lufs(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(r.split("Integrated loudness:")[1].split("I:")[1].split("LUFS")[0])


def decode(path, t0=None, dur=None):
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", f"{t0:.3f}"] if t0 is not None else []) + (["-t", f"{dur:.3f}"] if dur else []) + \
          ["-i", path, "-ac", "2", "-ar", "48000", "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).reshape(-1, 2).copy()


def write(path, x):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", "48000", "-ac", "2", "-i", "-", path],
                   input=np.ascontiguousarray(x, np.float32).tobytes(), check=True)


def tone(freq, dur, amp, fade=0.008):
    t = np.arange(int(dur * 48000)) / 48000
    y = amp * np.sin(2 * np.pi * freq * t)
    f = int(fade * 48000)
    y[:f] *= np.linspace(0, 1, f)
    y[-f:] *= np.linspace(1, 0, f)
    return np.stack([y, y], 1)


def place(buf, x, at):
    i0 = int(round(at * 48000))
    n = max(0, min(len(x), len(buf) - i0))
    buf[i0:i0 + n] += x[:n]


def audio():
    os.makedirs(WORK, exist_ok=True)
    dur = FRAMES / FPS
    N = int(round(dur * 48000))
    voice = np.zeros((N, 2), np.float32)
    # each voice piece levelled on its own (the takes were recorded at different levels), 15 ms edges
    p = os.path.join(WORK, "piece.wav")
    for s in SEGS:
        if s["kind"] != "durai" or not s["voice"]:
            continue
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s['raw']:.3f}", "-t", f"{s['end'] - s['start']:.3f}", "-i", TAKES[s["take"]],
             "-vn", "-ac", "2", "-ar", "48000", "-af", "highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120", p])
        x = decode(p) * 10 ** ((-14 - lufs(p)) / 20)
        e = int(0.015 * 48000)
        x[:e] *= np.linspace(0, 1, e)[:, None]
        x[-e:] *= np.linspace(1, 0, e)[:, None]
        place(voice, x, s["start"])
    # music: Five Armies (Kevin MacLeod, CC-BY); ducked 11 dB under speech, quieter under the cold open, fade at the end
    m = np.zeros((N, 2), np.float32)
    place(m, decode(MUSIC, MUSIC_AT, dur + 0.1), 0)
    probe = os.path.join(WORK, "music_probe.wav")
    write(probe, m)
    base = -18 - lufs(probe)

    def env(x):
        g = base
        for a, b in SPEECH:
            if a - 0.25 <= x <= b + 0.25:
                g = base - 11 * max(0, min(1, (x - (a - 0.25)) / 0.25, ((b + 0.25) - x) / 0.25))
        if x < 2.0:
            g -= 4
        if 11.66 <= x < 13.08:   # hush: the music falls away on "naan sonna doctor", then the boom
            g = base - 22 + 8 * max(0, (x - 12.7) / 0.38)
        if x > dur - 1.2:
            g -= 40 * (x - (dur - 1.2)) / 1.2
        return 10 ** (g / 20)
    ctl = np.arange(0, dur + 0.02, 0.01)
    m *= np.interp(np.arange(N) / 48000, ctl, [env(x) for x in ctl])[:, None].astype(np.float32)
    # sound effects: (output second, file, gain dB)
    fx = [
        (5.98, "Mister Horse Free SFX/Boom/Medium/Medium Cinematic Boom 03.wav", -4),   # CONFIRMED
        (7.10, "Whooshes/Slice Woosh.wav", -3), (8.14, "Whooshes/Slice Woosh.wav", -3),
        (9.16, "Whooshes/Slice Woosh.wav", -3), (10.72, "Whooshes/Slice Woosh.wav", -3),
        (11.37, "Whooshes/Transition Woosh.mp3", -6),                                    # back to Durai, punch-in
        (10.57, "Mister Horse Free SFX/Approach/Sci-fi Approach 01.wav", -16),          # rises into the match cut
        (13.10, "Mister Horse Free SFX/Boom/Medium/Medium Cinematic Boom 03.wav", -3),  # hood -> hood
        (14.73, "Mister Horse Free SFX/Boom/Medium/Medium Sci-fi Boom 01.wav", 0),      # DR. DOOM (on the mask)
        (16.55, "Mister Horse Free SFX/Boom/Soft/Soft Cinematic Boom 01.wav", -8),       # end card
        (EYES - 0.05, "Mister Horse Free SFX/Boom/Medium/Medium Sci-fi Boom 02.wav", -5), # eyes ignite
        (EYES - 0.35, "Whooshes/Slice Woosh.wav", -8),
    ]
    sfx = np.zeros((N, 2), np.float32)
    for at, f, gdb in fx:
        place(sfx, decode(os.path.join(SFX, f)) * 10 ** (gdb / 20), at)
    # ECG monitor (synthesised 1 kHz): heartbeat beeps, then the flatline under the end card
    for at in ECG_BEEPS:
        place(sfx, tone(1000, 0.08, 0.09 if 6.3 <= at < 11.62 else 0.05), at)
    place(sfx, tone(1000, dur - FLATLINE, 0.075, fade=0.25), FLATLINE)
    # hospital call chime (two soft notes) as the card flips to DOCTOR HAS ARRIVED
    place(sfx, tone(988, 0.16, 0.05, fade=0.03), ARRIVAL["flip"])
    place(sfx, tone(784, 0.24, 0.05, fade=0.05), ARRIVAL["flip"] + 0.15)
    pre = os.path.join(WORK, "pre.wav")
    write(pre, voice + m + sfx)
    g = -14 - lufs(pre)
    out = os.path.join(WORK, "doom_mix.wav")
    run(["ffmpeg", "-v", "error", "-y", "-i", pre, "-af", f"volume={g:.2f}dB,alimiter=limit=0.8:attack=2:release=60:level=false", "-ar", "48000", out])
    print("music base", round(base, 1), "final", round(lufs(out), 1))


def eye_track(paths):
    """Iris centres per frame with MediaPipe's face landmarker (local model). Frames without a face (head down) take
    the nearest found frame; then 5-frame smoothing so the light doesn't jitter."""
    import cv2, mediapipe as mp
    from mediapipe.tasks import python as mpt
    from mediapipe.tasks.python import vision
    opts = vision.FaceLandmarkerOptions(base_options=mpt.BaseOptions(model_asset_path=os.path.join(ROOT, "tools", "mediapipe", "face_landmarker.task")),
                                        running_mode=vision.RunningMode.VIDEO, num_faces=1)
    rows = []
    with vision.FaceLandmarker.create_from_options(opts) as lm:
        for i, pth in enumerate(paths):
            rgb = cv2.cvtColor(cv2.imread(pth), cv2.COLOR_BGR2RGB)
            res = lm.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb)), int(i * 1000 / 30))
            if not res.face_landmarks:
                rows.append(None)
                continue
            q = res.face_landmarks[0]
            pt = lambda k: [q[k].x * 1080, q[k].y * 1920]
            rows.append(pt(468) + pt(473))      # iris centres (image-left eye, image-right eye)
    ok = [i for i, r in enumerate(rows) if r is not None]
    print("eyes found in", len(ok), "of", len(rows), "frames")
    full = np.array([rows[min(ok, key=lambda j: abs(j - i))] for i in range(len(rows))], float)
    k = np.ones(5) / 5
    pad = np.pad(full, ((2, 2), (0, 0)), mode="edge")
    return np.stack([np.convolve(pad[:, c], k, "valid") for c in range(4)], 1)


def glow():
    """Doom light over Durai's eyes in the ending clip: the eye band falls into hood shadow, then each eye becomes a
    soft green light (hot core, green halo, wide bloom) that spills green onto the face and the hood rim. Built as
    light (blurred, additive), not drawn shapes; it ignites with a small overshoot and flickers like a flame."""
    import cv2
    s = next(x for x in SEGS if x.get("glow"))
    a, b = round(s["start"] * FPS), round(s["end"] * FPS)
    paths = [os.path.join(SEQ, f"{f + 1:05d}.jpg") for f in range(a, b)]
    tr = eye_track(paths)
    ign = round(EYES * FPS)
    rng = np.random.default_rng(7)
    yy, xx = np.mgrid[0:1920, 0:1080].astype(np.float32)
    for i, pth in enumerate(paths):
        f = a + i
        if f < ign - 2:
            continue
        t = f - ign
        lvl = float(np.interp(t, [-2, 0, 3, 7], [0, 0.35, 1.25, 1.0])) * (0.9 + 0.1 * rng.random())
        img = cv2.imread(pth).astype(np.float32) / 255
        lx, ly, rx, ry = tr[i]
        d = max(60.0, float(np.hypot(rx - lx, ry - ly)))
        ang = np.arctan2(ry - ly, rx - lx)
        cx, cy = (lx + rx) / 2, (ly + ry) / 2
        # 1) hood shadow over the eye band (real eyes disappear into darkness)
        u = (xx - cx) * np.cos(ang) + (yy - cy) * np.sin(ang)
        v = -(xx - cx) * np.sin(ang) + (yy - cy) * np.cos(ang)
        band = np.exp(-((u / (0.95 * d)) ** 4 + (v / (0.32 * d)) ** 4))
        img *= (1 - 0.8 * min(1, lvl) * band)[..., None]
        # 2) light: hot core + halo per eye, wide bloom around both
        light = np.zeros((1920, 1080), np.float32)
        for ex, ey in ((lx, ly), (rx, ry)):
            eu = (xx - ex) * np.cos(ang) + (yy - ey) * np.sin(ang)
            ev = -(xx - ex) * np.sin(ang) + (yy - ey) * np.cos(ang)
            r2 = (eu / (0.20 * d)) ** 2 + (ev / (0.075 * d)) ** 2
            light += 1.6 * np.exp(-r2) + 0.55 * np.exp(-r2 / 9)
        bloom = np.exp(-(((xx - cx) / (1.1 * d)) ** 2 + ((yy - cy - 0.15 * d) / (0.7 * d)) ** 2))
        light = light * lvl
        green = np.array([110, 255, 61], np.float32) / 255           # BGR of #3DFF6E
        hot = np.array([235, 255, 225], np.float32) / 255
        core = np.clip(light - 1.0, 0, 1)[..., None]
        add = light[..., None] * green + core * (hot - green)
        add += (0.22 * bloom * lvl)[..., None] * green
        # 3) spill: the face and hood rim around the eyes pick up green light
        lum = img.mean(2, keepdims=True)
        add += (0.55 * bloom * lvl)[..., None] * lum * green
        out = 1 - (1 - img) * (1 - np.clip(add, 0, 1))                 # screen
        cv2.imwrite(pth, np.clip(out * 255, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
    print("glow", b - ign, "frames")


def data():
    d = dict(frames=FRAMES, seq="doom", segs=SEGS, subs=SUBS, beeps=ECG_BEEPS, flatline=FLATLINE,
                          status=dict(start=0.0, confirm=5.98, end=6.30),
             arrival=ARRIVAL,
             reveal=dict(kicker=13.20, title=14.77, end=15.82, text="DR. DOOM"),
             shakes=[5.98, 13.12, 14.77],
             outro=dict(start=16.60, line1="THE DOCTOR", line2="WILL SEE YOU NOW.", small="AVENGERS: DOOMSDAY  ·  IN CINEMAS"))
    with open(os.path.join(ROOT, "remotion", "src", "doom.json"), "w", encoding="utf-8") as fh:
        json.dump(d, fh, indent=1)
    print("data ok", FRAMES, "frames")


if __name__ == "__main__":
    for step in sys.argv[1:] or ["frames", "audio", "data"]:
        {"frames": frames, "audio": audio, "data": data}[step]()
