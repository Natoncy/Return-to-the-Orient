"""Mirror Karim's finished island x -> S - x. Together with Rotation90 2 -> 3 in the session map this mirrors it on the
session map along the diagonal through the harbour and the excavation, so the harbour keeps its coast.

python mirror_island.py <in dir: gamedata.data, rd3d.data> <vanilla island dir> <work dir> <symmetry.json> <guidmap.json> [--reuse]

Writes <work dir>/gamedata.data, rd3d.data, <name>.a7minfo and _gamedata/. The slow part (terrain meshes, height pages, tint
pages, minimap images) depends only on the terrain: --reuse keeps the one from the last run.

island_transform.py does the terrain; the objects are done here, because the models themselves cannot be mirrored:
- a model that is symmetric left-right gets Direction -d, one that is symmetric front-back pi - d (symmetry.js measures
  which fits better), and it is shifted when its box is not centred on its origin
- harbour office and lighthouse are written for the mirrored island in build.py: pi - d, no shift
- the oasis (oasis.py), the paths and the pond are written for the mirrored island too: -d, no shift

The new ground (ground.py: excavation filled, plateau level) is only in the CoarseHeightMap and the game's height map so far;
the drawn terrain follows here. Height pages: vanilla's page - vanilla's coarse height is the fine relief of the old rock,
so it fades out on the new ground, where a Catmull-Rom curve through the coarse heights takes its place (the coarse map
alone would show its 0.5 grid as facets). Meshes (far view): every vertex moves with the ground, normals from the new slope.
"""
import collections, hashlib, json, math, os, shutil, struct, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import filedb as F, island_transform as X

NAME = 'colony02_storyisland_01'
OWN = {1404008201: 'z', 1404008204: 'z', 1404008270: 'x', 1404008271: 'x', 1404008272: 'x', 1404008273: 'x'}          # built for the mirrored island: no shift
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

def map_pictures(isl):
    """The pictures of the island (minimap, strategic map) still show the pit and the ruins: sand, oasis and market instead.
    mapimage and activemapimage cover the whole island, gamemapimage 2 px per tile with a border of 128; row 0 = high z."""
    from PIL import Image
    here = os.path.dirname(os.path.abspath(__file__))
    z = np.load(os.path.join(here, 'out/paint.npz'))
    G, S = Ground(), isl.S
    import oasis, pond
    n = 4                                                               # texels per tile of the painting
    up = lambda g: np.asarray(Image.fromarray((g * 255).astype('u1')).resize((S * n, S * n), Image.BILINEAR)).astype(float) / 255
    sand, green = up(z['sand'][:, ::-1]), up(z['green'][:, ::-1])
    slope = np.clip(1 + 0.5 * (np.kron(G.gx[:-1:2, :-1:2] - G.gz[:-1:2, :-1:2], np.ones((n, n)))), 0.7, 1.25)[..., None]
    block = lambda chars: np.kron(oasis.mask(lambda c: c in chars, 1)[:, ::-1], np.ones((n, n)))[..., None]
    speck = np.random.RandomState(3).rand(S * n, S * n, 1)
    for f in ('mapimage', 'activemapimage', 'gamemapimage'):
        p = os.path.join(isl.game, f + '.png')
        im = Image.open(p)
        A = np.asarray(im.convert('RGBA')).astype(float)
        h, w = A.shape[:2]
        x0, size = (128, w - 256) if f == 'gamemapimage' else (0, w)
        pic = Image.fromarray(A[x0:x0 + size, x0:x0 + size, :3].astype('u1')).resize((S * n, S * n), Image.BICUBIC)
        old = np.asarray(pic).astype(float)[::-1]
        near = old[104 * n:118 * n, (S - 120) * n:(S - 100) * n].reshape(-1, 3)      # floor of the old library terrace
        tone = np.median(near, 0)
        lum = tone.mean()
        new = tone * slope * (0.94 + 0.12 * speck)
        g = np.array([0.62, 0.72, 0.30]) * lum * (0.75 + 0.5 * speck)
        new = new * (1 - green[..., None]) + g * green[..., None]
        for chars, c in (('dcpa', (0.55, 0.66, 0.28)), ('~', (0.75, 0.95, 0.92)), ('N', (0.95, 1.0, 0.9)), ('W', (1.35, 1.15, 0.80)), ('DCPA', (1.3, 1.15, 0.85))):
            b = block(chars) * 0.8
            new = new * (1 - b) + np.array(c) * lum * (0.85 + 0.3 * speck) * b
        b = (pond.field((np.arange(S * n)[None] + 0.5) / n, (np.arange(S * n)[:, None] + 0.5) / n) < 0)[..., None] * 0.9
        new = new * (1 - b) + np.array((0.45, 0.68, 0.70)) * lum * b
        out = (old * (1 - sand[..., None]) + new * sand[..., None]).clip(0, 255).astype('u1')[::-1]
        small = np.asarray(Image.fromarray(out).resize((size, size), Image.LANCZOS)).astype(float)
        keep = np.asarray(Image.fromarray(((sand[::-1]) * 255).astype('u1')).resize((size, size), Image.BILINEAR)).astype(float)[..., None] / 255
        part = A[x0:x0 + size, x0:x0 + size, :3]
        A[x0:x0 + size, x0:x0 + size, :3] = np.where(keep > 0.01, small, part)
        Image.fromarray(A.astype('u1')).convert(im.mode).save(p)
        dds = p[:-4] + '_0.dds'
        head = open(dds, 'rb').read(148)
        fmt = X.DXGI[struct.unpack_from('<I', head, 128)[0]]
        tmp = os.path.join(isl.folder, 'tex')
        os.makedirs(tmp, exist_ok=True)
        r = subprocess.run([TEXCONV, '-y', '-nologo', '-o', tmp, '-f', fmt, '-m', str(struct.unpack_from('<I', head, 28)[0] or 1), p], capture_output=True, text=True)
        assert r.returncode == 0, r.stdout
        new_dds = open(os.path.join(tmp, f + '.dds'), 'rb').read()
        assert new_dds[:20] == head[:20] and new_dds[128:132] == head[128:132], 'other picture format ' + f
        X.write_file(dds, new_dds)


class Ground:
    """out/ground.npz (ground.py), mirrored: H vanilla, N new, share of new ground; vertices 0.5 apart"""
    def __init__(self):
        z = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out/ground.npz'))
        self.H0 = z['H']                                                     # not mirrored
        self.H, self.N, self.share = (z[k][:, ::-1] for k in ('H', 'N', 'share'))
        self.gz, self.gx = np.gradient(self.N, 0.5)
        self.n = self.N.shape[0]

    def at(self, grid, x, z):
        i, j = min(int(x * 2), self.n - 2), min(int(z * 2), self.n - 2)
        a, b = x * 2 - i, z * 2 - j
        return (grid[j, i] * (1 - a) + grid[j, i + 1] * a) * (1 - b) + (grid[j + 1, i] * (1 - a) + grid[j + 1, i + 1] * a) * b

    def curve(self, pos):
        p = np.clip(np.asarray(pos, dtype=float) * 2, 0, self.n - 1)
        i = np.minimum(np.floor(p).astype(int), self.n - 2)
        W = np.zeros((len(p), self.n))
        for k in range(-1, 3):
            w = np.array([X._catmull_rom(k - f) for f in p - i])
            np.add.at(W, (np.arange(len(p)), np.clip(i + k, 0, self.n - 1)), w)
        return W

    def detail(self, xs, zs, hi):
        A, B = X._lerp(np.asarray(zs) * 2, self.n), X._lerp(np.asarray(xs) * 2, self.n)
        sh = A @ self.share @ B.T
        if sh.max() <= 0:
            return hi
        bump = (self.curve(zs) @ self.N @ self.curve(xs).T - A @ self.N @ B.T) * 256
        return hi * (1 - sh) + bump * sh

    def meshes(self, isl):
        """move the vertices of the mirrored .tmc chunks to the new ground, add the new material to the nodes that show it"""
        ter = isl.rd3d.first('Terrain')
        ids = np.array(F.unpack(ter.first('MaterialIDs2'), 'i')).reshape(-1, F.scalar(ter.first('MaterialMapWidth'), 'i') // 2)
        al = np.array(F.unpack(ter.first('MaterialAlphas2'), 'i')).reshape(-1, F.scalar(ter.first('MaterialMapWidth'), 'i'))
        show = np.zeros(ids.shape, dtype=bool)
        for k in range(6):
            a = ((al >> 5 * k) & 31).reshape(ids.shape[0], 2, ids.shape[1], 2).max((1, 3))
            show |= (((ids >> 5 * k) & 31) == 22) & (a > 0)
        moved = nodes = 0
        for li, lv in enumerate(ter.first('Levels').children):
            folder = os.path.join(isl.game, 'meshes', str(li))
            ns, n = F.scalar(lv.first('NodeSizeWS'), 'i'), F.scalar(lv.first('LevelSizeX'), 'i')
            for name in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
                a, b = (int(v) for v in name[:-4].split('x'))
                doc = F.read(open(os.path.join(folder, name), 'rb').read())
                dirty = False
                for k, c in enumerate(doc.path('Meshes/map').children):
                    nx, nz = a * X.NODES + k % X.NODES, b * X.NODES + k // X.NODES
                    raw = bytearray(c.first('Vertices').value)
                    x0, z0 = nx * ns, nz * ns
                    if nx >= n or nz >= n or not raw or x0 >= isl.S or z0 >= isl.S:
                        continue
                    if show[max(0, z0 - 1):z0 + ns + 1, max(0, x0 - 1):x0 + ns + 1].any():
                        F.set_scalar(c.first('UsedMaterialBits'), 'i', F.scalar(c.first('UsedMaterialBits'), 'i') | 1 << 22)
                        nodes += 1
                        dirty = True
                    if self.share[z0 * 2:(z0 + ns) * 2 + 1, x0 * 2:(x0 + ns) * 2 + 1].max(initial=0) <= 0:
                        continue
                    for o in range(0, len(raw), 16):
                        xs, y, zs = struct.unpack_from('<HHH', raw, o)
                        x, z = min(xs / 32, isl.S), min(zs / 32, isl.S)
                        sh = self.at(self.share, x, z)
                        old, new = self.at(self.H, x, z), self.at(self.N, x, z)
                        if sh <= 0 and old == new:
                            continue
                        h = (y - 32768) / 256
                        rel = h - old
                        h = new + (rel if rel < -20 else rel * (1 - sh))      # the skirt hangs 41 lower
                        struct.pack_into('<H', raw, o + 2, max(0, min(65535, round(32768 + h * 256))))
                        gx, gz = self.at(self.gx, x, z), self.at(self.gz, x, z)
                        nrm = X.normalize([X.dec(raw[o + 8]) * (1 - sh) - gz * sh, X.dec(raw[o + 9]) * (1 - sh) + sh, X.dec(raw[o + 10]) * (1 - sh) - gx * sh])
                        tan = X.normalize([X.dec(raw[o + 12]) * (1 - sh), X.dec(raw[o + 13]) * (1 - sh) - gx * sh, X.dec(raw[o + 14]) * (1 - sh) - sh])
                        raw[o + 8:o + 11] = bytes(X.enc(v) for v in nrm)       # stored z, y, x
                        raw[o + 12:o + 15] = bytes(X.enc(v) for v in tan)
                        moved += 1
                    c.first('Vertices').value = bytes(raw)
                    dirty = True
                if dirty:
                    X.write_file(os.path.join(folder, name), F.write(doc))
        return '%d mesh vertices on the new ground, %d nodes with the new material' % (moved, nodes)


def mirror(src, van, work, sym, gmap, reuse=False, source=None):
    log, stats = [], collections.Counter()
    read = lambda _: [(n, open(os.path.join(src, n), 'rb').read()) for n in ('gamedata.data', 'rd3d.data')]
    os.makedirs(work, exist_ok=True)
    shutil.copyfile(os.path.join(van, NAME + '.a7minfo'), os.path.join(work, NAME + '.a7minfo'))
    cache = os.path.join(work, 'terrain_cache.json')
    probe = X.Island(work, NAME, read, None)
    ter = probe.rd3d.first('Terrain')
    key = hashlib.md5(b''.join(ter.path(p).value for p in ('CoarseHeightMap/map', 'MaterialIDs2', 'MaterialAlphas2'))).hexdigest()
    reuse = reuse and os.path.exists(cache) and json.load(open(cache))['key'] == key
    if not reuse:
        shutil.rmtree(os.path.join(work, '_gamedata'), ignore_errors=True)
        shutil.copytree(os.path.join(van, '_gamedata'), os.path.join(work, '_gamedata'))
    isl = probe
    ter = isl.rd3d.first('Terrain')
    t = X.Transform(isl.S, True, 1.0, 1e9)
    cm = ter.first('CoarseHeightMap')
    G = Ground()
    assert np.abs(np.array(F.unpack(cm.first('map'), 'h')).reshape(G.n, -1)[:, ::-1] - G.N * 256).max() < 1, 'out/ground.npz is not the ground of this rd3d'
    isl.coarse0 = (F.scalar(cm.first('width'), 'i'), [int(v) for v in np.round(G.H0 * 256).ravel()])   # what the vanilla pages lie on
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
        for name, fn in (('meshes', lambda: (X._meshes(isl, t, None, log), log.append(G.meshes(isl)))),
                         ('height pages', lambda: X._height_pages(isl, t, source or os.path.join(van, '_gamedata', NAME), log, G.detail)),
                         ('tints', lambda: X._tint_pages(isl, t, log)), ('images', lambda: (X._images(isl, TEXCONV, log), map_pictures(isl)))):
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
