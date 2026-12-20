"""Word times in short windows of the Yazhu take (to place bleeps exactly on private names).

~/.video-skill/Scripts/python.exe stories/yazhu-v1/words.py 26-40 103-120 ...
Prints each word with its start/end in take seconds (Tamil transcription, so names come out spelled oddly).
"""
import subprocess
import sys

import numpy as np
from faster_whisper import WhisperModel

SR = 16000
AUD = "1_raw/VID20261205120735_audio.m4a"
model = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4)
for win in sys.argv[1:]:
    a, b = map(float, win.split("-"))
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-t", str(b - a), "-i", AUD, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32)
    segs, _ = model.transcribe(x, language="ta", word_timestamps=True, vad_filter=False, beam_size=5)
    print(f"== {win}")
    for sg in segs:
        print("   " + "  ".join(f"{w.word.strip()}[{a + w.start:.2f}-{a + w.end:.2f}]" for w in sg.words))
