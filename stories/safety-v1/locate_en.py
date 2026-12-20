"""Sentence times for the chosen blocks: Whisper translating to English (steadier than Tamil transcription here),
in windows around each block; matched by eye against the user's English lines.  -> work/locate_en.txt"""
import subprocess
import numpy as np
from faster_whisper import WhisperModel
SR = 16000
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", "3_subtitles/VID20261214222711_audio.mp3", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                                 capture_output=True, check=True).stdout, np.float32)
WIN = [("question", 84, 110), ("creative+why", 198, 265), ("forget", 333, 395), ("client", 385, 462), ("core", 455, 522),
       ("tomorrow", 578, 608), ("family", 652, 697), ("safety", 733, 787)]
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=8)
with open("stories/safety-v1/work/locate_en.txt", "w", encoding="utf-8") as f:
    for label, a, b in WIN:
        segs, _ = m.transcribe(x[int(a * SR):int(b * SR)], language="ta", task="translate", beam_size=5, vad_filter=True,
                               vad_parameters={"min_silence_duration_ms": 250}, condition_on_previous_text=False)
        f.write(f"=== {label} {a}-{b}\n")
        for s in segs:
            f.write(f"{s.start + a:8.2f} {s.end + a:8.2f}  {s.text.strip()}\n")
        f.flush()
        print(label, flush=True)
