#!/usr/bin/env python3
"""How uneven is a plot? Prints how far the ground inside a 6 x 4 plot lies above and below its middle, over every possible place on the
Old World islands. The podium of the embassy (RISE in model.py) follows from it. Needs numpy; two seconds.

Usage: python3 plot_heights.py <extracted>/data/sessions/islands/pool/moderate [width] [depth]
"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../kidusi_orient"))
import filedb  # noqa: E402
import rda  # noqa: E402


def grid(doc, name, dtype):
    tag = next(n for _, n in doc.walk() if n.name == name and n.is_tag)
    return np.frombuffer(max((c.value for _, c in tag.walk() if not c.is_tag), key=len), dtype)


def island(job):
    path, w, d = job
    doc = filedb.read(dict(rda.rda_read(path))["gamedata.data"])
    h, area = grid(doc, "HeightMap", "<i2") / 128, grid(doc, "AreaIDs", "<u2")
    n = round(len(h) ** .5)
    s = (n - 1) // 2
    if n * n != len(h) or s * s != len(area):
        return os.path.basename(path)
    h, land = h.reshape(n, n), area.reshape(s, s) == 8193  # buildable
    out = []
    for hh, ll in ((h, land), (h.T, land.T)):  # both ways round
        free = sliding_window_view(ll, (d, w)).all((2, 3))
        plot = sliding_window_view(hh, (2 * d + 1, 2 * w + 1))[::2, ::2]
        lo, hi, mid = plot.min((2, 3)), plot.max((2, 3)), plot[:, :, d, w]
        ok = free & (lo > .6)  # dry
        out.append(np.stack([hi[ok] - mid[ok], mid[ok] - lo[ok]], 1))
    return np.concatenate(out)


if __name__ == "__main__":
    root, w, d = sys.argv[1], *(int(a) for a in (sys.argv[2:4] or (6, 4)))
    files = [os.path.join(root, n, n + ".a7m") for n in sorted(os.listdir(root)) if any(k in n for k in ("_l_", "_m_", "_s_"))]
    with ProcessPoolExecutor(8) as ex:
        res = list(ex.map(island, [(f, w, d) for f in files if os.path.exists(f)]))
    print("skipped:", [r for r in res if isinstance(r, str)])
    a = np.concatenate([r for r in res if not isinstance(r, str)])
    print(len(res), "islands,", len(a), "plots")
    for k, name in enumerate(("above the middle", "below the middle")):
        print(name, {q: round(float(np.percentile(a[:, k], q)), 2) for q in (50, 90, 99, 99.9, 100)})
