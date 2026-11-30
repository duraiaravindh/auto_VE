"""Word timings for long, multi-speaker takes: Whisper runs on short overlapping windows, so it cannot loop.

Run from the AI Video Editor folder:
    python engine/transcribe_chunks.py <clip> <out.json> [window_seconds]
Writes a list of {"w", "s", "e"} words in clip seconds (Tamil script as Whisper hears it). Used for timing only;
the words themselves come from the user's transcript. The clip is only read.
"""
import json
import os
import subprocess
import sys

sys.path.insert(0, "engine")
from analyze_references import FF
import torch
import whisper

clip, out = sys.argv[1], sys.argv[2]
win = float(sys.argv[3]) if len(sys.argv) > 3 else 24.0
raw = subprocess.run([FF, "-v", "error", "-i", clip, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
import numpy as np
audio = np.frombuffer(raw, np.float32)
torch.set_num_threads(4)
model = whisper.load_model("small", device="cpu", download_root=os.path.expanduser("~/.cache/whisper"))
words, t, step = [], 0.0, win - 2.0  # 2 s overlap; words in the overlap are taken from the earlier window
dur = len(audio) / 16000
while t < dur:
    seg = audio[int(t * 16000):int(min(t + win, dur) * 16000)]
    r = model.transcribe(seg, language="ta", word_timestamps=True, fp16=False, temperature=0.0, condition_on_previous_text=False)
    limit = t + step if t + win < dur else dur + 1
    last = words[-1]["e"] if words else -1
    for s in r["segments"]:
        for w in s.get("words", []):
            ws = round(t + w["start"], 2)
            if last - 0.05 <= ws < limit and ws >= (words[-1]["s"] + 0.01 if words else -1):
                words.append({"w": w["word"].strip(), "s": ws, "e": round(t + w["end"], 2)})
    print(f"{clip.split('/')[-1]} {t:.0f}/{dur:.0f}s words {len(words)}", flush=True)
    t += step
json.dump(words, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
