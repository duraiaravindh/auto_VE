"""The user's English translation (SRT.TXT) as numbered (who, text) lines per take: T1[i], T2[i]."""
import re

def _parse(a, b):
    lines = open("SRT.TXT", encoding="utf-8").read().splitlines()[a - 1:b]
    out = []
    for ln in lines:
        m = re.match(r"\*\s+(Host|Arun):\s*(.*)", ln.strip())
        if m:
            t = m.group(2).replace("*", "").strip()
            out.append(("H" if m.group(1) == "Host" else "A", t))
    return out

T1 = _parse(71, 140)
T2 = _parse(299, 460)

if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    for name, L in (("T1", T1), ("T2", T2)):
        for i, (w, t) in enumerate(L):
            print(f"{name}[{i}] {w}: {t[:110]}")
