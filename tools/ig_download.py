"""Download Instagram Reels / posts from pasted links.

  python tools/ig_download.py <url> [<url> ...] [--to DIR] [--audio]
  python tools/ig_download.py                     (no url: takes the link from the clipboard, else asks)

Saves to 2_broll/instagram/ by default:
  <yyyy-mm-dd>_<uploader>_<shortcode>.mp4   best quality, H.264 + AAC, plays everywhere
  <same>.txt                                link, uploader, date, duration, size, music, caption
  <same>.m4a                                only with --audio (the reel's sound on its own)
Already-downloaded reels are skipped (archive file in the same folder).

Login: public reels usually download as they are. When Instagram asks for a login, it retries with
  1. tools/ig_cookies.txt   (Netscape cookies.txt exported from your browser while logged in), then
  2. cookies read straight from Firefox, Edge, Chrome (Chromium browsers often block this on Windows).
"""
import argparse, json, re, subprocess, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
DEFAULT_DIR = ROOT / "2_broll" / "instagram"
COOKIE_FILE = ROOT / "tools" / "ig_cookies.txt"
LINK = re.compile(r"https?://(?:www\.|m\.)?instagram\.com/(?:[\w.]+/)?(reels?|p|tv)/([\w-]+)", re.I)

try:
    import yt_dlp
except ImportError:
    sys.exit("yt-dlp is missing: python -m pip install -U yt-dlp")


def clean_links(text):
    """every Instagram reel/post link in the text, tracking junk (?igsh=, utm) removed, duplicates dropped"""
    out = []
    for kind, code in LINK.findall(text or ""):
        kind = "reel" if kind.lower().startswith("reel") else kind.lower()
        u = f"https://www.instagram.com/{kind}/{code}/"
        if u not in out: out.append(u)
    return out


def clipboard():
    try:
        return subprocess.run(["powershell", "-NoProfile", "-Command", "Get-Clipboard -Raw"],
                              capture_output=True, text=True, timeout=10).stdout
    except Exception:
        return ""


def cookie_options():
    """anonymous first, then the cookies file, then each browser"""
    yield "no login", {}
    if COOKIE_FILE.exists():
        yield "tools/ig_cookies.txt", {"cookiefile": str(COOKIE_FILE)}
    for b in ("firefox", "edge", "chrome"):
        yield f"{b} cookies", {"cookiesfrombrowser": (b,)}


def needs_login(msg):
    m = msg.lower()
    return any(k in m for k in ("login", "log in", "cookies", "rate-limit", "rate limit", "not available", "private",
                                "requested content is not available", "401", "403", "empty media response"))


class Quiet:
    def debug(self, m): pass
    def info(self, m): pass
    def warning(self, m): pass
    def error(self, m): pass


def ffprobe(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height:format=duration",
                        "-of", "json", str(p)], capture_output=True, text=True)
    try: return json.loads(r.stdout)
    except Exception: return {}


def make_h264(p):
    """re-encode only if Instagram served VP9/AV1/HEVC, so every player and our pipeline can open it"""
    info = ffprobe(p)
    v = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), {})
    if not v or v.get("codec_name") == "h264": return v
    tmp = p.with_name(p.stem + "_h264.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(p), "-c:v", "libx264", "-crf", "16", "-preset", "medium",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(tmp)], check=True)
    tmp.replace(p)
    return next((s for s in ffprobe(p).get("streams", []) if s.get("codec_type") == "video"), v)


def write_info(p, e, url):
    date = e.get("upload_date") or ""
    if len(date) == 8: date = f"{date[:4]}-{date[4:6]}-{date[6:]}"
    music = " - ".join(x for x in (e.get("artist") or e.get("creator"), e.get("track")) if x)
    lines = [f"link:      {url}",
             f"uploader:  {e.get('uploader') or e.get('channel') or ''} (@{e.get('uploader_id') or e.get('channel') or ''})",
             f"posted:    {date}",
             f"duration:  {e.get('duration') or 0:.1f} s",
             f"size:      {e.get('width')}x{e.get('height')}"]
    if music: lines.append(f"music:     {music}")
    for k, lab in (("like_count", "likes"), ("comment_count", "comments"), ("view_count", "views")):
        if e.get(k) is not None: lines.append(f"{lab + ':':<10} {e[k]:,}")
    lines += ["", "caption:", (e.get("description") or "").strip()]
    p.with_suffix(".txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def download(url, out_dir, audio=False):
    out_dir.mkdir(parents=True, exist_ok=True)
    base = {
        "outtmpl": str(out_dir / "%(upload_date>%Y-%m-%d|unknown)s_%(uploader_id|uploader|instagram)s_%(id)s%(playlist_index&_{}|)s.%(ext)s"),
        "format": "bv*[vcodec^=avc1]+ba/b[vcodec^=avc1]/bv*+ba/b",
        "merge_output_format": "mp4",
        "restrictfilenames": True,
        "download_archive": str(out_dir / ".downloaded.txt"),
        "noplaylist": False,
        "quiet": True, "no_warnings": True, "noprogress": True, "logger": Quiet(),
        "retries": 3, "socket_timeout": 30,
    }
    first, tried = "", []
    for label, extra in cookie_options():
        opts = {**base, **extra}
        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=True)
        except Exception as ex:
            msg = str(ex).replace("ERROR: ", "").strip()
            if label == "no login":
                first = msg
                if not needs_login(msg): break   # a real error (bad link, deleted reel): cookies won't help
            else:
                tried.append(f"{label}: {msg.splitlines()[0][:90]}")
            continue
        if info is None:
            print(f"  already downloaded: {url}"); return []
        entries = [x for x in (info.get("entries") or [info]) if x]
        files = []
        for e in entries:
            reqs = e.get("requested_downloads") or []
            p = pathlib.Path(reqs[0]["filepath"]) if reqs else None
            if not p or not p.exists():
                print(f"  already downloaded: {url}"); continue
            if p.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp", ".heic"):
                files.append(p); continue   # photo inside a carousel post
            v = make_h264(p)
            write_info(p, e, url)
            if audio:
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(p), "-vn", "-c:a", "copy", str(p.with_suffix(".m4a"))])
            mb = p.stat().st_size / 1e6
            print(f"  saved {p.relative_to(ROOT) if p.is_relative_to(ROOT) else p}  "
                  f"({v.get('width')}x{v.get('height')}, {e.get('duration') or 0:.1f} s, {mb:.1f} MB, via {label})")
            files.append(p)
        return files
    print(f"  FAILED {url}\n    {first.splitlines()[0][:300] if first else 'unknown error'}")
    for t in tried: print(f"    also tried {t}")
    if needs_login(first):
        print("    Instagram wants a login for this one. Log in to Instagram in Firefox (or export cookies.txt\n"
              "    from your browser with a 'Get cookies.txt' extension and save it as tools/ig_cookies.txt), then retry.")
    return None


def main():
    ap = argparse.ArgumentParser(description="Download Instagram Reels from pasted links")
    ap.add_argument("urls", nargs="*", help="one or more links (or any text containing them)")
    ap.add_argument("--to", default=str(DEFAULT_DIR), help="folder to save into")
    ap.add_argument("--audio", action="store_true", help="also save the reel's sound as .m4a")
    a = ap.parse_args()
    links = clean_links(" ".join(a.urls))
    if not links and not a.urls:
        links = clean_links(clipboard())
        if links: print("link from clipboard")
        else: links = clean_links(input("Paste Instagram reel link(s): "))
    if not links:
        sys.exit("No Instagram reel/post link found. Links look like https://www.instagram.com/reel/XXXXXXXX/")
    out = pathlib.Path(a.to)
    fails = 0
    for u in links:
        print(f"downloading {u}")
        if download(u, out, a.audio) is None: fails += 1
    print(f"done: {len(links) - fails} ok, {fails} failed  ->  {out}")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
