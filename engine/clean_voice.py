"""Clean the voice in a recording before mixing: lift speech out of room noise, fans, clatter and music.

Usage (from the AI Video Editor folder):
    python engine/clean_voice.py <video or audio> <out.wav> [--method demucs|clearvoice] [--from S --to S]

Methods (both free and local; models download once on first use):
  demucs      Separates the voice from everything else (htdemucs, "vocals" stem). Best when the problem is music,
              clatter or background sounds. Keeps several speakers natural.
  clearvoice  Speech enhancement (ClearerVoice-Studio MossFormer2_SE_48K). Best for steady hiss, fan or room noise
              on one or two speakers.

Always compare a 20 s stretch with the original (use --from/--to) before cleaning a whole take: on several people
talking over each other, a cleaner can make voices sound thin or watery. Keep the original if it does.

Runs in the tools environment at ~/.video-skill (torch, demucs, clearvoice), found automatically.
"""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile

VENV_PY = os.path.expanduser("~/.video-skill/Scripts/python.exe")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("out")
    ap.add_argument("--method", choices=["demucs", "clearvoice"], default="demucs")
    ap.add_argument("--from", dest="t0", type=float)
    ap.add_argument("--to", dest="t1", type=float)
    a = ap.parse_args()
    if not os.path.exists(VENV_PY):
        sys.exit("tools environment missing: ~/.video-skill (see .claude/skills/youtube-longform-editor)")

    tmp = tempfile.mkdtemp(prefix="cleanvoice_")
    try:
        rate = 44100 if a.method == "demucs" else 48000
        wav = os.path.join(tmp, "in.wav")
        cut = (["-ss", str(a.t0)] if a.t0 is not None else []) + (["-to", str(a.t1)] if a.t1 is not None else [])
        subprocess.run(["ffmpeg", "-v", "error", "-y", *cut, "-i", a.src, "-vn", "-ac", "2" if a.method == "demucs" else "1",
                        "-ar", str(rate), wav], check=True)
        if a.method == "demucs":
            subprocess.run([VENV_PY, "-m", "demucs", "--two-stems=vocals", "-n", "htdemucs", "-o", tmp, wav], check=True)
            shutil.copy(os.path.join(tmp, "htdemucs", "in", "vocals.wav"), a.out)
        else:
            code = ("import sys\nfrom clearvoice import ClearVoice\n"
                    "cv = ClearVoice(task='speech_enhancement', model_names=['MossFormer2_SE_48K'])\n"
                    "out = cv(input_path=sys.argv[1], online_write=False)\n"
                    "cv.write(out, output_path=sys.argv[2])\n")
            subprocess.run([VENV_PY, "-c", code, wav, os.path.abspath(a.out)], check=True)
        print("clean voice ->", a.out)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
