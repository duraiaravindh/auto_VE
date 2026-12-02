"""Whisper timing anchors for the teaching stretch (60 s onward). Text is NOT used; only timings of recognisable words."""
import json, sys, os, whisper, torch
torch.set_num_threads(6)
m = whisper.load_model(sys.argv[3] if len(sys.argv) > 3 else "small", device="cpu", download_root=os.path.expanduser("~/.cache/whisper"))
r = m.transcribe(sys.argv[1], language="ta", word_timestamps=True, fp16=False, temperature=0.0, condition_on_previous_text=False)
out = [{"a": round(w["start"] + 60, 2), "b": round(w["end"] + 60, 2), "w": w["word"]} for s in r["segments"] for w in s["words"]]
json.dump(out, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=0)
for s in r["segments"]:
    print(f"{s['start']+60:7.2f}-{s['end']+60:7.2f} {s['text']}")
