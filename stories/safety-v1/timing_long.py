"""Sentence times across the whole conversation (raw 115-787 s) for the 16:9 long version: Whisper small translating
to English in 30 s windows (steadier than Tamil transcription on this take), VAD on.  -> work/timing_long.txt
The text shown on screen is the user's own English; these times only place it."""
import subprocess
import numpy as np
from faster_whisper import WhisperModel
SR = 16000
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", "3_subtitles/VID20261214222711_audio.mp3", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                                 capture_output=True, check=True).stdout, np.float32)
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=8)
with open("stories/safety-v1/work/timing_long.txt", "w", encoding="utf-8") as f:
    for a in range(115, 787, 30):
        b = min(a + 32, 787)
        segs, _ = m.transcribe(x[int(a * SR):int(b * SR)], language="ta", task="translate", beam_size=5, vad_filter=True,
                               vad_parameters={"min_silence_duration_ms": 250}, condition_on_previous_text=False)
        for s in segs:
            f.write(f"{s.start + a:8.2f} {s.end + a:8.2f}  {s.text.strip()}\n")
        f.flush()
        print(a, flush=True)
