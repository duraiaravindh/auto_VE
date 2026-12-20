"""Download free-licence stock clips (Pexels, Pikwizard, Coverr, or any page with an mp4) as 1080p B-roll.

  python tools/stock_get.py <page-url> <name> [--max 20] [--to 2_broll]

Saves <to>/<name>.mp4 (long side 1920 or --long, H.264 crf 18, no audio, first --max seconds) and appends the source
link to <to>/CREDITS.txt. Name clips with the story prefix (e.g. rewind8_shatter) so stories never overwrite each other.
"""
import argparse, json, pathlib, re, subprocess, sys, tempfile, urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"


def get(url, binary=False):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
        return data if binary else data.decode("utf-8", "replace")


def find_mp4(page):
    m = re.search(r"pexels\.com/(?:[a-z-]+/)?video/[^/]*?-?(\d+)/?", page)
    if m: return f"https://www.pexels.com/download/video/{m.group(1)}/", "Pexels (free to use, pexels.com/license)"
    html = get(page)
    links = sorted(set(re.findall(r"https?://[^\"'\s\\]+?\.mp4", html)))
    if "pikwizard.com" in page:
        code = page.rstrip("/").split("/")[-1]
        own = [l for l in links if code in l]
        best = sorted(own, key=lambda l: ("large" in l, "medium" in l), reverse=True)
        if best: return best[0], "Pikwizard (free stock)"
    if "coverr.co" in page:
        best = sorted([l for l in links if "1080p" in l]) or links
        if best: return best[0], "Coverr (free license)"
    if links: return links[0], "check licence"
    sys.exit("no mp4 link found on that page")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("page"); ap.add_argument("name")
    ap.add_argument("--max", type=float, default=20)
    ap.add_argument("--start", type=float, default=0)
    ap.add_argument("--to", default=str(ROOT / "2_broll"))
    ap.add_argument("--long", type=int, default=1920, help="long side in px (3840 keeps 4K for full-screen crops)")
    a = ap.parse_args()
    url, lic = find_mp4(a.page)
    out = pathlib.Path(a.to); out.mkdir(parents=True, exist_ok=True)
    dst = out / f"{a.name}.mp4"
    tmp = pathlib.Path(tempfile.gettempdir()) / f"stock_{a.name}.mp4"
    tmp.write_bytes(get(url, binary=True))
    pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height,r_frame_rate:format=duration",
                                    "-of", "json", str(tmp)], capture_output=True, text=True).stdout)
    w, h = pr["streams"][0]["width"], pr["streams"][0]["height"]
    sc = f"scale={a.long}:-2" if w >= h else f"scale=-2:{a.long}"
    if max(w, h) <= a.long: sc = "null"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a.start), "-i", str(tmp), "-t", str(a.max), "-an", "-vf", f"{sc},format=yuv420p",
                    "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-colorspace", "bt709", "-color_primaries", "bt709",
                    "-color_trc", "bt709", "-movflags", "+faststart", str(dst)], check=True)
    tmp.unlink(missing_ok=True)
    with open(out / "CREDITS.txt", "a", encoding="utf-8") as f:
        f.write(f"{dst.name}\t{lic}\t{a.page}\n")
    d = float(pr["format"]["duration"])
    print(f"saved {dst.name}: source {w}x{h} {d:.1f}s -> {min(d - a.start, a.max):.1f}s  [{lic}]")


if __name__ == "__main__":
    main()
