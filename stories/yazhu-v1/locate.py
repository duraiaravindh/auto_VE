"""Rough time anchors for the Yazhu kid podcast: Whisper 'small' translating to English, segment times only.
Used only to find where each chapter sits; subtitle text comes from the user's SRT.TXT."""
import json, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel
src, out = sys.argv[1], sys.argv[2]
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=8)
audio = np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",src,"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True,check=True).stdout,np.float32)
segs, info = m.transcribe(audio, language="ta", task="translate", vad_filter=True, beam_size=1)
res = []
with open(out, "w", encoding="utf-8") as f:
    for s in segs:
        res.append([round(s.start, 2), round(s.end, 2), s.text.strip()])
        f.write(f"{s.start:8.2f} {s.end:8.2f}  {s.text.strip()}\n"); f.flush()
