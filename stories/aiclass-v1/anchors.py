"""Timing anchors for video002: Whisper small word times (text ignored) + speaker by pitch (girl high, man low)."""
import json, os, sys, subprocess
import numpy as np
wav, out = sys.argv[1], sys.argv[2]
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", wav, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout
x = np.frombuffer(raw, np.float32)
hop, win = 800, 1600  # 50 ms hop
rows = []
for i in range(0, len(x) - win, hop):
    f = x[i:i + win] - np.mean(x[i:i + win])
    e = 20 * np.log10(np.sqrt(np.mean(f ** 2)) + 1e-9)
    ac = np.correlate(f, f, "full")[win - 1:]
    lo, hi = 16000 // 500, 16000 // 80  # 80-500 Hz
    k = lo + int(np.argmax(ac[lo:hi]))
    conf = ac[k] / (ac[0] + 1e-9)
    rows.append((i / 16000, e, 16000 / k if conf > 0.45 else 0))
floor = np.percentile([r[1] for r in rows], 12)
lab = []
for t, e, p in rows:
    s = "-" if e < floor + 9 else ("G" if p > 230 else ("M" if 0 < p < 200 else "?"))
    lab.append(s)
line = ""
for j in range(0, len(lab), 10):  # one char per 50 ms, 10 per 0.5 s block
    pass
print("pitch track (each char 50 ms; G=girl M=man ?=unclear -=quiet), rows of 5 s:")
for j in range(0, len(lab), 100):
    print(f"{j*0.05:5.1f} " + "".join(lab[j:j + 100]))
import whisper, torch
torch.set_num_threads(4)
m = whisper.load_model("small", device="cpu", download_root=os.path.expanduser("~/.cache/whisper"))
r = m.transcribe(wav, language="ta", word_timestamps=True, fp16=False, temperature=0.0, condition_on_previous_text=False)
words = [{"a": round(w["start"], 2), "b": round(w["end"], 2), "w": w["word"]} for s in r["segments"] for w in s["words"]]
json.dump(words, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print()
print(" | ".join(f"{w['a']:.2f}{w['w']}" for w in words))
