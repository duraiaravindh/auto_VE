"""Transcribe a Tamil / Tanglish / English talk with Gemini. Reads GEMINI_API_KEY from the environment or .env.

  python tools/gemini_transcribe.py <audio-or-video> [--model NAME] [--out DIR]
  python tools/gemini_transcribe.py --models          list the models this key can use

Writes <name>_gemini.json (segments: start, end, tamil, tanglish, english) and <name>_gemini.txt (readable)
into 3_subtitles/. Gemini's timestamps are approximate: cut and caption timing still come from Whisper word times.
"""
import argparse, json, os, pathlib, re, subprocess, sys, tempfile, time

ROOT = pathlib.Path(__file__).resolve().parents[1]

PROMPT = """You are transcribing a short Instagram Reel talk by a Tamil creator from Tamil Nadu, India.
He speaks colloquial Tamil mixed with English words (Tanglish). Transcribe EVERYTHING he says, word for word,
including fillers only when they carry meaning. Do not summarise, skip, or correct his grammar.

Split into natural sentences or short phrases (one caption-sized idea each, usually 2-6 seconds).
For each segment return:
  "start": seconds from the beginning (number, 0.1 s precision),
  "end":   seconds,
  "tamil": the words exactly as spoken, Tamil words in Tamil script and English words in English letters,
  "tanglish": the same words romanised the way Tamil people type on Instagram (e.g. "naan office ku poren"),
  "english": a natural, plain English translation (subtitle style, not literal word-by-word).

Also return:
  "summary": 2-3 sentences on what the talk is about,
  "theme_ideas": 3 short ideas for the Reel's visual theme/mood that fit the story,
  "key_lines": the 3-5 most powerful lines (English) for on-screen headings,
  "people_places_things": names, places, films, brands or objects he mentions (for B-roll search),
  "unsure": any words you could not hear clearly, with their time.

Return ONLY valid JSON: {"segments": [...], "summary": "...", "theme_ideas": [...], "key_lines": [...],
"people_places_things": [...], "unsure": [...]}"""


def api_key():
    k = os.environ.get("GEMINI_API_KEY", "").strip() or os.environ.get("GOOGLE_API_KEY", "").strip()
    if k: return k
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            for name in ("GEMINI_API_KEY=", "GOOGLE_API_KEY="):
                if line.strip().startswith(name):
                    v = line.split("=", 1)[1].strip().strip('"').strip("'")
                    if v: return v
    return ""


def pick_model(client):
    """the newest-generation text model (pro preferred within a version)"""
    names = [m.name.split("/")[-1] for m in client.models.list()
             if "generateContent" in (getattr(m, "supported_actions", None) or [])]
    def ver(n):
        m = re.search(r"gemini-(\d+(?:\.\d+)?)", n); return float(m.group(1)) if m else 0
    good = [n for n in names if n.startswith("gemini-") and not any(x in n for x in ("tts", "image", "live", "embedding", "lite", "thinking-exp"))]
    # newest generation first (a 3.x flash beats a 2.5 pro); within a version prefer pro, then stable over preview
    c = [n for n in good if re.fullmatch(r"gemini-\d+(?:\.\d+)?-(pro|flash)(-preview.*)?", n)]
    c.sort(key=lambda n: (ver(n), "pro" in n, "preview" not in n), reverse=True)
    return c[0] if c else "gemini-2.5-flash"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("src", nargs="?")
    ap.add_argument("--model", default=None)
    ap.add_argument("--out", default=str(ROOT / "3_subtitles"))
    ap.add_argument("--models", action="store_true")
    ap.add_argument("--note", default="", help="extra context for the model, e.g. two speakers; adds a speaker field")
    a = ap.parse_args()
    k = api_key()
    if not k: sys.exit("No GEMINI_API_KEY: add a line GEMINI_API_KEY=... to the .env file in the project root")
    from google import genai
    from google.genai import types
    client = genai.Client(api_key=k)
    if a.models:
        for m in client.models.list():
            if "generateContent" in (getattr(m, "supported_actions", None) or []): print(m.name.split("/")[-1])
        print("would pick:", pick_model(client)); return
    if not a.src: ap.error("give an audio or video file")
    src = pathlib.Path(a.src)
    model = a.model or pick_model(client)

    # small mono mp3 keeps the upload quick; the model only needs the voice
    tmp = pathlib.Path(tempfile.gettempdir()) / (src.stem + "_gem.mp3")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vn", "-ac", "1", "-ar", "16000", "-b:a", "64k", str(tmp)], check=True)
    print(f"uploading {tmp.name} ({tmp.stat().st_size / 1e6:.1f} MB) to Gemini, model {model}")
    f = client.files.upload(file=str(tmp))
    while getattr(f.state, "name", str(f.state)) == "PROCESSING":
        time.sleep(2); f = client.files.get(name=f.name)

    prompt = PROMPT
    if a.note:
        prompt += ("\n\nCONTEXT: " + a.note + "\nFor every segment also return \"speaker\": a short label for who speaks "
                   "(keep the labels consistent through the whole file). Split a segment wherever the speaker changes.")
    res = None
    for attempt in range(6):          # Gemini is often busy (503): wait and retry
        try:
            res = client.models.generate_content(
                model=model, contents=[f, prompt],
                config=types.GenerateContentConfig(response_mime_type="application/json", temperature=0.2))
            break
        except Exception as ex:
            if attempt == 5 or not any(c in str(ex) for c in ("503", "UNAVAILABLE", "429", "500")): raise
            print(f"  busy ({str(ex)[:40]}...), retrying in {30 * (attempt + 1)} s", flush=True); time.sleep(30 * (attempt + 1))
    try: client.files.delete(name=f.name)
    except Exception: pass
    tmp.unlink(missing_ok=True)

    txt = res.text.strip()
    txt = re.sub(r"^```(?:json)?\s*|\s*```$", "", txt)
    data = json.loads(txt)
    data["model"] = model
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    base = re.sub(r"_audio$", "", src.stem)
    (out / f"{base}_gemini.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    def mmss(s): return f"{int(s // 60)}:{s % 60:04.1f}"
    lines = [f"Transcript ({model}) of {src.name}", "", "SUMMARY: " + data.get("summary", ""), ""]
    for s in data.get("segments", []):
        lines += [f"[{mmss(float(s.get('start', 0)))} - {mmss(float(s.get('end', 0)))}]" + (f"  {s['speaker']}" if s.get("speaker") else ""),
                  f"  {s.get('tamil', '')}", f"  {s.get('tanglish', '')}", f"  EN: {s.get('english', '')}", ""]
    for key, lab in (("key_lines", "KEY LINES"), ("theme_ideas", "THEME IDEAS"), ("people_places_things", "MENTIONS"), ("unsure", "UNSURE")):
        if data.get(key):
            lines.append(lab + ":"); lines += [f"  - {x if isinstance(x, str) else json.dumps(x, ensure_ascii=False)}" for x in data[key]]; lines.append("")
    (out / f"{base}_gemini.txt").write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {out / (base + '_gemini.txt')} ({len(data.get('segments', []))} segments)")


if __name__ == "__main__":
    main()
