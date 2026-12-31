#!/usr/bin/env python3
"""Embassy tower meshes: writes oriental_embassy_tower_lod0..3.rdm byte by byte from model.build(lod).

Usage: python3 export_mesh.py [mod root]
The container (header, material and vertex-format blocks) comes from fountain02's n_well03_lod0.rdm; only vertices, indices,
counts, pointers and the bounding box are replaced. Game (x, y, z) = Blender (x, z, y), so the game shows what Blender shows.
Tangents follow vanilla: T = -dP/du, B = -dP/dv with v running down. Smooth faces get averaged normals, split at 50 degrees.
"""
import math
import os
import struct
import sys

sys.dont_write_bytecode = True
import model  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "../../../..")
TEMPLATE = os.path.join(MOD, "data/graphics/buildings/orient/fountain02/rdm/n_well03_lod0.rdm")
CLOTH_TEMPLATE = os.path.join(MOD, "data/graphics/buildings/orient/harbor_orient_04/rdm/harbor_14_cloth_lod0.rdm")
OUT = os.path.join(MOD, "data/graphics/buildings/orient/oriental_embassy/rdm")

sub = lambda a, b: [x - y for x, y in zip(a, b)]
dot = lambda a, b: sum(x * y for x, y in zip(a, b))
cross = lambda a, b: [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def unit(v):
    n = math.sqrt(dot(v, v))
    return [x / n for x in v] if n > 1e-12 else [0.0, 1.0, 0.0]


def newell(p):
    n = [0.0, 0.0, 0.0]
    for a, b in zip(p, p[1:] + p[:1]):
        n[0] += (a[1] - b[1]) * (a[2] + b[2])
        n[1] += (a[2] - b[2]) * (a[0] + b[0])
        n[2] += (a[0] - b[0]) * (a[1] + b[1])
    return n


def triangles(mesh):
    """-> vertices, indices. Fan triangles (all polygons are convex or star-shaped from their first corner)"""
    faces = []
    for pts, uvs, smooth in mesh.faces:
        p = [(x, z, y) for x, y, z in pts][::-1]  # the axis swap mirrors, so the winding turns round
        shift = math.floor(sum(u for u, _ in uvs) / len(uvs))  # strips tile: stay near 0, half floats are finest there
        faces.append((p, [(u - shift, 1 - v) for u, v in uvs][::-1], smooth, newell(p)))
    around = {}
    for p, _, smooth, n in faces:
        if smooth:
            for q in p:
                around.setdefault(tuple(round(c, 4) for c in q), []).append(n)
    verts, index, idx = [], {}, []
    lim = math.cos(math.radians(50))
    for p, uv, smooth, n in faces:
        fn = unit(n)
        nn = [unit([sum(c) for c in zip(*[m for m in around[tuple(round(c, 4) for c in q)] if dot(unit(m), fn) > lim])]) if smooth else fn for q in p]
        for k in range(1, len(p) - 1):
            ix = (0, k, k + 1)
            P, U = [p[i] for i in ix], [uv[i] for i in ix]
            g = cross(sub(P[1], P[0]), sub(P[2], P[0]))
            if dot(g, g) < 1e-14:
                continue
            e1, e2, a, c = sub(P[1], P[0]), sub(P[2], P[0]), sub(U[1], U[0]), sub(U[2], U[0])
            det = a[0] * c[1] - c[0] * a[1]
            if abs(det) < 1e-12:  # one colour: any frame does
                du, dv = e1, cross(fn, e1)
            else:
                du = [(x * c[1] - y * a[1]) / det for x, y in zip(e1, e2)]
                dv = [(y * a[0] - x * c[0]) / det for x, y in zip(e1, e2)]
            for i, pt, u in zip(ix, P, U):  # corners with the same place, normal and uv share one averaged tangent frame
                key = (struct.pack("<4e", *pt, 0) + byte3(nn[i]), struct.pack("<2e", *u), det > 0)
                if key not in index:
                    index[key] = len(verts)
                    verts.append([key, nn[i], [0.0] * 3, [0.0] * 3])
                v = verts[index[key]]
                w = math.sqrt(dot(g, g))
                for acc, d in ((v[2], unit(du)), (v[3], unit(dv))):
                    for q in range(3):
                        acc[q] -= d[q] * w
                idx.append(index[key])
    flat = lambda d, m: byte3(unit([x - q * dot(d, m) for x, q in zip(d, m)]))
    verts = [k[0] + flat(t, m) + flat(b, m) + k[1] for k, m, t, b in verts]
    return verts, idx


def byte3(v):
    q = [max(0, min(255, round((x + 1) * 127.5))) for x in v]
    return bytes(q + [1 if q[2] < 128 else 0])


def write(verts, idx, path, template=TEMPLATE, stride=24):
    b = open(template, "rb").read()
    u32 = lambda o: struct.unpack_from("<I", b, o)[0]
    entry = u32(32)
    assert u32(entry - 8) == 1, "template must have one Meta block"
    vb, ib, mi = u32(entry + 12), u32(entry + 16), u32(entry + 20)
    assert u32(vb - 4) == stride and u32(ib - 4) == 2 and u32(mi - 8) == 1
    assert len(verts) < 65536, f"{len(verts)} vertices do not fit 16 bit indices"
    old_tail = ib + 2 * u32(ib - 8)
    vbuf, ibuf = b"".join(verts), struct.pack("<%dH" % len(idx), *idx)
    head, tail = bytearray(b[:vb]), bytearray(b[old_tail:])
    new_ib = vb + len(vbuf) + 8
    delta = new_ib + len(ibuf) - old_tail
    for buf in (head, tail):
        for o in range(0, len(buf) - 3, 4):
            v = struct.unpack_from("<I", buf, o)[0]
            if old_tail <= v < len(b):
                struct.pack_into("<I", buf, o, v + delta)
    struct.pack_into("<I", head, vb - 8, len(verts))
    struct.pack_into("<I", head, entry + 16, new_ib)
    struct.pack_into("<2I", head, mi, 0, len(idx))
    pos = [struct.unpack_from("<3e" if stride == 24 else "<3f", v) for v in verts]
    lo, hi = [min(p[k] for p in pos) for k in range(3)], [max(p[k] for p in pos) for k in range(3)]
    struct.pack_into("<6f", head, entry + 28, *lo, *hi)
    with open(path, "wb") as f:
        f.write(bytes(head) + vbuf + struct.pack("<2I", len(idx), 2) + ibuf + bytes(tail))
    print(f"{os.path.basename(path)}: {len(verts)} vertices, {len(idx) // 3} triangles, box {[round(x, 3) for x in lo]} .. {[round(x, 3) for x in hi]}")


def cloth():
    """the banner as a sheet the game moves: 60 byte vertices (position, normal, tangent, bitangent, uv, pins), held along the rod, facing the street"""
    grid = model.banner_cloth()
    verts, idx, n = [], [], len(grid[0])
    for j, row in enumerate(grid):
        for x, z, u, v in row:
            verts.append(struct.pack("<14f", x, z, 0, 0, 0, -1, -1, 0, 0, 0, 1, 0, u, 1 - v) + (b"\xff\0\0\xff" if j == 0 else b"\0\0\0\xff"))
    for j in range(len(grid) - 1):
        for k in range(n - 1):
            a, b, c, d = j * n + k, j * n + k + 1, (j + 1) * n + k + 1, (j + 1) * n + k
            idx += [a, b, c, a, c, d] if (j + k) % 2 else [a, b, d, b, c, d]
    return verts, idx


if __name__ == "__main__":
    for lod in range(4):
        mesh = model.build(lod)
        write(*triangles(mesh), os.path.join(OUT, f"oriental_embassy_tower_lod{lod}.rdm"))
    write(*cloth(), os.path.join(OUT, "oriental_embassy_tower_banner_cloth.rdm"), CLOTH_TEMPLATE, 60)
    print("banners hang in the cfg at", [tuple(round(c, 3) for c in (x, z, y)) for x, y, z in mesh.banners])
