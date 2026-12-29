"""Trodden paths in the sand as three ground decals: market (stalls), bazaar (stalls and down to the noria), pond.

python paths.py "<mod root>" [preview.png]     writes data/graphics/buildings/orient/kidusi/maps/karim_path_*_{diff,norm}_k.dds
Lines are in coordinates of the finished (mirrored) island; picture row 0 = high z, u along +x (docs: ground-decals.md).
build.py writes the cfgs (cfg()), extras.json places them. Colour = the island's own sand, darker and a little browner;
the edge fades out, so the ground below shows."""
import math, os, struct, subprocess, sys
import numpy as np
from PIL import Image

DIR = 'data/graphics/buildings/orient/kidusi'
SAND = 'D:/anno_data/1800/data/dlc06/graphics/landscape/terrain/colony02/colony02_beach_06_diff_0.dds'
TINT = (0.70, 0.64, 0.58)
# name: centre X, Z, half width, half depth, pixels
AREAS = {'bazaar': (84.5, 103.2, 7.6, 5.0, 2048), 'pond': (95.0, 97.25, 5.0, 6.25, 1024), 'market': (84.5, 111.8, 7.6, 5.0, 2048)}
C = (83.0, 110.5)
ring = lambda rx, rz, up: [(C[0] + rx * math.cos(a), C[1] + (up if math.sin(a) > 0 else rz) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 25)]
# points, half width, strength
LINES = [
    (ring(2.8, 2.6, 2.6), 0.26, 0.85), (ring(5.1, 4.75, 4.35), 0.27, 0.9),
    # between the stalls
    ([(80.3, 110.6), (77.9, 110.5)], 0.17, 0.75), ([(80.6, 109.2), (78.3, 108.3)], 0.17, 0.7), ([(81.6, 108.2), (80.7, 106.4)], 0.17, 0.75),
    ([(83.05, 107.9), (82.9, 105.6)], 0.19, 0.8), ([(84.4, 108.3), (85.5, 106.5)], 0.18, 0.75), ([(85.5, 109.4), (87.6, 108.4)], 0.17, 0.7),
    ([(85.8, 110.5), (88.8, 110.2)], 0.17, 0.75),
    ([(80.4, 112.05), (78.4, 112.95)], 0.17, 0.75), ([(81.5, 112.85), (80.2, 114.2)], 0.17, 0.75), ([(82.85, 113.05), (82.85, 114.9)], 0.18, 0.8), ([(84.5, 112.7), (85.35, 114.45)], 0.18, 0.75),
    # to the noria
    ([(78.75, 107.6), (78.55, 105.2), (78.6, 102.5), (78.55, 99.5)], 0.25, 0.9),
    ([(80.5, 106.1), (79.6, 104.3), (78.95, 102.6), (78.65, 101.0)], 0.19, 0.75), ([(81.5, 105.9), (80.4, 104.2), (79.3, 102.8), (78.7, 101.4)], 0.17, 0.65),
    ([(83.0, 105.8), (84.0, 103.8), (84.9, 101.6), (85.35, 99.5)], 0.24, 0.9), ([(83.7, 105.9), (84.5, 103.6), (85.1, 101.7), (85.4, 100.2)], 0.17, 0.65),
    # to the pond
    ([(85.2, 106.5), (87.2, 105.0), (89.4, 103.6), (91.2, 102.3), (92.5, 100.5), (93.4, 98.0), (94.1, 95.2), (95.4, 93.3), (97.4, 92.7), (99.0, 93.1), (99.4, 93.9)], 0.24, 0.85),
    ([(87.5, 107.7), (88.7, 105.9), (90.0, 104.0), (91.3, 102.2), (92.6, 100.3)], 0.19, 0.75),
]


def smooth(p):
    """Catmull-Rom through the points"""
    P = [np.array(q, float) for q in p]
    P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    out = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]
        for t in np.linspace(0, 1, 10, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [P[-2]])


def noise(X, Z, cell, seed):
    """smooth value noise, fixed in the world"""
    r = np.random.RandomState(seed).rand(256, 256)
    x, z = X / cell, Z / cell
    i, j = np.floor(x).astype(int), np.floor(z).astype(int)
    a, b = x - i, z - j
    a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
    g = lambda p, q: r[p % 256, q % 256]
    return (g(i, j) * (1 - a) + g(i + 1, j) * a) * (1 - b) + (g(i, j + 1) * (1 - a) + g(i + 1, j + 1) * a) * b


def picture(name):
    cx, cz, hx, hz, n = AREAS[name]
    X, Z = np.meshgrid(cx - hx + (np.arange(n) + 0.5) * 2 * hx / n, cz + hz - (np.arange(n) + 0.5) * 2 * hz / n)
    wob = (noise(X, Z, 0.9, 1) - 0.5) * 0.22, (noise(X, Z, 0.9, 2) - 0.5) * 0.22
    Xw, Zw = X + wob[0], Z + wob[1]
    fine = 0.5 * noise(X, Z, 0.16, 3) + 0.3 * noise(X, Z, 0.07, 4) + 0.2 * noise(X, Z, 0.035, 5)
    big = noise(X, Z, 1.3, 6)
    patch = 0.6 * noise(X, Z, 0.45, 7) + 0.4 * noise(X, Z, 0.18, 8)         # worn unevenly
    A = np.zeros_like(X)
    for pts, w, k in LINES:
        q = smooth(pts)
        d = np.full(X.shape, 9.0)
        for a, b in zip(q, q[1:]):
            m = 1.2
            ix = slice(*np.clip([(min(a[0], b[0]) - m - cx + hx) * n / 2 / hx, (max(a[0], b[0]) + m - cx + hx) * n / 2 / hx], 0, n).astype(int))
            iz = slice(*np.clip([(cz + hz - max(a[1], b[1]) - m) * n / 2 / hz, (cz + hz - min(a[1], b[1]) + m) * n / 2 / hz], 0, n).astype(int))
            if ix.stop <= ix.start or iz.stop <= iz.start:
                continue
            e = b - a
            x, z = Xw[iz, ix] - a[0], Zw[iz, ix] - a[1]
            t = np.clip((x * e[0] + z * e[1]) / max(1e-9, e @ e), 0, 1)
            d[iz, ix] = np.minimum(d[iz, ix], np.hypot(x - t * e[0], z - t * e[1]))
        e = d / (w * (0.75 + 0.5 * big))
        core = np.clip(1.3 - 0.8 * e + 1.1 * (fine - 0.5), 0, 1) * np.clip(0.45 + 0.85 * patch, 0, 1)
        halo = 0.22 * np.exp(-(d / (2.1 * w)) ** 2)                     # single steps beside the path
        a = k * np.maximum(core * core * (3 - 2 * core), halo * (fine > 0.5) * 1.4)
        A = 1 - (1 - A) * (1 - a * (1 - 0.45 * A))
    s = np.clip((X - 90.7) / 1.4, 0, 1)                                 # one decal hands over to the other
    s = s * s * (3 - 2 * s)
    A = A * (s if name == 'pond' else 1 - s)
    t = np.clip((Z - 107.1) / 0.8, 0, 1)
    t = t * t * (3 - 2 * t)
    A = A * (t if name == 'market' else 1 - t if name == 'bazaar' else 1)
    edge = np.minimum(np.minimum(X - cx + hx, cx + hx - X), np.minimum(Z - cz + hz, cz + hz - Z))
    A = np.clip(A, 0, 0.9) * np.clip(edge / 0.3, 0, 1)
    sand = np.asarray(Image.open(SAND).convert('RGB')).astype(float)
    m = sand.shape[0]
    u, v = (X / 4 * m).astype(int) % m, (Z / 4 * m).astype(int) % m
    rgb = sand[v, u] * np.array(TINT) * (0.93 + 0.16 * fine)[..., None]
    h = -0.045 * A + 0.02 * (fine - 0.5) * A                            # trodden in, uneven
    px = 2 * hx / n, 2 * hz / n
    gx, gz = np.gradient(h, axis=1) / px[0], -np.gradient(h, axis=0) / px[1]
    l = np.sqrt(gx ** 2 + gz ** 2 + 1)
    nrm = np.stack([-gx / l * 127.5 + 127.5, gz / l * 127.5 + 127.5, 255 / l, np.full_like(l, 255)], -1)
    return np.concatenate([rgb, 255 * A[..., None]], -1).clip(0, 255).astype('u1'), nrm.clip(0, 255).astype('u1')


def write(mod):
    maps = os.path.join(mod, DIR, 'maps')
    for name in AREAS:
        for kind, a in zip(('diff', 'norm'), picture(name)):
            im = Image.fromarray(a, 'RGBA')
            for k in range(3):
                n = im.size[0] >> k
                png = os.path.join(maps, 'karim_path_%s_%s_%d.png' % (name, kind, k))
                chans = [c.resize((n, n), Image.BOX) for c in im.split()]               # colour not weighted with alpha
                Image.merge('RGBA', chans).save(png)
                subprocess.run(['C:/tools/texconv.exe', '-nologo', '-y', '-f', 'BC7_UNORM', '-sepalpha', '-m', '0', '-o', maps, png], check=True, stdout=subprocess.DEVNULL)
                os.remove(png)


def ifo(path, ext):
    """only the box of the object, nothing to click or block"""
    v = lambda t, a: '    <%s>\n%s    </%s>\n' % (t, ''.join('      <%sf>%g</%sf>\n' % (c, x, c) for c, x in zip('xyzw', a)), t)
    box = lambda n: '  <%s>\n    <Name>%s</Name>\n%s  </%s>\n' % (n, n, v('Position', (0, 0, 0)) + v('Rotation', (0, 0, 0, 1)) + v('Extents', ext), n)
    open(path, 'w', encoding='latin1', newline='\r\n').write('<Info>\n%s%s</Info>\n' % (box('BoundingBox'), box('MeshBoundingBox')))


def cfg(name, mod):
    """a loose vanilla ground decal (8 x 8, type Terrain, shader 1) with other maps and size. The type and the shader belong together:
    Terrain with the shader of the cobblestones (2, for Terrain-Baked) draws nothing, and baked ones stopped at z 112"""
    s = open('D:/anno_data/1800/data/dlc06/graphics/landscape/terrain/decals/grass_3rdparty/gras_decal_green_3rdparty_02.cfg', encoding='latin1').read()
    _, _, hx, hz, _ = AREAS[name]
    import re
    def put(tag, v, n=0):
        nonlocal s
        s, k = re.subn(r'<%s>[^<]*<' % re.escape(tag), '<%s>%f<' % (tag, v), s, n)
        assert k, tag
    for t, v in (('Extent.x', hx), ('Extent.y', 3), ('Extent.z', hz), ('Radius', math.hypot(hx, 3, hz)), ('Extents.x', hx), ('Extents.y', 3), ('Extents.z', hz)):
        put(t, v)
    for tag, kind in (('cModelDiffTex', 'diff'), ('cModelNormalTex', 'norm')):
        s, k = re.subn(r'<%s>[^<]*<' % tag, '<%s>%s/maps/karim_path_%s_%s.psd<' % (tag, DIR, name, kind), s)
        assert k == 1, tag
    out = DIR + '/karim_path_%s.cfg' % name
    open(os.path.join(mod, out), 'w', encoding='latin1', newline='').write(s)
    ifo(os.path.join(mod, out[:-4] + '.ifo'), (hx, 3, hz))
    return out


if __name__ == '__main__':
    write(sys.argv[1])
    if len(sys.argv) > 2:
        bg = Image.new('RGBA', (1000, 1240), (173, 151, 122, 255))
        for n in ('bazaar', 'market'):
            a = Image.fromarray(picture(n)[0], 'RGBA').resize((1000, 658), Image.LANCZOS)
            bg.alpha_composite(a, (0, round((116.8 - AREAS[n][1] - AREAS[n][3]) * 65.8)))
        bg.convert('RGB').save(sys.argv[2])
