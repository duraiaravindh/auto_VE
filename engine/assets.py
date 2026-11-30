"""The Part Time Editing creator assets pack (public Google Drive folders) as a searchable local library.

The pack PDF and the folder catalogue live in references/assets_pack/. Files are fetched on demand into
2_broll/library/<category>/<folder path>/, so nothing big is copied until a Reel needs it.

Run from the AI Video Editor folder:
  python engine/assets.py search coin clink            words to match (all of them), any category
  python engine/assets.py search sad --cat music       one category: stock_videos_1, stock_videos_2, music,
                                                        sound_effects, transitions, overlays, green_screen, fonts
  python engine/assets.py get "Coin Drop Clink 01"     downloads every match (asks first if more than 10)
  python engine/assets.py kit                          the starter sound kit (coins, bells, whooshes, booms, pops, risers)
  python engine/assets.py refresh                      re-reads the Drive folders into the catalogue

Every listing shows a usage note: film scores and cartoon-rip sounds are copyright risks on Instagram, several
fonts are personal-use or demo only, and stock clips must be checked for watermarks (engine/watermark.py).
"""
import html
import json
import os
import re
import sys
import time
import urllib.request

PACK = "references/assets_pack"
CATALOGUE = f"{PACK}/catalogue.json"
LIBRARY = "2_broll/library"
ROOTS = {"stock_videos_1": "1BrWAEpCYAZux24isffD4ZI6Dr5FWUicS", "stock_videos_2": "1ee_KmmNdGTonJBuPzjv45OjP5XSRsQ22",
         "music": "150S3VGnFtlmeOYJVp0FCQJVY8-ve9Hex", "sound_effects": "1FypmT0r9UseA20GHkKnKnYAIENZNLO7Q",
         "transitions": "1-9fPY7v4fhGW7f5PQoxancpMxz5fCG20", "overlays": "1Adxvnm1VUbo0eeCcih9PWypsfePXbJgr",
         "green_screen": "1FU7wcC5koh8eKgMXG1qSMoUgrwzuxZ-4", "fonts": "15LdHwVk6_yolkjELbdxrOiz-WnC2_0C1"}
UA = {"User-Agent": "Mozilla/5.0"}
MH = "sound_effects/Sound Effects/Mister Horse Free SFX"
KIT = [f"{MH}/Clink", f"{MH}/Rewards", f"{MH}/Boom/Soft", f"{MH}/Boom/Medium", f"{MH}/Pop", f"{MH}/Swoosh",
       f"{MH}/Approach", "sound_effects/Sound Effects/Whooshes", "sound_effects/4 SFX/cinematic-hits-2025-02-19-18-27-16-utc"]
SKIP = re.compile(r"(^\._|\.lnk$|^desktop\.ini$)", re.I)  # mac resource forks and Windows shortcuts in the folders


def note(path):
    """What to watch out for before this file goes into a Reel."""
    p = path.lower()
    if p.startswith("music/"):
        if re.search(r"no ?copyright|royalty free|free dramatic|music for hope|cold cinema|infraction|soundride", p):
            return "royalty-free (check the creator's credit terms)"
        return "FILM/TV SCORE - copyright claim risk"
    if p.startswith("sound_effects/"):
        if "mister horse" in p:
            return "free SFX (Mister Horse)"
        if "ed edd eddy" in p:
            return "CARTOON RIP - copyright risk"
        return "source unknown - prefer Mister Horse"
    if p.startswith("fonts/"):
        if re.search(r"montserrat|poppins", p):
            return "free (OFL)"
        return "check licence: many fonts here are personal-use, trial or demo only"
    if p.startswith(("stock_videos", "green_screen", "overlays", "transitions")):
        return "check for watermarks before use (engine/watermark.py)"
    return ""


def _list(fid):
    req = urllib.request.Request(f"https://drive.google.com/embeddedfolderview?id={fid}", headers=UA)
    page = urllib.request.urlopen(req, timeout=60).read().decode("utf-8")
    time.sleep(0.3)
    out = []
    for href, name in re.findall(r'<a href="([^"]+)"[^>]*>.*?flip-entry-title">([^<]*)<', page, re.S):
        name = html.unescape(name)
        folder = re.search(r"/folders/([\w-]+)", href)
        out.append({"name": name, "folder": folder.group(1), "items": None} if folder else {"name": name, "id": re.search(r"/d/([\w-]+)", href).group(1)})
    return out


def _walk(fid, depth=0):
    items = _list(fid)
    for it in items:
        if "folder" in it and depth < 5:
            it["items"] = _walk(it["folder"], depth + 1)
    return items


def refresh():
    cat = {k: _walk(v) for k, v in ROOTS.items()}
    os.makedirs(PACK, exist_ok=True)
    with open(CATALOGUE, "w", encoding="utf-8") as f:
        json.dump(cat, f, ensure_ascii=False, indent=1)
    print("catalogue:", sum(1 for _ in files()), "files")


def files():
    """Yields (path, drive id) for every file in the catalogue; path is category/folders/name."""
    cat = json.load(open(CATALOGUE, encoding="utf-8"))

    def walk(items, path):
        for it in items:
            if "id" in it and not SKIP.search(it["name"]):
                yield f"{path}/{it['name']}", it["id"]
            elif it.get("items"):
                yield from walk(it["items"], f"{path}/{it['name']}")

    for k, v in cat.items():
        yield from walk(v, k)


def find(words, cat=None):
    words = [w.lower() for w in words]
    return [(p, i) for p, i in files() if (not cat or p.startswith(cat + "/")) and all(w in p.lower() for w in words)]


def fetch(path, fid):
    """Downloads one file into the library (skips it if already there) and returns the local path."""
    dest = os.path.join(LIBRARY, *path.split("/"))
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        return dest
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    req = urllib.request.Request(f"https://drive.usercontent.google.com/download?id={fid}&export=download&confirm=t", headers=UA)
    with urllib.request.urlopen(req, timeout=600) as r:
        if "text/html" in r.headers.get("Content-Type", ""):
            raise RuntimeError(f"Drive refused the download (quota or sharing change): {path}")
        with open(dest + ".part", "wb") as f:
            while chunk := r.read(1 << 20):
                f.write(chunk)
    os.replace(dest + ".part", dest)
    return dest


def _args():
    a, cat = sys.argv[2:], None
    if "--cat" in a:
        i = a.index("--cat")
        cat, a = a[i + 1], a[:i] + a[i + 2:]
    return a, cat


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    cmd = sys.argv[1] if len(sys.argv) > 1 else "help"
    if cmd == "refresh":
        refresh()
    elif cmd == "search":
        words, cat = _args()
        hits = find(words, cat)
        for p, _ in hits:
            print(f"{p}    [{note(p)}]")
        print(len(hits), "matches")
    elif cmd == "get":
        words, cat = _args()
        hits = find(words, cat)
        if len(hits) > 10 and input(f"{len(hits)} files match. Download all? [y/N] ").lower() != "y":
            sys.exit()
        for p, i in hits:
            print(fetch(p, i), f"[{note(p)}]")
    elif cmd == "kit":
        hits = [(p, i) for p, i in files() if any(p.startswith(k + "/") for k in KIT)]
        for n, (p, i) in enumerate(hits, 1):
            fetch(p, i)
            print(f"\r{n}/{len(hits)}", end="", flush=True)
        print("\nkit in", LIBRARY)
    else:
        print(__doc__)
