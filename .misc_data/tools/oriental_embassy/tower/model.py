"""Embassy tower geometry. Blender axes: x right, z up, the street is at -y (game -z). Footprint 6 x 4 (x +-3, y +-2).

Pure python; build(lod) returns a Mesh with polygons, uvs and smooth flags. Everything uses the one atlas of regions.py.
Every level of detail comes from the same script: the primitives below drop or merge parts by the global LOD (0 = full).
"""
import math

from regions import N, PX, REGION

TAU = 2 * math.pi
PAD = 1.5
LOD = 0
DEPTH = 1.2  # how far the foundation reaches below the ground; vanilla: 0.5 to 1.0
RISE = .56  # top of the podium above the middle of the plot. The ground inside a 6 x 4 plot rises up to 0.43 above its middle on
# 99.9 % of all plots of the Old World islands, 0.54 at most (tools/oriental_embassy/tower/plot_heights.py)


def arc(n):
    """segments of half an arch at the current level"""
    return (n, max(2, n // 2), 2, 1)[LOD]


def cell(name, s, t):
    """s, t in 0..1, t = 0 at the bottom of the picture"""
    x0, y0, x1, y1 = REGION[name]
    return ((x0 + PAD + s * (x1 - x0 - 2 * PAD)) / N, 1 - (y1 - PAD - t * (y1 - y0 - 2 * PAD)) / N)


def strip(name, length, t):
    """tiling strip: length in world units"""
    _, y0, _, y1 = REGION[name]
    return (length * PX / N, 1 - (y1 - PAD - t * (y1 - y0 - 2 * PAD)) / N)


class Mesh:
    def __init__(self):
        self.faces = []  # (points, uvs, smooth)
        self.banners = []  # where the cloths hang: top centre

    def face(self, pts, uvs, want=None, smooth=False):
        a = [0.0, 0.0, 0.0]
        for p, q in zip(pts, pts[1:] + pts[:1]):
            a[0] += (p[1] - q[1]) * (p[2] + q[2])
            a[1] += (p[2] - q[2]) * (p[0] + q[0])
            a[2] += (p[0] - q[0]) * (p[1] + q[1])
        if math.sqrt(sum(x * x for x in a)) < 1e-8:
            return
        if want and sum(x * y for x, y in zip(a, want)) < 0:
            pts, uvs = pts[::-1], uvs[::-1]
        self.faces.append((pts, uvs, smooth))

    def tris(self):
        return sum(len(f[0]) - 2 for f in self.faces)


class Wall:
    """flat frame on a wall: x along it, z up, d outwards"""

    def __init__(self, m, p0, p1, z0):
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        self.mat = "ashlar"
        self.m, self.o, self.L = m, (p0[0], p0[1], z0), math.hypot(dx, dy)
        self.u = (dx / self.L, dy / self.L)
        self.n = (self.u[1], -self.u[0], 0)  # polygons run counter-clockwise, so this points out

    def p(self, x, z, d=0.0):
        return (self.o[0] + self.u[0] * x + self.n[0] * d, self.o[1] + self.u[1] * x + self.n[1] * d, self.o[2] + z)

    def rect(self, x0, x1, z0, z1, name, d=0.0, planar=True, full=False):
        if x1 - x0 < 1e-5 or z1 - z0 < 1e-5:
            return
        q = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
        if full:
            uv = [cell(name, *s) for s in ((0, 0), (1, 0), (1, 1), (0, 1))]
        elif planar:
            return self.masonry(q, d)
        else:
            uv = [strip(name, x, t) for (x, _), t in zip(q, (0, 0, 1, 1))]
        self.m.face([self.p(x, z, d) for x, z in q], uv, self.n)

    def stone(self, x, z):
        return strip(self.mat, x + self.o[0] + self.o[1], min(1, max(0, z)))

    def masonry(self, q, d=0.0):
        """wall field, cut at every full unit of height because the strips do not tile upwards"""
        for k in range(math.floor(min(z for _, z in q)), math.ceil(max(z for _, z in q) - 1e-6)):
            c = q
            for lim, s in ((k, 1), (k + 1, -1)):
                o = []
                for a, b in zip(c, c[1:] + c[:1]):
                    ia, ib = (a[1] - lim) * s >= 0, (b[1] - lim) * s >= 0
                    if ia:
                        o.append(a)
                    if ia != ib:
                        t = (lim - a[1]) / (b[1] - a[1])
                        o.append((a[0] + t * (b[0] - a[0]), lim))
                c = o
            if len(c) > 2:
                self.m.face([self.p(x, z, d) for x, z in c], [self.stone(x, z - k) for x, z in c], self.n)

    def box(self, x0, x1, z0, z1, d0, d1, name="ashlar", front=None):
        """box standing out of the wall"""
        if front:
            self.rect(x0, x1, z0, z1, front, d1, full=True)
        else:
            self.rect(x0, x1, z0, z1, name, d1, planar=name == "ashlar")
        for a, b, w in (((x0, z0), (x0, z1), -1), ((x1, z0), (x1, z1), 1)):
            want = (self.u[0] * w, self.u[1] * w, 0)
            f = (lambda x, z, d: self.stone(x + d, z)) if name == "ashlar" else (lambda x, z, d: cell(name, d - d0, .5)) if REGION[name][2] - REGION[name][0] < N else (lambda x, z, d: strip(name, d, (z - z0) / (z1 - z0)))
            self.m.face([self.p(*a, d0), self.p(*a, d1), self.p(*b, d1), self.p(*b, d0)], [f(*a, d0), f(*a, d1), f(*b, d1), f(*b, d0)], want)
        for z, w in ((z0, -1), (z1, 1)):
            self.m.face([self.p(x0, z, d0), self.p(x1, z, d0), self.p(x1, z, d1), self.p(x0, z, d1)],
                        [strip("moulding", x0, .5), strip("moulding", x1, .5), strip("moulding", x1, .5 + .4), strip("moulding", x0, .9)], (0, 0, w))

    def opening(self, x0, x1, z0, z1, cx, a, sill, spring, rise, back="mashrabiya", depth=.10, ring="ablaq", rw=.07, rd=.03, seg=5, skin=None):
        """wall field x0..x1, z0..z1 with a pointed arch opening, its reveal, the window and a raised voussoir ring"""
        if LOD > 1 and not skin:  # far away: a flat wall with the window laid on it
            self.rect(x0, x1, z0, z1, "ashlar")
            out, H = arch(cx, a, sill, spring, rise, arc(seg)), spring + rise - sill
            self.m.face([self.p(x, z, .025) for x, z in out], [cell(back, (x - cx) / (2 * a) + .5, (z - sill) / H) for x, z in out], self.n)
            return
        out = arch(cx, a, sill, spring, rise, arc(seg))
        self.rect(x0, x1, z0, sill, "ashlar")
        self.rect(x0, cx - a, sill, spring, "ashlar")
        self.rect(cx + a, x1, sill, spring, "ashlar")

        def fld(x, z):
            if skin:
                return cell(skin, (x - x0) / (x1 - x0), (z - spring) / (z1 - spring) * .999)
            return self.stone(x, z)
        top = out[1:-1]
        cols = [(x1, spring)] + top + [(x0, spring)]
        for (xa, za), (xb, zb) in zip(cols, cols[1:]):
            q = [(xa, za), (xa, z1), (xb, z1), (xb, zb)]
            if skin:
                self.m.face([self.p(*c) for c in q], [fld(*c) for c in q], self.n)
            else:
                self.masonry(q)
        run = 0.0
        mid = (cx, (sill + spring) / 2)
        for (xa, za), (xb, zb) in zip(out, out[1:]):
            L = math.hypot(xb - xa, zb - za)
            w = (mid[0] - (xa + xb) / 2, mid[1] - (za + zb) / 2)
            want = (self.u[0] * w[0], self.u[1] * w[0], w[1])
            self.m.face([self.p(xa, za), self.p(xb, zb), self.p(xb, zb, -depth), self.p(xa, za, -depth)],
                        [strip("moulding", run, .3), strip("moulding", run + L, .3), strip("moulding", run + L, .75), strip("moulding", run, .75)], want)
            run += L
        self.m.face([self.p(cx - a, sill), self.p(cx + a, sill), self.p(cx + a, sill, -depth), self.p(cx - a, sill, -depth)],
                    [strip("moulding", 0, .3), strip("moulding", 2 * a, .3), strip("moulding", 2 * a, .7), strip("moulding", 0, .7)], (0, 0, 1))
        if back:
            H = spring + rise - sill
            self.m.face([self.p(x, z, -depth) for x, z in out], [cell(back, (x - cx) / (2 * a) + .5, (z - sill) / H) for x, z in out], self.n)
        if ring:
            self.ring(cx, a, sill, spring, rise, ring, rw, rd, seg)

    def ring(self, cx, a, sill, spring, rise, name, rw, rd, seg, d=0.0):
        inn, outr = arch(cx, a, sill, spring, rise, arc(seg)), arch(cx, a + rw, sill, spring, rise + rw * 1.25, arc(seg))
        run = 0.0
        for i in range(len(inn) - 1):
            A, B, C, D = inn[i], inn[i + 1], outr[i + 1], outr[i]
            L = math.hypot(B[0] - A[0], B[1] - A[1])
            self.m.face([self.p(*q, d + rd) for q in (A, B, C, D)], [strip(name, run, 0), strip(name, run + L, 0), strip(name, run + L, 1), strip(name, run, 1)], self.n)
            w = ((C[0] + D[0]) / 2 - cx, (C[1] + D[1]) / 2 - (sill + spring) / 2)
            for (P, Q), s in (((C, D), 1), ((A, B), -1))[:2 if LOD == 0 else 0]:
                self.m.face([self.p(*P, d), self.p(*Q, d), self.p(*Q, d + rd), self.p(*P, d + rd)],
                            [strip(name, run, .1), strip(name, run + L, .1), strip(name, run + L, .3), strip(name, run, .3)],
                            (self.u[0] * w[0] * s, self.u[1] * w[0] * s, w[1] * s))
            run += L


def arch(cx, a, sill, spring, rise, n):
    """pointed arch outline from bottom right over the apex to bottom left"""
    r = (a * a + rise * rise) / (2 * a)
    end = math.asin(min(1.0, rise / r))
    if rise > a:
        right = [(cx - (r - a) + r * math.cos(end * k / n), spring + r * math.sin(end * k / n)) for k in range(n + 1)]
    else:
        right = [(cx + a * math.cos(math.pi / 2 * k / n), spring + rise * math.sin(math.pi / 2 * k / n)) for k in range(n + 1)]
    left = [(2 * cx - x, z) for x, z in reversed(right)]
    return [(cx + a, sill)] + right + left[1:] + [(cx - a, sill)]


# ---------- polygons seen from above ----------

def rect_poly(hx, y0, y1):
    return [(-hx, y0), (hx, y0), (hx, y1), (-hx, y1)]


def cham(cx, cy, h, c):
    return [(cx - h + c, cy - h), (cx + h - c, cy - h), (cx + h, cy - h + c), (cx + h, cy + h - c),
            (cx + h - c, cy + h), (cx - h + c, cy + h), (cx - h, cy + h - c), (cx - h, cy - h + c)]


def ngon(cx, cy, r, n, turn=.5):
    return [(cx + r * math.cos(TAU * (k + turn) / n), cy + r * math.sin(TAU * (k + turn) / n)) for k in range(n)]


def grow(poly, d):
    """mitred offset of a convex counter-clockwise polygon"""
    out, n = [], len(poly)
    for i in range(n):
        a, b, c = poly[i - 1], poly[i], poly[(i + 1) % n]
        n1, n2 = nrm(a, b), nrm(b, c)
        k = 1 + n1[0] * n2[0] + n1[1] * n2[1]
        out.append((b[0] + d * (n1[0] + n2[0]) / k, b[1] + d * (n1[1] + n2[1]) / k))
    return out


def nrm(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy)
    return (dy / L, -dx / L)


def edges(poly):
    return list(zip(poly, poly[1:] + poly[:1]))


def belt(m, poly, z, prof, smooth=False):
    """moulding around a polygon. prof: start offset, then (offset, height, region, t0, t1) steps going up"""
    off, carry = prof[0], 0.0
    for step, (o1, dz, name, t0, t1) in enumerate(prof[1:], 2):
        dz += carry
        carry = 0.0
        if step < len(prof) and math.hypot(dz, o1 - off) < (0, .035, .075, .13)[LOD]:
            carry = dz  # too fine for this level: the next step takes its height
            continue
        if name in ("ashlar", "brick"):
            t0, t1 = 0, min(1, abs(dz))
        A, B = grow(poly, off), grow(poly, o1)
        run = 0.0
        for i in range(len(poly)):
            j = (i + 1) % len(poly)
            n = nrm(poly[i], poly[j])
            L = math.dist(A[i], A[j])
            Lr = L
            if name in MOTIF:  # whole motifs per side, not squashed when the band is lower than its strip
                x0, y0, x1, y1 = REGION[name]
                real = max(1e-3, math.hypot(dz, o1 - off))
                k = max(.6, min(2.6, (y1 - y0) / PX * abs(t1 - t0) / real))
                Lr = max(1, round(L * k * PX / MOTIF[name])) * MOTIF[name] / PX
            want = (n[0] * dz, n[1] * dz, off - o1) if abs(dz) > 1e-6 else (0, 0, 1 if o1 < off else -1)
            m.face([(*A[i], z), (*A[j], z), (*B[j], z + dz), (*B[i], z + dz)],
                   [strip(name, run, t0), strip(name, run + Lr, t0), strip(name, run + Lr, t1), strip(name, run, t1)], want)
            run += Lr
        off, z = o1, z + dz
    return z


def deck(m, poly, z, name="slate"):
    x0, y0 = min(p[0] for p in poly), min(p[1] for p in poly)
    for k in range(1, len(poly) - 1):
        t = [poly[0], poly[k], poly[k + 1]]
        m.face([(*p, z) for p in t], [(p[0] * PX / N, 1 - (REGION[name][3] - 1.5 - ((p[1] - y0) % 9) * 252 / max(1.0, max(q[1] for q in poly) - y0)) / N) for p in t], (0, 0, 1))


def pave(m, x0, x1, y0, y1, z):
    """floor of investor slabs. The picture is one unit square and repeats, so the floor is cut at every full unit"""
    xs, ys = ([a] + [k for k in range(math.ceil(a + 1e-6), math.ceil(b - 1e-6))] + [b] for a, b in ((x0, x1), (y0, y1)))
    for xa, xb in zip(xs, xs[1:]):
        for ya, yb in zip(ys, ys[1:]):
            s, t = math.floor(xa + 1e-6), math.floor(ya + 1e-6)
            m.face([(xa, ya, z), (xb, ya, z), (xb, yb, z), (xa, yb, z)], [cell("paving", x - s, y - t) for x, y in ((xa, ya), (xb, ya), (xb, yb), (xa, yb))], (0, 0, 1))


MOTIF = {"frieze": 128, "muqarnas": 32, "cobaltband": 32, "jali": 32}
CORNICE = [0, (.03, .04, "moulding", 0, .3), (.03, .10, "cobaltband", 0, 1), (.05, .02, "moulding", .5, .7), (.20, .26, "muqarnas", 0, 1),
           (.23, .03, "goldband", 0, .4), (.23, .06, "goldband", 0, 1), (.06, .0, "moulding", .2, .9)]
SMALL = [0, (.02, .02, "moulding", 0, .3), (.09, .12, "muqarnas", .33, 1), (.11, .05, "goldband", 0, 1), (.02, 0, "moulding", .2, .9)]
SILL = [0, (.05, .03, "moulding", .6, .8), (.05, .06, "moulding", .2, .7), (0, .03, "moulding", .7, 1)]
FRIEZE = [0, (.025, .02, "moulding", .7, .9), (.025, .28, "frieze", 0, 1), (0, .03, "moulding", .7, 1)]


def merlons(m, poly, z, w=.17, h=.19, t=.07, gap=.05):
    """ogee crenellation"""
    if LOD == 3:
        return
    shape = [(-.5, 0), (.5, 0), (.5, .42), (.2, .68), (0, 1), (-.2, .68), (-.5, .42)]
    if LOD == 2:
        shape = [shape[i] for i in (0, 1, 2, 4, 6)]
    for a, b in edges(poly):
        wl = Wall(m, a, b, z)
        n = max(1, int((wl.L + gap) / (w + gap)))
        step = wl.L / n
        for k in range(n):
            c = (k + .5) * step
            pts = [(c + x * w, y * h) for x, y in shape]
            uv = [cell("marble", .1 + (x - c + w / 2) * 3, .1 + y * 3) for x, y in pts]
            m.face([wl.p(x, y, 0) for x, y in pts], uv, wl.n)
            m.face([wl.p(x, y, -t) for x, y in pts], uv, tuple(-v for v in wl.n))
            for (xa, ya), (xb, yb) in list(zip(pts[1:], pts[2:] + pts[:1]))[:99 if LOD < 2 else 0]:
                w_ = (yb - ya, -(xb - xa))
                m.face([wl.p(xa, ya, 0), wl.p(xb, yb, 0), wl.p(xb, yb, -t), wl.p(xa, ya, -t)],
                       [strip("moulding", 0, .75), strip("moulding", .1, .75), strip("moulding", .1, .95), strip("moulding", 0, .95)],
                       (wl.u[0] * w_[0], wl.u[1] * w_[0], w_[1]))


# ---------- round parts ----------

def lathe(m, cx, cy, z, prof, seg, name, rep=1, melon=0.0, gores=0, t0=0.0, t1=1.0):
    """prof = [(r, z)] from the bottom up; the region is repeated rep times around"""
    if LOD:
        seg = rep * max(math.ceil((6, 5, 4)[LOD - 1] / rep), round(seg / rep * (.6, .45, .25)[LOD - 1]))
        if len(prof) > (7, 5, 4)[LOD - 1]:
            prof = prof[:-1][::(2, 2, 3)[LOD - 1]] + prof[-1:]
    zs = [0.0]
    for (ra, za), (rb, zb) in zip(prof, prof[1:]):
        zs.append(zs[-1] + math.hypot(rb - ra, zb - za))
    per = seg / rep

    def pt(j, k):
        r = prof[j][0]
        a = TAU * k / seg
        if gores:
            r *= 1 - melon * abs(math.cos(gores * a / 2)) ** 3
        return (cx + r * math.cos(a), cy + r * math.sin(a), z + prof[j][1])
    for j in range(len(prof) - 1):
        ta, tb = (t0 + (t1 - t0) * zs[i] / zs[-1] for i in (j, j + 1))
        dr, dz = prof[j + 1][0] - prof[j][0], prof[j + 1][1] - prof[j][1]
        for k in range(seg):
            s0, s1 = (k % per) / per, (k % per + 1) / per
            a = TAU * (k + .5) / seg
            q = [pt(j, k), pt(j, k + 1), pt(j + 1, k + 1), pt(j + 1, k)]
            uv = [cell(name, s0, ta), cell(name, s1, ta), cell(name, s1, tb), cell(name, s0, tb)]
            if prof[j + 1][0] < 1e-6:
                q, uv = q[:3], uv[:2] + [cell(name, (s0 + s1) / 2, tb)]
            if prof[j][0] < 1e-6:
                q, uv = q[1:], uv[1:]
            m.face(q, uv, (math.cos(a) * dz, math.sin(a) * dz, -dr), True)


ONION = [(.80, 0), (.90, .09), (.975, .20), (1.0, .34), (.985, .47), (.92, .62), (.81, .76), (.66, .90), (.48, 1.03), (.31, 1.15), (.17, 1.27), (.08, 1.40), (.04, 1.50)]


def dome(m, cx, cy, z, r, seg, gores, melon=.045, lod=1):
    prof = [(a * r, b * r) for a, b in (ONION if lod == 0 else ONION[::2])]
    lathe(m, cx, cy, z, prof, seg, "gore", gores, melon, gores)
    return z + 1.5 * r


def finial(m, cx, cy, z, s, crescent=True):
    prof = [(.10, -.06), (.05, .02), (.035, .08), (.09, .15), (.105, .21), (.07, .28), (.03, .33), (.06, .39), (.065, .43), (.03, .48), (.02, .60), (0 if not crescent else .015, .74)]
    if not crescent:
        prof = [prof[i] for i in (0, 2, 4, 6, 8, 9, 11)]
    lathe(m, cx, cy, z, [(a * s, b * s) for a, b in prof], 8 if crescent else 6, "gold", 1)
    if crescent and LOD < 3:
        R, zc, n = .17 * s, z + .90 * s, (14, 9, 6)[LOD]
        outer, inner = [], []
        for k in range(n + 1):
            a = math.radians(128 + 284 * k / n)
            outer.append((R * math.cos(a), R * math.sin(a)))
            b = math.radians(142 + 256 * k / n)
            inner.append((.76 * R * math.cos(b), .76 * R * math.sin(b) + .20 * R))
        inner[0], inner[-1] = outer[0], outer[-1]
        t = .022 * s
        g = lambda x, y: cell("gold", .5 + x, .5 + y)
        for k in range(n):
            q = [outer[k], outer[k + 1], inner[k + 1], inner[k]]
            for sg in (-1, 1):
                m.face([(cx + x, cy + sg * t, zc + y) for x, y in q], [g(x, y) for x, y in q], (0, sg, 0))
            for (P, Q), sg in (((outer[k], outer[k + 1]), 1), ((inner[k], inner[k + 1]), -1)):
                m.face([(cx + P[0], cy - t, zc + P[1]), (cx + Q[0], cy - t, zc + Q[1]), (cx + Q[0], cy + t, zc + Q[1]), (cx + P[0], cy + t, zc + P[1])],
                       [cell("gold", .1, .1), cell("gold", .2, .1), cell("gold", .2, .2), cell("gold", .1, .2)], (sg * (P[0] + Q[0]), 0, sg * (P[1] + Q[1]) - (0 if sg > 0 else -.4 * R)))


def column(m, cx, cy, z, r, h, seg=8):
    if LOD > 1:
        return
    lathe(m, cx, cy, z, [(r * 1.5, 0), (r * 1.5, .04 * h), (r * 1.05, .07 * h), (r, .10 * h), (r * .92, .84 * h)], seg, "marble")
    lathe(m, cx, cy, z + .84 * h, [(r * .92, 0), (r * 1.2, .02 * h), (r * 1.0, .04 * h), (r * 1.7, .13 * h), (r * 1.8, .16 * h), (0, .16 * h)], seg, "gold")


def chhatri(m, cx, cy, z, r, h, n=6, crescent=False, seg=18):
    """domed kiosk on columns, with a lit lantern inside"""
    base = ngon(cx, cy, r, n)
    z = belt(m, base, z, [0, (0, .14, "jali", 0, 1), (.03, .0, "moulding", .3, .7), (.03, .03, "goldband", 0, 1), (-.05, 0, "moulding", .2, .9)])
    deck(m, base, z - .02)
    for a, b in edges(ngon(cx, cy, r * .90, n)):
        wl = Wall(m, a, b, z)
        wl.rect(0, wl.L, 0, h, "qamariya", full=True)
    for x, y in ngon(cx, cy, r * .90, n if LOD < 2 else 0):
        q = r * .085
        lathe(m, x, y, z, [(q * 1.3, 0), (q, h * .10), (q * .9, h * .86)], 5, "marble")
        lathe(m, x, y, z + h * .86, [(q, 0), (q * 1.9, h * .14), (0, h * .14)], 5, "gold")
    top = belt(m, base, z + h, [-.25 * r, (-.02, 0, "moulding", .2, .8), (-.02, .07, "cobaltband", 0, 1), (r * .16, -.0, "goldband", 0, 1), (r * .16, .03, "goldband", 0, 1), (-.02, .06, "moulding", .3, .9), (-.02, .05, "goldband", 0, 1), (-.2 * r, 0, "moulding", .3, .9)])
    deck(m, grow(base, -.2 * r), top)  # inside the last ledge, not under it: two flat faces a hair apart flicker
    top = dome(m, cx, cy, top, r * .88, seg, 6 if seg == 18 else 8)
    finial(m, cx, cy, top, r * (1.3 if crescent else 1.0), crescent)


# ---------- building ----------

BANNER = dict(x=1.40, w=.50, h=.90, cols=5, rows=7, d=.05)  # centre left and right, size, grid of the cloth, distance from the wall. It ends 0.1 above the battlements of the portal


def banner_cloth():
    """grid of one banner around its top centre: rows from the rod down, then (x, z, u, v) with v down. The cloth is a separate mesh that the game moves"""
    b = BANNER
    return [[((k / (b["cols"] - 1) - .5) * b["w"], -j / (b["rows"] - 1) * b["h"], *cell("banner", k / (b["cols"] - 1), 1 - j / (b["rows"] - 1))) for k in range(b["cols"])] for j in range(b["rows"])]


def banner(m, wall, cx, top):
    """the rod; the cloth hangs from it"""
    w, d = BANNER["w"], BANNER["d"]
    wall.box(cx - w * .54, cx + w * .54, top, top + .035, 0, d + .03, "goldband")


def topiary(m, cx, cy, z, h, r):
    """clipped yew: a cone, or a ball when it is low"""
    if h > .6:
        pr = [(r * .55, 0), (r, .10), (r * .88, .28), (r * .60, .56), (r * .28, .82), (0, .98)]
        lathe(m, cx, cy, z, [(a, b * h) for a, b in pr], 10, "hedge", 2)
    else:
        lathe(m, cx, cy, z, [(r * math.sin(math.pi * k / 6), h * .5 * (1 - math.cos(math.pi * k / 6))) for k in range(7)], 10, "hedge", 2)


def roof(m, a, b, z, h):
    """slated skirt roof between two polygons with the same number of corners, lead-gilt ridge on the hips"""
    for i in range(len(a)):
        j = (i + 1) % len(a)
        n = nrm(a[i], a[j])
        L = math.dist(a[i], a[j])
        w = L / 2 - math.dist(b[i], b[j]) / 2
        run = min(1, math.hypot(h, abs((b[i][0] - a[i][0]) * n[0] + (b[i][1] - a[i][1]) * n[1])))
        m.face([(*a[i], z), (*a[j], z), (*b[j], z + h), (*b[i], z + h)],
               [strip("slate", 0, 0), strip("slate", L, 0), strip("slate", L - w, run), strip("slate", w, run)], (n[0], n[1], .5))


def dormer(m, wl, cx, d0, d1, w=.30, h=.36):
    """window gable standing in the slope"""
    zb = .06
    wl.rect(cx - w / 2, cx + w / 2, zb, zb + h, "mashrabiya", d1, full=True)
    top = zb + h
    m.face([wl.p(cx - w / 2 - .03, top, d1 + .01), wl.p(cx + w / 2 + .03, top, d1 + .01), wl.p(cx, top + .20, d1 + .01)], [cell("marble", 0, 0), cell("marble", 1, 0), cell("marble", .5, .7)], wl.n)
    for s in (-1, 1):
        x = cx + s * w / 2
        m.face([wl.p(x, zb, d1), wl.p(x, top, d1), wl.p(x, top, d0), wl.p(x, zb, d0)], [cell("marble", *q) for q in ((0, 0), (0, 1), (1, 1), (1, 0))], (wl.u[0] * s, wl.u[1] * s, 0))
        for side in (1, -1)[:2 if LOD == 0 else 1]:  # slates, and the underside of the eaves
            m.face([wl.p(x + s * .05, top - .03, d1 + .04), wl.p(cx, top + .21, d1 + .04), wl.p(cx, top + .21, d0), wl.p(x + s * .05, top - .03, d0)],
                   [strip("slate", 0, .1), strip("slate", 0, .4), strip("slate", .6, .4), strip("slate", .6, .1)], (wl.u[0] * s * side, wl.u[1] * s * side, side))


def chimney(m, cx, cy, z, h):
    p = [(cx - .11, cy - .19), (cx + .11, cy - .19), (cx + .11, cy + .19), (cx - .11, cy + .19)]
    t = belt(m, p, z, [0, (0, h * .7, "brick", 0, 1), (.03, .04, "moulding", .1, .5), (.03, .05, "moulding", .2, .8), (0, .02, "moulding", .7, .9),
                       (0, h * .14, "brick", 0, 1), (.045, .05, "moulding", 0, .5), (.045, .05, "moulding", .2, .8), (-.02, 0, "moulding", .3, .8)])
    deck(m, grow(p, -.02), t)
    for s in (-.09, .09) if LOD < 2 else ():
        lathe(m, cx, cy + s, t - .01, [(.055, 0), (.042, .15), (.055, .17), (0, .165)], 8, "terracotta")


def clock(m, wall, cx, z, r, d=.07, n=20):
    n = (n, 14, 10, 8)[LOD]
    ring = [(cx + r * math.cos(TAU * k / n), z + r * math.sin(TAU * k / n)) for k in range(n)]
    m.face([wall.p(x, y, d) for x, y in ring], [cell("clock", .5 + (x - cx) / r * .49, .5 + (y - z) / r * .49) for x, y in ring], wall.n)
    for (xa, ya), (xb, yb) in zip(ring, ring[1:] + ring[:1]):
        w = ((xa + xb) / 2 - cx, (ya + yb) / 2 - z)
        m.face([wall.p(xa, ya, 0), wall.p(xb, yb, 0), wall.p(xb, yb, d), wall.p(xa, ya, d)], [cell("gold", *q) for q in ((0, 0), (.2, 0), (.2, .2), (0, .2))], (wall.u[0] * w[0], wall.u[1] * w[0], w[1]))


def lamp_post(m, x, y, z, h=.62):
    if LOD == 3:
        return
    lathe(m, x, y, z, [(.06, 0), (.05, .05), (.018, .10), (.016, h)], 6, "iron")
    lathe(m, x, y, z + h, [(.02, 0), (.055, .05), (.055, .13), (.035, .15)], 6, "lamp")
    lathe(m, x, y, z + h + .15, [(.065, 0), (.03, .05), (0, .13)], 6, "iron")


def storey(m, poly, z, h, spec, mat="ashlar"):
    """walls all around; spec(edge index, length) -> list of (width share, kwargs or None)"""
    for i, (a, b) in enumerate(edges(poly)):
        wl = Wall(m, a, b, z)
        wl.mat = mat
        bays = spec(i, wl.L)
        tot = sum(w for w, _ in bays)
        x = 0.0
        for w, k in bays:
            w = w / tot * wl.L
            if k is None:
                wl.rect(x, x + w, 0, h, "ashlar")
            else:
                wl.opening(x, x + w, 0, h, x + w / 2, **k)
            x += w


FRONT, FLOOR = -1.45, .24  # front of the plinth, and its top (the terrace) above the podium
ENTRY = .36  # landing before the portal above the middle of the plot; the ground there rises 0.32 at most. Lower than the terrace, or the stairs get steep
GAP, STEP, FOOT = 1.20, -1.46, -1.985  # the entrance is cut into podium and plinth: half width, front edge of the landing, foot of the stairs
NOOK, CORE = -1.18, .95  # the cut ends beside the portal at y = NOOK; behind the portal (|x| < CORE) it goes on to -1.0, clear of the door niche


def notched(x, y0, y1):
    """footprint with the entrance cut out of its front"""
    return [(-x, y0), (-GAP, y0), (-GAP, NOOK), (-CORE, NOOK), (-CORE, -1.0), (CORE, -1.0), (CORE, NOOK), (GAP, NOOK), (GAP, y0), (x, y0), (x, y1), (-x, y1)]


def podium(m):
    """The building stays level (no terrain adaption), so it stands on a podium that is higher than the ground anywhere on the plot.
    Stairs and landing are let into its front; walls and stairs go on below the ground for the downhill side."""
    X, Y0, Y1 = 2.87, -1.77, 1.92
    top, lip = RISE - .10, .03
    plan = notched(X, Y0, Y1)
    prof = [(0, top), (lip, top + .02), (lip, top + .08), (0, RISE)]
    rings = [grow(plan, d) for d, _ in prof]
    for i, (a, b) in enumerate(edges(plan)):
        if 3 <= i <= 5:  # behind the portal
            continue
        wl, j = Wall(m, a, b, 0), (i + 1) % len(plan)
        wl.rect(0, wl.L, 0 if 1 <= i <= 7 else -DEPTH, top, "ashlar")
        for k, (t0, t1) in enumerate(((.02, .05), (.02, .09), (.05, .10))):  # coping
            q = [(*rings[k][i], prof[k][1]), (*rings[k][j], prof[k][1]), (*rings[k + 1][j], prof[k + 1][1]), (*rings[k + 1][i], prof[k + 1][1])]
            dz, dd = prof[k + 1][1] - prof[k][1], prof[k][0] - prof[k + 1][0]
            m.face(q, [strip("ashlar", 0, t0), strip("ashlar", wl.L, t0), strip("ashlar", wl.L, t1), strip("ashlar", 0, t1)], (wl.n[0] * dz, wl.n[1] * dz, dd))
    for x0, x1, y0, y1 in ((-X, -GAP, Y0, FRONT), (GAP, X, Y0, FRONT), (-X, .1 - X, FRONT, Y1), (X - .1, X, FRONT, Y1), (.1 - X, X - .1, Y1 - .1, Y1)):  # the plinth covers the rest
        n = math.ceil(y1 - y0)
        h = (y1 - y0) / n  # stones at their real size: the strip is one unit high
        for y in (y0 + k * h for k in range(n)):
            m.face([(x0, y, RISE), (x1, y, RISE), (x1, y + h, RISE), (x0, y + h, RISE)], [strip("ashlar", x0, 0), strip("ashlar", x1, 0), strip("ashlar", x1, h), strip("ashlar", x0, h)], (0, 0, 1))
    # stairs and landing
    pave(m, -GAP, GAP, STEP, NOOK, ENTRY)
    n = (7, 7, 4, 2)[LOD]
    rise, tread = ENTRY / n, (STEP - FOOT) / n
    for k in range(n):
        z1, y1, u = ENTRY - k * rise, STEP - k * tread, .37 * k
        y0 = y1 - tread
        m.face([(-GAP, y0, z1), (GAP, y0, z1), (GAP, y1, z1), (-GAP, y1, z1)], [strip("moulding", u, .02), strip("moulding", u + 2 * GAP, .02), strip("moulding", u + 2 * GAP, .37), strip("moulding", u, .37)], (0, 0, 1))
        m.face([(-GAP, y0, z1 - rise), (GAP, y0, z1 - rise), (GAP, y0, z1), (-GAP, y0, z1)], [strip("ashlar", u, .01), strip("ashlar", u + 2 * GAP, .01), strip("ashlar", u + 2 * GAP, .115), strip("ashlar", u, .115)], (0, -1, 0))
        for s in (-1, 1):  # cheeks of the steps that stand out before the podium
            if min(y1, Y0) - y0 > 1e-6:
                wl = Wall(m, *((s * GAP, y) for y in (y0, min(y1, Y0))[::s]), 0)
                wl.rect(0, wl.L, -DEPTH, z1, "ashlar")
    Wall(m, (-GAP, FOOT), (GAP, FOOT), 0).rect(0, 2 * GAP, -DEPTH, 0, "ashlar")


def build(lod=0):
    global LOD
    LOD = lod
    m = Mesh()
    podium(m)
    done = len(m.faces)
    # --- plinth. From here on z = 0 is the top of the podium; everything is lifted by RISE at the end
    z = belt(m, notched(2.84, FRONT, 1.89), 0, [0, (0, .14, "ashlar", 0, .14), (.03, .02, "moulding", .3, .5), (.03, .06, "moulding", .2, .8), (0, .02, "moulding", .7, .9)])
    for x0, x1, y0, y1 in ((GAP, 2.84, FRONT, NOOK), (CORE, 2.84, NOOK, -.90), (2.45, 2.84, -.90, 1.50)):  # terrace; the palace covers the middle
        pave(m, x0, x1, y0, y1, z)
        pave(m, -x1, -x0, y0, y1, z)
    pave(m, -2.84, 2.84, 1.50, 1.89, z)
    base = z  # FLOOR
    for s in (-1, 1):
        bx = [(s * 1.34 - .10, -1.74), (s * 1.34 + .10, -1.74), (s * 1.34 + .10, FRONT - .035), (s * 1.34 - .10, FRONT - .035)]
        t = belt(m, bx, 0, [0, (0, .30, "ashlar", .1, .35), (.02, 0, "moulding", .3, .5), (.02, .05, "goldband", 0, 1), (0, 0, "moulding", .3, .5)])
        deck(m, bx, t)
        lamp_post(m, s * 1.34, -1.62, t)
        # planted beds
        bed = [(s * 2.15 - .65, -1.74), (s * 2.15 + .65, -1.74), (s * 2.15 + .65, FRONT - .06), (s * 2.15 - .65, FRONT - .06)]
        t = belt(m, bed, 0, [0, (0, .10, "cobaltband", 0, 1), (.025, 0, "moulding", .3, .5), (.025, .04, "moulding", .2, .8), (-.05, 0, "moulding", .3, .9)])
        hd = grow(bed, -.05)
        t2 = t + .09
        for i, (a, b) in enumerate(edges(hd)):
            wl = Wall(m, a, b, t - .03)
            reps = max(1, round(wl.L / .5))
            for q in range(reps):
                wl.m.face([wl.p(wl.L * q / reps, 0), wl.p(wl.L * (q + 1) / reps, 0), wl.p(wl.L * (q + 1) / reps, .12), wl.p(wl.L * q / reps, .12)],
                          [cell("hedge", 0, 0), cell("hedge", 1, 0), cell("hedge", 1, .3), cell("hedge", 0, .3)], wl.n)
        xs = [hd[0][0] + (hd[1][0] - hd[0][0]) * q / 3 for q in range(4)]
        for xa, xb in zip(xs, xs[1:]):
            m.face([(xa, hd[0][1], t2), (xb, hd[0][1], t2), (xb, hd[2][1], t2), (xa, hd[2][1], t2)], [cell("hedge", *q) for q in ((0, 0), (1, 0), (1, 1), (0, 1))], (0, 0, 1))
        for x, h, r in ((1.70, .95, .15), (2.15, .38, .15), (2.60, .95, .15)):
            topiary(m, s * x, (hd[0][1] + hd[2][1]) / 2, t2 - .01, h, r)

    # --- lower palace, two storeys
    CY = .36
    low = rect_poly(2.55, -.98, 1.60)
    z = belt(m, low, base, [.06, (.06, .10, "ashlar", 0, .05), (0, .04, "moulding", .7, 1)])
    # Windows. The surround (2 a + 2 rw) has to be narrower than the bay, or neighbours lie in one plane and flicker. Widths are world
    # units here (they add up to the wall), placed between the corner turrets (0.355 from the corners) and the portal (x 1.13)
    big = dict(a=.27, sill=.02, spring=.82, rise=.33, back="qamariya", depth=.13)
    side = dict(big, a=.24, rise=.30, rw=.06)
    front = dict(big, a=.20, rise=.26, rw=.05)
    small = dict(a=.155, sill=.12, spring=.50, rise=.20, back="mashrabiya", depth=.07, rw=.045, seg=4, ring="moulding")
    slit = dict(small, a=.14, rise=.18, rw=.035)

    def ground(i, L):
        return ([(.36, None), (.505, front), (.505, front), (2.36, None), (.505, front), (.505, front), (.36, None)], [(.375, None)] + [(.61, side)] * 3 + [(.375, None)],
                [(.45, None)] + [(.70, big)] * 6 + [(.45, None)])[i % 2 or i]

    def upper(i, L):
        return ([(.36, None)] + [(.365, slit)] * 3 + [(2.19, None)] + [(.365, slit)] * 3 + [(.36, None)], [(.35, None)] + [(.47, small)] * 4 + [(.35, None)],
                [(.5, None)] + [(.41, small)] * 10 + [(.5, None)])[i % 2 or i]
    storey(m, low, z, 1.34, ground)
    z = belt(m, low, z + 1.34, FRIEZE)
    storey(m, low, z, .86, upper, "brick")
    z = belt(m, low, z + .86, CORNICE)
    lowtop = z
    mid = rect_poly(1.86, CY - 1.10, CY + 1.10)
    roof(m, grow(low, .17), grow(mid, .03), z, .46)
    for s in (-1, 1):
        for y in (-.02, .80):
            chimney(m, s * 2.24, y, z, 1.35)
    # corner turrets
    for sx in (-1, 1):
        for y in (-.93, 1.53):
            t = ngon(sx * 2.50, y, .33, 8)
            q = belt(m, t, base, [.06, (.06, .16, "ashlar", 0, .08), (0, .04, "moulding", .7, 1), (0, .65, "ashlar", 0, 1), (0, .64, "ashlar", 0, 1)] + FRIEZE[1:] + [(0, .84, "ashlar", .3, .72)] + SMALL[1:] + [(0, .30, "ashlar", .1, .25)] + SMALL[1:])
            deck(m, grow(t, .02), q)  # eight corners below, six above
            chhatri(m, sx * 2.50, y, q, .33, .50, 6)

    # --- portal
    px, py, ph = 1.02, -1.32, 3.72
    foot = ENTRY - RISE
    por = [(-px, py), (px, py), (px, -.5), (-px, -.5)]
    zp = belt(m, por, foot, [.05, (.05, .04, "ashlar", 0, .06), (0, .03, "moulding", .7, 1)])
    for a, b in edges(por)[1::2]:
        Wall(m, a, b, zp).rect(0, -.5 - py, 0, 1.9, "ashlar")
        Wall(m, a, b, zp + 1.9).rect(0, -.5 - py, 0, ph - 1.9, "ashlar")
    Wall(m, *edges(por)[2], lowtop - .3).rect(0, 2 * px, 0, zp + ph - lowtop + .3, "ashlar")
    f = Wall(m, por[0], por[1], zp)
    W = 2 * px
    for x0, x1, z0 in ((.09, .35, 0), (W - .35, W - .09, 0), (.35, W - .35, ph - .27)):  # backing: one looks between the strips of the frame, they stand out by different amounts
        f.rect(x0, x1, z0, ph, "moulding", planar=False)
    # frame: stone edge, tile border, gold line
    for x0, x1, nm, d in ((0, .09, "moulding", 0), (.09, .12, "goldband", .01), (.12, .32, "frieze", .015), (.32, .35, "goldband", .01)):
        for s in (0, 1):
            xa, xb = (x0, x1) if s == 0 else (W - x1, W - x0)
            m.face([f.p(xa, 0, d), f.p(xb, 0, d), f.p(xb, ph, d), f.p(xa, ph, d)], [strip(nm, 0, 0), strip(nm, 0, 1), strip(nm, 8.75, 1), strip(nm, 8.75, 0)], f.n)
    f.rect(.35, W - .35, ph - .27, ph - .24, "goldband", .012, planar=False)
    q = 8 * 128 / PX
    m.face([f.p(.12, ph - .24, .027), f.p(W - .12, ph - .24, .027), f.p(W - .12, ph - .02, .027), f.p(.12, ph - .02, .027)],
           [strip("frieze", 0, 0), strip("frieze", q, 0), strip("frieze", q, 1), strip("frieze", 0, 1)], f.n)
    f.rect(.09, W - .09, ph - .02, ph, "goldband", .022, planar=False)
    zi = ph - .27
    cx, a, spring, rise = px, .56, 1.95, .80
    f.opening(.35, W - .35, 0, zi, cx, a, 0, spring, rise, back=None, depth=.05, ring="ablaq", rw=.10, rd=.045, seg=8, skin="arabesque")
    # stepped, ever smaller arches lead to the door
    d, orders = -.05, [("muqarnas", .07), ("cobaltband", .035), ("muqarnas", .07), ("goldband", .03)]
    deep = .055  # of each order. The niche has to end before the foot of the palace wall behind it (y -1.04)
    aa, sp, ri = a, spring, rise
    for nm, inset in orders:
        o1, o2 = arch(cx, aa, 0, sp, ri, arc(8)), arch(cx, aa - inset, 0, sp - inset * .3, ri - inset * .9, arc(8))
        run = 0.0
        for i in range(len(o1) - 1):
            A, B, C, D = o1[i], o1[i + 1], o2[i + 1], o2[i]
            L = math.dist(A, B)
            uv = lambda t: [strip(nm, run, t[0]), strip(nm, run + L, t[0]), strip(nm, run + L, t[1]), strip(nm, run, t[1])]
            m.face([f.p(*A, d), f.p(*B, d), f.p(*C, d - .015), f.p(*D, d - .015)], uv((1, 0)), f.n)
            w = (cx - (C[0] + D[0]) / 2, 1.0 - (C[1] + D[1]) / 2)
            m.face([f.p(*D, d - .015), f.p(*C, d - .015), f.p(*C, d - deep), f.p(*D, d - deep)],
                   [strip("moulding", run, .3), strip("moulding", run + L, .3), strip("moulding", run + L, .8), strip("moulding", run, .8)], (f.u[0] * w[0], f.u[1] * w[0], w[1]))
            run += L
        aa, sp, ri, d = aa - inset, sp - inset * .3, ri - inset * .9, d - deep
    m.face([f.p(cx - a, 0, -.05), f.p(cx + a, 0, -.05), f.p(cx + a, 0, d), f.p(cx - a, 0, d)], [strip("moulding", 0, .02), strip("moulding", 2 * a, .02), strip("moulding", 2 * a, .9), strip("moulding", 0, .9)], (0, 0, 1))
    # back wall: door, lit star window above
    o = arch(cx, aa, 0, sp, ri, arc(8))
    top = sp + ri
    m.face([f.p(x, zz, d) for x, zz in o], [cell("arabesque", (x - cx) / (2 * aa) * .6 + .5, zz / top) for x, zz in o], f.n)
    dr = arch(cx, .235, 0, .98, .30, arc(6))
    m.face([f.p(x, zz, d + .012) for x, zz in dr], [cell("door", (x - cx) / .47 + .5, zz / 1.28) for x, zz in dr], f.n)
    f.ring(cx, .235, 0, .98, .30, "ablaq", .06, .035, 6, d)
    wd = arch(cx, .17, 1.52, 1.86, .24, arc(5))
    m.face([f.p(x, zz, d + .012) for x, zz in wd], [cell("qamariya", (x - cx) / .34 + .5, (zz - 1.52) / .58) for x, zz in wd], f.n)
    f.ring(cx, .17, 1.52, 1.86, .24, "goldband", .035, .03, 5, d)
    zq = belt(m, por, zp + ph, CORNICE)
    deck(m, grow(por, .06), zq)
    merlons(m, grow(por, .20), zq - .01, w=.20, h=.25, gap=.05)
    for s in (-1, 1):  # slender engaged pillars with gilded domelets
        x = s * (px + .03)
        lathe(m, x, py, foot, [(.085, .18), (.078, ph + .10)], 10, "marble")
        lathe(m, x, py, foot, [(.13, 0), (.13, .12), (.09, .18)], 10, "gold")
        lathe(m, x, py, foot + 1.72, [(.085, 0), (.105, .03), (.105, .09), (.085, .12)], 10, "gold")
        lathe(m, x, py, foot + ph + .10, [(.08, 0), (.15, .20), (.17, .24), (.17, .32), (.12, .33), (.12, .60), (.15, .62), (.15, .66), (0, .66)], 10, "gold")
        finial(m, x, py, dome(m, x, py, foot + ph + .76, .16, 12, 4, .02), .5, False)

    # --- second block
    z = belt(m, mid, lowtop + .42, [.04, (.04, .12, "ashlar", 0, .06), (0, .04, "moulding", .7, 1)])
    tall = dict(a=.19, sill=.12, spring=.98, rise=.26, back="qamariya", depth=.10, rw=.055, ring="moulding")
    storey(m, mid, z, 1.42, lambda i, L: [(.86, None), (2.0, None), (.86, None)] if i == 0 else [(.3, None)] + [(.52, tall)] * (6 if i == 2 else 3) + [(.3, None)], "brick")
    for i, (p, q) in enumerate(edges(mid)):  # stone corners
        wl = Wall(m, p, q, z)
        wl.box(0, .17, 0, 1.42, 0, .03)
        wl.box(wl.L - .17, wl.L, 0, 1.42, 0, .03)
    fr = Wall(m, mid[0], mid[1], z)
    for s in (-1, 1):
        banner(m, fr, 1.86 + s * BANNER["x"], 1.34)
        m.banners.append((s * BANNER["x"], mid[0][1] - BANNER["d"], z + 1.34 + RISE))
    z = belt(m, mid, z + 1.42, FRIEZE)
    z = belt(m, mid, z, CORNICE)
    skirt = rect_poly(1.17, CY - 1.17, CY + 1.17)
    roof(m, grow(mid, .17), skirt, z, .62)
    deck(m, skirt, z + .62)
    for i, (p, q) in enumerate(edges(grow(mid, .02))):
        wl = Wall(m, p, q, z)
        for s in (-.42, .42):
            dormer(m, wl, wl.L / 2 + s, *((-.62, -.12) if i % 2 else (.02, .20)))
    midtop = z + .60
    for sx in (-1, 1):
        for sy in (-1, 1):
            c = (sx * 1.62, CY + sy * .86)
            t = ngon(*c, .30, 8)
            q = belt(m, t, z, [0, (0, .42, "ashlar", 0, .13)] + SMALL[1:])
            deck(m, grow(t, .02), q)
            chhatri(m, *c, q, .30, .48, 6)

    # --- tower shaft
    sh = cham(0, CY, 1.12, .30)
    z = belt(m, sh, midtop, [.08, (.08, .30, "ashlar", 0, .15), (0, .06, "moulding", .7, 1)])
    giant = dict(a=.27, sill=.06, spring=1.30, rise=.38, back="qamariya", depth=.13, rw=.065, ring="ablaq")
    slim = dict(a=.115, sill=.12, spring=.52, rise=.17, back="mashrabiya", depth=.07, rw=.04, seg=4, ring="moulding")
    nook = dict(a=.115, sill=.12, spring=.52, rise=.17, back="mashrabiya", depth=.06, rw=.035, seg=4, ring="moulding")
    for lvl in range(2):
        zs, h = z, 1.84
        for i, (p, q) in enumerate(edges(sh)):
            wl = Wall(m, p, q, zs)
            wl.mat = "brick"
            if i % 2:
                for t in range(2):
                    w2 = Wall(m, p, q, zs + t * .92)
                    w2.mat = "brick"
                    w2.opening(0, wl.L, 0, .92, wl.L / 2, **nook)
                continue
            s = (wl.L - .78) / 2
            if lvl == 0:
                wl.opening(s, s + .78, 0, h, wl.L / 2, **giant)
            else:
                wl.opening(s, s + .78, 0, 1.0, wl.L / 2, a=.24, sill=.08, spring=.62, rise=.24, back="qamariya", depth=.08, rw=.05, ring="moulding")
                w2 = Wall(m, p, q, zs + 1.0)
                w2.mat = "brick"
                w2.rect(s, s + .78, 0, h - 1.0, "brick")
                clock(m, wl, wl.L / 2, 1.42, .36)
            for t in range(2):
                w2 = Wall(m, p, q, zs + t * .92)
                w2.mat = "brick"
                w2.opening(0, s, 0, .92, s / 2, **slim)
                w2.opening(wl.L - s, wl.L, 0, .92, wl.L - s / 2, **slim)
        for x, y in grow(sh, .015) if LOD < 2 else ():
            lathe(m, x, y, zs + .10, [(.05, 0), (.05, h - .22)], 6, "marble")
            lathe(m, x, y, zs, [(.075, 0), (.075, .07), (.05, .10)], 6, "marble")
            lathe(m, x, y, zs + h - .12, [(.05, 0), (.085, .08), (.085, .12), (0, .12)], 6, "gold")
        z = belt(m, sh, zs + h, FRIEZE if lvl == 0 else SILL)
    z = belt(m, sh, z, FRIEZE)
    # gallery on a deep muqarnas crown
    z = belt(m, sh, z, [0, (.03, .03, "goldband", 0, 1), (.13, .16, "muqarnas", .33, 1), (.15, .03, "goldband", 0, .5), (.32, .30, "muqarnas", 0, 1), (.36, .03, "goldband", 0, .5), (.36, .08, "goldband", 0, 1), (.34, 0, "moulding", .2, .5)])
    gal = grow(sh, .34)
    deck(m, gal, z)
    zt = belt(m, gal, z, [0, (0, .24, "jali", 0, 1), (.02, 0, "moulding", .3, .5), (.02, .04, "goldband", 0, 1), (-.05, 0, "moulding", .3, .8)])
    belt(m, grow(gal, -.05)[::-1], z, [0, (0, .24, "jali", 0, 1), (0, zt - z - .24, "moulding", .3, .5)])  # the side towards the tower
    for sx in (-1, 1):
        for sy in (-1, 1):
            chhatri(m, sx * .90, CY + sy * .90, z, .27, .50, 6)  # between the crown and the railing

    # --- octagonal crown
    oc = ngon(0, CY, .90, 8)
    z = belt(m, oc, z, [.05, (.05, .14, "ashlar", 0, .07), (0, .04, "moulding", .7, 1)])
    storey(m, oc, z, 1.18, lambda i, L: [(1, dict(a=.20, sill=.05, spring=.74, rise=.27, back="qamariya", depth=.11, rw=.055))])
    for x, y in oc:
        column(m, x, y, z, .05, 1.18, 6)
    z = belt(m, oc, z + 1.18, FRIEZE)
    z = belt(m, oc, z, [0, (.03, .02, "goldband", 0, .3), (.17, .20, "muqarnas", .1, 1), (.19, .06, "goldband", 0, 1), (0, 0, "moulding", .2, .9)])
    deck(m, oc, z)
    merlons(m, grow(oc, .17), z - .01, w=.15, h=.17)
    # drum and dome
    dn = ngon(0, CY, .80, 16)
    z = belt(m, dn, z, [0, (0, .12, "ashlar", 0, .06), (0, .25, "frieze", 0, 1), (.03, .02, "goldband", 0, .3), (.03, .06, "goldband", 0, 1), (-.08, 0, "moulding", .2, .9)])
    z = dome(m, 0, CY, z - .01, .98, 64, 16, .05, 0)
    finial(m, 0, CY, z, 1.1)
    m.faces[done:] = [([(x, y, z + RISE) for x, y, z in p], uv, smooth) for p, uv, smooth in m.faces[done:]]
    return m
