"""Is the ground that is drawn (height pages, meshes) the one the objects stand on?   python check_ground.py <mirrored work dir>
Prints, for the new ground only, |drawn - CoarseHeightMap| per page level and |mesh - CoarseHeightMap| per mesh level."""
import os, sys, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import filedb as F, island_transform as X, mirror_island as M
G = M.Ground()
root = os.path.join(sys.argv[1], '_gamedata', M.NAME)
for li in range(5):
    ts, d, worst, seen = 2.0 ** li / 32, [], (0, None), 0
    folder = os.path.join(root, 'normalmaps', str(li))
    for name in os.listdir(folder):
        a, b = (int(v) for v in name[:-4].split('x'))
        xs, zs = (a * 512 + np.arange(528) - 8) * ts, (b * 512 + np.arange(528) - 8) * ts
        A, B = X._lerp(zs * 2, G.n), X._lerp(xs * 2, G.n)
        sh = A @ G.share @ B.T
        if sh.max() < 0.99: continue
        page = (X.page_decode(X._ctt_read(os.path.join(folder, name))) - 32768) / 256
        lo = A @ G.N @ B.T
        e = np.where(sh > 0.99, np.abs(np.clip(page - lo, -1, 1)), 0)
        d.append(e[sh > 0.99]); seen += 1
        k = np.unravel_index(e.argmax(), e.shape)
        if e[k] > worst[0]: worst = (float(e[k]), (round(float(xs[k[1]]), 2), round(float(zs[k[0]]), 2)))
    if d:
        d = np.concatenate(d); print('pages level', li, seen, 'pages: median %.3f  99%% %.3f  99.9%% %.3f  worst %.2f at %s' % (np.median(d), *np.percentile(d, [99, 99.9]), *worst))
# the rim, where new ground and old rock mix: drawn ground against vanilla's relief faded out (finest pages)
VAN = 'D:/anno_data/1800/data/dlc06/sessions/islands/pool/%s/_gamedata/%s/normalmaps/0/' % (M.NAME, M.NAME)
vz, vx = np.nonzero(G.share > 0)
x0, x1, z0, z1 = vx.min() / 2 - 1, vx.max() / 2 + 1, vz.min() / 2 - 1, vz.max() / 2 + 1
def mosaic(folder, x0, x1, z0, z1):
    a0, a1, b0, b1 = int(x0 // 16), int(x1 // 16), int(z0 // 16), int(z1 // 16)
    out = np.full(((b1 - b0 + 1) * 512, (a1 - a0 + 1) * 512), np.nan)
    for a in range(a0, a1 + 1):
        for b in range(b0, b1 + 1):
            p = os.path.join(folder, '%dx%d.ctt' % (a, b))
            if os.path.exists(p):
                out[(b - b0) * 512:(b - b0 + 1) * 512, (a - a0) * 512:(a - a0 + 1) * 512] = (X.page_decode(X._ctt_read(p))[8:520, 8:520] - 32768) / 256
    return out, a0 * 16, b0 * 16
new, nx, nz = mosaic(os.path.join(root, 'normalmaps/0'), x0, x1, z0, z1)
old, ox, oz = mosaic(VAN, 192 - x1, 192 - x0, z0, z1)
xs, zs = np.arange(x0 * 32, x1 * 32) / 32, np.arange(z0 * 32, z1 * 32) / 32
A, B = X._lerp(zs * 2, G.n), X._lerp(xs * 2, G.n)
loN, loH, sh = (A @ g @ B.T for g in (G.N, G.H, G.share))
pick = lambda M_, X_, ax, az: M_[np.ix_(np.round((zs - az) * 32).astype(int), np.round((X_ - ax) * 32).astype(int))]
got = np.clip(pick(new, xs, nx, nz) - loN, -1, 1)
was = np.clip(pick(old, 192 - xs, ox, oz) - loH, -1, 1)
rim = (sh > 0) & (sh < 0.99) & ~np.isnan(got) & ~np.isnan(was)
e = np.abs(got - was * (1 - sh))[rim]
print('rim: %d texels, off by median %.3f  99%% %.3f  worst %.2f' % (rim.sum(), np.median(e), *np.percentile(e, [99, 100])))
for li in range(2, 9):
    folder = os.path.join(root, 'meshes', str(li)); d = []; ns = 2 ** li
    for name in os.listdir(folder):
        a, b = (int(v) for v in name[:-4].split('x'))
        for c in F.read(open(os.path.join(folder, name), 'rb').read()).path('Meshes/map').children:
            raw = X._read_vertices(c.first('Vertices').value)
            if not raw: continue
            V = np.array([struct.unpack_from('<HHH', v) for v in raw], dtype=float); x, y, z = V[:, 0] / 32, (V[:, 1] - 32768) / 256, V[:, 2] / 32
            sh = np.array([G.at(G.share, p, q) for p, q in zip(np.minimum(x, 191.9), np.minimum(z, 191.9))])
            if sh.max() < 0.5: continue
            idx = np.array(F.unpack(c.first('Indices'), 'H')).reshape(-1, 3)
            for w in ((1 / 3, 1 / 3, 1 / 3), (0.6, 0.2, 0.2), (0.2, 0.6, 0.2), (0.2, 0.2, 0.6)):
                px, py, pz = ((q[idx] * w).sum(1) for q in (x, y, z))
                for p, h, q in zip(px, py, pz):
                    if p < 191 and q < 191 and G.at(G.share, p, q) > 0.99:
                        r = h - G.at(G.N, p, q)
                        if r > -5: d.append(abs(r))
    if d: print('mesh level', li, len(d), 'samples: median %.3f  99%% %.3f  worst %.2f' % (np.median(d), *np.percentile(d, [99, 100])))
