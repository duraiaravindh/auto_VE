"""Whisper word timestamps for caption/cut timing (text comes from the Gemini transcript, not from here)."""
import json, pathlib, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel
ROOT = pathlib.Path(__file__).resolve().parents[2]
SRC = ROOT / "1_raw/VID_20261218_133936_648_bsl.mp4"
OUT = ROOT / "4_previews/rewind8-v1/work/words.json"
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(SRC), "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True, check=True).stdout
audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4)
segs, _ = m.transcribe(audio, language="en", word_timestamps=True, vad_filter=False, beam_size=5)
words = []
for s in segs:
    for w in s.words:
        words.append({"w": w.word.strip(), "s": round(w.start, 2), "e": round(w.end, 2)})
    print(f"{s.start:6.2f}-{s.end:6.2f} {s.text.strip()}", flush=True)
OUT.write_text(json.dumps(words, indent=1), encoding="utf-8")
print("words:", len(words))
