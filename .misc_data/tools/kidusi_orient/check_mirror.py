"""Check mirror_island.py: python check_mirror.py <unmirrored dir> <mirrored work dir> <vanilla island dir>
1. drawn ground: every mirrored height page against the vanilla page seen in a mirror (world units)
2. the document mirrored back must equal the unmirrored one (grids, props, paths; objects keep their own turn rule)"""
import os, sys, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, filedb as F, island_transform as X
from mirror_island import NAME, Ground
G = Ground()                        # the filled excavation and the plateau differ on purpose (check_ground.py looks at them)
SAME = (np.abs(G.N - G.H) < 0.002) & (G.share <= 0)
src, work, van = sys.argv[1:4]
A, B = [os.path.join(p, '_gamedata', NAME, 'normalmaps') for p in (van, work)]
for li in range(3):
    err, worst = [], (0, None)
    P = 12 >> li
    for f in sorted(os.listdir(os.path.join(B, str(li)))):
        a, b = map(int, f[:-4].split('x'))
        va = os.path.join(A, str(li), '%dx%d.ctt' % (P - 1 - a, b))
        m, v = X.page_decode(X._ctt_read(os.path.join(B, str(li), f))), X.page_decode(X._ctt_read(va))
        # texel t = vertex t - 8; vertex g -> 512 - g within the page pair
        e = np.abs(np.asarray(m)[8:520, 9:520] - np.asarray(v)[8:520, 9:520][:, ::-1]) / 256
        ts = 2.0 ** li / 32
        same = X._lerp((b * 512 + np.arange(512)) * ts * 2, G.n) @ SAME.astype(float) @ X._lerp((a * 512 + 1 + np.arange(e.shape[1])) * ts * 2, G.n).T > 0.999
        e = np.where(same, e, 0)
        err.append(e[same])
        if e.max() > worst[0]:
            k = np.unravel_index(e.argmax(), e.shape); s = 2 ** li / 32
            worst = (float(e.max()), (round((a * 512 + k[1] + 1) * s, 1), round((b * 512 + k[0]) * s, 1)))
    e = np.concatenate(err)
    print('level %d: %d pages, mean %.4f, 99%% %.3f, 99.9%% %.3f, over 0.1: %.3f%%, worst %.2f at x,z %s' % (li, len(err), e.mean(), np.percentile(e, 99), np.percentile(e, 99.9), 100 * (e > .1).mean(), *worst))
# back again
read = lambda d: (lambda _: [(n, open(os.path.join(d, n), 'rb').read()) for n in ('gamedata.data', 'rd3d.data')])
a, b = X.Island(work, NAME, read(src), None), X.Island(work, NAME, read(work), None)
t = X.Transform(b.S, True, 1.0, 1e9)
X._rd3d(b, t); X._gamedata(b, t)
bad = 0
for x, y, skip in ((a.rd3d, b.rd3d, ('Flags', 'HasMeshArray')), (a.gd, b.gd, ('AreaManagerData',))):
    p, q = list(x.walk()), list(y.walk())
    assert len(p) == len(q)
    for (n1, u), (n2, w) in zip(p, q):
        if u.is_tag or any(s in n1 for s in skip) or u.value == w.value:
            continue
        if len(u.value) in (12, 16) and max(abs(i - j) for i, j in zip(struct.unpack('<%df' % (len(u.value) // 4), u.value), struct.unpack('<%df' % (len(u.value) // 4), w.value))) < 1e-4:
            continue
        bad += 1
        print('differs', n1, len(u.value), sum(i != j for i, j in zip(u.value, w.value)))
print('mirrored back:', 'equal' if not bad else '%d differences' % bad)
