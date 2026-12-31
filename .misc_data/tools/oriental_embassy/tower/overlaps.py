#!/usr/bin/env python3
"""Finds faces of the model that lie in one plane, look the same way and overlap: they flicker in game (z-fighting).
Uses the coordinates as the mesh stores them (half floats: steps of 0.002 at height 2 to 4 and 0.008 above 8), so gaps that vanish there count too.

Usage: python3 overlaps.py [gap]        default 0.006. Slivers under 0.01 in total are bits of columns inside the walls.
"""
import collections
import math
import struct
import sys

sys.dont_write_bytecode = True
import model  # noqa: E402


def stored(p):
    return struct.unpack("<3e", struct.pack("<3e", *p))


def area(p):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) / 2


def clip(p, q):
    """convex, counter-clockwise polygons in the plane"""
    for a, b in zip(q, q[1:] + q[:1]):
        side = lambda v: (b[0] - a[0]) * (v[1] - a[1]) - (b[1] - a[1]) * (v[0] - a[0])
        out = []
        for u, v in zip(p, p[1:] + p[:1]):
            su, sv = side(u), side(v)
            if su >= 0:
                out.append(u)
            if (su >= 0) != (sv >= 0):
                t = su / (su - sv)
                out.append((u[0] + t * (v[0] - u[0]), u[1] + t * (v[1] - u[1])))
        p = out
        if len(p) < 3:
            return []
    return p


def check(lod, gap):
    planes = collections.defaultdict(list)
    for face, (pts, _, _) in enumerate(model.build(lod).faces):
        for k in range(1, len(pts) - 1):
            p = [stored(pts[i]) for i in (0, k, k + 1)]
            a, b = ([p[j][i] - p[0][i] for i in range(3)] for j in (1, 2))
            n = (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
            size = math.sqrt(sum(x * x for x in n))
            if size > 1e-7:
                n = [x / size for x in n]
                planes[tuple(round(x * 50) for x in n)].append((sum(x * y for x, y in zip(n, p[0])), face, p, n))
    found = collections.defaultdict(float)
    for key, tris in planes.items():
        tris.sort(key=lambda t: t[0])
        drop = max(range(3), key=lambda i: abs(key[i]))
        u, v = (i for i in range(3) if i != drop)
        flat = []
        for _, _, p, _ in tris:
            q = [(c[u], c[v]) for c in p]
            q = q if area(q) > 0 else q[::-1]
            flat.append((q, min(x for x, _ in q), max(x for x, _ in q), min(y for _, y in q), max(y for _, y in q)))
        for i, (da, fa, pa, na) in enumerate(tris):
            for j in range(i + 1, len(tris)):
                if tris[j][0] - da > gap:
                    break
                A, B = flat[i], flat[j]
                if fa == tris[j][1] or A[1] >= B[2] - 1e-4 or B[1] >= A[2] - 1e-4 or A[3] >= B[4] - 1e-4 or B[3] >= A[4] - 1e-4:
                    continue
                c = clip(A[0], B[0])
                size = area(c) / abs(na[drop]) if len(c) > 2 else 0
                if size > 2e-5:
                    found[tuple(round(x, 1) + 0.0 for x in na), round(da, 2), round(sum(q[2] for q in pa) / 3)] += size
    print(f"LOD {lod}: overlapping area {sum(found.values()):.4f}")
    for (n, d, z), size in sorted(found.items(), key=lambda x: -x[1])[:12]:
        print(f"   {size:.4f} facing {n}, {d} from the origin, height about {z}")


for level in range(4):
    check(level, float(sys.argv[1]) if len(sys.argv) > 1 else .006)
