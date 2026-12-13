# blender -b --factory-startup --python detect.py -- out.json wav1 wav2 ...
# speech segments by frame energy -> Start/Stop/.../End marker times; also RMS/peak dB per file
import sys, wave, json
import numpy as np

FRAME = 0.02        # s
GAP = 0.22
MINSEG = 0.12       # drop blips shorter than this
REL_DB = -30.0

def load(p):
    w = wave.open(p); n = w.getnframes(); ch = w.getnchannels(); sr = w.getframerate(); sw = w.getsampwidth()
    d = np.frombuffer(w.readframes(n), dtype={2: "<i2", 4: "<i4"}[sw]).astype(np.float64) / (2 ** (8 * sw - 1))
    d = d.reshape(-1, ch).mean(axis=1)
    return d, sr

def analyse(p):
    d, sr = load(p)
    hop = int(FRAME * sr)
    nf = len(d) // hop
    fr = d[:nf * hop].reshape(nf, hop)
    rms = np.sqrt((fr ** 2).mean(axis=1)) + 1e-9
    db = 20 * np.log10(rms)
    ref = np.percentile(db, 95)
    on = db > ref + REL_DB
    segs = []; i = 0
    while i < nf:
        if on[i]:
            j = i
            while j < nf and on[j]: j += 1
            segs.append([i * FRAME, j * FRAME]); i = j
        else:
            i += 1
    merged = []
    for s in segs:
        if merged and s[0] - merged[-1][1] < GAP: merged[-1][1] = s[1]
        else: merged.append(s)
    merged = [s for s in merged if s[1] - s[0] >= MINSEG]
    marks = []
    for k, (a, b) in enumerate(merged):
        marks.append(["Start", round(a, 4)])
        marks.append(["End" if k == len(merged) - 1 else "Stop", round(b, 4)])
    full = 20 * np.log10(np.sqrt((d ** 2).mean()) + 1e-12)
    pk = 20 * np.log10(np.abs(d).max() + 1e-12)
    return {"markers": marks, "rms": round(full, 2), "peak": round(pk, 2), "dur": round(len(d) / sr, 3)}

args = sys.argv[sys.argv.index("--") + 1:]
files = [l.strip() for l in open(args[1][1:], encoding="utf-8") if l.strip()] if args[1].startswith("@") else args[1:]
out = {p: analyse(p) for p in files}
json.dump(out, open(args[0], "w"), indent=1)
print("DONE", len(out))
