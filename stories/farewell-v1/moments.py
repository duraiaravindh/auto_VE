"""Moment map of every farewell take: loud bursts (cheers, group laughs, claps) and long silences.
python stories/farewell-v1/moments.py  ->  prints per take and writes moments.txt"""
import glob, subprocess, numpy as np
out = []
for n, f in enumerate(sorted(glob.glob("1_raw/VID*.mp4")), 1):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vn", "-ac", "1", "-ar", "8000", "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32)
    hop = 4000  # 0.5 s
    m = len(x) // hop
    e = 20 * np.log10(np.sqrt((x[:m * hop].reshape(m, hop) ** 2).mean(1)) + 1e-9)
    med = np.median(e)
    sm = np.convolve(e, np.ones(4) / 4, "same")  # 2 s average
    hot = sm > np.percentile(sm, 96)
    ev, i = [], 0
    while i < m:
        if hot[i]:
            j = i
            while j < m and hot[j]: j += 1
            if j - i >= 2: ev.append((i / 2, j / 2, sm[i:j].max() - med))
            i = j
        else: i += 1
    # merge bursts closer than 4 s
    mg = []
    for a, b, p in ev:
        if mg and a - mg[-1][1] < 4: mg[-1] = (mg[-1][0], b, max(mg[-1][2], p))
        else: mg.append((a, b, p))
    quiet = sm < med - 10
    out.append(f"TAKE {n}  {f.split('/')[-1]}  {m/120:.1f} min  median {med:.0f} dB")
    for a, b, p in mg:
        out.append(f"  {int(a//60):02d}:{a%60:04.1f}-{int(b//60):02d}:{b%60:04.1f}  +{p:.0f} dB  {'BIG' if p > np.percentile(sm, 99) - med else ''}")
    out.append(f"  quiet seconds: {quiet.sum()/2:.0f}")
open("stories/farewell-v1/moments.txt", "w").write("\n".join(out))
print("\n".join(out))
