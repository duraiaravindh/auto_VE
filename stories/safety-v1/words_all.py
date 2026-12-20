"""Word-level times for the whole safety (Arun/Aravindh) take (Tamil transcription): the real speech times every subtitle and graphic is
anchored to (the translate pass in work/loc.txt has segment times that run 1-5 s early).

~/.video-skill/Scripts/python.exe stories/safety-v1/words_all.py
Writes work/words_all.json: [{"s", "e", "text", "words": [[s, e, word], ...]}, ...] and a readable work/words_all.txt.
"""
import json
import subprocess

import numpy as np
from faster_whisper import WhisperModel

SR = 16000
AUD = "3_subtitles/VID20261214222711_audio.mp3"
OFF = 58.0  # the first minute is a TV news clip playing on a phone: not used, not transcribed
raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(OFF), "-i", AUD, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
x = np.frombuffer(raw, np.float32)
model = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=8)
segs, _ = model.transcribe(x, language="ta", word_timestamps=True, vad_filter=True, vad_parameters={"min_silence_duration_ms": 300},
                           beam_size=1, condition_on_previous_text=False)
out = []
with open("stories/safety-v1/work/words_all.txt", "w", encoding="utf-8") as f:
    for sg in segs:
        ws = [[round(w.start + OFF, 2), round(w.end + OFF, 2), w.word.strip()] for w in sg.words]
        out.append({"s": round(sg.start + OFF, 2), "e": round(sg.end + OFF, 2), "text": sg.text.strip(), "words": ws})
        f.write(f"{sg.start + OFF:8.2f} {sg.end + OFF:8.2f}  " + "  ".join(f"{w[2]}[{w[0]:.2f}]" for w in ws) + "\n")
        f.flush()
json.dump(out, open("stories/safety-v1/work/words_all.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(len(out), "segments")
