"""Voice pitch of the whole Yazhu take, to tell who is speaking: Durai (adult, ~90-170 Hz) or Yazhu (child, ~230-420 Hz).
Both clip mics are mixed into one track, so pitch is the reliable speaker cue.

~/.video-skill/Scripts/python.exe stories/yazhu-v1/pitch.py     -> work/pitch.npz (f0 per 10 ms, NaN where unvoiced)
"""
import subprocess

import librosa
import numpy as np

SR = 16000
AUD = "1_raw/VID20261205120735_audio.m4a"
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", AUD, "-ac", "1", "-ar", str(SR), "-af", "highpass=f=60,lowpass=f=1500", "-f", "f32le", "-"],
                     capture_output=True, check=True).stdout
x = np.frombuffer(raw, np.float32).copy()
hop = 160
f0 = librosa.yin(x, fmin=70, fmax=520, sr=SR, frame_length=1024, hop_length=hop, trough_threshold=0.1)
rms = librosa.feature.rms(y=x, frame_length=1024, hop_length=hop)[0]
n = min(len(f0), len(rms))
f0, rms = f0[:n], rms[:n]
db = 20 * np.log10(rms + 1e-9)
# yin always returns a value: keep it only where the frame is loud enough and the estimate is stable (voiced speech)
stable = np.abs(np.diff(np.log(f0), prepend=np.log(f0[0]))) < 0.06
voiced = (db > np.percentile(db, 30) + 8) & stable
f0 = np.where(voiced, f0, np.nan)
np.savez_compressed("stories/yazhu-v1/work/pitch.npz", f0=f0.astype(np.float32), db=db.astype(np.float32), hop=hop / SR)
print("frames", n, "voiced", int(voiced.sum()))
