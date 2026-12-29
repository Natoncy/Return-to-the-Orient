"""Give a decoded Enbesa rd3d.xml the ground of the Orient islands.

python reskin_terrain.py "<mod root>" <vanilla rd3d.xml> <out rd3d.xml>

- MaterialSetFileName: colony02_01 -> enbesa_orient_karim (the painted material IDs and alphas stay). That set is written
  here from enbesa_orient.materialset with one change: ID 0 comes first and is the sand beach_06. On this island ID 0 is
  painted under everything, on the others it is a rare accent; the shared set draws it over the beaches as grey beach_10.
- PropGrid/FileNames: dry bushes and all trees except stumps -> empty.prp, in place, so every instance keeps its index.
  The rule was read from the vanilla and the Orient rd3d of eight existing islands; it is the same on all of them.
- CoarseHeightMap: the new ground of ground.py (excavation filled, plateau of the library level), node bounds with it. The
  height pages and meshes follow in mirror_island.py.
- MaterialIDs2 / MaterialAlphas2: on the new ground only sand is left (rock, mud and dry grass faded out), and the fertile
  ground of the oasis is painted as ID 22, colony02_grass_08_green, which only this set has.
- PropGrid/Instances: rocks.json (large boulders over the two empty cliff niches) added, its "remove" list taken out; props
  buried by the new ground and the furniture of the library taken out; palms and grass of the oasis added.
The other half of the reskin (VegetationPropSetName) sits in the gamedata, see patch_island.py.
"""
import json, math, os, re, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oasis, pond

EMPTY = 'data/graphics/props/orient/empty/empty.prp'
P = 'data/dlc06/graphics/props/terrain_props/'
GONE = re.compile('^' + P + r'(trees/|bushes/bushes_dry/|bushes/bushes_dead/bush_dead_01_02\.|trees_dead/(?!tree_dead_stump))')

SETS = os.path.join(sys.argv[1], 'data/config/engine/material_sets')
m = open(os.path.join(SETS, 'enbesa_orient.materialset'), encoding='utf-8', newline='').read()
block = re.search(r'[ \t]*<Material>\s*<ID>0</ID>.*?</Material>\r?\n', m, re.S)
m = m[:block.start()] + m[block.end():]
i = m.index('<Material>'); i = m.rindex('\n', 0, i) + 1
m = m[:i] + block.group(0).replace('colony02_beach_10.xml', 'colony02_beach_06.xml') + m[i:]
green = block.group(0).replace('<ID>0</ID>', '<ID>22</ID>').replace('colony02_beach_10.xml', 'colony02_grass_08_green.xml')
green = re.sub(r'<Repetition>[^<]*', '<Repetition>6.000000', green)
i = m.rindex('</Material>') + len('</Material>')                 # last = drawn on top
m = m[:i] + m[i:i + len(re.match(r'\s*', m[i:]).group(0).split('<')[0].split('\n')[0]) + 1] + green.rstrip('\r\n') + m[i:]
open(os.path.join(SETS, 'enbesa_orient_karim.materialset'), 'w', encoding='utf-8', newline='').write(m)
open(os.path.join(SETS, 'enbesa_orient_karim.xml.lnk'), 'w', encoding='utf-8', newline='').write('data/config/engine/material_sets/enbesa_orient_karim.materialset')

s = open(sys.argv[2], encoding='utf-8', newline='').read()
s, k = re.subn(r'(<MaterialSetFileName>)data/config/engine/material_sets/colony02_01\.xml(<)', r'\1data/config/engine/material_sets/enbesa_orient_karim.xml\2', s)
assert k == 1, 'MaterialSetFileName'
a = s.index('<FileNames>', s.index('<PropGrid>')); b = s.index('</FileNames>', a)
gone, kept = [], []
def swap(m):
    p = m.group(2).replace('\\', '/').lower()
    (gone if GONE.match(p) else kept).append(p)
    return m.group(1) + (EMPTY if GONE.match(p) else m.group(2)) + m.group(3)
s = s[:a] + re.sub(r'(<None>)([^<]*)(</None>)', swap, s[a:b]) + s[b:]
HERE = os.path.dirname(os.path.abspath(__file__))
Z = np.load(os.path.join(HERE, 'out/ground.npz'))
HN, share = Z['N'], Z['soil']
m = re.search(r'<CoarseHeightMap>\s*<width>(\d+)</width>\s*<height>\d+</height>\s*<map>([^<]*)', s)
W, H = int(m.group(1)), np.array([int(v) for v in m.group(2).split()])
assert np.array_equal(H, np.round(Z['H'] * 256).ravel()), 'out/ground.npz belongs to another island'
s = s[:m.start(2)] + ' '.join(str(int(v)) for v in np.round(HN * 256).ravel()) + s[m.end(2):]
hit = {(ix, iz): HN[iz, ix] for iz, ix in zip(*np.nonzero(HN != Z['H']))}
n = 0
def level(m):
    global n
    ns = int(re.search(r'<NodeSizeWS>(\d+)<', m.group(0)).group(1))
    size = int(re.search(r'<LevelSizeX>(\d+)<', m.group(0)).group(1))
    a = re.search(r'<MaxYArray>\s*<width>\d+</width>\s*<height>\d+</height>\s*<map>([^<]*)', m.group(0))
    v = [int(x) for x in a.group(1).split()]
    for (ix, iz), y in hit.items():
        for cx in {ix // (2 * ns), (ix - 1) // (2 * ns)}:            # a vertex on the edge belongs to both nodes
            for cz in {iz // (2 * ns), (iz - 1) // (2 * ns)}:
                if 0 <= cx < size and 0 <= cz < size and v[cz * size + cx] < math.ceil(y):
                    v[cz * size + cx] = math.ceil(y)
                    n += 1
    return m.group(0)[:a.start(1)] + ' '.join(map(str, v)) + m.group(0)[a.end(1):]
a = s.index('<Levels>', s.index('<Terrain>')); b = s.index('</Levels>', a)
s = s[:a] + re.sub(r'<None>\s*<Version>.*?</NodeSizeWS>', level, s[a:b], 0, re.S) + s[b:]
print(len(hit), 'height vertices changed,', n, 'node bounds')

# ---- painted ground: 6 slots per tile (IDs, 5 bits each) with 6 alphas per texel, 2 x 2 texels per tile
SAND = {0, 1, 2, 3, 4, 5, 7, 8, 12, 14, 16, 18, 19, 21, 27}       # all beach_06 without ground cover in the karim set
GREEN = 22
def words(tag):
    a = re.search(r'<%s>([^<]*)' % tag, s)
    v = np.array([int(x) for x in a.group(1).split()], dtype=np.int64)
    w = int(round(math.sqrt(v.size)))
    return a, v.reshape(w, w)
am, A = words('MaterialAlphas2'); im, I = words('MaterialIDs2')
n = A.shape[0]
assert n == 2 * I.shape[0] and n == W - 1
ids = np.stack([(I >> 5 * k) & 31 for k in range(6)], -1)
al = np.stack([(A >> 5 * k) & 31 for k in range(6)], -1).astype(float)
top_a, top_i = A >> 30, I >> 30
used = np.repeat(np.repeat(ids, 2, 0), 2, 1)
assert not (al[used == GREEN] > 0).any(), 'ID 22 is painted already'
new = (share[:-1, :-1] + share[1:, :-1] + share[:-1, 1:] + share[1:, 1:]) / 4            # per texel
plants = ~np.isin(used, list(SAND))
al = np.where(plants, al * (1 - new[..., None]), al)
green = oasis.green(2) * np.clip(new * 1.5, 0, 1)
tiles = 0
for tz, tx in zip(*np.nonzero(green.reshape(n // 2, 2, n // 2, 2).max((1, 3)) > 0.02)):
    t = al[2 * tz:2 * tz + 2, 2 * tx:2 * tx + 2]
    base = [k for k in range(6) if ids[tz, tx, k] in SAND and t[:, :, k].min() > 30]
    k = min((k for k in range(6) if k not in base[:1]), key=lambda k: t[:, :, k].sum())   # the emptiest slot, not the sand below
    ids[tz, tx, k] = GREEN
    t[:, :, k] = green[2 * tz:2 * tz + 2, 2 * tx:2 * tx + 2] * 31
    tiles += 1
A2 = sum(np.round(al[..., k]).astype(np.int64) << 5 * k for k in range(6)) + (top_a << 30)
I2 = sum(ids[..., k].astype(np.int64) << 5 * k for k in range(6)) + (top_i << 30)
for tag, v in (('MaterialAlphas2', A2), ('MaterialIDs2', I2)):
    a, _ = words(tag)
    s = s[:a.start(1)] + ' '.join(str(int(x)) for x in v.ravel()) + s[a.end(1):]
np.savez_compressed(os.path.join(HERE, 'out/paint.npz'), sand=new, green=green)
print(tiles, 'tiles with fertile ground')

def ground(x, z):
    i, j = min(int(x * 2), W - 2), min(int(z * 2), W - 2)
    a, b = x * 2 - i, z * 2 - j
    return (HN[j, i] * (1 - a) + HN[j, i + 1] * a) * (1 - b) + (HN[j + 1, i] * (1 - a) + HN[j + 1, i + 1] * a) * b
R = json.load(open(os.path.join(HERE, 'rocks.json')))
a = s.index('<FileNames>', s.index('<PropGrid>')); b = s.index('</FileNames>', a)
names = re.findall(r'<None>([^<]*)</None>', s[a:b])
i0 = s.index('<Instances>', b); i1 = s.index('</Instances>', i0)
inst = re.findall(r'<None>.*?</None>', s[i0:i1], re.S)
def gone_prop(t):
    x, y, z = map(float, re.search(r'<Position>([^<]*)<', t).group(1).split())
    f = names[int((re.search(r'<Index>(\d+)<', t) or [0, 0])[1])]
    return any(f.endswith(g['file']) and math.hypot(x - g['pos'][0], z - g['pos'][1]) < 0.3 for g in R['remove'])
kept_i = [t for t in inst if not gone_prop(t)]
assert len(inst) - len(kept_i) == len(R['remove']), len(inst) - len(kept_i)
for g in R['move']:                                            # by = [x, y, z], not mirrored
    k = [i for i, t in enumerate(kept_i) if names[int((re.search(r'<Index>(\d+)<', t) or [0, 0])[1])].endswith(g['file'])
         and math.dist(list(map(float, re.search(r'<Position>([^<]*)<', t).group(1).split())), g['pos']) < 0.1]
    assert len(k) == 1, g
    kept_i[k[0]] = re.sub(r'<Position>[^<]*<', '<Position>%.5f %.5f %.5f<' % tuple(p + d for p, d in zip(g['pos'], g['by'])), kept_i[k[0]])
swallowed = []
def buried(t):
    """below the new ground, or furniture and pots of the library; its rocks at the cliff stay"""
    x, y, z = map(float, re.search(r'<Position>([^<]*)<', t).group(1).split())
    f = names[int((re.search(r'<Index>(\d+)<', t) or [0, 0])[1])].replace('\\', '/')
    if f == EMPTY:
        return False
    house = 99.5 < x < 121.5 and 103.5 < z < 119.5 and '/rocks/' not in f
    shore = pond.distance(192 - x, z) < 3 and '/rocks/' in f            # boulders reach deep into the ground
    down = share[round(z * 2), round(x * 2)] > 0.3 and y < ground(x, z) - 0.1 and not shore
    oas = oasis.at(int(192 - x), int(z)) != '_' and '/rocks/' not in f
    if house or down or oas:
        swallowed.append(os.path.basename(f)[:-4])
        return True
    return False
kept_i = [t for t in kept_i if not buried(t)]
for g in R['rocks']:
    f = P + 'rocks/rocks_colony02/' + g['file'] + '.prp'
    q = math.radians(g['deg']) / 2
    kept_i.append('<None><Index>%d</Index><Position>%g %g %g</Position><Rotation>0 %.7g 0 %.7g</Rotation><Scale>%g %g %g</Scale><Color>1 1 1 1</Color></None>' %
                  (names.index(f), *g['pos'], math.sin(q), math.cos(q), *[g['scale']] * 3))
green_props = oasis.plants(ground) + pond.plants(ground)
def fence(line, scale):
    """pieces along a line of the mirrored island: 1 unit (01, 02) and half a unit (03, 05), tilted with the ground"""
    out, F2 = [], 'data/dlc01/graphics/props/fences/addon_01_fence_02_element_side_0%d.prp'
    for (a, b), (c, d) in zip(line, line[1:]):
        L = math.hypot(c - a, d - b)
        halves = max(1, round(L / (0.49 * scale)))
        sizes = [2] * (halves // 2) + [1] * (halves % 2)
        k, at = L / (halves * 0.49), 0
        for i, w in enumerate(sizes):
            t0, t1 = at / halves, (at + w) / halves
            at += w
            p, q = [(S0 - (a + (c - a) * t), b + (d - b) * t) for t in (t0, t1)]
            y0, y1 = ground(*p), ground(*q)
            yaw, tilt = math.atan2(-(q[1] - p[1]), q[0] - p[0]) / 2, math.atan2(y1 - y0, L * w / halves) / 2
            sy, cy, sz, cz = math.sin(yaw), math.cos(yaw), math.sin(tilt), math.cos(tilt)
            out.append((F2 % ((1, 2) if w == 2 else (3, 5))[i % 2], (p[0] + q[0]) / 2, (y0 + y1) / 2 - 0.02, (p[1] + q[1]) / 2,
                        (sy * sz, sy * cz, cy * sz, cy * cz), min(k, scale * 1.15)))
    return out
S0 = 192
fences = [f for g in R['fences'] for f in fence(g['line'], g['scale'])]
for f, x, y, z, q, k in fences:
    f = next(n for n in names if n.replace('\\', '/').endswith(os.path.basename(f)))
    kept_i.append('<None><Index>%d</Index><Position>%.5f %.5f %.5f</Position><Rotation>%.7g %.7g %.7g %.7g</Rotation><Scale>%.4g %.4g %.4g</Scale><Color>1 1 1 1</Color></None>' %
                  (names.index(f), x, y, z, *q, k, k, k))
more = []
for f, x, y, z, a, k in green_props:
    if f not in names:
        names.append(f)
        more.append(f)
    kept_i.append('<None><Index>%d</Index><Position>%.5f %.5f %.5f</Position><Rotation>0 %.7g 0 %.7g</Rotation><Scale>%.4g %.4g %.4g</Scale><Color>1 1 1 1</Color></None>' %
                  (names.index(f), x, y, z, math.sin(a / 2), math.cos(a / 2), k, k, k))
s = s[:i0] + '<Instances>' + ''.join(kept_i) + s[i1:]
s = s[:b] + ''.join('<None>%s</None>' % f for f in more) + s[b:]
print(len(swallowed), 'buried props and library furniture removed,', len(green_props), 'plants in the oasis and at the pond,', len(fences), 'fence pieces')
print(len(R['rocks']), 'rocks added,', len(R['remove']), 'props removed')
open(sys.argv[3], 'w', encoding='utf-8', newline='').write(s)
print(len(gone), 'props emptied,', len(kept), 'kept')
print('kept terrain props:', sorted(p[len(P):] for p in kept if p.startswith(P)))
