"""Give a decoded Enbesa rd3d.xml the ground of the Orient islands.

python reskin_terrain.py "<mod root>" <vanilla rd3d.xml> <out rd3d.xml>

- MaterialSetFileName: colony02_01 -> enbesa_orient_karim (the painted material IDs and alphas stay). That set is written
  here from enbesa_orient.materialset with one change: ID 0 comes first and is the sand beach_06. On this island ID 0 is
  painted under everything, on the others it is a rare accent; the shared set draws it over the beaches as grey beach_10.
- PropGrid/FileNames: dry bushes and all trees except stumps -> empty.prp, in place, so every instance keeps its index.
  The rule was read from the vanilla and the Orient rd3d of eight existing islands; it is the same on all of them.
- CoarseHeightMap: raised to the sand cover over the excavation (out/cover.json), MaxYArray of every level with it. The
  height pages stay, so the drawn ground is still the old pit, hidden under the cover, while models adapt to the cover.
- PropGrid/Instances: rocks.json (large boulders over the two empty cliff niches) added, its "remove" list taken out.
The other half of the reskin (VegetationPropSetName) sits in the gamedata, see patch_island.py.
"""
import json, math, os, re, sys

EMPTY = 'data/graphics/props/orient/empty/empty.prp'
P = 'data/dlc06/graphics/props/terrain_props/'
GONE = re.compile('^' + P + r'(trees/|bushes/bushes_dry/|bushes/bushes_dead/bush_dead_01_02\.|trees_dead/(?!tree_dead_stump))')

SETS = os.path.join(sys.argv[1], 'data/config/engine/material_sets')
m = open(os.path.join(SETS, 'enbesa_orient.materialset'), encoding='utf-8', newline='').read()
block = re.search(r'[ \t]*<Material>\s*<ID>0</ID>.*?</Material>\r?\n', m, re.S)
m = m[:block.start()] + m[block.end():]
i = m.index('<Material>'); i = m.rindex('\n', 0, i) + 1
m = m[:i] + block.group(0).replace('colony02_beach_10.xml', 'colony02_beach_06.xml') + m[i:]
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
cover = {tuple(map(int, k.split(','))): v - 0.05 for k, v in json.load(open(os.path.join(HERE, 'out/cover.json'))).items()}
m = re.search(r'<CoarseHeightMap>\s*<width>(\d+)</width>\s*<height>\d+</height>\s*<map>([^<]*)', s)
W, H = int(m.group(1)), [int(v) for v in m.group(2).split()]
hit = {}
for (ix, iz), y in cover.items():
    if round(y * 256) > H[iz * W + ix]:
        H[iz * W + ix] = round(y * 256)
        hit[(ix, iz)] = y
s = s[:m.start(2)] + ' '.join(map(str, H)) + s[m.end(2):]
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
print(len(hit), 'height vertices raised to the cover,', n, 'node bounds')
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
for g in R['rocks']:
    f = P + 'rocks/rocks_colony02/' + g['file'] + '.prp'
    q = math.radians(g['deg']) / 2
    kept_i.append('<None><Index>%d</Index><Position>%g %g %g</Position><Rotation>0 %.7g 0 %.7g</Rotation><Scale>%g %g %g</Scale><Color>1 1 1 1</Color></None>' %
                  (names.index(f), *g['pos'], math.sin(q), math.cos(q), *[g['scale']] * 3))
s = s[:i0] + '<Instances>' + ''.join(kept_i) + s[i1:]
print(len(R['rocks']), 'rocks added,', len(R['remove']), 'props removed')
open(sys.argv[3], 'w', encoding='utf-8', newline='').write(s)
print(len(gone), 'props emptied,', len(kept), 'kept')
print('kept terrain props:', sorted(p[len(P):] for p in kept if p.startswith(P)))
