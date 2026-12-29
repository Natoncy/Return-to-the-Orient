"""Shape of the new ground: the excavation filled up to the old sand cover, the plateau of the former library levelled.

heights(H) -> new heights, share of new ground, the same without the stairs = share of new sand (all on the height-map vertices, 2 per tile, island NOT mirrored)
- H = vanilla CoarseHeightMap in world units, cover = cover.json (surface of the vanilla excavation cover)
- inside the cover the ground is what could be seen before: the higher one of cover and terrain, with a soft crease between
  them. The rim of the cover lies below the terrain all around, so nothing has to be blended there
- PLATEAU: level ground at 9.6 with a ramp down to the dig site instead of the old terrace steps
- the oasis (oasis.json) is eased, with nearly level pads below its buildings
- the ground along the harbour stairs (stairs.py) is cut down to the steps
- the pond (pond.py) in place of the ritual pool: a hollow with a flat rim

Everything else (rd3d, gamedata, meshes, height pages, painted ground) takes its heights from here.
"""
import json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PLATEAU = 9.6
CREASE = 0.25          # width of the soft crease between cover and terrain, in height


def load_cover(shape):
    C = np.full(shape, np.nan)
    for k, v in json.load(open(os.path.join(HERE, 'cover.json'))).items():
        i, j = map(int, k.split(','))
        C[j, i] = v
    return C


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def blur(A, sigma):
    """gaussian, edges repeated; sigma in vertices"""
    r = int(3 * sigma + 1)
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    k /= k.sum()
    for ax in (0, 1):
        P = np.pad(A, [(r, r) if a == ax else (0, 0) for a in (0, 1)], 'edge')
        A = np.apply_along_axis(lambda v: np.convolve(v, k, 'valid'), ax, P)
    return A


def grid(shape):
    zz, xx = np.mgrid[0:shape[0], 0:shape[1]] / 2.0
    return xx, zz


def plateau_share(shape):
    x, z = grid(shape)
    return (step(99.6, 101.4, x) * (1 - step(119.6, 121.0, x)) * step(101.8, 106.2, z) * (1 - step(116.4, 118.2, z)))


def heights(H):
    import oasis, pond, stairs
    C = load_cover(H.shape)
    inside = ~np.isnan(C)
    d = np.where(inside, C - H, -9.0)
    t = np.clip(0.5 + d / (2 * CREASE), 0, 1)
    N = np.where(inside, H * (1 - t) + np.where(inside, C, 0) * t + CREASE * t * (1 - t) / 2, H)
    share = np.where(inside, t, 0.0)
    w = plateau_share(H.shape)
    N = N * (1 - w) + PLATEAU * w
    share = np.maximum(share, w)
    # the last bits of the old terrace steps and of the crease
    soft = blur(np.maximum(share, 0), 1.5)
    edge = np.clip(4 * soft * (1 - soft), 0, 1) * step(98, 100, grid(H.shape)[0]) * (1 - step(120, 122, grid(H.shape)[0]))
    N = N * (1 - edge) + blur(N, 1.6) * edge
    # the oasis: small bumps out (fields follow the ground), an even bed for the canals, then the pads: planes through the ground there
    w = oasis.area() * (share > 0.2)
    N = N * (1 - w) + blur(N, 2.2) * w
    x, z = grid(H.shape)
    far, top, sum_ = np.full(N.shape, 99.0), np.zeros(N.shape), np.zeros(N.shape) + 1e-12
    for cx, cz, y in oasis.canals():
        d2 = (x - cx) ** 2 + (z - cz) ** 2
        far = np.minimum(far, np.hypot(np.maximum(np.abs(x - cx) - 0.5, 0), np.maximum(np.abs(z - cz) - 0.5, 0)))
        g = np.exp(-d2 / 1.5) + 1e-9 / (1 + d2)
        top, sum_ = top + g * y, sum_ + g
    q = 1 - step(0.3, 2.3, far)
    N = N * (1 - q) + top / sum_ * q
    share = np.maximum(share, q)
    for x0, z0, x1, z1, slope, e, height in oasis.pads():
        m = (x >= x0) & (x <= x1) & (z >= z0) & (z <= z1)
        A = np.c_[x[m], z[m], np.ones(m.sum())]
        a, b, c = np.linalg.lstsq(A, N[m], rcond=None)[0]
        k = min(1.0, slope / max(1e-9, float(np.hypot(a, b))))
        cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
        plane = (a * cx + b * cz + c if height is None else height) + k * (a * (x - cx) + b * (z - cz))
        q = step(-e, 0, np.minimum(np.minimum(x - x0, x1 - x), np.minimum(z - z0, z1 - z)))
        N = N * (1 - q) + plane * q
        share = np.maximum(share, q * (share > 0.2))
    N, w = pond.shape(N, x, z)
    share = np.maximum(share, w)
    soil = np.clip(np.maximum(share, blur(share, 1.0) * (np.abs(N - H) > 0.02)), 0, 1)
    N, w = stairs.shape(N, x, z)
    return N, np.maximum(soil, w), soil


if __name__ == '__main__':
    import re, sys
    sys.path.insert(0, HERE)
    s = open(sys.argv[1], encoding='utf-8').read()                        # vanilla rd3d.xml
    m = re.search(r'<CoarseHeightMap>\s*<width>(\d+)</width>\s*<height>\d+</height>\s*<map>([^<]*)', s)
    H = np.array([int(v) for v in m.group(2).split()], dtype=float).reshape(-1, int(m.group(1))) / 256
    N, share, soil = heights(H)
    N = np.where(np.abs(N - H) < 1 / 256, H, np.round(N * 256) / 256)
    np.savez_compressed(os.path.join(HERE, 'out/ground.npz'), H=H, N=N, share=share, soil=soil)
    print('%d height vertices changed, up to %.2f up and %.2f down' % ((N != H).sum(), (N - H).max(), (H - N).max()))
