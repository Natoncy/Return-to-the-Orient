"""python barefoot.py <work dir>: barefoot copies of the worshippers for the prayer hall. Only the hall uses them (install.py, group grandmosque_hall).
nomad02 is barefoot already. His painted feet are carried over to the other bodies by the place on the foot, in the skin tone of each body; everything else of the texture stays.
Writes 1404/<body>/maps/<body>_bare_diff_0..4.dds and 1404/bare/<body>_<normal|muscular>.{cfg,ifo} (short paths)."""
import sys, os, re, glob, shutil, struct, subprocess, numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, *['..'] * 3)); BODY = 'data/graphics/units/orient/1404/'; UNITS = 'data/graphics/units/orient/inhabitants/residents/'
TEXCONV, SRC = 'C:/tools/texconv.exe', ('nomad02', 't1')
# body: (tier, part of the texture with plain skin x0, y0, x1, y1 in 256ths, top of the foot as a share of the height)
BARE = dict(nomad01=('t1', (125, 12, 145, 40), .13), envoy01=('t2', (128, 8, 160, 26), .13), envoy02=('t2', (90, 215, 112, 240), .13))
U = lambda b, o: struct.unpack_from('<I', b, o)[0]
def mesh(body, tier, kind='normal'):
    b = open(f'{ROOT}/{BODY}{body}/rdm/{body}_{tier}_{kind}_m_01.rdm', 'rb').read(); m = U(b, 32); vb, ib = U(b, m + 12), U(b, m + 16); nv, vs, ni = U(b, vb - 8), U(b, vb - 4), U(b, ib - 8); V = np.frombuffer(b, np.uint8, nv * vs, vb).reshape(nv, vs)
    return V[:, :6].copy().view('<f2').astype(float), V[:, 20:24].copy().view('<f2').astype(float), np.frombuffer(b, '<u2', ni, ib).reshape(-1, 3).astype(int)
def feet(P, I, top=.13):
    """triangles of the feet and, for every corner, its place on the foot seen from above, between three marks: big toe (0, 0), little toe (1, 0), heel (0, 1); and its height. Both feet are folded onto one"""
    lo, h = P[:, 1].min(), np.ptp(P[:, 1]); c = P[P[:, 1] < lo + top * h, 0]; P = np.c_[np.abs(P[:, 0] - (c.min() + c.max()) / 2), P[:, 1:]]; T = P[I]; k = T[..., 1].max(1) < lo + top * h; q = T[k]; a = q.reshape(-1, 3); H = np.ptp(a[:, 1])
    f = a[a[:, 1] - lo < .3 * H][:, [0, 2]]; big, little, heel = f[f[:, 1].argmin()], f[f[:, 0].argmax()], f[f[:, 1] > f[:, 1].max() - .02].mean(0)
    return k, np.concatenate([(q[..., [0, 2]] - big) @ np.linalg.inv(np.array([little - big, heel - big])), (q[..., 1:2] - lo) / H], -1)
def texels(uv, size):
    """(triangle, y, x, barycentric) of every texel in the triangles"""
    for n, t in enumerate(uv * size - .5):
        a, b = np.floor(t.min(0)).astype(int), np.ceil(t.max(0)).astype(int); y, x = np.mgrid[a[1]:b[1] + 1, a[0]:b[0] + 1]; M = np.array([[*t.T[0]], [*t.T[1]], [1, 1, 1]])
        if abs(np.linalg.det(M)) < 1e-9: continue
        w = np.linalg.solve(M, np.array([x.ravel(), y.ravel(), np.ones(x.size)])).T; yield n, y.ravel(), x.ravel(), w
def read(body, W):
    subprocess.run([TEXCONV, '-nologo', '-y', '-ft', 'png', '-f', 'R8G8B8A8_UNORM', '-o', W, os.path.normpath(f'{ROOT}/{BODY}{body}/maps/{body}_diff_0.dds')], capture_output=True, check=True); return np.asarray(Image.open(f'{W}/{body}_diff_0.png').convert('RGBA')).astype(np.float32)
def textures(W):
    im = read(SRC[0], W); P, uv, I = mesh(*SRC); k, q = feet(P, I); pts, col = [], []
    for n, y, x, w in texels(uv[I[k]], 256):
        g = (w > -.001).all(1); pts.append(w[g] @ q[n]); col.append(im[y[g].clip(0, 255), x[g].clip(0, 255), :3])
    pts, col = np.concatenate(pts), np.concatenate(col); tone = np.median(col, 0)
    for body, (tier, (x0, y0, x1, y1), top) in BARE.items():
        im = read(body, W); P, uv, I = mesh(body, tier); k, q = feet(P, I, top); skin = np.median(im[y0:y1, x0:x1, :3].reshape(-1, 3), 0); other = np.zeros((256, 256), bool); best = np.full((256, 256), 9.); new = im.copy()
        for n, y, x, w in texels(uv[I[~k]], 256): g = (w > -.02).all(1) & (y >= 0) & (y < 256) & (x >= 0) & (x < 256); other[y[g], x[g]] = True
        pad = 5
        for n, t in enumerate(uv[I[k]] * 256 - .5):                       # the triangle and a rim of 5 texels round it, for the smaller mip levels
            a, b = np.floor(t.min(0)).astype(int) - pad, np.ceil(t.max(0)).astype(int) + pad; y, x = [c.ravel() for c in np.mgrid[a[1]:b[1] + 1, a[0]:b[0] + 1]]; M = np.array([t[:, 0], t[:, 1], [1, 1, 1]])
            if abs(np.linalg.det(M)) < 1e-6: continue
            w = np.linalg.solve(M, np.array([x, y, np.ones(len(x))])).T; c = w.clip(0, None); c /= c.sum(1, keepdims=True); d = np.hypot(*((c @ t) - np.c_[x, y]).T); d[d < .01] = 0; g = (y >= 0) & (y < 256) & (x >= 0) & (x < 256) & (d <= pad); y, x, c, d = y[g], x[g], c[g], d[g]
            g = (d < best[y, x]) & ((d == 0) | ~other[y, x]); y, x, c, d = y[g], x[g], c[g], d[g]; near = ((pts[None] - (c @ q[n])[:, None]) ** 2 * [1, 1, .3]).sum(2).argsort(1)[:, :3]; new[y, x, :3] = (col[near].mean(1) / tone * skin).clip(0, 255); best[y, x] = d
        print(body, 'skin', skin.round(), 'foot texels', (best < .01).sum(), 'of them shared with other parts', ((best < .01) & other).sum())
        L = Image.fromarray(new.round().astype(np.uint8), 'RGBA'); out = os.path.normpath(f'{ROOT}/{BODY}{body}/maps'); files = []
        L.save(f'{W}/{body}_bare.png')
        for i in range(5): f = f'{W}/{body}_bare_diff_{i}.png'; L.resize((256 >> i,) * 2, Image.BOX).save(f); files.append(os.path.normpath(f))
        subprocess.run([TEXCONV, '-nologo', '-y', '-sepalpha', '-f', 'BC7_UNORM', '-m', '0', '-o', out, *files], capture_output=True, check=True)
def units():
    """the unit files with the barefoot texture"""
    out = []; os.makedirs(f'{ROOT}/{BODY}bare', exist_ok=True)
    for f in sorted(glob.glob(f'{glob.escape(ROOT)}/{UNITS}residence_colony_02_tier_0[12]_*_m_0[12]/*_m_0[12].cfg')):
        b = open(f, 'rb').read(); m = re.search(rb'1404/(\w+)/maps/(\w+)_diff\.psd', b); body = m.group(1).decode()
        if '_small_' in f or body not in BARE: continue
        assert b.count(m.group(0)) == 1, f; g = f'{ROOT}/{BODY}bare/{body}_' + ('muscular' if 'muscular' in f else 'normal'); open(g + '.cfg', 'wb').write(b.replace(m.group(0), b'1404/%s/maps/%s_bare_diff.psd' % (m.group(1), m.group(2)))); shutil.copyfile(f[:-4] + '.ifo', g + '.ifo'); out.append(os.path.relpath(g + '.cfg', ROOT).replace('\\', '/'))
    return out
if __name__ == '__main__': os.makedirs(sys.argv[1], exist_ok=True); textures(sys.argv[1]); print(*units(), sep='\n')
