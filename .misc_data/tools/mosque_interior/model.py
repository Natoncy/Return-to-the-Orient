"""Grand Mosque prayer hall: inner shell and furnishings. Building axes: +y up, +z towards the mihrab, one tile = 1."""
import math, numpy as np
from contextlib import contextmanager
from atlas import CELLS, SIZE
V3 = lambda *a: np.array(a, float)
class Mesh:
    """Vertices carry two UV sets: a cell of the source atlas (atlas.py) and a place on an island, in tiles, which pack() turns
    into the baked atlas. Islands with the same key, or mirrored at x = 0, share one place."""
    def __init__(s): s.P, s.N, s.UV, s.L, s.I, s.isl, s.n, s.islands, s.res, s._key, s._k, s._open = [], [], [], [], [], [], 0, [], 1., None, 0, None
    def uv(s, cell, u, v):
        x, y, w, h = CELLS[cell]; e = 2.5; return ((x + e + np.asarray(u) * (w - 2 * e)) / SIZE, (y + e + np.asarray(v) * (h - 2 * e)) / SIZE)
    @contextmanager
    def same(s, key):
        """islands made inside are identical to those of the first use of the key"""
        old = s._key, s._k; s._key, s._k = key, 0; yield; s._key, s._k = old
    @contextmanager
    def dense(s, res): old = s.res; s.res = res; yield; s.res = old
    @contextmanager
    def island(s): s._open = s._new(); yield; s._open = None
    def _new(s):
        key = (s._key, s._k) if s._key else None; s._k += 1; s.islands.append(dict(key=key, res=s.res)); return len(s.islands) - 1
    def add(s, P, N, uv, I, loc, at=(0, 0)):
        P, N, uv, I, loc = map(np.asarray, (P, N, uv, I, loc)); a = P[I]; g = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0])
        keep = np.linalg.norm(g, axis=1) > 1e-7; flip = (g * N[I].sum(1)).sum(1) < 0; I = I.copy(); I[flip] = I[flip][:, [0, 2, 1]]
        k = s._open if s._open is not None else s._new(); s.P.append(P); s.N.append(N); s.UV.append(uv); s.L.append(loc + np.asarray(at, float)); s.isl.append(np.full(len(P), k)); s.I.append(I[keep] + s.n); s.n += len(P)
    def grid(s, P, N, cell, U, V, at=(0, 0)):
        """P, N: (r, c, 3); U, V: (r, c) inside the cell, v = 0 is the top of the picture"""
        P = np.asarray(P, float); r, c = P.shape[:2]; k = np.arange(r * c).reshape(r, c); q = np.stack([k[:-1, :-1], k[:-1, 1:], k[1:, 1:], k[1:, :-1]], -1).reshape(-1, 4)
        N = N / np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9)
        x = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2).max(0))]; y = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2).max(1))]; X, Y = np.meshgrid(x, y)
        s.add(P.reshape(-1, 3), N.reshape(-1, 3), np.c_[tuple(x.reshape(-1) for x in s.uv(cell, U, V))], np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]]], np.c_[X.reshape(-1), Y.reshape(-1)], at)
    def quad(s, o, du, dv, n, cell, box=(0, 0, 1, 1), nu=1, nv=1, at=(0, 0)):
        """o = lower left corner of the picture, du along its width, dv along its height (up)"""
        o, du, dv = map(np.asarray, (o, du, dv)); a, b = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1))
        P = o + a[..., None] * du + b[..., None] * dv; s.grid(P, np.broadcast_to(np.asarray(n, float), P.shape), cell, box[0] + a * (box[2] - box[0]), box[3] - b * (box[3] - box[1]), at)
    def tiled(s, o, du, dv, n, cell, tw, th):
        """repeats a cell every tw x th on one island; cut pieces at the end"""
        o, du, dv = (np.asarray(q, float) for q in (o, du, dv)); W, H = np.linalg.norm(du), np.linalg.norm(dv); nx = max(1, round(W / tw)); tw = W / nx
        with s.island():
            for j in range(math.ceil(H / th - 1e-6)):
                h = min(th, H - j * th)
                for i in range(nx): s.quad(o + du * (i / nx) + dv * (j * th / H), du / nx, dv * (h / H), n, cell, (0, 1 - h / th, 1, 1), at=(i * tw, j * th))
    def lathe(s, prof, c, cell='gold', seg=10, box=(0, 0, 1, 1), inward=False):
        pr = np.asarray(prof, float); a = np.linspace(0, 2 * math.pi, seg + 1); t = np.gradient(pr, axis=0); n = np.c_[t[:, 1], -t[:, 0]]
        if inward: n = -n
        P = np.stack([c[0] + pr[:, :1] * np.cos(a), np.repeat(c[1] + pr[:, 1:], seg + 1, 1), c[2] + pr[:, :1] * np.sin(a)], -1); N = np.stack([n[:, :1] * np.cos(a), np.repeat(n[:, 1:], seg + 1, 1), n[:, :1] * np.sin(a)], -1)
        v = np.linspace(1, 0, len(pr)); U, W = np.meshgrid(a / (2 * math.pi), v); s.grid(P, N, cell, box[0] + U * (box[2] - box[0]), box[1] + W * (box[3] - box[1]))
    def box(s, lo, hi, cell, faces='xXyYzZ', side=None):
        x, y, z = lo; X, Y, Z = hi; w, h, d = X - x, Y - y, Z - z; side = side or cell
        F = dict(x=((x, y, Z), (0, 0, -d), (0, h, 0), (-1, 0, 0), side), X=((X, y, z), (0, 0, d), (0, h, 0), (1, 0, 0), side), z=((x, y, z), (w, 0, 0), (0, h, 0), (0, 0, -1), cell), Z=((X, y, Z), (-w, 0, 0), (0, h, 0), (0, 0, 1), cell),
                 Y=((x, Y, z), (w, 0, 0), (0, 0, d), (0, 1, 0), side), y=((x, y, z), (w, 0, 0), (0, 0, d), (0, -1, 0), side))
        for f in faces: s.quad(*F[f])
    def poly(s, loop, n, cell, uvf):
        """ear clipping of a simple polygon given in 3D"""
        n = np.asarray(n, float); L = np.asarray(loop, float); ax = int(np.argmax(np.abs(n))); q = np.delete(L, ax, 1); k = list(range(len(q))); T = []
        cr = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if sum(q[i][0] * q[(i + 1) % len(q)][1] - q[(i + 1) % len(q)][0] * q[i][1] for i in k) < 0: k = k[::-1]
        while len(k) > 3:
            for i in range(len(k)):
                a, b, c = k[i - 1], k[i], k[(i + 1) % len(k)]
                if cr(q[a], q[b], q[c]) <= 1e-9: continue
                if any(cr(q[a], q[b], q[p]) >= -1e-9 and cr(q[b], q[c], q[p]) >= -1e-9 and cr(q[c], q[a], q[p]) >= -1e-9 for p in k if p not in (a, b, c)): continue
                T.append((a, b, c)); k.pop(i); break
            else: raise ValueError('ear clipping failed')
        T.append(tuple(k)); u, v = np.array([uvf(p) for p in L]).T; s.add(L, np.broadcast_to(n, L.shape), np.c_[s.uv(cell, u, v)], np.array(T), q)
    def board(m, o, eu, ev, loop, th, cell, uvf, edge='gold', skip=()):
        """flat piece with thickness: outline (u, v) from o along eu and ev; skip = edges that nobody sees"""
        o, eu, ev = V3(*o), V3(*eu), V3(*ev); n = np.cross(eu, ev); n /= np.linalg.norm(n); q = np.array(loop, float); a = sum(q[i][0] * q[i - 1][1] - q[i - 1][0] * q[i][1] for i in range(len(q))); L = [o + u * eu + v * ev for u, v in loop]; co = {tuple(np.round(p, 9)): c for p, c in zip(L, loop)}
        for f in (1, -1): m.poly([p + n * f * th / 2 for p in L], n * f, cell, lambda p, f=f: uvf(*co[tuple(np.round(p - n * f * th / 2, 9))]))
        for i in range(len(q)):
            if i in skip: continue
            p, r = q[i], q[(i + 1) % len(q)]; d = (r - p) * np.sign(a); w = eu * -d[1] + ev * d[0]; A = L[i] - n * th / 2; m.quad(A, n * th, L[(i + 1) % len(q)] - L[i], w / np.linalg.norm(w), edge, (.1, .1, .3, .6))
    def pack(s, W, H, pad=5):
        """returns P, N, source uv, atlas uv, triangles, bake flag per triangle, texels per tile"""
        P, N, UV, L, I, isl = (np.concatenate(x) for x in (s.P, s.N, s.UV, s.L, s.I, s.isl)); n = len(s.islands); mem = [np.flatnonzero(isl == k) for k in range(n)]; src = list(range(n)); swap = {}; first = {}; look = {}
        kk = lambda v, p, nn: (len(v),) + tuple(np.round(np.r_[p.min(0), p.max(0), nn.mean(0)], 2) + 0.)
        for k, d in enumerate(s.islands):
            v = mem[k]
            if d['key']:
                if d['key'] in first and len(mem[first[d['key']]]) == len(v): src[k] = first[d['key']]; L[v] = L[mem[src[k]]]; continue
                first[d['key']] = k
        for k in range(n):
            if src[k] != k: continue
            v = mem[k]; p = P[v]; look.setdefault(kk(v, p, N[v]), k)
        for k in range(n):
            if src[k] != k: continue
            v = mem[k]; m = np.array([-1, 1, 1]); o = look.get(kk(v, P[v] * m, N[v] * m))
            if o is None or o == k or src[o] != o or P[v, 0].mean() <= 0 or abs(P[v, 0].mean()) < .02: continue
            w = mem[o]; dist = np.abs(P[v][:, None] * m - P[w][None]).max(2) + 9 * (np.abs(N[v][:, None] * m - N[w][None]).max(2) > .05); j = dist.argmin(1)
            if dist[np.arange(len(v)), j].max() > .004: continue
            e = np.ptp(L[w], axis=0)                                       # closed rings meet themselves: keep the seam where it is
            if any(((dist[i] < .004).sum() > 1 and np.ptp(L[w[dist[i] < .004]], axis=0).max() > .02) for i in range(len(v))): continue
            src[k] = o; L[v] = L[w[j]]
        for k in range(n):                                               # shared islands point to a primary one
            while src[src[k]] != src[k]: src[k] = src[src[k]]
        prim = [k for k in range(n) if src[k] == k]; lo = {k: L[mem[k]].min(0) for k in prim}; ext = {k: np.ptp(L[mem[k]], axis=0) * s.islands[k]['res'] for k in prim}
        def shelves(q):
            it = []
            for k in prim: w, h = np.maximum(1, np.ceil(ext[k] * q)) + 2 * pad; r = h > w; it.append((h if not r else w, w if not r else h, r, k))
            it.sort(key=lambda t: (-t[0], -t[1])); rows, y, out = [], 0, {}
            for h, w, r, k in it:
                if w > W: return None
                for R in rows:
                    if R[2] + w <= W and h <= R[1]: out[k] = (R[2], R[0], r); R[2] += w; break
                else:
                    if y + h > H: return None
                    rows.append([y, h, w]); out[k] = (0, y, r); y += h
            return out
        a, b = 40., 2000.
        while b - a > 1: c = (a + b) / 2; a, b = (c, b) if shelves(c) else (a, c)
        pos = shelves(a); A = np.zeros_like(L)
        for k in range(n):
            o = src[k]; x, y, r = pos[o]; l = (L[mem[k]] - lo[o]) * s.islands[o]['res'] * a; l = l[:, ::-1] if r else l; A[mem[k]] = (l + (x + pad, y + pad)) / (W, H)
        bake = np.isin(isl, prim)[I[:, 0]]; return P, N, UV, A, I, bake, a

XW, ZF, ZB, YA, YC, XC, ZC, YS = 3.38, .37, 6.0, 2.0, 3.03, 3.02, 5.62, 3.40    # lower walls, front, back, aisle ceiling, clerestory top / walls, half-dome springing
ARCH = lambda w, a, b, top: [(-w, 0), (-w, a), (-w * .80, b), (-w * .40, top - .19), (0, top), (w * .40, top - .19), (w * .80, b), (w, a), (w, 0)]
DOORS = [(0, ARCH(.375, .94, 1.29, 1.745))] + [(s * .773, ARCH(.258, .75, 1.10, 1.545)) for s in (-1, 1)] + [(s * 2.285, ARCH(.374, .94, 1.286, 1.741)) for s in (-1, 1)]    # 4 mm clear of the mosque's own arches

def skin(P, I):
    """returns f(origin, points): how far the outer skin of the mosque is from the origin in the direction of every point"""
    A, E, F = P[I[:, 0]], P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]; G = np.cross(E, F)
    def one(o, q):
        d = q - o; d = d / np.linalg.norm(d); h = np.cross(d, F); a = (E * h).sum(1); ok = np.abs(a) > 1e-9; a = np.where(ok, a, 1); s = o - A; u = (s * h).sum(1) / a; k = np.cross(s, E); v = k @ d / a; t = (F * k).sum(1) / a
        ok &= (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (t > 1e-4); i = np.flatnonzero(ok); i = i[np.argsort(t[i])]; out = G[i] @ d > 0; n = 2 * out.sum() - len(i)    # so many solids around the origin
        if n <= 0: return t[i[0]] if len(i) else 9.
        for j, x in zip(i, out):
            n += -1 if x else 1
            if n == 0: return t[j]
        return 9.
    return lambda o, Q: np.array([one(np.asarray(o, float), q) for q in np.reshape(Q, (-1, 3))]).reshape(np.shape(Q)[:-1])
CUSHIONS = (2.58, 2.86, 3.14, 3.42)
HD = 1.29                                                                # height of the half-domes and of the arches before them

DIKKA = dict(y=(.89, .96), xo=1.10, zf=1.385, ax=.45, cx=1.055, az=.505, bz=1.335)      # below the wheel chandelier at (0, .95)
RACK = (.545, 1.00), (.390, .4484)                                                       # x (mirrored), z
def entrance(m):
    """dikka (gallery of the muezzins) on columns round the central entrance, one platform below the small chandelier; kursi, shoe racks"""
    up, dn = V3(0, 1, 0), V3(0, -1, 0); g = lambda k: DIKKA[k]; y0, y1 = g('y'); xo, zf, ax, cx, az, bz = (g(k) for k in ('xo', 'zf', 'ax', 'cx', 'az', 'bz'))
    # ---- dikka: floor with a hatch for the ladder, painted soffit and edge, carved parapet
    hz, hx = .53, .95
    floor = [(-xo, xo, hz, zf), (-hx, xo, ZF, hz)]
    for a, b, c, d in floor:
        m.tiled((a, y0, c), (b - a, 0, 0), (0, 0, d - c), dn, 'star', .34, .34)
        with m.dense(.3): m.tiled((a, y1, c), (b - a, 0, 0), (0, 0, d - c), up, 'wood', .5, .5)
    m.quad((-hx, y0, ZF), (0, 0, hz - ZF), (0, y1 - y0, 0), (-1, 0, 0), 'wood', (0, 0, .6, .3)); m.quad((-xo, y0, hz), (xo - hx, 0, 0), (0, y1 - y0, 0), (0, 0, -1), 'wood', (0, 0, .6, .3))
    runs = [((-xo, zf), (xo, zf), (0, 1))] + [((s * xo, zf), (s * xo, ZF if s > 0 else hz), (s, 0)) for s in (-1, 1)]
    runs += [((xo, ZF), (-hx, ZF), (0, -1))]                              # the back shows through the door arches
    H, t = .20, .02
    for a, b, n in runs:
        A, B, n = V3(a[0], 0, a[1]), V3(b[0], 0, b[1]), V3(n[0], 0, n[1]); d = B - A; L = np.linalg.norm(d); e = d / L; k = max(1, round(L / .30))
        m.tiled(A + up * y0, d, (0, y1 - y0, 0), n, 'trim', 1.12, y1 - y0)
        for i in range(k):
            for f, o in ((1, 0), (-1, t)): m.quad(A + d * (i / k) - n * o + up * y1, d / k, (0, H, 0), n * f, 'panel', (0, 0, .667, 1) if L / k > .2 else (0, 0, .333, 1))
        for q, w, nn in ((A + n * .006 + up * (y1 + H), -n * (t + .012), up), (A + n * .006 + up * (y1 + H - .018), up * .018, n), (A - n * (t + .006) + up * (y1 + H - .018), up * .018, -n)): m.quad(q, d, w, nn, 'gold', (0, .2, 1, .4))
    for x, z in [(s * x, zf - t / 2) for s in (-1, 1) for x in (ax, xo - t / 2)] + [(-xo + t / 2, hz + t / 2), (-hx + .012, ZF + .02), (xo - t / 2, ZF + .02)]:
        with m.same('post'): m.box((x - .017, y1 - .012, z - .017), (x + .017, y1 + H + .03, z + .017), 'wood', 'xXzZY'); m.lathe([(.008, 0), (.018, .014), (.012, .032), (0, .05)], (x, y1 + H + .03, z), 'gold', 6)
    # ---- columns and the pointed arches between them
    top = .23; c = y0 - top
    for s in (-1, 1):
        for x, z in ((ax, az), (ax, bz), (cx, bz)):
            with m.same('column'):
                m.lathe([(.047, 0), (.047, .035), (.040, .05), (.044, .062), (.035, .085), (.034, .5 * c), (.031, c - .12)], (s * x, 0, z), 'marble', 12)
                m.lathe([(r, c - h) for r, h in ((.031, .13), (.040, .115), (.034, .10), (.036, .075), (.050, .02), (.052, 0), (0, 0))], (s * x, 0, z), 'gold', 12); m.box((s * x - .030, c, z - .030), (s * x + .030, y0, z + .030), 'wood', 'xXzZ')
    def arch(p, q):
        """painted spandrel between two columns"""
        p, q = V3(p[0], 0, p[1]), V3(q[0], 0, q[1]); L = np.linalg.norm(q - p) - .06; e = (q - p) / np.linalg.norm(q - p); half = [(0, 0), (.02, .035), (.10, .10), (.25, .155), (.5, .195)]; loop = [(u * L, v) for u, v in half] + [((1 - u) * L, v) for u, v in half[-2::-1]] + [(L, top), (0, top)]
        m.board(p + e * .03 + up * c, e, up, loop, .024, 'star', lambda u, v: (u / max(L, .6), 1 - v / .6), 'gold', (len(loop) - 3, len(loop) - 2, len(loop) - 1))
    arch((-ax, az), (ax, az)); arch((-ax, bz), (ax, bz))
    for s in (-1, 1): arch((s * ax, az), (s * ax, bz)); arch((s * ax, bz), (s * cx, bz))
    for z in (ZF + .035, ZF + .115): m.box((-1.105, 0, z), (-1.087, y1 + .16, z + .018), 'wood')           # ladder to the hatch, left end
    for i in range(int((y1 - .02) / .105)): m.box((-1.102, .09 + i * .105, ZF + .053), (-1.090, .102 + i * .105, ZF + .115), 'wood', 'xXyY')
    # ---- kursi, the seat of the Quran reader, facing the mihrab: before the dikka, beside the large pier
    X, Z = .90, 1.505; old, m.res = m.res, 2.4; m.box((X - .14, 0, Z), (X + .14, .05, Z + .295), 'wood', 'xXzZY'); m.box((X - .12, .05, Z + .03), (X + .12, .27, Z + .175), 'panel', 'xXzZY', 'panel'); m.box((X - .10, .27, Z + .035), (X + .10, .295, Z + .165), 'rug', 'xXzZY', 'rug')
    w = .12; back = [(-w, 0), (-w, .40), (-w * .86, .46), (-w * .45, .515), (0, .57), (w * .45, .515), (w * .86, .46), (w, .40), (w, 0)]; m.board((X, .05, Z + .02), (1, 0, 0), (0, 1, 0), back, .018, 'panel', lambda u, v: (v / .6, .5 + u / .3), 'gold', (len(back) - 1,))
    for s in (-1, 1): m.board((X + s * .127, .05, Z + .03), (0, 0, 1), (0, 1, 0), [(0, 0), (.145, 0), (.145, .27), (.12, .315), (.05, .325), (0, .37)], .014, 'panel', lambda u, v: (v / .6, .02 + u / .3), 'gold', (0,)); m.lathe([(.008, 0), (.016, .012), (.010, .028), (0, .042)], (X + s * .108, .458, Z + .02), 'gold', 6)
    m.box((X - .075, .05, Z + .202), (X + .075, .235, Z + .282), 'panel', 'xXzZ', 'wood'); m.box((X - .085, .235, Z + .192), (X + .085, .25, Z + .290), 'gold', 'xXzZyY')
    for k in (-1, 1):                                                    # lectern with the open book, spine towards the reader
        m.board((X + k * .004, .25, Z + .198), (k * .84, .54, 0), (0, 0, 1), [(0, 0), (.10, 0), (.10, .086), (0, .086)], .006, 'panel', lambda u, v: (u / .5, v / .25), 'wood')
        m.quad((X, .257, Z + .202), (k * .072, .0466, 0), (0, 0, .078), V3(-k * .055, .085, 0) / math.hypot(.055, .085), 'marble', (.2, .2, .4, .4))
    for i, (a, b) in enumerate(((-.235, -.185), (-.185, -.14))): m.box((X + a, 0, Z + .05), (X + b, .085 * (i + 1), Z + .165), 'wood', 'xzZY')
    m.res = old
    # ---- two shoe racks with two rows inside, behind the balustrades left and right of the entrance
    (a, b), (z0, z1), lev = *RACK, (.045, .135)
    for s in (-1, 1):
        for x in (a, b - .016): x = min(s * x, s * (x + .016)); m.box((x, 0, z0), (x + .016, .165, z1), 'wood')
        for y in lev: m.box((min(s * a, s * b) + .016, y - .014, z0 + .002), (max(s * a, s * b) - .016, y, z1 - .002), 'wood', 'yYzZ')
    def shoe(x, y, z, cell):
        """as simple as the feet of the Orient units (6 points, .058 x .024 x .018 at their scale of .5), toe towards the balustrade"""
        heel, toe, top = [V3(x + s * .0085, y, z + .029) for s in (-1, 1)], [V3(x + s * .0065, y, z - .029) for s in (-1, 1)], [V3(x + s * .0095, y + .018, z + .008) for s in (-1, 1)]
        with m.same('shoe' + cell), m.dense(1.5):
            for (p, q, r, t), c in (((*toe, *top), cell), ((heel[1], heel[0], top[1], top[0]), 'dark')): n = np.cross(q - p, r - p); m.grid(np.array([[r, t], [p, q]]), np.broadcast_to(n * np.sign(n[1]), (2, 2, 3)), c, np.array([[0, 1.]] * 2), np.array([[0, 0], [1., 1]]))
            for k, f in ((0, -1), (1, 1)): n = np.cross(toe[k] - heel[k], top[k] - heel[k]); m.poly([heel[k], toe[k], top[k]], n * np.sign(n[0]) * f / np.linalg.norm(n), cell, lambda p: ((z - p[2]) / .06 + .5, 1 - (p[1] - y) / .06))
    r = np.random.default_rng(7); n = 6; w = (b - a - .032) / n
    for o in (-1, 1):
        for j, y in enumerate(lev):
            for i in range(n):
                if (o, j, i) in ((-1, 0, 4), (-1, 1, 1), (1, 0, 2), (1, 1, 5)): continue      # free places
                c = ('hide', 'red', 'tan', 'dark')[r.integers(4)]; x = o * (a + .016 + w * (i + .5)) + r.uniform(-.004, .004)
                for s in (-1, 1): shoe(x + s * .0135, y, (z0 + z1) / 2, c)

def build(P0, I0):
    m = Mesh(); up, dn = V3(0, 1, 0), V3(0, -1, 0); exit_ = skin(P0, I0)
    def fit(o, Q, gap=.10):
        """pulls points towards o until they lie inside the outer skin"""
        o = np.asarray(o, float); l = np.linalg.norm(Q - o, axis=-1); k = np.minimum(1, (exit_(o, Q) - gap) / np.maximum(l, 1e-6)); return o + (Q - o) * k[..., None]
    # ---- floor: marble edge, saf prayer carpet rows, medallion under the dome. Fine cells, because every vertex follows the terrain.
    fy = .02; nx, nz, zs = 14, 8, (.64, 5.53); cw, cd = 6.0 / nx, (zs[1] - zs[0]) / nz
    for sg in (-1, 1):
        def strip(x0, x1, z0, z1, cell, tw, td):
            nu, nv = max(1, round((x1 - x0) / tw)), max(1, round((z1 - z0) / td)); a, b = (x1 - x0) / nu, (z1 - z0) / nv
            for i in range(nu):
                for j in range(nv):
                    x = x0 + i * a; m.quad((x if sg > 0 else -x - a, fy, z0 + j * b), (a, 0, 0), (0, 0, b), up, cell, at=(x if sg > 0 else XW - x - a, z0 + j * b))
        with m.island():
            strip(0, XW, ZF - .06, zs[0], 'marble', .5, .33); strip(0, XW, zs[1], ZB, 'marble', .5, .47); strip(3.0, XW, *zs, 'marble', .38, .5)
            for j in range(nz):
                for i in range(7):
                    if i < 2 and 2 <= j <= 4: continue
                    x = i * cw; m.quad((x if sg > 0 else -x - cw, fy, zs[0] + j * cd), (cw, 0, 0), (0, 0, cd), up, 'carpet', at=(x if sg > 0 else XW - x - cw, zs[0] + j * cd))
            for i in range(3):
                for j in range(6):
                    a, b, u = 2 * cw / 3, cd / 2, i / 6; x = i * a; f = (.5 + u, .5 + u + 1 / 6) if sg > 0 else (.5 - u - 1 / 6, .5 - u)
                    m.quad((x if sg > 0 else -x - a, fy, zs[0] + 2 * cd + j * b), (a, 0, 0), (0, 0, b), up, 'medallion', (f[0], 1 - (j + 1) / 6, f[1], 1 - j / 6), at=(x if sg > 0 else XW - x - a, zs[0] + 2 * cd + j * b))
    # ---- lower walls: tiled dado, painted band, stone, windows
    def wall(a, b, n, wins=(), dado=True, y1=YA, back=0):
        a, b, n = V3(a[0], 0, a[1]), V3(b[0], 0, b[1]), V3(n[0], 0, n[1]); d = b - a; L = np.linalg.norm(d); e = d / L
        m.tiled(a, d, (0, .92, 0), n, 'dado', .92, .92); m.tiled(a + up * .92, d, (0, .10, 0), n, 'band', 1.07, .10)
        m.tiled(a + up * 1.02, d, (0, y1 - .12 - 1.02, 0), n, 'wall', 1.6, 1.6); m.tiled(a + up * (y1 - .12), d, (0, .12, 0), n, 'trim', 1.6, .12)
        for t in wins: m.quad(a + e * (t * L - .17) + n * .012 + up * 1.08, e * .34, (0, .72, 0), n, 'window')
    for s in (-1, 1):
        wall((s * XW, ZF), (s * XW, 1.47), (-s, 0), (.5,)); wall((s * XW, 1.47), (s * XW, 4.51), (-s, 0), (.26, .5, .74)); wall((s * XW, 4.51), (s * XW, 5.66), (-s, 0), (.46,))
        k = math.sqrt(.5); wall((s * XW, 5.66), (s * 3.04, ZB), (-s * k, -k)); wall((s * 3.04, ZB), (s * 1.12, ZB), (0, -1), (.21, .58))
        wall((s * 1.12, ZB), (s * .62, ZB), (0, -1))
    m.res = .8
    # ---- soffits between the lower and the clerestory walls
    for s in (-1, 1): m.tiled((min(s * XC, s * XW), YA, ZF), (XW - XC, 0, 0), (0, 0, ZB - ZF), dn, 'star', .36, .36)
    m.tiled((-XC, YA, ZC), (2 * XC, 0, 0), (0, 0, ZB - ZC), dn, 'star', .38, .38)
    m.res = 1.
    # ---- facade wall with the five real arches, seen from the hall and, as portico wall lining, in the jambs
    def pierced(z, n, x0, x1, y1, holes, cell, sc, yb=0.):
        loop = [(x0, yb)]
        for c, o in sorted(holes, key=lambda h: h[0]): loop += [(c + x, y) for x, y in o]
        loop += [(x1, yb), (x1, y1), (x0, y1)]
        ys = [y for _, y in loop]; m.poly([(x, y, z) for x, y in loop], n, cell, lambda p: ((p[0] - x0) / (x1 - x0) if sc is None else .5 + p[0] / sc, 1 - p[1] / (sc or y1)))
    def jamb(z0, z1, c, o, cell):
        q = np.array([(c + x, y) for x, y in o]); cen = np.array([c, .6]); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
        for i in range(len(q) - 1):
            a, b = q[i], q[i + 1]; d = b - a; n = V3(-d[1], d[0], 0); n /= np.linalg.norm(n); n *= np.sign(np.dot(n[:2], cen - (a + b) / 2)) or 1
            m.quad((a[0], a[1], z0), (0, 0, z1 - z0), (d[0], d[1], 0), n, cell, (0, 0, .4, min(1, l[i + 1] - l[i])))
    for x0, x1 in ((-XW, -1.53), (-1.15, 1.15), (1.53, XW)):
        H = [h for h in DOORS if x0 < h[0] < x1]; pierced(ZF, (0, 0, 1), x0, x1, YA, H, 'wall', 7.2)
        m.tiled((x0, YA - .12, ZF + .006), (x1 - x0, 0, 0), (0, .12, 0), (0, 0, 1), 'trim', 1.6, .12)
    for c, o in DOORS:                                                  # frames are narrower where two arches share a pillar: overlapping ones flicker
        jamb(.312, ZF, c, o, 'ablaq'); q = np.array(o); out = q * [1, 1]; e = .085 if abs(c) > 1 else .062; big = np.array([(x * (1 + e / max(abs(q[0, 0]), .1)), y + (.09 if y > 0 else 0)) for x, y in q]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
        P = np.stack([np.c_[c + q[:, 0], q[:, 1], np.full(len(q), ZF + .008)], np.c_[c + big[:, 0], big[:, 1], np.full(len(q), ZF + .008)]], 1)
        for i in range(len(q) - 1):                                    # striped voussoirs around every arch
            f = (L[i + 1] - L[i]) / 1.0; m.grid(P[i:i + 2], np.broadcast_to(V3(0, 0, 1), (2, 2, 3)), 'ablaq', np.array([[0, .25]] * 2), np.array([[0, 0], [min(f, 1)] * 2]))
    for s in (-1, 1):                                                   # low marble balustrades close the two narrow arches
        x = s * .773; m.box((x - .25, .30, .325), (x + .25, .34, .365), 'marble')
        for k in range(5): m.lathe([(.022, 0), (.03, .03), (.014, .09), (.026, .16), (.014, .24), (.028, .30)], (x - .2 + k * .1, 0, .345), 'marble', 6)
    # ---- clerestory
    def upper(a, b, n, wins, y0=YA, y1=YC):
        a, b, n = V3(a[0], y0, a[1]), V3(b[0], y0, b[1]), V3(n[0], 0, n[1]); d = b - a; L = np.linalg.norm(d); e = d / L; h = y1 - y0
        m.tiled(a, d, (0, .1, 0), n, 'band', 1.07, .1); m.tiled(a + up * .1, d, (0, h - .1, 0), n, 'wall', 1.6, 1.6)
        for t in wins: m.quad(a + e * (t * L - .17) + n * .012 + up * .2, e * .34, (0, .68, 0), n, 'window')
    for s in (-1, 1):
        upper((s * XC, ZF), (s * XC, 1.47), (-s, 0), (.5,)); upper((s * XC, 1.47), (s * XC, 4.51), (-s, 0), (.26, .5, .74)); upper((s * XC, 4.51), (s * XC, ZC), (-s, 0), (.5,))
        for z, n in ((ZF, 1), (ZC, -1)): upper((s * XC, z), (s * 1.12, z), (0, n), (.24, .56))
    for z, n in ((ZF, 1), (ZC, -1)): upper((1.12, z), (-1.12, z), (0, n), (.2, .5, .8))
    for x, z, n in ((.39, ZC - .014, -1), (-.39, ZC - .014, -1)): m.quad((x - .17, 2.36, z), (.34, 0, 0), (0, .34, 0), (0, 0, n), 'roundel')
    m.res = .8
    # ---- lining of the pillars and arch walls between the bays: the shell only has the faces its builder could see from outside
    def lining(ax, planes, u0, u1, tops, arches):
        """arch wall across axis ax (0 = x, 2 = z): one face on each plane, looking away from the other, and the arch soffits"""
        pt = lambda c, u, y: (c, y, u) if ax == 0 else (u, y, c)
        loop = [(u0, 0)] + [p for h in arches for p in h] + [(u1, 0)]
        up1 = ZC if ax == 0 else XC                                      # above the aisles only as far out as the clerestory
        def rim(top): return ([(u1, YA), (up1, YA), (up1, top)] if u1 > up1 else [(u1, top)]) + ([(-up1, top), (-up1, YA), (u0, YA)] if u0 < -up1 else [(u0, top)])
        for c, o, top in zip(planes, planes[::-1], tops):
            n = np.zeros(3); n[ax] = np.sign(c - o); m.poly([pt(c, u, y) for u, y in loop + rim(top)], n, 'wall', lambda p: ((p[2] if ax == 0 else .5 + p[0]) / 7.2 + (.5 - .5 / 7.2 if ax else 0), 1 - p[1] / 7.2))
        for h in arches:
            q = np.array(h, float); cen = np.array([q[:, 0].mean(), q[:, 1].max() * .45])
            for i in range(len(q) - 1):
                p, r = q[i], q[i + 1]; d = r - p; k = np.array([-d[1], d[0]]); k *= np.sign(k @ (cen - (p + r) / 2)) / np.linalg.norm(k); nu = V3(0, k[1], 0); nu[2 - ax] = k[0]; A, B, C = V3(*pt(planes[0], *p)), V3(*pt(planes[1], *p)), V3(*pt(planes[0], *r))
                m.quad(A, B - A, C - A, nu, 'wall', (.4, 0, .46, min(1, np.linalg.norm(d) / 7.2)))
    hall = lambda a, b: [(a, 0), (a, 2.12), (a + .08 * (b - a) / .87, 2.40), (a + .22 * (b - a) / .87, 2.63), ((a + b) / 2, 2.82), (b - .22 * (b - a) / .87, 2.63), (b - .08 * (b - a) / .87, 2.40), (b, 2.12), (b, 0)]
    for s in (-1, 1):
        lining(0, (s * 1.12, s * 1.54), ZF, 1.48, (YC, YC), [hall(.545, 1.405)]); lining(0, (s * 1.12, s * 1.54), 4.50, ZB, (YC, YC), [hall(4.565, 5.435)])
        for z in ((1.455, 1.86), (4.525, 4.12)):
            small = [(2.905, 0), (2.905, 1.43), (2.95, 1.59), (3.02, 1.72), (3.14, 1.83), (3.25, 1.72), (3.33, 1.59), (3.375, 1.43), (3.375, 0)]; A = [hall(1.595, 2.645), small]
            if s < 0: A = [[(-u, y) for u, y in h[::-1]] for h in A[::-1]]
            lining(2, z, *sorted((s * 1.53, s * 3.39)), (YC, YC), A)
    m.res = 1.                                                          # striped marble on the four piers, which carry the dome
    for s in (-1, 1):
        for z0, z1 in ((1.41, 1.91), (4.07, 4.58)):
            x0, x1 = sorted((s * 1.08, s * 1.61))
            for o, d, n in (((x0, z0), (x1 - x0, 0), (0, -1)), ((x0, z1), (x1 - x0, 0), (0, 1)), ((x0, z0), (0, z1 - z0), (-1, 0)), ((x1, z0), (0, z1 - z0), (1, 0))):
                m.tiled((o[0], .16, o[1]), (d[0], 0, d[1]), (0, 3.24, 0), (n[0], 0, n[1]), 'ablaq', .53, 1.); e = V3(n[0], 0, n[1]) * .02; f = V3(d[0], 0, d[1]); f /= np.linalg.norm(f)
                m.quad(V3(o[0], 0, o[1]) + e - f * .02, V3(d[0], 0, d[1]) + f * .04, (0, .16, 0), n and (n[0], 0, n[1]), 'marble', (0, .1, .9, .35)); m.quad(V3(o[0], .16, o[1]) + e - f * .02, V3(d[0], 0, d[1]) + f * .04, -e, up, 'marble', (0, .1, .9, .13))
                m.quad(V3(o[0], 3.30, o[1]) + e - f * .02, V3(d[0], 0, d[1]) + f * .04, (0, .10, 0), (n[0], 0, n[1]), 'trim', (0, 0, .34, 1)); m.quad(V3(o[0], 3.30, o[1]) + e - f * .02, V3(d[0], 0, d[1]) + f * .04, -e, dn, 'trim', (0, .8, .34, 1)); m.quad(V3(o[0], 3.40, o[1]) + e - f * .02, V3(d[0], 0, d[1]) + f * .04, -e, up, 'trim', (0, 0, .34, .2))
    m.res = .8
    # ---- the four great arches under the main dome
    a = np.linspace(0, math.pi, 25); E = np.r_[[[1.15, 3.0]], np.c_[1.15 * np.cos(a), YS + HD * np.sin(a)], [[-1.15, 3.0]]]; nn = np.r_[[[-1., 0]], np.c_[-np.cos(a) / 1.15, -np.sin(a) / HD], [[1., 0]]]
    for ax, c0, c1, mid in ((2, 1.855, 1.47, 0), (2, 4.125, 4.51, 0), (0, 1.125, 1.53, 2.99), (0, -1.125, -1.53, 2.99)):
        pt = lambda c, u, y: np.stack([np.full_like(u, c), y, u] if ax == 0 else [u, y, np.full_like(u, c)], -1); u = mid + E[:, 0]; n = np.zeros(3); n[ax] = np.sign(c0 - c1)
        m.grid(np.stack([pt(c0, u, E[:, 1]), pt(c0, u, np.full(len(u), 5.26))]), np.broadcast_to(n, (2, len(u), 3)), 'wall', np.stack([.5 + E[:, 0] / 7.2] * 2), np.stack([1 - (E[:, 1] - 2.4) / 7.2, np.full(len(u), 1 - 2.86 / 7.2)]))
        k = pt(0., nn[:, 0], nn[:, 1]); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(E, axis=0), axis=1))] / 4.2
        for i in range(len(u) - 1): m.grid(np.stack([pt(c0, u, E[:, 1]), pt(c1, u, E[:, 1])])[:, i:i + 2], np.stack([k, k])[:, i:i + 2], 'ablaq', np.array([[0, 0], [.4, .4]]), np.array([[l[i] % .8, l[i] % .8 + l[i + 1] - l[i]]] * 2).clip(0, 1))
    m.res = .62
    # ---- ceilings: loft from a rectangle to a circle or half ellipse, then a dome with the painted rosette
    def ray(a, hx, hz):
        c, s = np.cos(a), np.sin(a); k = 1 / np.maximum(np.abs(c) / hx, np.abs(s) / hz); return k * c, k * s
    def cupola(cx, cz, hx, hz, y0, y1, r, H, a, cell2='star', rz=None, rows=7, drum=0., axis=0, wall=None, clamp=True):
        """rectangle hx x hz at y0 -> ellipse r x rz at y1 -> optional drum -> dome of height H"""
        rz = rz or r; x, z = ray(a, hx, hz); ex, ez = r * np.cos(a), rz * np.sin(a); o = np.ones_like(a)
        A, B = np.stack([cx + x, y0 * o, cz + z], -1), np.stack([cx + ex, y1 * o, cz + ez], -1); P = np.stack([A * (1 - t) + B * t for t in (0, .5, 1)])
        P[1, :, 1] += (y1 - y0) * .12; free = np.abs(np.sin(a) if axis == 2 else np.cos(a)) < 1e-6 if axis else o < 0      # free: the open edge of a half-dome
        ring = np.stack([cx + ex, np.full_like(a, y1), cz + ez], -1); lift = V3(0, .03, 0); f = fit((cx, y1 + .03, cz), ring + lift) - lift if clamp else ring; ring = np.where(free[:, None], ring, f); P[2] = ring; N = np.stack([np.stack([cx - q[:, 0], -.9 * o, cz - q[:, 2]], -1) for q in P]); m.grid(P, N, cell2, .5 + (P[..., 0] - cx) / (2.05 * hx), .5 + (P[..., 2] - cz) / (2.05 * hz))
        yb = y1 + drum; t = np.linspace(0, math.pi / 2, rows + 1)[:, None]; P = np.stack([cx + ex * np.cos(t), yb + H * np.sin(t) * np.ones_like(ex), cz + ez * np.cos(t)], -1)
        if clamp: P = np.where(free[None, :, None], P, fit((cx, yb + .02, cz), P))
        if wall:
            Q = np.stack([ring, P[0]]); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(ring, axis=0), axis=1))]; nn = np.stack([-np.cos(a), 0 * a, -np.sin(a)], -1); w = max(1, round(u[-1] / 1.15)) / u[-1]
            with m.island():
                for i in range(len(a) - 1):
                    u0 = u[i] * w % 1; m.grid(Q[:, i:i + 2], np.stack([nn, nn])[:, i:i + 2], wall, np.array([[u0, min(1, u0 + (u[i + 1] - u[i]) * w)]] * 2), np.array([[1, 1], [0, 0]]), (u[i], 0))
        N = np.stack([-ex / r ** 2 * np.cos(t), -np.sin(t) / H * np.ones_like(ex), -ez / rz ** 2 * np.cos(t)], -1); k = .49 * (1 - t / (math.pi / 2)); m.grid(P, N, 'dome', .5 + k * np.cos(a), .5 + k * np.sin(a))
        return ex, ez, yb
    # painted cross vault in the corner bays
    F = lambda n: np.unique(np.r_[np.linspace(0, 2 * math.pi, n + 1)])
    def corners(hx, hz, n): c = math.atan2(hz, hx); return np.unique(np.round(np.r_[F(n), c, math.pi - c, math.pi + c, 2 * math.pi - c], 9))
    for s in (-1, 1):
        for z0, z1 in ((ZF, 1.48), (4.50, ZC)):
            hx, hz = (XC - 1.52) / 2, (z1 - z0) / 2; cupola(s * (XC + 1.52) / 2, (z0 + z1) / 2, hx, hz, YC - .17, YC - .03, .42, .36, corners(hx, hz, 24), rows=5, drum=.08, wall='trim')
    # half-domes over the four arms
    for z, sg, depth in ((1.48, -1, 1.48 - ZF), (4.50, 1, ZC - 4.50)):
        a = np.linspace(0, math.pi, 25) * sg; c = math.atan2(depth, 1.15); a = np.unique(np.round(np.r_[a, sg * c, sg * (math.pi - c)], 9)); cupola(0, z, 1.15, depth, YC - .17, YC, 1.15, HD, a, rz=depth - .02, drum=YS - YC, rows=10, axis=2, wall='band')
    for s in (-1, 1):
        d = XC - 1.52; c = math.atan2(1.15, d); a = np.unique(np.round(np.r_[np.linspace(-math.pi / 2, math.pi / 2, 25), c, -c], 9)) + (math.pi if s < 0 else 0)
        cupola(s * 1.52, 2.99, d, 1.15, YC - .17, YC, d - .02, HD, a, rz=1.15, drum=YS - YC, rows=10, axis=1, wall='band')
    # main dome: pendentives, drum with a ring of windows, painted shell
    a = corners(1.14, 1.145, 48); r = 1.13; ex, ez, yb = cupola(0, 2.99, 1.14, 1.145, 5.24, 5.52, r, 1.42, a, rows=10, drum=.44)
    b = np.linspace(0, 2 * math.pi, 49); y = np.array([5.52, 5.58, 5.96])
    for j, cell in ((0, 'band'), (1, 'wall')):
        P = np.stack([np.stack([r * np.cos(b), np.full_like(b, q), 2.99 + r * np.sin(b)], -1) for q in y[j:j + 2]])
        for i in range(48): m.grid(P[:, i:i + 2], np.stack([np.stack([-np.cos(b), 0 * b, -np.sin(b)], -1)] * 2)[:, i:i + 2], cell, np.array([[i % 4 / 4, (i % 4 + 1) / 4]] * 2), np.array([[1, 1], [0, 0]]) if j == 0 else np.array([[.24, .24], [0, 0]]))
    for i in range(16):
        q = 2 * math.pi * (i + .5) / 16; n = V3(-math.cos(q), 0, -math.sin(q)); e = V3(-math.sin(q), 0, math.cos(q)); m.quad(V3(0, 5.60, 2.99) - n * (r - .025) - e * .09, e * .18, (0, .34, 0), n, 'window')
    with m.dense(.3): m.lathe([(1.44, 5.18), (1.44, 5.50)], (0, 0, 2.99), 'gold', 24)    # behind the slit under the outer drum, faces outwards
    m.res = .8
    # ---- portico: painted ceiling and the back of the courtyard arcade, which the shell leaves open
    m.tiled((-3.05, YA, -.42), (6.1, 0, 0), (0, 0, .73), dn, 'star', .37, .37)
    bay = ARCH(.32, .74, .92, 1.22); pierced(-.405, (0, 0, 1), -3.05, 3.05, YA, [(x, bay) for x in (-2.675, -1.915, -.76, 0, .76, 1.915, 2.675)], 'wall', 7.2)
    m.res = 1.25
    # ---- mihrab: gilded frame, tiled wall, real niche with a half-dome
    z = ZB - .205; ni = ARCH(.24, .72, .93, 1.12); pierced(z, (0, 0, -1), -.62, .62, 1.62, [(0, ni)], 'tile', 1.75)
    for s in (-1, 1): m.box((min(s * .62, s * .70), 0, z - .05), (max(s * .62, s * .70), 1.62, ZB), 'gold', 'xXz')
    m.box((-.70, 1.62, z - .05), (.70, 1.74, ZB), 'gold', 'xXyYz'); m.quad((-.60, 1.635, z - .056), (1.2, 0, 0), (0, .09, 0), (0, 0, -1), 'band'); m.quad((-.70, 1.74, ZB - .02), (1.4, 0, 0), (0, .18, 0), (0, 0, -1), 'trim'); m.quad((-.70, 1.92, ZB - .01), (1.4, 0, 0), (0, .08, 0), (0, 0, -1), 'wall', (0, 0, .8, .05))
    a = np.linspace(0, math.pi, 11); y = np.array([0, .36, .72]); P = np.stack([np.stack([.24 * np.cos(a), np.full_like(a, q), z + .24 * np.sin(a)], -1) for q in y]); N = np.stack([np.stack([-np.cos(a), 0 * a, -np.sin(a)], -1)] * 3); m.grid(P, N, 'dado', np.repeat((a / math.pi)[None], 3, 0), np.repeat(np.array([[1.], [.5], [0]]), 11, 1))
    m.quad((-.14, .02, ZB), (.28, 0, 0), (0, 0, .04), up, 'marble', (0, 0, 1, .1))
    t = np.linspace(0, math.pi / 2, 6)[:, None]; P = np.stack([.24 * np.cos(a) * np.cos(t), .72 + .41 * np.sin(t) * np.ones_like(a), z + .24 * np.sin(a) * np.cos(t)], -1); N = V3(0, .72, z) - P; N[..., 1] *= .4; k = .49 * (1 - t / (math.pi / 2)); m.grid(P, N, 'dome', .5 + k * np.cos(a), .5 + k * np.sin(a))
    q = np.array(ni); big = np.array([(x * 1.17, yy + (.05 if yy else 0)) for x, yy in q])
    for i in range(len(q) - 1): m.grid(np.stack([[(*q[k], z - .008), (*big[k], z - .008)] for k in (i, i + 1)]).astype(float), np.broadcast_to(V3(0, 0, -1), (2, 2, 3)), 'gold', np.array([[0, .3]] * 2), np.array([[0, 0], [.5, .5]]))
    # ---- minbar, right of the mihrab, stairs facing the congregation
    x0, x1, zf, zt, H, n = .82, 1.08, 4.86, 5.66, .88, 8; dz, dy = (zt - zf) / n, H / n
    for i in range(n): m.quad((x0, i * dy, zf + i * dz), (x1 - x0, 0, 0), (0, dy, 0), (0, 0, -1), 'wood', (0, 0, 1, .4)); m.quad((x0, (i + 1) * dy, zf + i * dz), (x1 - x0, 0, 0), (0, 0, dz), up, 'rug', (.1, 0, .24, 1))
    m.quad((x0, H, zt), (x1 - x0, 0, 0), (0, 0, ZB - zt), up, 'rug', (.1, 0, .24, 1))
    for x, s in ((x0, -1), (x1, 1)):
        for d in (0, .02):                                              # stringer with railing, both sides visible
            X, S = x + s * (.02 - d), s if d == 0 else -s; f = lambda p: ((p[2] - zf) / (ZB - zf), 1 - p[1] / 1.2)
            m.poly([(X, 0, zf), (X, .22, zf), (X, H + .22, zt), (X, H + .22, ZB), (X, 0, ZB)], (S, 0, 0), 'panel', f)
        m.quad((min(x, x + s * .02), .22, zf), (.02, 0, 0), (0, H, zt - zf), V3(0, zt - zf, -H) / math.hypot(H, zt - zf), 'gold')
        m.quad((min(x, x + s * .02), 0, zf), (.02, 0, 0), (0, .22, 0), (0, 0, -1), 'gold')
        for zp in (zt + .02, ZB - .05): m.box((x - .012, H, zp - .012), (x + .012, H + .62, zp + .012), 'gold', 'xXzZ')
        m.box((x - .018, 0, zf - .036), (x + .018, .80, zf), 'panel', 'xXzZ', 'wood')
    m.box((x0 - .04, .72, zf - .04), (x1 + .04, .86, zf + .004), 'panel', 'xXyYzZ', 'wood'); m.box((x0 - .04, H + .60, zt - .03), (x1 + .04, H + .68, ZB - .01), 'panel', 'xXyYzZ', 'wood')
    c = ((x0 + x1) / 2, H + .68, (zt + ZB) / 2); m.lathe([(.15, 0), (.15, .05), (.10, .10), (.055, .24), (.02, .36), (.012, .42)], c, 'dome', 10, (.42, .08, .58, .3)); m.lathe([(.008, .42), (.022, .45), (.008, .48), (.0, .55)], c, 'gold', 6)
    # ---- bookshelves and reading stands in the side arms, candle stands by the mihrab
    def stand(cx, cz, y=.02):
        """folding stand with an open book, spine along x: for a reader sitting at smaller or larger x"""
        with m.same('stand'), m.dense(2.2):
            for k in (-1, 1):
                m.board((cx - .07, y, cz - k * .07), (1, 0, 0), (0, .20 / .244, k * .14 / .244), [(0, 0), (.14, 0), (.14, .244), (.07, .254), (0, .244)], .007, 'panel', lambda u, v: (v / .5, u / .25), 'wood')
                m.quad((cx - .06, y + .145, cz), (.12, 0, 0), (0, .055, k * .075), V3(0, .075, -k * .055) / .093, 'marble', (.2, .2, .4, .4))
    for s in (-1, 1):
        for zc in (2.32, 3.68):
            a, b = sorted((s * XW, s * 3.17)); m.box((a, 0, zc - .40), (b, .80, zc + .40), 'wood', 'zZY'); xf = s * 3.17; m.quad((xf, 0, zc + .40 * (-s)), (0, 0, .80 * s), (0, .80, 0), (-s, 0, 0), 'books')
        for zc in CUSHIONS: stand(s * 2.86, zc)                          # one before every cushion, the reader looks at the shelves
        cx = s * .62
        with m.same('candle'): m.lathe([(.075, 0), (.08, .02), (.03, .05), (.018, .10), (.032, .16), (.016, .22), (.016, .40), (.034, .43), (.05, .47), (.05, .48), (0, .48)], (cx, 0, 5.62), 'gold', 10); m.lathe([(.024, .48), (.024, .70), (.018, .705), (0, .70)], (cx, 0, 5.62), 'marble', 8); m.lathe([(.003, .70), (.002, .722), (0, .722)], (cx, 0, 5.62), 'dark', 4)
        with m.same('burner'): m.lathe([(.06, 0), (.065, .015), (.02, .04), (.016, .12), (.03, .16), (.07, .20), (.078, .25), (.066, .27), (.05, .31), (.02, .35), (.008, .36), (.012, .385), (0, .40)], (s * 1.34, 0, 1.18), 'gold', 10)
        for z, r, k in ((.62, .085, 1.), (.80, .07, .85), (.66, .06, .7)):    # water jars in the front corners
            with m.same('jar%g' % k): m.lathe(np.array([(.05, 0), (.085, .05), (.10, .13), (.085, .21), (.04, .26), (.035, .30), (.05, .325), (.036, .32), (.03, .28)]) * k, (s * {.62: 3.22, .80: 3.24, .66: 3.02}[z], 0, z), 'star', 12, (0, 0, .75, .5))
        for i, (x, z) in enumerate(((3.12, 4.86), (3.22, 5.02), (3.17, 4.94))):  # rolled carpets by the wall
            r, y0 = .05, .02 + .05 + (.085 if i == 2 else 0); t = np.linspace(0, 2 * math.pi, 9); P = np.stack([np.stack([s * x + r * np.cos(t), y0 + r * np.sin(t), np.full_like(t, z + q)], -1) for q in (0, .62)]); N = np.stack([np.stack([np.cos(t), np.sin(t), 0 * t], -1)] * 2)
            m.grid(P, N, 'rug', np.array([[0.] * 9, [.6] * 9]), np.repeat(np.linspace(0, 1, 9)[None], 2, 0))
            for q, nn in ((0, -1), (.62, 1)): m.grid(np.stack([np.repeat([[s * x, y0, z + q]], 9, 0), P[0] * [1, 1, 0] + [0, 0, z + q]]), np.broadcast_to(V3(0, 0, nn), (2, 9, 3)), 'medallion', np.stack([np.full(9, .5), .5 + .2 * np.cos(t)]), np.stack([np.full(9, .5), .5 + .2 * np.sin(t)]))
        for zc in CUSHIONS:                                              # cushions before the reading stands
            with m.same('cushion'):
                t = np.linspace(0, 2 * math.pi, 17); sq = 1 / np.maximum(np.abs(np.cos(t)), np.abs(np.sin(t))) ** .75; m.grid(np.stack([np.stack([s * 2.62 + r * sq * np.cos(t), np.full_like(t, y), zc + r * sq * np.sin(t)], -1) for r, y in ((.075, .02), (.088, .045), (.078, .066), (.045, .078), (.0, .080))]), np.stack([np.stack([k * np.cos(t), 0 * t + q, k * np.sin(t)], -1) for k, q in ((1, -.4), (1, .3), (.6, .8), (.2, 1), (0, 1))]), 'medallion', np.stack([.5 + k * sq * np.cos(t) for k in (.36, .33, .30, .17, 0)]), np.stack([.5 + k * sq * np.sin(t) for k in (.36, .33, .30, .17, 0)]))
    # longcase clock left of the mihrab, a common gift to Ottoman mosques in the 1800s
    m.box((-1.02, 0, 5.80), (-.76, .16, 5.99), 'wood', 'xXzY'); m.box((-.98, .16, 5.83), (-.80, .74, 5.99), 'panel', 'xXz', 'wood'); m.box((-1.01, .74, 5.81), (-.77, 1.00, 5.99), 'wood', 'xXyYz')
    m.quad((-.985, .765, 5.802), (.19, 0, 0), (0, .19, 0), (0, 0, -1), 'roundel'); m.box((-1.03, 1.00, 5.79), (-.75, 1.03, 5.99), 'gold', 'xXyYz'); m.lathe([(.03, 0), (.012, .03), (.022, .06), (0, .11)], (-.89, 1.03, 5.89), 'gold', 8)
    entrance(m)
    # ---- hanging lamps: glass oil lamps on gilded wheels
    m.res = 1.
    def chain(x, z, y0, y1):
        w = .007; y1 = min(y1, y1 - .4 + float(exit_((x, y1 - .4, z), V3(x, y1, z))) - .015)
        with m.dense(.5):
            for d, nn in (((w, 0, 0), (0, 0, 1)), ((0, 0, w), (1, 0, 0))):
                for f in (1, -1):
                    with m.same('chain'): m.quad(V3(x, y0, z) - V3(*d) / 2, d, (0, y1 - y0, 0), V3(*nn) * f, 'gold')
    def lamp(x, z, y, k=1.):
        with m.same('lamp'): m.lathe(np.array([(.0, 0), (.020, .006), (.040, .035), (.042, .06), (.022, .095), (.034, .13)]) * k, (x, y, z), 'glass', 8); m.lathe(np.array([(.036, .128), (.036, .136), (.0, .15)]) * k, (x, y, z), 'gold', 8)
    def egg(x, z, y):
        with m.same('egg'): m.lathe([(0, -.05), (.022, -.036), (.032, -.004), (.024, .03), (.006, .046), (0, .05)], (x, y, z), 'marble', 8); m.lathe([(0, -.085), (.008, -.07), (0, -.048)], (x, y, z), 'gold', 6)
    def hoop(cx, cz, y, R, seg, h, cell='gold', w=.02, rep=1):
        a = np.linspace(0, 2 * math.pi, seg + 1); u = np.linspace(0, 1, seg + 1); one = np.ones(seg + 1); C = lambda r, q: np.stack([cx + r * np.cos(a), np.full_like(a, q), cz + r * np.sin(a)], -1); n = lambda k, v: np.stack([k * np.cos(a), 0 * a + v, k * np.sin(a)], -1)
        for r, g in ((R - w / 2, -1), (R + w / 2, 1)):
            if cell == 'gold': m.grid(np.stack([C(r, y), C(r, y + h)]), np.stack([n(g, 0)] * 2), 'gold', np.stack([u] * 2), np.stack([one, 0 * one]))
            else:
                with m.island():
                    for i in range(seg): e = 2 * math.pi * R / seg; m.grid(np.stack([C(r, y), C(r, y + h)])[:, i:i + 2], np.stack([n(g, 0)] * 2)[:, i:i + 2], cell, np.array([[(i % 4) / 4, (i % 4 + 1) / 4]] * 2), np.array([[1., 1.], [0., 0.]]), (i * e, 0))
        for q, g in ((y, -1), (y + h, 1)): m.grid(np.stack([C(R - w / 2, q), C(R + w / 2, q)]), np.stack([n(0, g)] * 2), 'gold', np.stack([u] * 2), np.stack([one, 0 * one]))
    def rod(p, q, w=.008):
        d = q - p; f = np.cross(d, up if abs(d[1]) < .99 * np.linalg.norm(d) else V3(1, 0, 0)); f /= np.linalg.norm(f); g = np.cross(d, f); g /= np.linalg.norm(g)
        with m.same('rod'):
            for a, b in ((f, g), (g, f)):
                for k in (1, -1): m.quad(p - a * w / 2, a * w, d, b * k, 'gold')
    def wheel(cx, cz, y, R, n, top):
        """small wheel chandelier for the arms"""
        with m.same('wheel'): hoop(cx, cz, y, R, 16, .035)
        hub = V3(cx, y + .26, cz)
        for i in range(n): q = 2 * math.pi * i / n; lamp(cx + R * math.cos(q), cz + R * math.sin(q), y - .11, .85)
        for i in range(4): q = math.pi / 4 + i * math.pi / 2; rod(V3(cx + R * math.cos(q), y + .035, cz + R * math.sin(q)), hub)
        with m.same('hub'): m.lathe([(.0, -.07), (.012, -.05), (.03, -.02), (.034, .0), (.012, .05), (.0, .07)], hub, 'gold', 8)
        chain(cx, cz, y + .3, top)
    # the great chandelier: three rings of lamps round a turned stem, hung from the crown of the main dome
    cz = 2.99
    for R, y, seg, n, k in ((.96, 1.34, 48, 24, 1.05), (.64, 1.62, 32, 16, .95), (.33, 1.88, 24, 8, .9)):
        hoop(0, cz, y, R, seg, .075, 'trim', .022); hoop(0, cz, y - .012, R, seg, .016, 'gold', .04); hoop(0, cz, y + .071, R, seg, .016, 'gold', .04)
        for i in range(n):
            q = 2 * math.pi * (i + .5) / n; c, e = math.cos(q), math.sin(q); a = V3((R + .012) * c, y + .03, cz + (R + .012) * e); b = V3((R + .085) * c, y + .055, cz + (R + .085) * e); rod(a, b, .009); lamp((R + .085) * c, cz + (R + .085) * e, y + .04, k)
            if i % 2 == 0 and R > .5: egg(R * c, cz + R * e, y - .075)
        for i in range(8 if R > .5 else 4): q = 2 * math.pi * i / (8 if R > .5 else 4); c, e = math.cos(q), math.sin(q); rod(V3(R * c, y + .04, cz + R * e), V3(.03 * c, y + .04, cz + .03 * e), .012); rod(V3(R * c, y + .08, cz + R * e), V3(.02 * c, y + .08 + (2.62 - y) * (.86 if R > .9 else .8 if R > .5 else .7), cz + .02 * e), .006)
    m.lathe([(0, 1.10), (.018, 1.12), (.010, 1.15), (.055, 1.20), (.085, 1.27), (.06, 1.34), (.026, 1.40), (.022, 1.50), (.055, 1.57), (.062, 1.63), (.03, 1.70), (.02, 1.80), (.045, 1.88), (.03, 1.96), (.014, 2.06), (.014, 2.30), (.04, 2.36), (.05, 2.44), (.03, 2.54), (.012, 2.64), (0, 2.68)], (0, 0, cz), 'gold', 14)
    with m.same('chain'): pass
    chain(0, cz, 2.64, 7.37)
    for x, y, z in ((-2.2, 1.5, 2.99), (2.2, 1.5, 2.99), (0, 1.9, .95), (0, 1.5, 4.98)): wheel(x, z, y, .30, 8, 4.6)      # the one above the dikka hangs higher; its light: install.py LIGHTS, bake.py lamps
    for s in (-1, 1):
        for z in (.92, 5.06): chain(s * 2.27, z, 1.66, 3.62); lamp(s * 2.27, z, 1.44, 1.7)
    return m
