"""Finds holes: places where a camera above the ground sees the back of a face first. The game does not draw backs, so one looks through.
Looks at the shipped .rdm from 48 directions; see-through texels of the atlas (railings, banners) count as air.

blender -b --factory-startup --python holes.py -- <layer dir> [lod] [pixels across, default 500]
"""
import collections
import math
import os
import struct
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

LAYERS, *rest = sys.argv[sys.argv.index("--") + 1:]
LOD, RES = int(rest[0]) if rest else 0, int(rest[1]) if len(rest) > 1 else 500
HERE = os.path.dirname(os.path.abspath(__file__))
b = open(os.path.join(HERE, f"../../../../data/graphics/buildings/orient/oriental_embassy/rdm/oriental_embassy_tower_lod{LOD}.rdm"), "rb").read()
u = lambda o: struct.unpack_from("<I", b, o)[0]
vb, ib = u(u(32) + 12), u(u(32) + 16)
half = np.frombuffer(b, np.uint8, u(vb - 8) * 24, vb).reshape(-1, 24).copy().view(np.float16).astype(np.float64)
tri = np.frombuffer(b, "<u2", u(ib - 8), ib).reshape(-1, 3)[:, ::-1]  # the axis swap mirrors
P, UV = half[:, [0, 2, 1]], half[:, 10:12]
img = bpy.data.images.load(os.path.join(LAYERS, "embassy_tower_diff.png"))
N = img.size[0]
alpha = np.array(img.pixels[:], np.float32).reshape(N, N, 4)[::-1, :, 3]  # row 0 = top
tree = BVHTree.FromPolygons(P.tolist(), tri.tolist())


def solid(face, p):
    a, e, f = P[tri[face]]
    e, f, q = e - a, f - a, np.array(p) - a
    d00, d01, d11, d20, d21 = e @ e, e @ f, f @ f, q @ e, q @ f
    den = d00 * d11 - d01 * d01
    if abs(den) < 1e-16:
        return True
    v, w = (d11 * d20 - d01 * d21) / den, (d00 * d21 - d01 * d20) / den
    t = UV[tri[face]]
    s = t[0] * (1 - v - w) + t[1] * v + t[2] * w
    return alpha[int(s[1] % 1 * N) % N, int(s[0] % 1 * N) % N] > .4


found, rays = collections.Counter(), 0
for el in (8, 25, 42, 62):
    for k in range(12):
        az, e = math.radians(k * 30 + 7), math.radians(el)
        out = Vector((math.sin(az) * math.cos(e), -math.cos(az) * math.cos(e), math.sin(e)))
        right = Vector((math.cos(az), math.sin(az), 0))
        up = out.cross(right)
        step = 8 / RES
        for i in range(RES):
            for j in range(int(20 / step)):
                o = Vector((0, 0, 8.5)) + right * ((i + .5) * step - 4) + up * ((j + .5) * step - 10) + out * 40
                for _ in range(12):
                    hit, n, face, _ = tree.ray_cast(o, -out)
                    if hit is None or hit.z < .02:
                        break
                    if solid(face, hit):
                        rays += 1
                        if n.dot(out) < -1e-3 and not any(q.dot(out) > 1e-3 for _, q, _, _ in tree.find_nearest_range(hit, 3e-4)):  # sheets drawn on both sides are fine
                            found[tuple(round(c * 5) / 5 for c in hit)] += 1
                        break
                    o = hit - out * 1e-4
print(f"HOLES lod {LOD}: {sum(found.values())} of {rays} rays")
for c, n in found.most_common(25):
    print("  ", n, "near x %.1f y %.1f height %.1f" % c)
