"""Mirror Karim's finished island x -> S - x. Together with Rotation90 2 -> 3 in the session map this mirrors it on the
session map along the diagonal through the harbour and the excavation, so the harbour keeps its coast.

python mirror_island.py <in dir: gamedata.data, rd3d.data> <vanilla island dir> <work dir> <symmetry.json> <guidmap.json> [--reuse]

Writes <work dir>/gamedata.data, rd3d.data, <name>.a7minfo and _gamedata/. The slow part (terrain meshes, height pages, tint
pages, minimap images) depends only on the terrain: --reuse keeps the one from the last run.

island_transform.py does the terrain; the objects are done here, because the models themselves cannot be mirrored:
- a model that is symmetric left-right gets Direction -d, one that is symmetric front-back pi - d (symmetry.js measures
  which fits better), and it is shifted when its box is not centred on its origin
- harbour office and lighthouse are written for the mirrored island in build.py: pi - d, no shift
- the sand cover has a mirrored mesh (build.py): -d, no shift
"""
import collections, hashlib, json, math, os, shutil, struct, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import filedb as F, island_transform as X

NAME = 'colony02_storyisland_01'
OWN = {1404008201: 'z', 1404008204: 'z', 1404008263: 'x'}          # built for the mirrored island: no shift
TEXCONV = 'C:/tools/texconv.exe'

def rot(q, v):
    x, y, z, w = q
    tx, ty, tz = 2 * (y * v[2] - z * v[1]), 2 * (z * v[0] - x * v[2]), 2 * (x * v[1] - y * v[0])
    return [v[0] + w * tx + (y * tz - z * ty), v[1] + w * ty + (z * tx - x * tz), v[2] + w * tz + (x * ty - y * tx)]

def mirror_object(o, S, sym, gmap, stats):
    if o.first('Position') is None:
        return
    guid = F.scalar(o.first('guid'), 'i')
    var = F.scalar(o.first('Variation'), 'i') if o.first('Variation') is not None else 0
    cfgs = gmap.get(str(guid), [])
    m = sym.get(cfgs[var]) if var < len(cfgs) else None
    flip, shift = 'x', 0.0
    if guid in OWN:
        flip = OWN[guid]
    elif m and 'x' in m:
        if m['z'][0] < 0.6 * m['x'][0]:
            flip = 'z'
        k = 0 if flip == 'x' else 2
        shift = -(m['b'][k] + m['b'][k + 3])                       # - 2 x box centre
    p = F.unpack(o.first('Position'), 'f')
    p[0] = S - p[0]
    q = o.path('Mesh/Orientation')
    if q is not None:
        x, y, z, w = F.unpack(q, 'f')
        nq = [x, -y, -z, w] if flip == 'x' else [z, w, x, y]
        F.pack(q, 'f', nq)
        if abs(shift) > 1e-3:
            sc = o.path('Mesh/Scale')
            s = F.unpack(sc, 'f') if sc is not None else [1.0]
            s = s * 3 if len(s) == 1 else s
            v = [shift * s[0], 0, 0] if flip == 'x' else [0, 0, shift * s[2]]
            d = rot(nq, v)
            p = [p[i] + d[i] for i in range(3)]
            stats['shifted'] += 1
    F.pack(o.first('Position'), 'f', p)
    dn = o.first('Direction')
    d = F.scalar(dn, 'f') if dn is not None else 0.0
    d = (-d if flip == 'x' else math.pi - d) % (2 * math.pi)
    if dn is not None:
        F.set_scalar(dn, 'f', d)
    elif d:
        i = o.children.index(o.first('Position'))
        o.children.insert(i + 1, F.attrib('Direction', struct.pack('<f', d)))
    stats['flip ' + flip] += 1
    pr = o.first('Prop')
    if pr is not None and pr.first('Position') is not None:
        a = F.unpack(pr.first('Position'), 'f'); a[0] = S - a[0]
        F.pack(pr.first('Position'), 'f', a)
        if pr.first('Rotation') is not None:
            x, y, z, w = F.unpack(pr.first('Rotation'), 'f')
            F.pack(pr.first('Rotation'), 'f', [x, -y, -z, w])
        stats['prop'] += 1

def bezier(isl, t):
    """X._objects does positions and turns too: run it on the objects that have a path only"""
    keep = [(objs, list(objs.children)) for _, objs in isl.objects()]
    for objs, ch in keep:
        objs.children[:] = [o for o in ch if o.path('BezierPath/Path') is not None]
    X._objects(isl, t)
    for objs, ch in keep:
        objs.children[:] = ch

def mirror(src, van, work, sym, gmap, reuse=False, source=None):
    log, stats = [], collections.Counter()
    read = lambda _: [(n, open(os.path.join(src, n), 'rb').read()) for n in ('gamedata.data', 'rd3d.data')]
    os.makedirs(work, exist_ok=True)
    shutil.copyfile(os.path.join(van, NAME + '.a7minfo'), os.path.join(work, NAME + '.a7minfo'))
    cache = os.path.join(work, 'terrain_cache.json')
    probe = X.Island(work, NAME, read, None)
    ter = probe.rd3d.first('Terrain')
    key = hashlib.md5(ter.path('CoarseHeightMap/map').value).hexdigest()
    reuse = reuse and os.path.exists(cache) and json.load(open(cache))['key'] == key
    if not reuse:
        shutil.rmtree(os.path.join(work, '_gamedata'), ignore_errors=True)
        shutil.copytree(os.path.join(van, '_gamedata'), os.path.join(work, '_gamedata'))
    isl = probe
    ter = isl.rd3d.first('Terrain')
    t = X.Transform(isl.S, True, 1.0, 1e9)
    cm = ter.first('CoarseHeightMap')
    isl.coarse0 = (F.scalar(cm.first('width'), 'i'), F.unpack(cm.first('map'), 'h'))
    X._rd3d(isl, t)
    X._gamedata(isl, t)
    grid = isl.gd.path('IrrigationManager/m_StaticTileGrid')
    assert len(grid.all('block')) == 2, 'irrigation tiles are not empty'
    X._info(isl, t)
    bezier(isl, t)
    for _, doc in isl.areas:
        aom = doc.first('AreaObjectManager')
        for kind in ('GameObject', 'EditorObject', 'NaturePreset', 'Prop'):
            objs = aom.path(kind + '/objects')
            for o in (objs.children if objs is not None else []):
                if o.path('BezierPath/Path') is None:
                    mirror_object(o, isl.S, sym, gmap, stats)
    flags = lambda: [ter.path(n + '/Levels') for n in ('AllNormalMapLevels', 'TintMapLevels')]
    if reuse:
        c = json.load(open(cache))
        for lv, h in zip(ter.first('Levels').children, c['mesh']):
            lv.path('HasMeshArray/bits').value = bytes.fromhex(h)
        for fs, hs in zip(flags(), c['flags']):
            for f, h in zip(fs.children, hs):
                f.path('Flags/map').value = bytes.fromhex(h)
    else:
        for name, fn in (('meshes', lambda: X._meshes(isl, t, None, log)),
                         ('height pages', lambda: X._height_pages(isl, t, source or os.path.join(van, '_gamedata', NAME), log)),
                         ('tints', lambda: X._tint_pages(isl, t, log)), ('images', lambda: X._images(isl, TEXCONV, log))):
            a = time.time(); fn(); print('%s %.0f s' % (name, time.time() - a), flush=True)
        json.dump(dict(key=key, mesh=[lv.path('HasMeshArray/bits').value.hex() for lv in ter.first('Levels').children],
                       flags=[[f.path('Flags/map').value.hex() for f in fs.children] for fs in flags()]), open(cache, 'w'))
    for entry, doc in isl.areas:
        data = F.write(doc)
        entry.first('Data').value = data
        F.set_scalar(entry.first('ByteCount'), 'i', len(data))
    X.write_file(os.path.join(work, 'gamedata.data'), F.write(isl.gamedata))
    X.write_file(os.path.join(work, 'rd3d.data'), F.write(isl.rd3d))
    X.write_file(isl.info_path, F.write(isl.info))
    print('; '.join(log), dict(stats))

if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    mirror(a[0], a[1], a[2], json.load(open(a[3])), json.load(open(a[4])), '--reuse' in sys.argv)
