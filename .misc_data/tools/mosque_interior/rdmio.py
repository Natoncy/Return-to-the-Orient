"""Reads single-Meta .rdm meshes (P4h_N4b_G4b_B4b_T2h) and writes a new geometry into the frame of an existing one."""
import struct, numpy as np
# No direct sun on the hall. The game's far shadow cascades let the sun through 1-2 tiles of wall (depth bias), which flickers.
# Material switch "self shadowing" with a height map above 1 (HEIGHT) makes ParallaxSelfShadowing() return 0 = always in the sun's
# shadow; lamps, ambient and glow stay. SCALE must stay >= .25 (two samples). The same switch moves the texture lookup by
# .005 * SCALE * (view.T / view.N): the tangents are therefore tilted towards the normal (T' = LEAN T + K N, same for B), which
# leaves LEAN of the moving part and a constant part (SHIFT, taken off the UVs here); lean() rewrites the normal map to match.
SCALE, HEIGHT, LEAN = .26, 16., .2; K = (1 - LEAN ** 2) ** .5; SHIFT = .005 * SCALE * K
def lean(x, y):
    """normal map xy for the tilted tangents; slopes beyond their reach get flatter"""
    z = np.sqrt(np.clip(1 - x * x - y * y, 1e-4, 1)); f = np.minimum(1, .9 * LEAN * z / np.maximum(K * (x + y), 1e-9)); x, y = x * f, y * f
    c = 1 / np.sqrt(x * x + y * y + (LEAN * z - K * (x + y)) ** 2); return x * c, y * c
U = lambda b, o: struct.unpack_from('<I', b, o)[0]
def load(path):
    b = open(path, 'rb').read(); m = U(b, 32); vb, ib, mi = U(b, m + 12), U(b, m + 16), U(b, m + 20)
    nv, vs, ni, is_ = U(b, vb - 8), U(b, vb - 4), U(b, ib - 8), U(b, ib - 4)
    assert vs == 24 and is_ == 2
    V = np.frombuffer(b, np.uint8, nv * vs, vb).reshape(nv, vs)
    return dict(b=b, meta=m, vb=vb, ib=ib, mi=mi, nv=nv, ni=ni, V=V, P=V[:, :6].copy().view('<f2').astype(float),
                N=V[:, 8:11] / 127.5 - 1, UV=V[:, 20:24].copy().view('<f2').astype(float),
                I=np.frombuffer(b, '<u2', ni, ib).reshape(-1, 3).astype(int))
def pack(P, N, UV, I, plain=False):
    """vanilla convention: T = -dP/du, B = -dP/dv, 4th byte of N/T/B = 1 when the z byte is below 128; plain = without the no-sun trick above"""
    T, B = np.zeros_like(P), np.zeros_like(P)
    a, b, c = P[I[:, 0]], P[I[:, 1]], P[I[:, 2]]; ua, ub, uc = UV[I[:, 0]], UV[I[:, 1]], UV[I[:, 2]]
    e1, e2, d1, d2 = b - a, c - a, ub - ua, uc - ua; det = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]
    s = np.where(np.abs(det) < 1e-12, 0, 1 / np.where(np.abs(det) < 1e-12, 1, det))[:, None]
    t, w = (e1 * d2[:, 1:] - e2 * d1[:, 1:]) * s, (e2 * d1[:, :1] - e1 * d2[:, :1]) * s
    for k in range(3): np.add.at(T, I[:, k], -t); np.add.at(B, I[:, k], -w)
    def unit(v, f):
        v = v - N * (v * N).sum(1, keepdims=True); l = np.linalg.norm(v, axis=1, keepdims=True)
        return np.where(l > 1e-9, v / np.maximum(l, 1e-9), f)
    alt = np.where(np.abs(N[:, 1:2]) < .9, np.cross(N, [0, 1, 0]), np.cross(N, [1, 0, 0])); alt /= np.linalg.norm(alt, axis=1, keepdims=True)
    T = unit(T, alt); B = unit(B, np.cross(N, T))
    if not plain: T, B = (LEAN * v - K * N for v in (T, B)); UV = UV - SHIFT        # stored tangents point backwards
    V = np.zeros((len(P), 24), np.uint8); V[:, :8] = np.c_[P, np.ones(len(P))].astype('<f2').view(np.uint8).reshape(-1, 8)
    for o, v in ((8, N), (12, T), (16, B)):
        q = np.rint(v * 127.5 + 127.5).clip(0, 255).astype(np.uint8); V[:, o:o + 3] = q; V[:, o + 3] = q[:, 2] < 128
    V[:, 20:24] = np.ascontiguousarray(UV, '<f2').view(np.uint8).reshape(-1, 4)
    return V
def write(path, frame, P, N, UV, I, plain=False):
    f = frame; b = f['b']; assert len(P) < 65536
    V = pack(P, N, UV, I, plain); idx = I.astype('<u2').tobytes()
    vend = f['vb'] + f['nv'] * 24; assert f['ib'] - 8 == vend, (vend, f['ib'])
    iend = f['ib'] + f['ni'] * 2; head, tail = bytearray(b[:f['vb']]), bytearray(b[iend:]); nib = f['vb'] + V.size + 8; shift = nib + len(idx) - iend
    m, moved = f['meta'], []
    known = {m + 16}                                     # the index pointer, set below
    def targets(o): return iend + 8 <= o < len(b) and 0 < U(b, o - 8) < 4096 and 0 < U(b, o - 4) <= 1024
    for buf, base in ((head, 0), (tail, iend)):
        for o in range(0, len(buf) - 3):
            if base + o in known: continue
            v = U(buf, o)
            if targets(v): moved.append((base + o, v)); 
    done = -9
    for o, v in moved:
        if o < done + 4: raise SystemExit(f'overlapping pointers at {o}')
        done = o; buf, base = (head, 0) if o < iend else (tail, iend); struct.pack_into('<I', buf, o - base, v + shift)
    struct.pack_into('<I', head, m + 16, nib); struct.pack_into('<I', head, f['vb'] - 8, len(P)); struct.pack_into('<6f', head, m + 28, *P.min(0), *P.max(0))
    assert U(b, f['mi'] - 8) == 1; struct.pack_into('<2I', head, f['mi'], 0, I.size)
    open(path, 'wb').write(bytes(head) + V.tobytes() + struct.pack('<2I', I.size, 2) + idx + bytes(tail)); return moved
