"""Rough crowd-noise map: share of energy above 3.5 kHz per 0.5 s (whistles/cheers/claps are broadband)."""
import subprocess, sys, numpy as np
SR = 22050
def load(p):
    b = subprocess.run(["ffmpeg","-v","error","-i",p,"-vn","-ac","1","-ar",str(SR),"-f","s16le","-"],capture_output=True,check=True).stdout
    return np.frombuffer(b,np.int16).astype(np.float32)/32768
for p in sys.argv[1:]:
    x = load(p); hop = SR//2; n = len(x)//hop
    out = []
    for i in range(n):
        s = x[i*hop:(i+1)*hop] * np.hanning(hop)
        S = np.abs(np.fft.rfft(s))**2; f = np.fft.rfftfreq(hop, 1/SR)
        hf = S[f>3500].sum()/(S[f>80].sum()+1e-12)
        lvl = 10*np.log10((s**2).mean()+1e-12)
        out.append((hf, lvl))
    hf = np.array([o[0] for o in out]); base = np.median(hf)
    print("==", p.split("/")[-1], f"median hf {base:.3f}")
    line = ""
    for i,(h,l) in enumerate(out):
        r = h/base
        c = "@" if r>3 else "#" if r>2 else "=" if r>1.4 else "."
        line += c
    for k in range(0, len(line), 20):
        print(f"{k/2:5.0f}s {line[k:k+20]}")
