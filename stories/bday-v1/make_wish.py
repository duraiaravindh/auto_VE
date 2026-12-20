"""Birthday-wish Reel (9:16, 1080x1920) for Thalaivar from the Rajini podcast: Arun's "Happy birthday, Thalaiva!",
his "Thalaiva, naan unga fan", Durai's wish, Arun's closing blessing, then an end card from Vibe with DEE.

  python stories/bday-v1/make_wish.py     cuts the clips into remotion/public/bday/wish/ and writes remotion/src/bday_wish.json;
                                          then render the BdayWish composition (BdayTeaser.tsx with kind="wish").
Same split screen as the teaser (Durai top, Arun bottom). Take-2 times come from the episode timeline (work/bday_ep.json),
face centres from face_landmarker on full-res frames.
"""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(__file__))
import make_teaser as T  # noqa: E402

T.OUT = OUT = "remotion/public/bday/wish"
MUSIC = "2_broll/library/music_cc/Heartwarming.mp3"  # Kevin MacLeod, CC-BY 4.0 (credit in the caption)

# (take, start, end, Durai's face, Arun's face, lines as said, key word in gold)
CLIPS = [
    ("t2", 2262.87, 2265.30, (950, 870), (2400, 880), ["Happy birthday, Thalaiva!"], "THALAIVA"),
    ("t2", 2133.07, 2155.95, (960, 1010), (2170, 920),
     ["And if I get to take a photo of him,", "all I would say is:", "\"Thalaiva, naan unga fan.\"", "\"Thalaiva, I am your fan.\"",
      "That says everything about our bond."], "FAN"),
    ("t2", 2188.90, 2201.95, (980, 887), (2330, 885),
     ["We all wish Rajinikanth a very happy birthday", "and good health to do many more films!"], "BIRTHDAY"),
    ("t2", 2265.30, 2278.60, (940, 860), (2450, 870),
     ["As I always say,", "\"Being your greatest fan", "is my biggest blessing of life.\"", "Thank you so much, Thalaiva."], "BLESSING"),
]


def main():
    os.makedirs(OUT, exist_ok=True)
    clips = []
    for k, (src, a, b, durai, arun, lines, key) in enumerate(CLIPS):
        a2, b2 = T.L.snap_in(src, a, 0.5), T.L.snap_out(src, b, 0.6)
        n = T.cut(k, src, a2, b2, durai, arun)
        clips.append({"src": f"bday/wish/c{k}.mp4", "frames": n, "lines": T.timed(src, a2, b2, lines), "key": key})
        print("clip", k, src, round(a2, 2), round(b2, 2), n, "frames")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", MUSIC, "-ar", "48000", "-ac", "2", f"{OUT}/music.wav"], check=True)
    for s in ("swell", "bigslam"):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"stories/bday-v1/work/sfx/{s}.wav", f"{OUT}/{s}.wav"], check=True)
    END = 165
    data = {"clips": clips, "end": END, "frames": sum(c["frames"] for c in clips) + END}
    json.dump(data, open("remotion/src/bday_wish.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("wish reel", data["frames"], "frames =", round(data["frames"] / 30, 1), "s")


if __name__ == "__main__":
    main()
