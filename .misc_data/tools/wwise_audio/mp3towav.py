# blender -b --factory-startup --python mp3towav.py -- in.mp3 out.wav [more pairs...]
import sys, wave, aud, numpy as np
args = sys.argv[sys.argv.index("--") + 1:]
for src, dst in zip(args[0::2], args[1::2]):
    s = aud.Sound(src)
    rate, ch = int(s.specs[0]), int(s.specs[1])
    d = np.clip(s.data(), -1.0, 1.0)
    pcm = (d * 32767.0).astype("<i2")
    w = wave.open(dst, "wb"); w.setnchannels(ch); w.setsampwidth(2); w.setframerate(rate)
    w.writeframes(pcm.tobytes()); w.close()
    print("OK", dst, rate, ch, round(len(pcm) / rate, 3), "s")
