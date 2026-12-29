"""The natural pond in place of the ritual pool (coordinates of the finished, mirrored island: X = 192 - x).

distance(X, Z)     -> distance from the waterline, negative on the water
shape(N, x, z)     -> ground heights with the hollow and its rim, share of new ground (for ground.py, unmirrored)
green(n, noise)    -> share of fertile ground per texel, unmirrored (for oasis.green)
plants(ground)     -> palms, bushes, grass, reeds, water plants as unmirrored prop instances (for reskin_terrain.py)
water(src, dst)    -> the water surface as one .rdm: the grid of the game's canal water bent to the shore (for build.py)
"""
import math, random, struct
import numpy as np

S = 192
CENTER, WATER = (99.5, 96.9), 11.05
RX, RZ = 2.1, 2.65
OVER = 0.5                               # the water plane ends this far inside the bank
PIER = (99.05, 93.6, 99.75, 95.6)        # kept free of plants


def radius(t):
    """uneven outline: distance of the shore from the centre in the direction t"""
    e = 1 / math.hypot(math.cos(t) / RX, math.sin(t) / RZ)
    return e * (1 + 0.06 * math.sin(2 * t + 0.7) + 0.05 * math.sin(3 * t + 2.0) + 0.03 * math.sin(5 * t))


def distance(X, Z):
    dx, dz = X - CENTER[0], Z - CENTER[1]
    return math.hypot(dx, dz) - radius(math.atan2(dz, dx))


def field(X, Z):
    return np.vectorize(distance)(X, Z)


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def shape(N, x, z):
    X = S - x
    near = (np.abs(X - CENTER[0]) < 9) & (np.abs(z - CENTER[1]) < 9)
    d = np.full(N.shape, 99.0)
    d[near] = field(X[near], z[near])
    bed = WATER + np.where(d < 0, -0.68 * (1 - np.exp(1.5 * np.minimum(d, 0))), 0.27 * np.clip(d, 0, 0.9))
    low, high = WATER + 0.25 - 0.85 * (d - 0.9), WATER + 0.25 + 1.0 * (d - 0.9)
    rest = np.clip(N, np.minimum(low, high), np.maximum(low, high))
    M = np.where(d < 0.9, bed, np.where(d < 4, rest, N))
    return M, np.where(np.abs(M - N) > 0.02, 1 - step(1.6, 2.8, d), 0) + (1 - step(1.2, 2.2, d)) * (np.abs(M - N) <= 0.02)


def green(n, noise):
    zz, xx = np.mgrid[0:S * n, 0:S * n]
    X, Z = S - (xx + 0.5) / n, (zz + 0.5) / n
    near = (np.abs(X - CENTER[0]) < 8) & (np.abs(Z - CENTER[1]) < 8)
    d = np.full(X.shape, 99.0)
    d[near] = field(X[near], Z[near])
    d = d + 0.22 * noise
    return step(-0.7, -0.15, d) * (1 - step(1.1, 2.0, d))


P1, P6 = 'data/graphics/props/terrain_props/vegetation/', 'data/dlc06/graphics/props/terrain_props/'
PALM = P1 + 'trees/jungle/tree_jungle_palm_%s.prp'


def plants(ground):
    rnd = random.Random(99)
    out, stems = [], []
    free = lambda X, Z, r=0.0: not (PIER[0] - r < X < PIER[2] + r and PIER[1] - 1.2 - r < Z < PIER[3] + r)
    def spot(d0, d1, gap, tries=60):
        for _ in range(tries):
            t = rnd.uniform(0, 2 * math.pi)
            d = rnd.uniform(d0, d1)
            r = radius(t) + d
            X, Z = CENTER[0] + r * math.cos(t), CENTER[1] + r * math.sin(t)
            if free(X, Z, 0.3 if gap else 0.0) and all(math.hypot(X - a, Z - b) > gap for a, b in stems):
                return X, Z
    def put(f, X, Z, scale, dy=0.0, y=None):
        out.append((f, S - X, (ground(S - X, Z) if y is None else y) + dy, Z, rnd.uniform(0, 2 * math.pi), scale))
    for i in range(15):
        p = spot(0.35, 1.9, 0.95)
        if p:
            stems.append(p)
            put(PALM % rnd.choice(('01', '01_02', '01_03', '02', '02_02', '03_01', '05_02')), *p, rnd.uniform(0.6, 0.95), -0.05)
    for i in range(16):
        put(P1 + 'bushes/bush_moderate_02_small.prp', *spot(0.25, 1.8, 0.0), rnd.uniform(0.5, 0.9))
    for i in range(10):
        put(P6 + 'bushes/bushes_watered/bush_colony02_watered_%s_0%d.prp' % (rnd.choice(('small', 'small', 'medium')), rnd.randint(1, 3)), *spot(0.3, 1.8, 0.0), rnd.uniform(0.6, 0.9))
    for i in range(120):
        put(P6 + 'grass/grass_watered/grass_watered_%s.prp' % rnd.choice(('06', '10')), *spot(0.08, 1.9, 0.0), rnd.uniform(0.7, 1.0))
    # reeds in a few clumps along the waterline, plants under and on the water
    for t0 in (0.35, 1.5, 2.6, 3.7, 5.6):
        for i in range(6):
            t, d = t0 + rnd.gauss(0, 0.16), rnd.uniform(-0.35, 0.08)
            r = radius(t) + d
            X, Z = CENTER[0] + r * math.cos(t), CENTER[1] + r * math.sin(t)
            if free(X, Z, 0.1):
                put(P1 + 'water/' + rnd.choice(('water_reed_01', 'water_reed_plant_01')) + '.prp', X, Z, rnd.uniform(0.45, 0.7))
    for i in range(14):
        p = spot(-1.1, -0.3, 0.0)
        put(P6 + 'bushes/bushes_water/bush_colony02_water_plant_0%d.prp' % rnd.randint(1, 5), *p, rnd.uniform(0.6, 0.9), -0.42, WATER)
    return out


def water(src, dst):
    """vertices P4h_N4b_G4b_B4b_T2h of a flat grid: square -> disc -> shore + OVER; one texture repeat per tile as in the canal"""
    b = bytearray(open(src, 'rb').read())
    u = lambda o: struct.unpack_from('<I', b, o)[0]
    meta = u(32)
    vb = u(meta + 12)
    n, size = u(vb - 8), u(vb - 4)
    assert size == 24 and u(meta - 8) == 1
    pts = []
    for i in range(n):
        o = vb + i * size
        x, _, z, w = struct.unpack_from('<4e', b, o)
        m, h = max(abs(x), abs(z)) * 2, math.hypot(x, z)
        X = Z = 0.0
        if h:
            t = math.atan2(z, x)
            r = m * (radius(t) + OVER)
            X, Z = r * math.cos(t), r * math.sin(t)
        struct.pack_into('<4e', b, o, X, 0.0, Z, w)
        struct.pack_into('<2e', b, o + 20, X + 0.5, Z + 0.5)
        pts.append((X, 0.0, Z))
    P = np.array(pts)
    struct.pack_into('<6f', b, meta + 28, *P.min(0), *P.max(0))
    open(dst, 'wb').write(bytes(b))
    return P.min(0), P.max(0)
