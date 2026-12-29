"""The oasis on the filled excavation, read from oasis.json (coordinates of the finished, mirrored island: X = 192 - x).

objects()  -> new game objects for patch_island.py: noria, canals with water, farms, fields, warehouses, people
canals()   -> [x, z, height] of every canal tile, unmirrored: one gentle fall away from the noria, for ground.py
pads()     -> [x0, z0, x1, z1, slope, edge, height or None] below the buildings, unmirrored, for ground.py
green(n)   -> share of fertile ground per texel (n texels per tile), unmirrored, for reskin_terrain.py
plants(y)  -> palms, bushes and grass on the free fertile tiles, unmirrored prop instances for reskin_terrain.py
Everything random is seeded, so a rebuild gives the same oasis.
"""
import json, math, os, random
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
S = 192
O = json.load(open(os.path.join(HERE, 'oasis.json')))
ROWS, X0, Z0 = O['rows'], O['x0'], O['z0']
LIKE = 123380
THINGS, CANAL = 1404008270, 1404008271                      # build.py OASIS / CANALS: the order there is the variation
FIELDS = {'d': range(7, 13), 'c': range(13, 22), 'p': range(22, 27), 'a': range(27, 34)}
STRAIGHT, PLAIN = (1, 2, 3, 4, 5), (6, 7, 8, 9)              # canal pieces with boards / plain ones
OPEN = {'end': '+x', 'straight': '+x-x', 'curve': '+x-z', '3way': '+x-x-z', 'cross': '+x-x+z-z'}
FIRST = {'end': 0, 'curve': 10, '3way': 11, 'cross': 12}
WATER = 13
TREES = 'data/graphics/props/terrain_props/vegetation/trees/jungle/tree_jungle_palm_'
GRASS = 'data/dlc06/graphics/props/terrain_props/grass/grass_watered/grass_watered_'
BUSH = 'data/graphics/props/terrain_props/vegetation/bushes/bush_moderate_02_small'

def at(X, Z):
    r, c = Z - Z0, X - X0
    return ROWS[r][c] if 0 <= r < len(ROWS) and 0 <= c < len(ROWS[r]) and ROWS[r][c] != ' ' else '_'

CLEARED = {tuple(t) for t in O['cleared']['tiles']}

def tiles():
    for r, row in enumerate(ROWS):
        for c in range(len(row)):
            yield X0 + c, Z0 + r, at(X0 + c, Z0 + r)

def buildings():
    """[(letter, number, X0, Z0, X1, Z1)] of the upper-case blocks, in reading order"""
    seen, out, n = set(), [], {}
    for X, Z, ch in tiles():
        if not ch.isupper() or (X, Z) in seen:
            continue
        w = h = 1
        while at(X + w, Z) == ch: w += 1
        while at(X, Z + h) == ch: h += 1
        seen |= {(X + i, Z + j) for i in range(w) for j in range(h)}
        out.append((ch, n.get(ch, 0), X, Z, X + w, Z + h))
        n[ch] = n.get(ch, 0) + 1
    return out

def turned(dirs, deg):
    """open sides of a piece turned by Direction deg (0 / 90 / 180 / 270): local +x -> +z at 90"""
    ring = ['+x', '+z', '-x', '-z']
    return {ring[(ring.index(dirs[i:i + 2]) + deg // 90) % 4] for i in range(0, len(dirs), 2)}

def objects():
    rnd = random.Random(1404)
    out = []
    add = lambda guid, var, X, Z, deg: out.append(dict(guid=guid, var=var, like=LIKE, pos_m=[X, Z], deg_m=deg, scale=1.0))
    for ch, k, a, b, c, d in buildings():
        B = O['buildings'][ch]
        add(THINGS, B['var'][k % len(B['var'])], (a + c) / 2, (b + d) / 2, B['deg'][k % len(B['deg'])])
    last = {}
    for X, Z, ch in tiles():
        if ch in FIELDS:
            v = list(FIELDS[ch])
            pick = rnd.choice([q for q in v if q != last.get(ch)])
            last[ch] = pick
            add(THINGS, pick, X + 0.5, Z + 0.5, rnd.choice((0, 180)))
        elif ch == '~':
            side = {s for s, i, j in (('+x', 1, 0), ('-x', -1, 0), ('+z', 0, 1), ('-z', 0, -1)) if at(X + i, Z + j) == '~'}
            kind, deg = next((k, d) for k in OPEN for d in (0, 90, 180, 270) if turned(OPEN[k], d) == side)
            v = FIRST[kind] if kind != 'straight' else rnd.choice(STRAIGHT) if rnd.random() < 0.25 else rnd.choice(PLAIN)
            add(CANAL, v, X + 0.5, Z + 0.5, deg + (180 if kind == 'straight' and rnd.random() < 0.5 else 0))
            add(CANAL, WATER, X + 0.5, Z + 0.5, 0)
    for X, Z, deg in O['people']:
        out.append(dict(guid=1404008212, var=3, like=128749, pos=[S - X, Z], deg=-deg % 360))
    return out

def canals():
    tile = {(X, Z) for X, Z, ch in tiles() if ch == '~'}
    N = next(b for b in buildings() if b[0] == 'N')
    todo = [min(tile, key=lambda t: (abs(t[1] + 1 - N[3]), abs(t[0] - N[2])))]     # the tile at the wall of the noria
    dist = {todo[0]: 0}
    for X, Z in todo:
        for q in ((X + 1, Z), (X - 1, Z), (X, Z + 1), (X, Z - 1)):
            if q in tile and q not in dist:
                dist[q] = dist[(X, Z)] + 1
                todo.append(q)
    assert len(dist) == len(tile), 'canal tiles without water'
    return [[S - X - 0.5, Z + 0.5, O['water']['start'] - O['water']['fall'] * d] for (X, Z), d in dist.items()]

def pads():
    return [[S - c, b, S - a, d, O['buildings'][ch]['slope'], O['buildings'][ch]['edge'], O['buildings'][ch].get('height')] for ch, k, a, b, c, d in buildings()]

def mask(chars, n):
    M = np.zeros((S * n, S * n))
    for X, Z, ch in tiles():
        if chars(ch):
            x = S - 1 - X
            M[Z * n:(Z + 1) * n, x * n:(x + 1) * n] = 1
    return M

def area():
    """share of the oasis per height-map vertex"""
    from ground import blur
    M = mask(lambda ch: ch != '_', 2)
    V = np.zeros((S * 2 + 1, S * 2 + 1))
    V[:-1, :-1] = M
    return np.clip(blur(V, 2.0) * 1.6, 0, 1)

def green(n):
    from ground import blur
    M = mask(lambda ch: ch not in '_WN', n)
    for X, Z in CLEARED:
        M[Z * n:(Z + 1) * n, (S - 1 - X) * n:(S - X) * n] = 0
    G = blur(M, 0.55 * n)
    # uneven rim: shift the threshold with smooth noise
    r = np.random.RandomState(8)
    N = blur(r.rand(S * n, S * n), 0.7 * n)
    N = (N - N.mean()) / N.std()
    import pond
    return np.maximum(np.clip((G - 0.42 + 0.07 * N) / 0.3, 0, 1), pond.green(n, N))

def plants(ground):
    """[(file, x, y, z, turn, scale)], unmirrored; ground(x, z) = height"""
    rnd = random.Random(4041)
    out, stems = [], []
    free = [(X, Z) for X, Z, ch in tiles() if ch == '.']
    rnd.shuffle(free)
    palms = [TREES + k + '.prp' for k in ('01', '01_02', '01_03', '02', '02_02', '03_01', '05_02')]
    for X, Z in free:
        if rnd.random() > O['palms']['share']:
            continue
        for _ in range(6):
            x, z = X + rnd.uniform(0.2, 0.8), Z + rnd.uniform(0.2, 0.8)
            if all(math.hypot(x - a, z - b) > O['palms']['gap'] for a, b in stems):
                stems.append((x, z))
                out.append((rnd.choice(palms), S - x, ground(S - x, z) - 0.05, z, rnd.uniform(0, 6.283), rnd.uniform(0.62, 0.9)))
                break
    for X, Z in sorted(free):
        for _ in range(3):
            x, z = X + rnd.uniform(0.1, 0.9), Z + rnd.uniform(0.1, 0.9)
            out.append((GRASS + rnd.choice(('06', '10')) + '.prp', S - x, ground(S - x, z), z, rnd.uniform(0, 6.283), rnd.uniform(0.7, 1.0)))
        if rnd.random() < 0.3:
            x, z = X + rnd.uniform(0.2, 0.8), Z + rnd.uniform(0.2, 0.8)
            out.append((BUSH + '.prp', S - x, ground(S - x, z), z, rnd.uniform(0, 6.283), rnd.uniform(0.5, 0.8)))
    return [p for p in out if (int(S - p[1]), int(p[3])) not in CLEARED]

if __name__ == '__main__':
    import collections
    assert all(len(r) == len(ROWS[0]) for r in ROWS), [len(r) for r in ROWS]
    print(buildings()); print(collections.Counter(ch for _, _, ch in tiles())); print(len(objects()), 'objects')
