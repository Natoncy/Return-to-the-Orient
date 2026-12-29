# -*- coding: utf-8 -*-
"""
Edits a copied Anno 1800 island in place: mirror (x -> S - x), stretch the terrain above a height, remove slots.
Used by islands.py. All island documents are read and written with filedb.py (lossless).

Coordinates (checked against the vanilla files, see the notes in islands.py):
  world units: x, z in [0, S] (S = TerrainManager/WorldSize), y = height; grids are row-major with rows along z
  vertex grids (heights) have 2S+1 samples per row (0.5 units); cell grids S / 2S / S/2 ... cells
  rd3d CoarseHeightMap int16 1/256 units, gamedata HeightMap int16 1/128 units
  .tmc mesh vertex (16 bytes): x, height, z, U (uint16; x, z in 1/32 units, height 32768 + h*256, U = x inside the
      node 0..65535), normal zyx + V low byte, tangent zyx + V high byte (bytes, 127.5 = 0; world z first!)
  .ctt height pages: "_CTT" + raw size + zlib(FileDB); 512 texels + 8 border texels each side, vertex based
      (texel i = vertex i - 8); a pyramid Downsampled 66x66 (32768 + h*256) + deltas 132/264/528 that the game
      decodes coarse to fine - see "height pages" below (mirroring them needs a decode / encode)
  tint pages: DDS DXT1 512x512, texel centred, no border
  page / chunk files are named <x index>x<z index>
"""
import os
import math
import shutil
import struct
import subprocess
import tempfile
import zlib

import filedb as F


# =============================================================================================
# small helpers
# =============================================================================================
def write_file(path, data):
    """write a file; retries for a moment when Windows refuses (OSError 22 / locked by an indexer or preview)"""
    import time
    for attempt in range(40):
        try:
            with open(path, "wb") as fh:
                fh.write(data)
            return
        except OSError:
            if attempt == 39:
                raise
            time.sleep(0.25)


def mirror_rows(data, w, h, item):
    """reverse the order of the items in every row of a row-major grid"""
    row = w * item
    assert len(data) == row * h, "grid size mismatch"
    out = bytearray(len(data))
    for r in range(h):
        src = data[r * row:(r + 1) * row]
        dst = bytearray(row)
        for c in range(w):
            dst[(w - 1 - c) * item:(w - c) * item] = src[c * item:(c + 1) * item]
        out[r * row:(r + 1) * row] = dst
    return bytes(out)


def mirror_bits(data, w, h):
    """bit grid, rows padded to whole 32-bit words, least significant bit first"""
    stride = len(data) // h
    assert stride * h == len(data) and stride * 8 >= w and stride % 4 == 0
    out = bytearray(len(data))
    for r in range(h):
        row = data[r * stride:(r + 1) * stride]
        bits = [(row[x >> 3] >> (x & 7)) & 1 for x in range(w)]
        for x, b in enumerate(reversed(bits)):
            if b:
                out[r * stride + (x >> 3)] |= 1 << (x & 7)
    return bytes(out)


_REV2 = bytes(sum(((b >> (2 * i)) & 3) << (2 * (3 - i)) for i in range(4)) for b in range(256))


def flip_bc1(block):
    """mirror one DXT1 block left-right (colours stay, each row of 2-bit indices is reversed)"""
    return block[:4] + bytes(_REV2[b] for b in block[4:8])


def flip_bc4(block):
    """mirror one BC4 block left-right (16 3-bit indices, 4 per row)"""
    v = int.from_bytes(block[2:8], "little")
    out = 0
    for r in range(4):
        for c in range(4):
            out |= ((v >> (3 * (4 * r + c))) & 7) << (3 * (4 * r + 3 - c))
    return block[:2] + out.to_bytes(6, "little")


def flip_bc5(block):
    return flip_bc4(block[:8]) + flip_bc4(block[8:])


def mirror_blocks(data, w, h, size, flip):
    """block-compressed texture (w x h blocks): reverse the blocks of every row and mirror each block"""
    row = w * size
    assert len(data) == row * h, "texture size mismatch"
    out = bytearray(len(data))
    for r in range(h):
        for c in range(w):
            src = data[r * row + c * size:r * row + (c + 1) * size]
            out[r * row + (w - 1 - c) * size:r * row + (w - c) * size] = flip(src)
    return bytes(out)


def dec(b):
    return b / 127.5 - 1.0


def enc(v):
    return max(0, min(255, int(round((v + 1.0) * 127.5))))


def normalize(v):
    n = math.sqrt(sum(c * c for c in v)) or 1.0
    return [c / n for c in v]


# =============================================================================================
class Island:
    """one island folder: <folder>/<name>.a7m (+ .a7minfo, _gamedata/<name>/)"""

    def __init__(self, folder, name, rda_read, rda_bytes):
        self.folder, self.name = folder, name
        self._rda_bytes = rda_bytes
        self.a7m = os.path.join(folder, name + ".a7m")
        self.files = rda_read(self.a7m)                    # [(name, bytes)] - order is kept
        docs = dict(self.files)
        self.rd3d = F.read(docs["rd3d.data"])
        self.gamedata = F.read(docs["gamedata.data"])
        self.info_path = os.path.join(folder, name + ".a7minfo")
        self.info = F.read(open(self.info_path, "rb").read())
        self.gd = self.gamedata.first("GameSessionManager")
        self.areas = []                                    # (AreaManagerData entry, nested doc)
        for n in self.gd.first("AreaManagerData").children:
            if n.is_tag and n.first("Data") is not None:
                self.areas.append((n, F.read(n.first("Data").value)))
        self.S = F.unpack(self.gd.path("TerrainManager/WorldSize"), "i")[0]
        self.game = os.path.join(folder, "_gamedata", name)

    def save(self):
        for entry, doc in self.areas:
            data = F.write(doc)
            entry.first("Data").value = data
            F.set_scalar(entry.first("ByteCount"), "i", len(data))
        new = {"rd3d.data": F.write(self.rd3d), "gamedata.data": F.write(self.gamedata)}
        files = [(fn, new.get(fn, data)) for fn, data in self.files]
        write_file(self.a7m, self._rda_bytes(files))
        write_file(self.info_path, F.write(self.info))

    def objects(self):
        """(kind, objects tag) of every object list in the area documents"""
        for _, doc in self.areas:
            aom = doc.first("AreaObjectManager")
            for kind in ("GameObject", "EditorObject", "NaturePreset"):
                objs = aom.path(kind + "/objects")
                if objs is not None:
                    yield kind, objs


# =============================================================================================
# slots
# =============================================================================================
def remove_slots(isl, guids, cutout_guid=None, cutout_near=None, cutout_radius=10.0, log=None):
    """removes every object with one of the guids (and the cutout objects within cutout_radius of a removed object
    whose guid is in cutout_near), from the area documents, their object groups and the .a7minfo slot list"""
    removed_ids = set()
    near = []
    for kind, objs in isl.objects():
        keep = []
        for o in objs.children:
            g = F.scalar(o.first("guid"), "i") if o.first("guid") is not None else None
            if g in guids:
                removed_ids.add(o.first("ID").value)
                if cutout_near and g in cutout_near:
                    near.append(F.unpack(o.first("Position"), "f"))
            else:
                keep.append(o)
        objs.children[:] = keep
    cut = 0
    if cutout_guid and near:
        for kind, objs in isl.objects():
            keep = []
            for o in objs.children:
                if o.first("guid") is not None and F.scalar(o.first("guid"), "i") == cutout_guid:
                    p = F.unpack(o.first("Position"), "f")
                    if min(math.hypot(p[0] - q[0], p[2] - q[2]) for q in near) <= cutout_radius:
                        removed_ids.add(o.first("ID").value)
                        cut += 1
                        continue
                keep.append(o)
            objs.children[:] = keep
    for _, doc in isl.areas:
        groups = doc.path("AreaObjectManager/ObjectGroupCollection/ObjectGroups")
        for g in (groups.children if groups is not None else []):
            if g.is_tag and g.first("GameObjects") is not None:
                lst = g.first("GameObjects")
                lst.children[:] = [i for i in lst.children if i.value not in removed_ids]
    slots = isl.info.path("ObjectMetaInfo/SlotObjects")
    left = 0
    if slots is not None:                                  # pairs: slot type (value/id), list of slots
        kept = []
        ch = slots.children
        assert len(ch) % 2 == 0 and all(c.first("value") is not None for c in ch[::2]), "unexpected SlotObjects layout"
        for key, lst in zip(ch[::2], ch[1::2]):
            lst.children[:] = [s for s in lst.children if F.scalar(s.first("ObjectGuid"), "i") not in guids]
            if lst.children:
                kept += [key, lst]
                left += len(lst.children)
        slots.children[:] = kept
    if log is not None:
        log.append("%d slot objects removed%s, %d slots left" % (len(removed_ids) - cut, ", %d cave cutouts" % cut if cut else "", left))


# =============================================================================================
# mirror + stretch
# =============================================================================================
class Transform:
    def __init__(self, S, mirror, factor, above):
        self.S, self.mirror, self.k, self.above = S, mirror, factor, above

    def h(self, y):
        """height in world units"""
        return y if y <= self.above else self.above + (y - self.above) * self.k

    def x(self, x):
        return self.S - x if self.mirror else x

    def hq(self, v, unit):
        """quantised height (v / unit world units)"""
        return int(round(self.h(v / unit) * unit))

    def quat(self, q):
        """(x, y, z, w): reflect the rotation in the x mirror plane"""
        return [q[0], -q[1], -q[2], q[3]] if self.mirror else q

    def direction(self, d):
        return (-d) % (2 * math.pi) if self.mirror else d

    def vec(self, v, at_y=None):
        """a direction / tangent (x, y, z) at height at_y"""
        k = self.k if at_y is not None and at_y > self.above else 1.0
        return [-v[0] if self.mirror else v[0], v[1] * k, v[2]]


def _grid(node, w_name="width", h_name="height"):
    return F.scalar(node.first(w_name), "i"), F.scalar(node.first(h_name), "i")


def _mirror_grid(node, item, w_name="width", h_name="height", map_name="map"):
    w, h = _grid(node, w_name, h_name)
    m = node.first(map_name)
    m.value = mirror_rows(m.value, w, h, item)


def _heights(node, unit, t, w_name="width", h_name="height", map_name="map"):
    """int16 vertex height grid: mirror + stretch"""
    w, h = _grid(node, w_name, h_name)
    m = node.first(map_name)
    vals = F.unpack(m, "h")
    out = []
    for r in range(h):
        row = vals[r * w:(r + 1) * w]
        if t.mirror:
            row = row[::-1]
        out += [max(-32768, min(32767, t.hq(v, unit))) for v in row]
    F.pack(m, "h", out)


def transform_island(isl, t, source, ground_names=None, texconv=None, log=None):
    """mirror (t.mirror) and stretch (t.k above t.above) the whole island; source: the vanilla island's _gamedata/<name>
    folder (its height pages); ground_names: ground cover ID -> prop file"""
    if not t.mirror and t.k == 1.0:                        # shape kept: only the ground cover names change
        _ground_names(isl, ground_names, log)
        return
    cm = isl.rd3d.path("Terrain/CoarseHeightMap")
    isl.coarse0 = (F.scalar(cm.first("width"), "i"), F.unpack(cm.first("map"), "h"))   # before the transform
    _rd3d(isl, t)
    _gamedata(isl, t)
    _objects(isl, t)
    _info(isl, t)
    _meshes(isl, t, ground_names, log)
    _height_pages(isl, t, source, log)
    _tint_pages(isl, t, log)
    if t.mirror:
        _images(isl, texconv, log)


# --- rd3d --------------------------------------------------------------------------------------
def _rd3d(isl, t):
    S = t.S
    ter = isl.rd3d.first("Terrain")
    _heights(ter.first("CoarseHeightMap"), 256.0, t)
    if t.mirror:
        mw = F.scalar(ter.first("MaterialMapWidth"), "i")
        bs = F.scalar(ter.first("MaterialIDBlockSize"), "i")
        ter.first("MaterialIDs2").value = mirror_rows(ter.first("MaterialIDs2").value, mw // bs, mw // bs, 4)
        ter.first("MaterialAlphas2").value = mirror_rows(ter.first("MaterialAlphas2").value, mw, mw, 4)
        for name, size, flip in (("TintsMap", 8, flip_bc1), ("GritMap2", 16, flip_bc5), ("SlushMap", 8, flip_bc4)):
            n = ter.first(name)
            w, h = _grid(n)
            n.first("map").value = mirror_blocks(n.first("map").value, w, h, size, flip)
        for name in ("AllNormalMapLevels", "TintMapLevels"):
            n = ter.path(name + "/BaseTextureData")
            w, h = _grid(n)
            n.first("map").value = mirror_blocks(n.first("map").value, w, h, 8, flip_bc1)
        am = ter.first("ActiveMap")
        am.first("bits").value = mirror_bits(am.first("bits").value, *_grid(am, "x", "y"))
        for name in ("WaterInfos", "WaterFlow"):
            _mirror_grid(isl.rd3d.first(name), 4)
    # node bounds of every level (the mesh levels' HasMeshArray is set again by _meshes)
    for i, lv in enumerate(ter.first("Levels").children):
        ns = F.scalar(lv.first("NodeSizeWS"), "i")
        n = F.scalar(lv.first("LevelSizeX"), "i")
        mins = F.unpack(lv.path("MinYArray/map"), "h")
        maxs = F.unpack(lv.path("MaxYArray/map"), "h")
        hb = lv.path("HasMeshArray/bits").value
        stride = len(hb) // n
        has = [[(hb[r * stride + (c >> 3)] >> (c & 7)) & 1 for c in range(n)] for r in range(n)]
        nmin, nmax, nhas = [], [], bytearray(len(hb))
        for r in range(n):
            for k in range(n):
                cols = _preimage(k, ns, n, t)
                nmin.append(int(math.floor(t.h(min(mins[r * n + c] for c in cols)))))
                nmax.append(int(math.ceil(t.h(max(maxs[r * n + c] for c in cols)))))
                if any(has[r][c] for c in cols):
                    nhas[r * stride + (k >> 3)] |= 1 << (k & 7)
        F.pack(lv.path("MinYArray/map"), "h", nmin)
        F.pack(lv.path("MaxYArray/map"), "h", nmax)
        lv.path("HasMeshArray/bits").value = bytes(nhas)
    # props
    for inst in isl.rd3d.path("PropGrid/Instances").children:
        p = F.unpack(inst.first("Position"), "f")
        F.pack(inst.first("Position"), "f", [t.x(p[0]), t.h(p[1]), p[2]])
        F.pack(inst.first("Rotation"), "f", t.quat(F.unpack(inst.first("Rotation"), "f")))


def _preimage(k, ns, n, t):
    """original node columns (0..n-1) that cover new node column k (node size ns)"""
    if not t.mirror:
        return [k]
    a, b = t.S - (k + 1) * ns, t.S - k * ns                # mirrored range of node k
    lo = max(0, int(math.floor(a / ns)))
    hi = min(n - 1, int(math.ceil(b / ns)) - 1)
    return list(range(lo, hi + 1)) if lo <= hi else [min(n - 1, max(0, lo))]


# --- gamedata --------------------------------------------------------------------------------
def _sparse_uniform(isl, node):
    """Sparse grid (SparseEnabled, e.g. AreaIDs of colony01_d_06): a header block (mode 1: block size, default), then one
    block per tile of the grid (mode 2 = the whole tile holds 'default'; x / y = tile corner, left out when 0), then an
    end block (mode 0). Only grids whose tiles all hold the same value are supported: mirroring leaves those unchanged."""
    blocks = node.all("block")
    modes = [F.scalar(b.first("mode"), "B") for b in blocks]
    tiles = blocks[1:-1]
    assert modes[0] == 1 and modes[-1] == 0 and all(m == 2 for m in modes[1:-1]), \
        "%s: sparse %s has tiles with their own data (modes %s) - mirroring them is not implemented" % (isl.name, node.name, sorted(set(modes)))
    assert len({b.first("default").value for b in tiles}) <= 1, "%s: sparse %s is not uniform" % (isl.name, node.name)
    gw, gh = _grid(node, "x", "y")
    bw, bh = F.scalar(blocks[0].first("x"), "h"), F.scalar(blocks[0].first("y"), "h")     # tile size (int16)
    assert len(tiles) == (gw // bw) * (gh // bh), "%s: sparse %s does not cover the whole grid" % (isl.name, node.name)


def _gamedata(isl, t):
    g = isl.gd
    S = t.S
    pa = F.unpack(g.path("SessionSettings/PlayableArea"), "i")
    assert pa == [0, 0, S, S], "%s: unexpected PlayableArea %s" % (isl.name, pa)
    _heights(g.path("TerrainManager/HeightMap"), 128.0, t, "Width", "Height", "HeightMap")
    if not t.mirror:
        return
    w = g.path("WorldManager")
    for node in (w.first("Water"), w.first("RiverGrid"), g.path("RegrowManager/TreeMap"), g.path("AnimalManager/HerdGrid")):
        node.first("bits").value = mirror_bits(node.first("bits").value, *_grid(node, "x", "y"))
    for node, item in ((g.first("AreaIDs"), 2), (w.path("StreetMap/StreetID"), 1), (w.path("EnvironmentGrid/EnvironmentGRid"), 1)):
        if node.first("SparseEnabled") is not None:
            _sparse_uniform(isl, node)
            continue
        gw, gh = _grid(node, "x", "y")
        node.first("val").value = mirror_rows(node.first("val").value, gw, gh, len(node.first("val").value) // (gw * gh))
    assert not any(w.path("StreetMap/StreetID/val").value), "%s has streets" % isl.name
    vm = w.path("StreetMap/VarMapData")                    # missing on the newer (FileDB v2 / v3) islands
    if vm is not None:
        blocks = vm.all("block")
        assert len(blocks) == 2 and F.scalar(blocks[1].first("mode"), "B") == 0 and len(blocks[0].children) == 4, \
            "%s: StreetMap VarMapData is not empty" % isl.name
    am = g.path("SessionSoundManager/AmbientMoodSoundHandler/AmbientMoodGrid/DatasetCountGrid")
    gw, gh = _grid(am, "x", "y")
    cells = am.first("val").children
    assert len(cells) == gw * gh
    am.first("val").children[:] = [cells[r * gw + (gw - 1 - c)] for r in range(gh) for c in range(gw)]
    # spawn areas: cell index lists (z * S + x) and (x0, z0, x1, z1) rectangles, x1 / z1 exclusive
    for e in g.first("SpawnAreaPoints").children:
        if not e.is_tag:
            continue
        xs = F.scalar(e.first("m_XSize"), "i")
        grid = e.first("m_AreaPointGrid").children
        rect = e.first("m_AreaRect").children
        for i in range(1, len(grid), 2):
            cells = F.unpack(grid[i], "i")
            F.pack(grid[i], "i", [(c // xs) * xs + (xs - 1 - c % xs) for c in cells])
        for i in range(1, len(rect), 2):
            x0, z0, x1, z1 = F.unpack(rect[i], "i")
            F.pack(rect[i], "i", [xs - x1, z0, xs - x0, z1])
    for h in g.path("AnimalManager/HerdAreas").children:
        x, z = F.unpack(h.first("RandomPoint"), "i")
        F.pack(h.first("RandomPoint"), "i", [S - 1 - x, z])
        x0, z0, x1, z1 = F.unpack(h.first("BBox"), "i")
        F.pack(h.first("BBox"), "i", [S - 1 - x1, z0, S - 1 - x0, z1])
        dp = h.first("DangerPoints")
        if dp is not None:
            for p in dp.children:
                if p.name == "None":
                    x, z = F.unpack(p, "i")
                    F.pack(p, "i", [S - 1 - x, z])


def _objects(isl, t):
    for kind, objs in isl.objects():
        for o in objs.children:
            if o.first("Position") is None:
                continue
            p = F.unpack(o.first("Position"), "f")
            F.pack(o.first("Position"), "f", [t.x(p[0]), t.h(p[1]), p[2]])
            d = o.first("Direction")
            if d is not None:
                F.set_scalar(d, "f", t.direction(F.scalar(d, "f")))
            q = o.path("Mesh/Orientation")
            if q is not None:
                F.pack(q, "f", t.quat(F.unpack(q, "f")))
            path = o.path("BezierPath/Path")
            if path is None:
                continue
            for pt in path.first("BezierCurve").children:
                pp = F.unpack(pt.first("p"), "f")
                for name in ("i", "o", "u0"):
                    if pt.first(name) is not None:
                        F.pack(pt.first(name), "f", t.vec(F.unpack(pt.first(name), "f"), pp[1]))
                if pt.first("d") is not None and t.mirror:
                    dx, dz = F.unpack(pt.first("d"), "f")
                    F.pack(pt.first("d"), "f", [-dx, dz])
                F.pack(pt.first("p"), "f", [t.x(pp[0]), t.h(pp[1]), pp[2]])
            lo, hi = F.unpack(path.first("Minimum"), "f"), F.unpack(path.first("Maximum"), "f")
            F.pack(path.first("Minimum"), "f", [min(t.x(lo[0]), t.x(hi[0])), t.h(lo[1]), lo[2]])
            F.pack(path.first("Maximum"), "f", [max(t.x(lo[0]), t.x(hi[0])), t.h(hi[1]), hi[2]])


def _info(isl, t):
    S = t.S
    info = isl.info
    if t.mirror:
        g = info.first("ActiveMapGrid")
        g.first("bits").value = mirror_bits(g.first("bits").value, *_grid(g, "x", "y"))
        x0, z0, x1, z1 = F.unpack(info.first("ActiveMapRect"), "i")
        F.pack(info.first("ActiveMapRect"), "i", [S - x1, z0, S - x0, z1])
    slots = info.path("ObjectMetaInfo/SlotObjects")
    for lst in (slots.children if slots is not None else []):
        if lst.is_tag and lst.first("value") is None:
            for s in lst.children:
                p = F.unpack(s.first("Position"), "f")
                F.pack(s.first("Position"), "f", [t.x(p[0]), t.h(p[1]), p[2]])


# --- terrain meshes (.tmc) ---------------------------------------------------------------------
NODES = 32                                                 # nodes per chunk side


def _ground_names(isl, ground_names, log):
    if not ground_names:
        return
    root = os.path.join(isl.game, "meshes")
    n = 0
    for lvl in sorted(os.listdir(root)):
        for f in sorted(os.listdir(os.path.join(root, lvl))):
            path = os.path.join(root, lvl, f)
            d = F.read(open(path, "rb").read())
            for c in d.path("Meshes/map").children:
                for o in c.first("GroundObjects").children:
                    gid = F.scalar(o.first("ID"), "i")
                    if gid in ground_names:
                        o.first("FileName").value = ground_names[gid].encode("utf-16-le")
                        n += 1
            write_file(path, F.write(d))
    if log is not None:
        log.append("%d ground cover names" % n)


def _meshes(isl, t, ground_names, log):
    ter = isl.rd3d.first("Terrain")
    levels = ter.first("Levels").children
    min_mesh = F.scalar(ter.first("MinMeshLevel"), "i")
    root = os.path.join(isl.game, "meshes")
    total = 0
    for li, lv in enumerate(levels):
        folder = os.path.join(root, str(li))
        if not os.path.isdir(folder):
            continue
        ns = F.scalar(lv.first("NodeSizeWS"), "i")
        n = F.scalar(lv.first("LevelSizeX"), "i")
        chunks = (n + NODES - 1) // NODES
        docs = {}
        for a in range(chunks):
            for b in range(chunks):
                path = os.path.join(folder, "%dx%d.tmc" % (a, b))
                assert os.path.exists(path), "missing mesh chunk %s" % path
                docs[(a, b)] = F.read(open(path, "rb").read())
        template = docs[(0, 0)]

        def cell(nx, nz):
            a, b = nx // NODES, nz // NODES
            return docs[(a, b)].path("Meshes/map").children[(nz % NODES) * NODES + nx % NODES]
        old = {(nx, nz): cell(nx, nz) for nx in range(chunks * NODES) for nz in range(chunks * NODES)}
        aligned = (not t.mirror) or (t.S % ns == 0)
        new = {}
        for (nx, nz), c in old.items():
            if nx >= n or nz >= n:
                new[(nx, nz)] = c                          # outside the level: keep as it is
        # vertices / triangles
        if aligned:
            for (nx, nz), c in old.items():
                if nx >= n or nz >= n:
                    continue
                k = (n - 1 - nx) if t.mirror else nx
                new[(k, nz)] = _mesh_cell(c, t)
        else:
            for nz in range(n):
                tris = []
                ubits = [0] * n
                for nx in range(n):
                    c = old[(nx, nz)]
                    raw = _read_vertices(c.first("Vertices").value)
                    idx = F.unpack(c.first("Indices"), "h")
                    box = _node_box(raw)
                    vs = [_vertex_world(v, t, box) for v in raw]
                    for j in range(0, len(idx), 3):
                        if t.mirror:
                            tris.append((vs[idx[j]], vs[idx[j + 2]], vs[idx[j + 1]]))     # mirrored: reversed winding
                        else:
                            tris.append((vs[idx[j]], vs[idx[j + 1]], vs[idx[j + 2]]))
                    for k in _preimage_inverse(nx, ns, n, t):
                        ubits[k] |= F.scalar(c.first("UsedMaterialBits"), "i")
                for k in range(n):
                    new[(k, nz)] = _clip_cell(tris, k * ns, ns, ubits[k])
        # ground cover
        gos = {}
        for (nx, nz), c in old.items():
            go = c.first("GroundObjects")
            for o in go.children:
                pos = F.unpack(o.first("PositionsXZ"), "f")
                rot = list(o.first("RotationsY").value)
                cov = o.first("Coverages").value
                gid = F.scalar(o.first("ID"), "i")
                name = o.first("FileName").value
                if ground_names and gid in ground_names:
                    name = ground_names[gid].encode("utf-16-le")
                for j in range(len(rot)):
                    x, z = pos[2 * j], pos[2 * j + 1]
                    if t.mirror:
                        x = t.S - x - (1 if x == int(x) else 0)
                        rot[j] = (-rot[j]) & 255
                    k = min(n - 1, max(0, int(x // ns)))
                    gos.setdefault((k, min(n - 1, int(z // ns))), {}).setdefault((gid, name), []).append((x, z, rot[j], cov[j]))
        for key, c in new.items():
            if key[0] >= n or key[1] >= n:
                continue
            go = c.first("GroundObjects")
            go.children[:] = []
            for (gid, name), items in sorted(gos.get(key, {}).items()):
                o = F.Node(F.NONE, [])
                o.children.append(F.attrib("ID", struct.pack("<i", gid)))
                o.children.append(F.attrib("FileName", name))
                o.children.append(F.attrib("PositionsXZ", struct.pack("<%df" % (2 * len(items)), *[v for x, z, r, cv in items for v in (x, z)])))
                o.children.append(F.attrib("RotationsY", bytes(r for x, z, r, cv in items)))
                o.children.append(F.attrib("Coverages", bytes(cv for x, z, r, cv in items)))
                go.children.append(o)
        # HasMeshArray from the new meshes (mesh levels only)
        if li >= min_mesh:
            hb = lv.path("HasMeshArray/bits")
            stride = len(hb.value) // n
            bits = bytearray(len(hb.value))
            for (nx, nz), c in new.items():
                if nx < n and nz < n and c.first("Vertices").value:
                    bits[nz * stride + (nx >> 3)] |= 1 << (nx & 7)
            hb.value = bytes(bits)
        # write the chunks
        for (a, b), d in docs.items():
            cells = [new[(a * NODES + c, b * NODES + r)] for r in range(NODES) for c in range(NODES)]
            d.path("Meshes/map").children[:] = cells
            write_file(os.path.join(folder, "%dx%d.tmc" % (a, b)), F.write(d))
            total += 1
    if log is not None:
        log.append("%d mesh chunks" % total)


def _preimage_inverse(nx, ns, n, t):
    """new node columns the original node column nx lands in"""
    a, b = t.S - (nx + 1) * ns, t.S - nx * ns
    lo = max(0, int(math.floor(a / ns)))
    hi = min(n - 1, int(math.ceil(b / ns)) - 1)
    return list(range(lo, hi + 1))


def _read_vertices(v):
    return [v[k:k + 16] for k in range(0, len(v), 16)]


# A vertex stores x and z truncated to 1/32 units and U / V = the exact position inside the bounding box of its node's
# vertices (0 .. 65535 across that box, not across the nominal node). The box is recovered from the vertices at U / V
# 0 and 65535, then every position is taken from U / V (checked against the vanilla files: 0 <= exact - stored < 1/32).
def _box(stored, rel):
    if not stored:                      # a node without vertices (colony01_m_04 has some): any box will do
        return 0.0, 1.0
    lo = [s for s, r in zip(stored, rel) if r == 0]
    hi = [s for s, r in zip(stored, rel) if r == 65535]
    a = min(lo) if lo else min(stored)
    b = max(hi) if hi else max(stored)
    return a, (b - a) or 1.0


def _node_box(raw):
    xs, zs, us, vs = [], [], [], []
    for v in raw:
        x, y, z, u = struct.unpack_from("<HHHH", v, 0)
        xs.append(x / 32.0); zs.append(z / 32.0); us.append(u); vs.append(v[11] + 256 * v[15])
    return _box(xs, us) + _box(zs, vs)


def _vertex_world(v, t, box):
    """decoded, transformed vertex: [x, h, z, normal(3), tangent(3)], world units, exact x / z"""
    x, y, z, u = struct.unpack_from("<HHHH", v, 0)
    b = v[8:16]
    vv = b[3] + 256 * b[7]
    xmin, xspan, zmin, zspan = box
    xe, ze = xmin + u / 65535.0 * xspan, zmin + vv / 65535.0 * zspan
    xe = xe if -1e-4 <= xe - x / 32.0 < 1.0 / 32 + 1e-4 else x / 32.0
    ze = ze if -1e-4 <= ze - z / 32.0 < 1.0 / 32 + 1e-4 else z / 32.0
    h = (y - 32768) / 256.0
    nrm = [dec(b[0]), dec(b[1]), dec(b[2])]
    tan = [dec(b[4]), dec(b[5]), dec(b[6])]
    k = t.k if h > t.above else 1.0
    # normal and tangent are stored (z, y, x) - checked against the triangle normals of vanilla meshes. Vanilla
    # tangents always point to -x, so the mirrored tangent is reflected and then turned around: (-z, -y, x).
    if t.mirror:
        nrm[2] = -nrm[2]
        tan[0], tan[1] = -tan[0], -tan[1]
    nrm = normalize([nrm[0] * k, nrm[1], nrm[2] * k])
    tan = normalize([tan[0], tan[1] * k, tan[2]])
    return [t.x(xe), t.h(h), ze] + nrm + tan


def _pack_vertices(ws):
    """encode vertices; U / V relative to the bounding box of exactly these vertices"""
    if not ws:
        return b""
    xmin = min(w[0] for w in ws); xspan = (max(w[0] for w in ws) - xmin) or 1.0
    zmin = min(w[2] for w in ws); zspan = (max(w[2] for w in ws) - zmin) or 1.0
    out = []
    for w in ws:
        x, h, z = w[0], w[1], w[2]
        u = max(0, min(65535, int(round((x - xmin) / xspan * 65535))))
        v = max(0, min(65535, int(round((z - zmin) / zspan * 65535))))
        yy = max(0, min(65535, int(round(32768 + h * 256))))
        out.append(struct.pack("<HHHH", int(math.floor(x * 32 + 1e-4)), yy, int(math.floor(z * 32 + 1e-4)), u) + bytes(
            [enc(w[3]), enc(w[4]), enc(w[5]), v & 255, enc(w[6]), enc(w[7]), enc(w[8]), v >> 8]))
    return b"".join(out)


def _mesh_cell(c, t):
    """one node, aligned: transform every vertex, reverse the winding when mirrored"""
    raw = _read_vertices(c.first("Vertices").value)
    if raw:
        box = _node_box(raw)
        c.first("Vertices").value = _pack_vertices([_vertex_world(v, t, box) for v in raw])
        if t.mirror:
            idx = F.unpack(c.first("Indices"), "h")
            for j in range(0, len(idx), 3):
                idx[j + 1], idx[j + 2] = idx[j + 2], idx[j + 1]
            F.pack(c.first("Indices"), "h", idx)
    return c


def _clip_cell(tris, x0, ns, used_bits):
    """node built from the triangles of a whole node row, clipped to [x0, x0 + ns]"""
    x1 = x0 + ns
    verts, index, out = {}, [], []

    def lerp(a, b, f):
        return [a[i] + (b[i] - a[i]) * f for i in range(9)]

    def clip(poly, edge, keep_ge):
        res = []
        for i in range(len(poly)):
            a, b = poly[i], poly[(i + 1) % len(poly)]
            ina = a[0] >= edge if keep_ge else a[0] <= edge
            inb = b[0] >= edge if keep_ge else b[0] <= edge
            if ina:
                res.append(a)
            if ina != inb:
                p = lerp(a, b, (edge - a[0]) / (b[0] - a[0]))
                p[0] = edge
                res.append(p)
        return res
    for tri in tris:
        xs = [p[0] for p in tri]
        if max(xs) <= x0 or min(xs) >= x1:
            continue
        poly = clip(clip(list(tri), x0, True), x1, False)
        if len(poly) < 3:
            continue
        ids = []
        for p in poly:
            key = tuple(round(c, 5) for c in p[:3])
            if key not in verts:
                verts[key] = len(out)
                out.append(p)
            ids.append(verts[key])
        for j in range(1, len(ids) - 1):
            if len({ids[0], ids[j], ids[j + 1]}) == 3:
                index += [ids[0], ids[j], ids[j + 1]]
    assert len(out) < 32768
    return F.Node(F.NONE, [F.attrib("Indices", struct.pack("<%dh" % len(index), *index)),
                           F.attrib("Vertices", _pack_vertices(out)),
                           F.attrib("UsedMaterialBits", struct.pack("<i", used_bits if out else 0)),
                           F.Node("GroundObjects", [])])


# --- height pages (.ctt) -----------------------------------------------------------------------
def _ctt_read(path):
    raw = open(path, "rb").read()
    assert raw[:4] == b"_CTT"
    data = zlib.decompress(raw[8:])
    assert len(data) == struct.unpack_from("<I", raw, 4)[0]
    return F.read(data)


def _ctt_write(path, doc):
    data = F.write(doc)
    write_file(path, b"_CTT" + struct.pack("<I", len(data)) + zlib.compress(data, 9))      # rebuilt pages: 162 MB at level 1


def _ctt_arrays(doc):
    """[(node, width, item size, stride in texels)] of one page: Downsampled + the deltas"""
    hm = doc.first("HeightMap")
    out = [(hm.path("Downsampled/map"), F.scalar(hm.path("Downsampled/width"), "i"), 2)]
    for d in hm.first("Deltas").children:
        if d.is_tag:
            out.append((d.path("Data/map"), F.scalar(d.path("Data/width"), "i"), 1))
    return [(node, w, item, 528 // w) for node, w, item in out]


# How the game builds a height page and draws the ground - from the user's island editor (D:/anno_data/island-editor,
# server/ctt.js, which took it from the game's shaders terrain_compress.fx / terrain.fxh) and checked against vanilla:
#   - a page is a pyramid: Downsampled 66 x 66 (level 3), then the deltas 132 / 264 / 528 (levels 2 / 1 / 0; 8 / 7 / 6
#     bits, ScaleFactor 512 / 1024 / 2048). Level k = upsample(level k + 1) + (q - 2^(bits-1)) * 65535 /
#     (ScaleFactor * 2^(bits-1)), one step ~ 1/256 unit; upsample = Catmull-Rom 2x sampled at x * 0.5 - 0.25,
#     mirrored once at the edges
#   - texel s of level k lies at fine texel 2^k s + (2^k - 1) / 2; fine texel t at world page origin + (t - 8) texels
#   - the ground is drawn at lo + clamp(page - lo, -1, +1), lo = the CoarseHeightMap read bilinearly; buildings,
#     objects and the terrain's shadows go by lo
# So the arrays of a page can NOT be mirrored one by one around their own ends (s -> w - s, as until 2026-12-17): the
# levels then land 1 / 3 / 7 fine texels off each other, and the ground the game builds lies shifted by 7 texels
# (0.22 units on level 0) against lo - on every slope centimetres to decimetres above or below the surface the
# shadows use: blotchy shadows all over the ground of every mirrored island up close (user, 2026-12-17; vanilla
# moderate_s_02 stretched and mirrored that way: 9 cm off on average, 80 cm at the 99th percentile).
# What works: turning EVERY level around the page's middle (s -> w - 1 - s) mirrors the whole pyramid at once - a
# valid page that shows the vanilla ground exactly, only one fine texel beside the true mirror (x -> S - x). The
# pages are assembled that way from the vanilla pages (a mirrored page can lie across two vanilla ones), then the
# small rest - that one texel, and the copy's own lo (stretched, carved), with page - lo kept as in vanilla, the rule
# the island editor keeps - is added the way the island editor patches pages (applyDelta).
_UPSAMPLE = {}


def _catmull_rom(x):
    x = abs(x)
    if x <= 1:
        return 1.5 * x ** 3 - 2.5 * x * x + 1
    if x < 2:
        return -0.5 * x ** 3 + 2.5 * x * x - 4 * x + 2
    return 0.0


def _upsample(f):
    """the game's 2x upsample of a square n x n field"""
    import numpy as np
    n = f.shape[0]
    if n not in _UPSAMPLE:
        U = np.zeros((2 * n, n))
        for x in range(2 * n):
            c = x * 0.5 - 0.25
            taps = []
            for i in range(int(math.floor(c)) - 1, int(math.floor(c)) + 3):
                m = abs(i)                                 # mirrored once around 0 ...
                if m >= n:
                    m = 2 * (n - 1) - m                    # ... and around n - 1
                taps.append((m, _catmull_rom(i - c)))
            total = sum(w for _, w in taps)
            for m, w in taps:
                U[x, m] += w / total
        _UPSAMPLE[n] = U
    U = _UPSAMPLE[n]
    return U @ f @ U.T


def _lerp(pos, n):
    """matrix that reads n samples linearly at the (fractional) positions pos"""
    import numpy as np
    pos = np.clip(np.asarray(pos, dtype=float), 0, n - 1)
    i0 = np.minimum(np.floor(pos).astype(int), n - 2)
    W = np.zeros((len(pos), n))
    W[np.arange(len(pos)), i0] = 1 - (pos - i0)
    W[np.arange(len(pos)), i0 + 1] += pos - i0
    return W


def _page_levels(doc):
    """[(map node, width, bits, height of one step)] of a page from the finest level (528) to the Downsampled base
    (66, 16-bit values, bits None)"""
    hm = doc.first("HeightMap")
    levels = []
    for d in hm.first("Deltas").children:
        if d.is_tag:
            bits = F.scalar(d.first("QuantBits"), "i") if d.first("QuantBits") is not None else 8
            levels.append((d.path("Data/map"), F.scalar(d.path("Data/width"), "i"), bits,
                           65535.0 / (F.scalar(d.first("ScaleFactor"), "f") * (1 << (bits - 1)))))
    levels.sort(key=lambda lv: -lv[1])
    ds = hm.first("Downsampled")
    return levels + [(ds.first("map"), F.scalar(ds.first("width"), "i"), None, 1.0)]


def _page_get(doc):
    """the values of every level, finest first (numpy, float)"""
    import numpy as np
    out = []
    for node, n, bits, step in _page_levels(doc):
        if bits is None:
            out.append(np.array(F.unpack(node, "H"), dtype=float).reshape(n, n))
        else:
            out.append(np.frombuffer(node.value, dtype=np.uint8).astype(float).reshape(n, n))
    return out


def _page_set(doc, values):
    for (node, n, bits, step), v in zip(_page_levels(doc), values):
        if bits is None:
            F.pack(node, "H", [int(x) for x in v.ravel()])
        else:
            node.value = v.astype("uint8").tobytes()


def _synthesize(levels, values):
    """the finished 528 x 528 field (1/256 units + 32768) the game builds from the level values"""
    f = values[-1]
    for (node, n, bits, step), q in zip(reversed(levels[:-1]), reversed(values[:-1])):
        f = _upsample(f) + (q - (1 << (bits - 1))) * step
    return f


def page_decode(doc):
    """the finished height field of a page (528 x 528, rows along z, 1/256 units + 32768), as the game builds it"""
    return _synthesize(_page_levels(doc), _page_get(doc))


def _page_patch(levels, values, change, passes=6):
    """add the change field (528 x 528, 1/256 units) to a page so that the field it builds moves by it - the island
    editor's applyDelta (server/ctt.js): synthesis is linear, so the base takes the change at its own texels and every
    finer level corrects what the upsampled coarser ones got wrong; where a level's range runs out, the shortfall is
    put back into the base and the levels are done again. Returns (new values, largest miss, clipped values)."""
    import numpy as np
    K = len(levels) - 1
    n0 = change.shape[0]
    want = []
    for k in range(K + 1):
        W = _lerp((1 << k) * np.arange(n0 >> k) + ((1 << k) - 1) / 2.0, n0)
        want.append(change if k == 0 else W @ change @ W.T)
    base0 = values[K]
    nb = base0.shape[0]
    block = n0 // nb
    bias = np.zeros_like(base0)
    for p in range(passes):
        target = want[K] + bias
        base = np.where(target != 0, np.clip(np.round(base0 + target), 0, 65535), base0)
        done = base - base0
        new = [None] * K + [base]
        clipped = 0
        for k in range(K - 1, -1, -1):
            node, n, bits, step = levels[k]
            pred = _upsample(done)
            e = np.round((want[k] - pred) / step)
            q = np.clip(values[k] + e, 0, (1 << bits) - 1)
            clipped += int(np.count_nonzero(q != values[k] + e))
            new[k] = q
            done = pred + (q - values[k]) * step
        miss = want[0] - done
        worst = float(np.abs(miss).max())
        if not clipped or worst <= 0.75 or p == passes - 1:
            break
        # the largest miss under each base texel (not the mean: the misses are a few saturated texels)
        m = miss.reshape(nb, block, nb, block).transpose(0, 2, 1, 3).reshape(nb, nb, block * block)
        bias += np.take_along_axis(m, np.abs(m).argmax(axis=2)[..., None], 2)[..., 0] * 0.5
    return new, worst, clipped


def rebuild_height_pages(isl, source, coarse_src, mirror, log=None, detail=None):
    """every height page the copy has (rd3d AllNormalMapLevels flags), built again from the vanilla island's pages
    (`source` = its _gamedata/<name> folder, `coarse_src` = its CoarseHeightMap as (width, values)): the vanilla
    ground at the vertex each texel shows (x -> S - x when mirrored) with the vanilla page - lo, on the copy's lo; where
    vanilla has no page the game draws lo alone there, and so does the copy. The copy's CoarseHeightMap must be final
    (mirrored, stretched, carved). detail(xs, zs, page - lo) -> page - lo: what the copy draws on top of its own lo (rows
    zs, columns xs, world units of the copy), for ground that has nothing to do with the vanilla one any more."""
    import numpy as np
    S = isl.S
    ter = isl.rd3d.first("Terrain")
    cm = ter.first("CoarseHeightMap")
    W = F.scalar(cm.first("width"), "i")
    lo_dst = np.array(F.unpack(cm.first("map"), "h"), dtype=float).reshape(-1, W)
    lo_src = np.array(coarse_src[1], dtype=float).reshape(-1, coarse_src[0])

    def lo(grid, xs, zs):                                  # bilinear lo (1/256 units): rows zs, columns xs (world)
        per = (grid.shape[1] - 1) / float(S)
        return _lerp(zs * per, grid.shape[0]) @ grid @ _lerp(xs * per, grid.shape[1]).T
    pages = worst = clipped = 0
    for li, fl in enumerate(ter.path("AllNormalMapLevels/Levels").children):
        ts = 2.0 ** li / 32                                # world units per texel
        St = int(round(S / ts))
        P = F.scalar(fl.path("Flags/width"), "i")
        fmap = fl.path("Flags/map").value
        cache = {}

        def vanilla(A, B):
            """(level values, finished field) of a vanilla page, None where it has none"""
            if (A, B) not in cache:
                path = os.path.join(source, "normalmaps", str(li), "%dx%d.ctt" % (A, B))
                if A < 0 or B < 0 or not os.path.exists(path):
                    cache[(A, B)] = None
                else:
                    doc = _ctt_read(path)
                    cache[(A, B)] = (_page_get(doc), page_decode(doc))
            return cache[(A, B)]
        for b in range(P):
            for key in [k for k in cache if k[1] < b - 1]:
                del cache[key]
            for a in range(P):
                if not fmap[b * P + a]:
                    continue
                path = os.path.join(isl.game, "normalmaps", str(li), "%dx%d.ctt" % (a, b))
                doc = _ctt_read(path)
                levels = _page_levels(doc)
                # 1. the vanilla levels turned around the page's middle, texel by texel from the vanilla page that
                #    holds the vertex (inside first, else in its border; none: the copy's lo, no detail)
                values = []
                for k, (node, n, bits, step) in enumerate(levels):
                    c = (1 << k)
                    s = np.arange(n)
                    v = np.full((n, n), np.nan)
                    for dz, dx in ((0, 0), (0, -8), (0, 8), (-8, 0), (8, 0), (-8, -8), (-8, 8), (8, -8), (8, 8)):
                        # vertex at the texel's middle: page origin + 2^k s + (2^k - 1) / 2 - 8
                        gx = a * 512 + c * s + (c - 1) / 2.0 - 8
                        gz = b * 512 + c * s + (c - 1) / 2.0 - 8
                        sx = (St - 1 - gx) if mirror else gx
                        pa = np.floor_divide(np.round(sx).astype(int) + dx, 512)
                        pb = np.floor_divide(np.round(gz).astype(int) + dz, 512)
                        for B in np.unique(pb):
                            rows = np.nonzero(pb == B)[0]
                            for A in np.unique(pa):
                                cols = np.nonzero(pa == A)[0]
                                src = vanilla(int(A), int(B))
                                if src is None:
                                    continue
                                # source texel of level k: 2^k t + (2^k - 1) / 2 = sx - A * 512 + 8
                                tx = np.round((sx[cols] - A * 512 + 8 - (c - 1) / 2.0) / c).astype(int)
                                tz = np.round((gz[rows] - B * 512 + 8 - (c - 1) / 2.0) / c).astype(int)
                                okx, okz = (tx >= 0) & (tx < n), (tz >= 0) & (tz < n)
                                block = np.ix_(rows[okz], cols[okx])
                                free = np.isnan(v[block])
                                v[block] = np.where(free, src[0][k][np.ix_(tz[okz], tx[okx])], v[block])
                    if bits is None:                       # no vanilla page: the copy's lo
                        gx = a * 512 + c * s + (c - 1) / 2.0 - 8
                        v = np.where(np.isnan(v), np.clip(np.round(32768 + lo(lo_dst, gx * ts, (b * 512 + c * s + (c - 1) / 2.0 - 8) * ts)), 0, 65535), v)
                    else:
                        v = np.where(np.isnan(v), 1 << (bits - 1), v)
                    values.append(v)
                # 2. what the page must show: the vanilla page - lo at the vertex each texel shows, on the copy's lo
                g = np.arange(528) - 8
                gx, gz = a * 512 + g, b * 512 + g
                sx = (St - gx) if mirror else gx
                page = np.full((528, 528), np.nan)
                for dz, dx in ((0, 0), (0, -8), (0, 8), (-8, 0), (8, 0), (-8, -8), (-8, 8), (8, -8), (8, 8)):
                    pa, pb = np.floor_divide(sx + dx, 512), np.floor_divide(gz + dz, 512)
                    for B in np.unique(pb):
                        rows = np.nonzero(pb == B)[0]
                        for A in np.unique(pa):
                            cols = np.nonzero(pa == A)[0]
                            src = vanilla(int(A), int(B))
                            if src is None:
                                continue
                            block = np.ix_(rows, cols)
                            free = np.isnan(page[block])
                            if free.any():
                                page[block] = np.where(free, src[1][np.ix_(gz[rows] - B * 512 + 8, sx[cols] - A * 512 + 8)], page[block])
                hi = np.where(np.isnan(page), 0.0, page - 32768 - lo(lo_src, sx * ts, gz * ts))
                if detail is not None:
                    hi = detail(gx * ts, gz * ts, hi)
                want = 32768 + lo(lo_dst, gx * ts, gz * ts) + hi
                # 3. add the rest
                new, miss, clip = _page_patch(levels, values, want - _synthesize(levels, values))
                _page_set(doc, new)
                _ctt_write(path, doc)
                pages += 1
                worst = max(worst, miss)
                clipped += clip
    if log is not None:
        log.append("%d height pages rebuilt (largest miss %.1f / 256 units, %d values clipped)" % (pages, worst, clipped))
    return pages, worst, clipped


def _height_pages(isl, t, source, log, detail=None):
    """which pages the copy has - vanilla's, mirrored; on a level whose pages do not fit the island exactly, where a
    mirrored page lies across two vanilla ones, every page - and their heights (rebuild_height_pages)"""
    ter = isl.rd3d.first("Terrain")
    flags = ter.path("AllNormalMapLevels/Levels").children
    root = os.path.join(isl.game, "normalmaps")
    for li, fl in enumerate(flags):
        folder = os.path.join(root, str(li))
        St = int(round(t.S * 32 / 2 ** li))
        P = F.scalar(fl.path("Flags/width"), "i")
        assert P == (St + 511) // 512, "unexpected page count"
        fmap = fl.path("Flags/map").value
        have = set()
        for a in range(P):
            for b in range(P):
                path = os.path.join(folder, "%dx%d.ctt" % (a, b))
                assert os.path.exists(path) == bool(fmap[b * P + a]), "%s: page flags do not match the files (%s)" % (isl.name, path)
                if fmap[b * P + a]:
                    have.add((a, b))
        if not have:
            continue
        if not t.mirror:
            new = have
        elif St % 512 == 0:
            new = {(P - 1 - a, b) for a, b in have}
        else:
            new = {(a, b) for a in range(P) for b in range(P)}
        template = F.write(_ctt_read(os.path.join(folder, "%dx%d.ctt" % next(iter(have)))))
        for a, b in have:
            os.remove(os.path.join(folder, "%dx%d.ctt" % (a, b)))
        flag = bytearray(P * P)
        for a, b in new:
            _ctt_write(os.path.join(folder, "%dx%d.ctt" % (a, b)), F.read(template))    # heights follow below
            flag[b * P + a] = 1
        fl.path("Flags/map").value = bytes(flag)
    rebuild_height_pages(isl, source, isl.coarse0, t.mirror, log, detail)


# --- tint pages (.dds) ---------------------------------------------------------------------------
def _tint_pages(isl, t, log):
    if not t.mirror:
        return
    ter = isl.rd3d.first("Terrain")
    flags = ter.path("TintMapLevels/Levels").children
    root = os.path.join(isl.game, "tintmaps")
    written = 0
    for li, fl in enumerate(flags):
        folder = os.path.join(root, str(li))
        Wt = int(round(t.S * 32 / 2 ** li))
        P = F.scalar(fl.path("Flags/width"), "i")
        assert P == (Wt + 511) // 512
        fmap = fl.path("Flags/map").value
        pages = {}
        for a in range(P):
            for b in range(P):
                path = os.path.join(folder, "%dx%d.dds" % (a, b))
                # a flagged page must exist; an unflagged file is a vanilla leftover the game never loads (colony01_d_19
                # 0/2x5.dds) - it is dropped below with the other old pages
                assert os.path.exists(path) or not fmap[b * P + a], "%s: tint page %s is flagged but missing" % (isl.name, path)
                if fmap[b * P + a]:
                    d = open(path, "rb").read()
                    assert len(d) == 128 + 128 * 128 * 8 and d[84:88] == b"DXT1", "unexpected tint page %s" % path
                    pages[(a, b)] = d
        new = {}
        if Wt % 512 == 0:
            for (a, b), d in pages.items():
                new[(P - 1 - a, b)] = d[:128] + mirror_blocks(d[128:], 128, 128, 8, flip_bc1)
        else:
            assert len(pages) == P * P, "%s: tint level %d is not aligned and pages are missing" % (isl.name, li)
            Bw = Wt // 4
            for b in range(P):
                body = [bytearray(pages[(a, b)][128:]) for a in range(P)]
                out = [bytearray(len(x)) for x in body]
                for r in range(128):
                    row = b"".join(bytes(body[a][r * 1024:(r + 1) * 1024]) for a in range(P))
                    blocks = [row[i * 8:(i + 1) * 8] for i in range(P * 128)]
                    nb = [flip_bc1(blocks[Bw - 1 - i]) if i < Bw else blocks[i] for i in range(P * 128)]
                    for a in range(P):
                        out[a][r * 1024:(r + 1) * 1024] = b"".join(nb[a * 128:(a + 1) * 128])
                for a in range(P):
                    new[(a, b)] = pages[(a, b)][:128] + bytes(out[a])
        for a in range(P):
            for b in range(P):
                path = os.path.join(folder, "%dx%d.dds" % (a, b))
                if os.path.exists(path):
                    os.remove(path)
        flag = bytearray(P * P)
        for (a, b), d in new.items():
            write_file(os.path.join(folder, "%dx%d.dds" % (a, b)), d)
            flag[b * P + a] = 1
            written += 1
        fl.path("Flags/map").value = bytes(flag)
    if log is not None:
        log.append("%d tint pages" % written)


def _replace(src, dst):
    """replace dst with src; retries for a moment when another program (preview, indexer) holds dst open"""
    import time
    for attempt in range(20):
        try:
            os.replace(src, dst)
            return
        except OSError:
            if attempt == 19:
                raise
            time.sleep(0.5)


# --- minimap images ------------------------------------------------------------------------------
DXGI = {71: "BC1_UNORM", 72: "BC1_UNORM_SRGB", 77: "BC3_UNORM", 78: "BC3_UNORM_SRGB", 98: "BC7_UNORM", 99: "BC7_UNORM_SRGB",
        28: "R8G8B8A8_UNORM", 29: "R8G8B8A8_UNORM_SRGB"}


def _images(isl, texconv, log):
    assert texconv and os.path.isfile(texconv), "texconv.exe not found (needed to mirror the island images)"
    tmp = tempfile.mkdtemp(prefix="pic_img_")
    try:
        done = 0
        for f in sorted(os.listdir(isl.game)):
            path = os.path.join(isl.game, f)
            if not os.path.isfile(path):
                continue
            ext = os.path.splitext(f)[1].lower()
            args = [texconv, "-hflip", "-y", "-nologo", "-o", tmp]
            if ext == ".png":
                args += ["-ft", "png"]
            elif ext == ".dds":
                hdr = open(path, "rb").read(148)
                fmt = struct.unpack_from("<I", hdr, 128)[0] if hdr[84:88] == b"DX10" else None
                assert fmt in DXGI, "%s: unknown image format" % path
                args += ["-f", DXGI[fmt], "-m", str(struct.unpack_from("<I", hdr, 28)[0] or 1)]
            else:
                continue
            r = subprocess.run(args + [path], capture_output=True, text=True)
            out = os.path.join(tmp, f)
            if r.returncode != 0 or not os.path.exists(out):
                raise SystemExit("texconv failed on %s:\n%s" % (path, r.stdout + r.stderr))
            _replace(out, path)
            done += 1
        if log is not None:
            log.append("%d images" % done)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
