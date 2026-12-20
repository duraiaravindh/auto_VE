"""Exa web search from the terminal. Reads EXA_API_KEY from the environment or the project's .env file.

  python tools/exa.py "query"                  search, top results with highlights
  python tools/exa.py "query" -n 5             fewer results
  python tools/exa.py "query" --text           full page text instead of highlights (longer)
  python tools/exa.py --check                  confirm the key works (prints nothing secret)
"""
import argparse, json, os, pathlib, sys, urllib.error, urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]


def api_key():
    k = os.environ.get("EXA_API_KEY", "").strip()
    if k: return k
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            if line.strip().startswith("EXA_API_KEY="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""


def search(query, n=None, text=False):
    body = {"query": query, "type": "auto", "contents": {"text": True} if text else {"highlights": True}}
    if n: body["numResults"] = n
    req = urllib.request.Request("https://api.exa.ai/search", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "x-api-key": api_key()})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("query", nargs="?")
    ap.add_argument("-n", type=int, default=None)
    ap.add_argument("--text", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--json", action="store_true", help="raw JSON output")
    a = ap.parse_args()
    k = api_key()
    if not k:
        sys.exit("No EXA_API_KEY: paste it into the .env file in the project root (EXA_API_KEY=...)")
    q = "Exa search API" if a.check else a.query
    if not q: ap.error("give a query")
    try:
        res = search(q, 1 if a.check else a.n, a.text)
    except urllib.error.HTTPError as e:
        msg = e.read().decode(errors="replace")[:300]
        sys.exit(f"Exa error {e.code}: {msg}" + ("  (key rejected: check the value in .env)" if e.code in (401, 403) else ""))
    if a.check:
        print(f"Exa key OK (key ending ...{k[-4:]}), {len(res.get('results', []))} result returned"); return
    if a.json:
        print(json.dumps(res, indent=2, ensure_ascii=False)); return
    for i, r in enumerate(res.get("results", []), 1):
        date = (r.get("publishedDate") or "")[:10]
        print(f"{i}. {r.get('title') or '(no title)'}" + (f"  [{date}]" if date else ""))
        print(f"   {r.get('url')}")
        if a.text and r.get("text"):
            print("   " + r["text"][:1500].replace("\n", "\n   "))
        for h in (r.get("highlights") or [])[:3]:
            print("   - " + " ".join(h.split())[:400])
        print()
    cost = res.get("costDollars", {}).get("total")
    if cost is not None: print(f"(cost ${cost})")


if __name__ == "__main__":
    main()
