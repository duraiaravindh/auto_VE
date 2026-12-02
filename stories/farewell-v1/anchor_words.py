"""English-ish word timings for a take (faster-whisper small, language en), in 5-minute pieces to save memory.
Used only to anchor the user's transcript times.  ~/.video-skill/Scripts/python.exe stories/farewell-v1/anchor_words.py <16k.wav> <out.json>"""
import json, os, sys, wave
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import numpy as np
from faster_whisper import WhisperModel
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=6)
w = wave.open(sys.argv[1]); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
out, piece = [], 300 * 16000
if os.path.exists(sys.argv[2]):  # resume: keep finished 5-minute pieces, redo the last one
    out = json.load(open(sys.argv[2], encoding="utf-8"))
    done = int(out[-1]["s"] // 300) * 300 if out else 0
    out = [o for o in out if o["s"] < done]
else:
    done = 0
for off in range(done * 16000, len(x), piece):
    segs, _ = m.transcribe(x[off:off + piece], language="en", word_timestamps=True, vad_filter=True, condition_on_previous_text=False, beam_size=1)
    t0 = off / 16000
    for s in segs:
        out.append({"s": round(t0 + s.start, 2), "e": round(t0 + s.end, 2), "t": s.text.strip(), "w": [[q.word.strip(), round(t0 + q.start, 2)] for q in (s.words or [])]})
        print(f"{t0 + s.start:7.1f} {s.text.strip()[:90]}", flush=True)
    json.dump(out, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=0)
