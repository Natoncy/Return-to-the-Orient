import sys, wave, aud, numpy as np
lst = [l.strip() for l in open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8") if l.strip()]
for src, dst in zip(lst[0::2], lst[1::2]):
    s = aud.Sound(src)
    rate, ch = int(s.specs[0]), int(s.specs[1])
    d = np.clip(s.data(), -1.0, 1.0)
    pcm = (d * 32767.0).astype("<i2")
    w = wave.open(dst, "wb"); w.setnchannels(ch); w.setsampwidth(2); w.setframerate(rate)
    w.writeframes(pcm.tobytes()); w.close()
    print("OK", dst[-30:], rate, ch, round(len(pcm) / rate, 3), "s")
