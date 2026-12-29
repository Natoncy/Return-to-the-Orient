"""Orient skin for Karim's island (vanilla Kidusi Anitoni, colony02_storyisland_01) in the Orient session.

python build.py "<mod root>" <vanilla assets dir> [--notex]

  vanilla assets dir: one <guid>.xml per vanilla asset placed on the island (cut out of assets.xml).

Writes
  data/graphics/buildings/orient/kidusi/                recoloured maps + copies of the cfg/ifo/bfg/fc that use them
  assets_includes/buildings/assets_kidusi_orient.xml    VisualObject copies (variation order = vanilla order)
  out/island_map.json     old guid -> {new, scale, delete} for patch_island.py
  out/guidmap.json        guid -> cfg list for island.js (preview)
Meshes, normals and props stay vanilla. ONLY=<regex> rebuilds only the matching local maps.
"""
import math, os, re, struct, sys, json, subprocess, shutil, tempfile, hashlib
import numpy as np
from PIL import Image
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths, pond

MOD = sys.argv[1]
VA = sys.argv[2]
NOTEX = '--notex' in sys.argv
VAN = 'D:/anno_data/1800'
DST = 'data/graphics/buildings/orient/kidusi'
HERE = os.path.dirname(os.path.abspath(__file__))
OUTD = os.path.join(HERE, 'out')
os.makedirs(OUTD, exist_ok=True)
os.makedirs(os.path.join(MOD, DST, 'maps'), exist_ok=True)
TMP = tempfile.mkdtemp(prefix='kidusi_')
ONLY = re.compile(os.environ['ONLY']) if os.environ.get('ONLY') else None

# ------------------------------------------------------------------ colour helpers
def rgb2lab(rgb):
    c = rgb.astype(np.float32) / 255
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    M = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750], [0.0193339, 0.1191920, 0.9503041]], np.float32)
    xyz = c @ M.T / np.array([0.95047, 1.0, 1.08883], np.float32)
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)

def lab2rgb(lab):
    fy = (lab[..., 0] + 16) / 116
    fx = fy + lab[..., 1] / 500
    fz = fy - lab[..., 2] / 200
    f = np.stack([fx, fy, fz], -1)
    xyz = np.where(f > 0.206893, f ** 3, (f - 16 / 116) / 7.787) * np.array([0.95047, 1.0, 1.08883], np.float32)
    M = np.array([[3.2404542, -1.5371385, -0.4985314], [-0.9692660, 1.8760108, 0.0415560], [0.0556434, -0.2040259, 1.0572252]], np.float32)
    c = np.clip(xyz @ M.T, 0, 1)
    c = np.where(c > 0.0031308, 1.055 * c ** (1 / 2.4) - 0.055, 12.92 * c)
    return np.clip(np.rint(c * 255), 0, 255).astype(np.uint8)

def ss(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)

def warm(lab, strength=1.0):
    """No teal: cool hues (green, teal, blue, violet) are turned to terracotta / ochre. Greys and warm colours stay."""
    L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
    ch = np.hypot(a, b)
    h = np.degrees(np.arctan2(b, a)) % 360
    cool = ss(120, 150, h) * (1 - ss(330, 350, h)) * ss(6, 12, ch) * strength
    # green..teal -> ochre (hue 75), blue..violet -> terracotta (hue 40)
    nh = np.radians(np.where(h < 215, 75.0, 40.0))
    nc = ch * 0.9
    out = lab.copy()
    out[..., 1] = a * (1 - cool) + nc * np.cos(nh) * cool
    out[..., 2] = b * (1 - cool) + nc * np.sin(nh) * cool
    return out

def stone(dL, ta, tb, k=0.9, keep=(9, 17), kc=0.55):
    """Grey-brown Enbesa stone -> warm Orient sandstone / cream. The texture's own median is the reference; pixels
    whose colour is far from it (doors, metal, paint) keep theirs, then cool paint is warmed."""
    def f(rgb, alpha):
        lab = rgb2lab(rgb)
        m = (alpha > 8) & (lab[..., 0] > 12)
        Lm, am, bm = [float(np.median(lab[..., i][m])) for i in range(3)]
        d = np.hypot(lab[..., 1] - am, lab[..., 2] - bm)
        w = (1 - ss(keep[0], keep[1], d))[..., None]
        new = np.stack([Lm + dL + (lab[..., 0] - Lm) * k, ta + (lab[..., 1] - am) * kc, tb + (lab[..., 2] - bm) * kc], -1)
        lab = warm(new * w + lab * (1 - w))
        print('     median Lab %.0f %.1f %.1f -> %.0f %.1f %.1f' % (Lm, am, bm, Lm + dL, ta, tb))
        return lab2rgb(lab)
    return f

def enbesa(rgb, alpha):
    """Enbesa house paint -> Orient plaster: saturated orange / red-brown paint becomes sandstone, white plaster
    turns cream. Thatch, wood and the straw-yellow lines keep their colour (lower chroma or yellower hue)."""
    lab = rgb2lab(rgb)
    L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
    ch = np.hypot(a, b)
    h = np.degrees(np.arctan2(b, a)) % 360
    paint = (ss(38, 50, ch) * (1 - ss(66, 76, h)) * ss(5, 15, h))[..., None]
    sand = np.stack([58 + (L - 48) * 0.45, 5 + a * 0.06, 21 + b * 0.04], -1)
    lab = sand * paint + lab * (1 - paint)
    white = (ss(58, 70, L) * (1 - ss(8, 14, ch)) * (1 - paint[..., 0]))[..., None]
    cream = np.stack([L * 0.97 + 1, a + 2, b + 9], -1)
    lab = cream * white + lab * (1 - white)
    return lab2rgb(warm(lab))

def warm_only(rgb, alpha):
    return lab2rgb(warm(rgb2lab(rgb)))

F = 'dlc06/graphics/buildings/storytelling/fortress/maps/'
T = 'dlc06/graphics/buildings/storytelling/temple/maps/'
C = 'dlc06/graphics/buildings/public/cultural_01/cultural_01_module_01/maps/'
P3 = 'graphics/buildings/3rd_party/3rd_party_03/maps/'
# vanilla map (under data/, no extension) -> (local map, recolour); '@' = existing map of the mod
MAPS = {
    T + 'cultural_01_module_01_diff': ('kid_temple_diff', stone(9, 4, 22, keep=(12, 22))),
    C + 'cultural_01_module_01_diff': ('kid_temple_diff', None),        # same picture, second path
    T + 'templekit_ground_tileable_01_diff': ('kid_temple_ground_diff', stone(8, 4, 21)),
    C + 'statues_diff': ('kid_statues_diff', stone(9, 4, 21)),
    F + '3rd_party_03_module_01_dif': ('kid_module_diff', stone(9, 4, 23)),
    F + '3rd_party_03_module_01_top_02_dif': ('kid_top_02_diff', stone(8, 4, 22)),
    F + '3rd_party_03_stone_building_01_dif': ('kid_stone_building_diff', stone(9, 4, 23)),
    F + '3rd_party_07_prison_diff': ('kid_house_diff', stone(12, 3.5, 24)),
    P3 + '3rd_party_03_module_01_dif': ('kid_module_ow_diff', stone(16, 4, 23)),
    P3 + '3rd_party_03_module_01_top_dif': ('kid_top_ow_diff', stone(16, 4, 22)),
    'dlc06/graphics/buildings/residence/residence_colony02_tier01/maps/residence_colony02_01_diff': ('kid_hut_diff', enbesa),
    'graphics/buildings/public/logistic_01/maps/sunshades_diff_v2': ('kid_sunshades_v2_diff', warm_only),
    'graphics/buildings/public/logistic_01/maps/sunshades_diff': ('kid_sunshades_diff', warm_only),
    # quay ramp / stairs stone like Kahina's Orient harbour
    'graphics/buildings/3rd_party/quay_system_02/maps/quay_system_02_02_diff': ('@data/graphics/buildings/orient/kahina/maps/kahina_quay_stone_diff', None),
}
# fall-back colours for dyed cloth (cDiffuseColor) that is blue / teal / violet in vanilla
WARM_DYES = [(0.84, 0.42, 0.30), (0.90, 0.72, 0.42), (0.72, 0.27, 0.24), (0.93, 0.87, 0.74), (0.80, 0.55, 0.32)]

# ------------------------------------------------------------------ textures
def texconv(args):
    subprocess.run(['C:/tools/texconv.exe', '-nologo', '-y'] + args, check=True, stdout=subprocess.DEVNULL)

def build_maps():
    for src, (dst, fn) in MAPS.items():
        if fn is None or dst.startswith('@'):
            continue
        if ONLY and not ONLY.search(dst):
            continue
        dds = os.path.join(VAN, 'data', src + '_0.dds')
        texconv(['-ft', 'png', '-f', 'R8G8B8A8_UNORM', '-o', TMP, dds])
        im = Image.open(os.path.join(TMP, os.path.basename(src) + '_0.png')).convert('RGBA')
        arr = np.array(im)
        print('map', dst, im.size)
        arr[..., :3] = fn(arr[..., :3], arr[..., 3])
        im = Image.fromarray(arr, 'RGBA')
        mapdir = os.path.join(MOD, DST, 'maps')
        for k in range(5):
            if k:
                im = im.resize((max(1, im.width // 2), max(1, im.height // 2)), Image.BOX)
            p = os.path.join(TMP, '%s_%d.png' % (dst, k))
            im.save(p)
            texconv(['-sepalpha', '-f', 'BC7_UNORM', '-m', '1', '-o', mapdir, p])

# ------------------------------------------------------------------ cfg copies
def norm(p):
    return p.replace('\\', '/').lower().lstrip('/')

MAPKEY = {('data/' + k): v[0] for k, v in MAPS.items()}
converted = {}   # (cfg rel (norm), rigid) -> local rel or None (nothing to change)
sources = {}     # local base name -> vanilla rel

def is_cool(r, g, b):
    lab = rgb2lab(np.array([[[r * 255, g * 255, b * 255]]], np.float32).astype(np.uint8))[0, 0]
    ch = float(np.hypot(lab[1], lab[2]))
    h = float(np.degrees(np.arctan2(lab[2], lab[1])) % 360)
    return ch > 9 and 125 < h < 340

# vegetation of the Enbesa ground that the Orient islands do not have (same rule as reskin_terrain.py)
NO_PLANTS = re.compile(r'data[\\/]dlc06[\\/]graphics[\\/]props[\\/]terrain_props[\\/](?:trees[\\/][^<]*|grass[\\/][^<]*|bushes[\\/](?:bushes_dry[\\/][^<]*|bushes_dead[\\/]bush_dead_01_02))\.prp', re.I)
EMPTY = 'data\\graphics\\props\\orient\\empty\\empty.prp'
# the ground over the excavation: a terrain prop with its own textures (Enbesa mud) -> the sand of the Orient islands
def clip_rdm(d, ymin):
    """keep the part of a static single-mesh .rdm (P4h_N4b_G4b_B4b_T2h) above y = ymin; crossing triangles are cut. The result
    has the old size, spare indices are degenerate: run rdm_compact/rebuild.js on it."""
    d = bytearray(d)
    u = lambda o: struct.unpack_from('<I', d, o)[0]
    meta = u(32)
    assert u(meta - 8) == 1
    vb, ib = u(meta + 12), u(meta + 16)
    n, size, ni = u(vb - 8), u(vb - 4), u(ib - 8)
    assert size == 24 and u(ib - 4) == 2
    raw = np.frombuffer(bytes(d[vb:vb + n * size]), np.uint8).reshape(n, size)
    pos = raw[:, :8].copy().view('<f2').astype(np.float64)
    vec = raw[:, 8:20].astype(np.float64)
    uv = raw[:, 20:24].copy().view('<f2').astype(np.float64)
    V = [np.concatenate([pos[i], vec[i], uv[i]]) for i in range(n)]
    idx = np.frombuffer(bytes(d[ib:ib + 2 * ni]), '<u2').reshape(-1, 3)
    out, cuts = [], {}
    def cut(a, b):
        k = (min(a, b), max(a, b))
        if k not in cuts:
            f = (ymin - V[k[0]][1]) / (V[k[1]][1] - V[k[0]][1])
            V.append(V[k[0]] * (1 - f) + V[k[1]] * f)
            cuts[k] = len(V) - 1
        return cuts[k]
    for t in idx:
        p = []
        for i in range(3):
            a, b = int(t[i]), int(t[(i + 1) % 3])
            if V[a][1] >= ymin:
                p.append(a)
            if (V[a][1] >= ymin) != (V[b][1] >= ymin):
                p.append(cut(a, b))
        out += [(p[0], p[i], p[i + 1]) for i in range(1, len(p) - 1)]
    keep = sorted({i for t in out for i in t})
    new = {o: i for i, o in enumerate(keep)}
    assert len(keep) <= n and len(out) * 3 <= ni, (len(keep), n, len(out) * 3, ni)
    for i, o in enumerate(keep):
        v = V[o]
        d[vb + i * size:vb + (i + 1) * size] = v[:4].astype('<f2').tobytes() + np.clip(np.rint(v[4:16]), 0, 255).astype(np.uint8).tobytes() + v[16:].astype('<f2').tobytes()
    flat = [new[i] for t in out for i in t]
    flat += [0] * (ni - len(flat))
    d[ib:ib + 2 * ni] = np.array(flat, '<u2').tobytes()
    P = np.array([V[o][:3] for o in keep])
    struct.pack_into('<6f', d, meta + 28, *P.min(0), *P.max(0))
    return bytes(d), P

ADAPT_TOO = re.compile(r'/(tent0\d|ambassador|nomad_house|market_stalls)/')
CANNON_PROP = re.compile(r'<Config><ConfigType>PROP</ConfigType>(?:(?!</Config>).)*?props.weapons.cannon[^<]*\.prp(?:(?!</Config>).)*?</Config>\s*', re.S | re.I)

def adapt_models(s):
    """ADJUST_TO_TERRAIN_HEIGHT 1 on every MODEL whose transform has no Y offset (adaption drops that Y); decals stay"""
    out, n = [], 0
    for part in re.split(r'(?=<Config><ConfigType>(?:MODEL|DECAL|FILE|PROP|CLOTH|PARTICLE|LIGHT)</ConfigType>)', s):
        if part.startswith('<Config><ConfigType>MODEL<'):
            y = re.search(r'<Position\.y>([^<]*)<', part)
            if not y or abs(float(y.group(1))) < 0.02:
                part, k = re.subn(r'<ADJUST_TO_TERRAIN_HEIGHT>0<', '<ADJUST_TO_TERRAIN_HEIGHT>1<', part)
                n += k
            elif '<ADJUST_TO_TERRAIN_HEIGHT>0<' in part:
                NOT_ADAPTED.append(re.search(r'<FileName>([^<]*)<', part).group(1))
        out.append(part)
    return ''.join(out), n

NOT_ADAPTED = []

def convert_cfg(rel, depth=0, rigid=False, adapt=False):
    """Copy a cfg (mod first, else vanilla) next to the local maps if it (or a nested cfg) uses one of MAPS, a cool
    dye or a cannon prop. rigid: also switch terrain adaption off (ADJUST_TO_TERRAIN_HEIGHT / AdaptTerrainHeight 0),
    for the mod's buildable models that stand on the fortress terraces here: adapted, they melt onto the slope
    under the platform. The baked meshes ([[terrain_bake]]) are correct without adaption too.
    Returns the local rel path, or None when the original file can stay."""
    key = norm(rel)
    mode = 'rigid' if rigid else 'adapt' if adapt else ''
    if (key, mode) in converted:
        return converted[(key, mode)]
    converted[(key, mode)] = None
    src = os.path.join(MOD, key)
    if not os.path.exists(src):
        src = os.path.join(VAN, key)
    if not os.path.exists(src):
        print('  !! missing cfg', rel)
        return None
    s = open(src, encoding='latin1').read()
    n = 0
    if rigid:
        s, k = re.subn(r'<(ADJUST_TO_TERRAIN_HEIGHT|AdaptTerrainHeight)>1</', r'<\1>0</', s)
        n += k
    if adapt:
        s, k = adapt_models(s)
        n += k
    s, k = CANNON_PROP.subn('', s)
    n += k
    s, k = NO_PLANTS.subn(lambda m: EMPTY, s)
    n += k
    def tex(m):
        nonlocal n
        p = norm(m.group(2))
        base = re.sub(r'\.(psd|png|dds|tga)$', '', p)
        if base in MAPKEY:
            n += 1
            loc = MAPKEY[base]
            loc = loc[1:] if loc.startswith('@') else DST + '/maps/' + loc
            return m.group(1) + loc + '.psd' + m.group(3)
        return m.group(0)
    s = re.sub(r'(<c(?:Model|Cloth)Diff(?:use)?Tex>)([^<]+)(</)', tex, s)
    # dyed cloth / paint: cool colours become warm ones (stable pick per file + colour)
    def dye(m):
        nonlocal n
        r, g, b = float(m.group(2)), float(m.group(4)), float(m.group(6))
        if not is_cool(r, g, b):
            return m.group(0)
        n += 1
        w = WARM_DYES[int(hashlib.md5((key + m.group(2) + m.group(6)).encode()).hexdigest(), 16) % len(WARM_DYES)]
        return '%s%f%s%f%s%f' % (m.group(1), w[0], m.group(3), w[1], m.group(5), w[2])
    s = re.sub(r'(<cDiffuseColor\.r>)([0-9.]+)(</cDiffuseColor\.r>\s*<cDiffuseColor\.g>)([0-9.]+)(</cDiffuseColor\.g>\s*<cDiffuseColor\.b>)([0-9.]+)', dye, s)
    def sub(m):
        nonlocal n
        if depth > 6:
            return m.group(0)
        loc = convert_cfg(m.group(2), depth + 1, rigid, adapt)
        if not loc:
            return m.group(0)
        n += 1
        return m.group(1) + loc.replace('/', '\\') + m.group(3)
    s = re.sub(r'(<FileName>)([^<]+\.cfg)(</FileName>)', sub, s, flags=re.I)
    if not n:
        return None
    base = os.path.basename(key)[:-4]
    if mode == 'rigid' and (key, 'adapt') not in converted and ADAPT_TOO.search(key):
        base += '_deck'                     # the same model exists adapted (on the ground) and rigid (on a deck)
    if base in sources and sources[base] != (key, mode):
        base = base + '_' + hashlib.md5((key + mode).encode()).hexdigest()[:4]
    sources[base] = (key, mode)
    out = DST + '/' + base + '.cfg'
    open(os.path.join(MOD, out), 'w', encoding='latin1', newline='').write(s)
    for ext in ('.ifo', '.bfg', '.fc'):
        f = src[:-4] + ext
        if os.path.exists(f):
            shutil.copyfile(f, os.path.join(MOD, DST, base + ext))
    converted[(key, mode)] = out
    return out

# ------------------------------------------------------------------ what happens to which vanilla object
def variations(guid):
    r = ET.parse(os.path.join(VA, '%d.xml' % guid)).getroot()
    return [e.text for e in r.findall('Values/Object/Variations/Item/Filename')]

I = '1404_import/buildings/'
G = lambda p: 'data/graphics/' + p
NOMAD = [G(I + 'residence/south/nomad_house/s_nomad_house_0%d.cfg' % i) for i in (1, 2, 3, 4)]
ENVOY = [G(I + 'residence/south/ambassador/s_ambassador_house_0%d.cfg' % i) for i in (1, 2, 3, 4)]
TENTS = [G('buildings/orient/tent0%d/s_tent0%d.cfg' % (i, i)) for i in (3, 4, 5)]
STALL = 'buildings/orient/market_stalls/'
# small new buildings, placed by extras.json (the index is the object's variation)
NEW_BUILDINGS = [
    G(I + 'public/south/bazaar/s_bazaar.cfg'),                      # 0
    G(STALL + 'market_stand_05/market_stand_05.cfg'),               # 1
    G(STALL + 'market_stand_06/market_stand_06.cfg'),               # 2
    G(STALL + 'market_stand_07/market_stand_07.cfg'),               # 3
    G(STALL + 'market_stand_08/market_stand_08.cfg'),               # 4
    G(STALL + 'n_market_stand01/n_market_stand01.cfg'),             # 5
    G(STALL + 'n_market_stand02/n_market_stand02.cfg'),             # 6
    G(STALL + 's_market_stand01/s_market_stand_01.cfg'),            # 7
    TENTS[0], TENTS[1], TENTS[2],                                   # 8 9 10
    G('buildings/orient/nomad_house_a/s_nomad_house_a_01.cfg'),     # 11
    G('buildings/orient/nomad_house_a/s_nomad_house_a_03.cfg'),     # 12
    # production buildings on the sites of the four stone houses with straw roofs
    G(I + 'factory/south/carpet_workshop/s_carpet_workshop.cfg'),   # 13
    G(I + 'factory/south/perfumery/s_perfumery.cfg'),               # 14
    G(I + 'factory/south/roast_house/s_roast_house.cfg'),           # 15
    G(I + 'factory/south/confectioner/s_confectioner.cfg'),         # 16
]

# the oasis on the filled excavation (oasis.py, oasis.json); the order is the variation number
FIELD = 'buildings/orient/%s_fields/%s_field_%02d.cfg'
OASIS = [
    G('buildings/orient/noria2/s_noria.cfg'),                                       # 0
    G(I + 'public/south/oriental_market_building/s_oriental_market_building_01.cfg'),   # 1 warehouse, golden dome
    G(I + 'public/south/oriental_market_building/s_oriental_market_building_03.cfg'),   # 2 warehouse, slate dome
    G(I + 'farm/south/date_grove/s_date_grove.cfg'),                                # 3
    G('buildings/orient/agriculture_orient_10/agriculture_orient_10.cfg'),          # 4 chickpeas
    G(I + 'farm/south/coffee_plantation/s_coffee_plantation.cfg'),                  # 5 pomegranates
    G('buildings/orient/agriculture_orient_11/agriculture_orient_11.cfg'),          # 6 aniseed
    *[G(FIELD % (a, b, i)) for a, b, n in (('date', 'date_fields', 6), ('chickpea', 'chickpea_fields', 9),
                                           ('pomegranate', 'pomegranate_field', 5), ('anise', 'anise_fields', 7)) for i in range(1, n + 1)],   # 7 13 22 27
]
CANALS = [G('buildings/orient/canal/irrigation_channel_%s.cfg' % c) for c in (
    'end_01', 'short_01', 'short_02', 'short_03', 'short_04', 'short_05', 'long_01_01', 'long_01_02', 'long_01_03', 'long_01_04',
    'curv_01', '3way_01', 'cross_01')] + ['data/dlc06/graphics/effects/street/irrigation_system_01/irrigation_water_plane_01.cfg']

def oasis_cfg(rel):
    """Copy that always looks watered and at work: a VisualObject has no canal state (condition 67108864: plants on the fields,
    pipe and water of the noria) and plays sequence 1000, which is the idle one of a building (3000 = working). Models adapt."""
    s = open(os.path.join(MOD, rel), encoding='latin1').read()
    s0, base = s, os.path.basename(rel)[:-4]
    if '_field' in base or base == 's_noria':
        s = s.replace('<Conditions>67108864<', '<Conditions>0<')
    if '<SequenceID>3000<' in s:
        s = s.replace('<SequenceID>1000<', '<SequenceID>@<').replace('<SequenceID>3000<', '<SequenceID>1000<').replace('<SequenceID>@<', '<SequenceID>3000<')
    s = adapt_models(s)[0]
    if s == s0:
        return rel
    out = '%s/oasis/%s.cfg' % (DST, base)
    os.makedirs(os.path.join(MOD, DST, 'oasis'), exist_ok=True)
    open(os.path.join(MOD, out), 'w', encoding='latin1', newline='').write(s)
    if os.path.exists(os.path.join(MOD, rel[:-4] + '.ifo')):
        shutil.copyfile(os.path.join(MOD, rel[:-4] + '.ifo'), os.path.join(MOD, out[:-4] + '.ifo'))
    return out

# vanilla guid -> (new guid, name, mode, payload)
#   reskin: same cfgs with local maps     replace: list of mod cfgs, fitted into the old footprint (fit.py)
#   extra: new asset, nothing replaced (placed by extras.json)      remap: other existing guid      delete
PLAN = [
    (120263, 1404008230, 'kidusi_temple_walls_orient', 'reskin', None),
    (120260, 1404008231, 'kidusi_temple_platforms_orient', 'reskin', None),
    (120259, 1404008232, 'kidusi_temple_pillars_orient', 'reskin', None),
    (120253, 1404008233, 'kidusi_temple_battlements_orient', 'reskin', None),
    (120255, 1404008234, 'kidusi_temple_stones_orient', 'reskin', None),
    (120257, 1404008235, 'kidusi_temple_fire_bowl_orient', 'reskin', None),
    (120261, 1404008236, 'kidusi_temple_stairs_orient', 'reskin', None),
    (122784, 1404008237, 'kidusi_temple_statue_orient', 'reskin', None),
    (120252, 1404008238, 'kidusi_temple_altars_orient', 'reskin', None),
    (119951, 1404008239, 'kidusi_stone_houses_orient', 'reskin', None),
    (120243, 1404008240, 'kidusi_platforms_orient', 'reskin', None),
    (119934, 1404008241, 'kidusi_doors_orient', 'reskin', None),
    (100726, 1404008242, 'kidusi_modules_orient', 'reskin', None),
    (101600, 1404008243, 'kidusi_cloth_hanging_orient', 'reskin', None),
    (100860, 1404008244, 'kidusi_market_tent_orient', 'reskin', None),
    # quest objects that stay, as plain scenery (VisualObject: always visible, no quest logic)
    (128283, 1404008254, 'karim_rock_temple', 'reskin', None),
    (123937, 1404008255, 'karim_eight_columns', 'reskin', None),
    (123792, 1404008256, 'karim_bazaar_gate', 'reskin', None),
    (128284, 1404008257, 'karim_rock_tomb', 'reskin', None),
    (128281, 1404008258, 'karim_pool', 'reskin', None),
    (128282, 1404008259, 'karim_ruins', 'reskin', None),
    (128348, 1404008260, 'karim_old_scriptorium', 'reskin', None),
    (128349, 1404008261, 'karim_old_statue', 'reskin', None),
    (128317, 1404008262, 'karim_well', 'reskin', None),
    (128100, 1404008266, 'karim_hibiscus_bags', 'reskin', None),
    (123938, 1404008267, 'karim_tunnel', 'reskin', None),
    (123939, 1404008268, 'karim_mountain_path', 'reskin', None),
    (128316, 1404008269, 'karim_table', 'reskin', None),
    # Enbesa huts -> small Orient houses and tents, the one stone house on the hill -> an envoy house
    # (whole nomad compounds would shrink to 0.3 in the hut footprints, so tents and single houses come first)
    (120297, 1404008290, 'karim_small_houses', 'replace', ENVOY + TENTS + [NOMAD[1], NOMAD[2], G(STALL + 'n_market_stand01/n_market_stand01.cfg')]),
    (128315, 1404008291, 'karim_envoy_houses', 'replace', ENVOY),
    (123380, 1404008296, 'karim_tents', 'replace', TENTS),
    (0, 1404008292, 'karim_new_buildings', 'extra', NEW_BUILDINGS),
    (0, 1404008293, 'karim_camels', 'extra', [G('units/orient/camel/camel.cfg')]),
    (0, 1404008270, 'karim_oasis', 'extra', None),                  # OASIS, see oasis.py
    (0, 1404008271, 'karim_oasis_canals', 'extra', None),           # CANALS
    (0, 1404008272, 'karim_paths', 'extra', None),                  # ground decals, paths.py
    (0, 1404008273, 'karim_pond_water', 'extra', None),             # pond.py
    (100689, 1404008913, None, 'remap', {}),
    # tombs (a bazaar stands there now), priests, European scholar, hidden quest props, quest way points
    *[(g, None, None, 'delete', None) for g in (
        123787, 123788, 123789, 123790, 123791, 123989, 123990, 123998, 124040, 128330,
        123408, 123775, 124938, 128289, 128293, 128296, 128297, 128303, 128304, 128305, 128306, 128307, 128310, 128314,
        128324, 128331, 128340, 128341, 128346, 128350, 128351, 128352, 128879, 129210, 131075,
        128370, 128371, 128372, 128373, 128374, 128375, 128376, 128377, 128378, 128379, 128380, 129092, 129093,
        131609, 131610, 131611, 131612, 131613,
        80072, 80097, 80098,     # murmur of the Enbesa priests, digging sounds
        # the library with its shelves and tables (the bazaar stands there now), the sand cover (real terrain now: ground.py)
        123793, 123794, 123795, 123796, 123797, 123798, 123799, 123800, 123801, 123802, 130661, 128878)],
]
def file_block(name, cfg, pos, scale, yaw=0.0):
    """a FILE entry; yaw in degrees about y"""
    q = math.radians(yaw) / 2
    return '''<Config><ConfigType>FILE</ConfigType>
<Transformer><Config><ConfigType>ORIENTATION_TRANSFORM</ConfigType>
<Conditions>0</Conditions>
<Position.x>%f</Position.x>
<Position.y>%f</Position.y>
<Position.z>%f</Position.z>
<Rotation.x>0.000000</Rotation.x>
<Rotation.y>%f</Rotation.y>
<Rotation.z>0.000000</Rotation.z>
<Rotation.w>%f</Rotation.w>
<Scale>%f</Scale>
</Config>
</Transformer>
<Name>%s</Name>
<FileName>%s</FileName>
<AdaptTerrainHeight>0</AdaptTerrainHeight>
</Config>
''' % (*pos, math.sin(q), math.cos(q), scale, name, cfg.replace('/', '\\'))

def rigid_part(rel, drop=('Decals',)):
    """rigid local copy of a mod model for a pier: no ground decal (it would be painted on the sea floor)"""
    loc = convert_cfg(rel, rigid=True)
    p = os.path.join(MOD, loc)
    c = open(p, encoding='latin1').read()
    for tag in drop:
        c = re.sub(r'<%s>.*?</%s>\s*' % (tag, tag), '', c, 0, re.S)
    open(p, 'w', encoding='latin1', newline='').write(c)
    return loc

def set_box(ifo, name, pos, ext, n=0):
    """position and extents of the n-th <name> block of an .ifo"""
    m = list(re.finditer(r'<%s>.*?</%s>' % (name, name), ifo, re.S))[n]
    b = m.group(0)
    for tag, v in (('Position', pos), ('Extents', ext)):
        if v:
            b = re.sub(r'(<%s>\s*<xf>)[^<]*(</xf>\s*<yf>)[^<]*(</yf>\s*<zf>)[^<]*' % tag, lambda k: '%s%g%s%g%s%g' % (k.group(1), v[0], k.group(2), v[1], k.group(3), v[2]), b, 1)
    return ifo[:m.start()] + b + ifo[m.end():]

def set_bounds(s, c, e):
    """bounding volumes in the .cfg (culling)"""
    r = math.sqrt(sum(x * x for x in e))
    for pre in ('', 'Mesh'):
        for a, i in (('x', 0), ('y', 1), ('z', 2)):
            s = re.sub(r'(<%sCenter\.%s>)[^<]*' % (pre, a), r'\g<1>%f' % c[i], s, 1)
            s = re.sub(r'(<%sExtent\.%s>)[^<]*' % (pre, a), r'\g<1>%f' % e[i], s, 1)
        s = re.sub(r'(<%sRadius>)[^<]*' % pre, r'\g<1>%f' % r, s, 1)
    return s

# The island is mirrored after everything else (mirror_island.py). Models are not mirrored, only turned, so the parts of the
# two cfgs built here are written the way they have to stand on the mirrored island: local z is negated against the
# unmirrored layout of extras.json.
KONTOR_POS, KONTOR_SCALE = (0.9, 1.07, 1.8), 1.0      # building centre on the 7.2 x 7.2 foundation (extras.json)
SHIP_POS = (6.7, 1.280707, 8.1)                       # where trading ships berth; the marker 100772 stands there too

def kontor():
    """Karim's harbour office: loading pier and hitbox of the vanilla kontor with the mod's 1404 caravanserai in its original
    size as the building. The vanilla kontor is a stack of loose models on a 2.3 x 3.3 pier head, so all of it is replaced."""
    src = os.path.join(VAN, 'data/dlc06/graphics/buildings/storytelling/temple/temple_kontor')
    s = open(src + '.cfg', encoding='latin1').read()
    s = re.sub(r'<Clothes>.*?</Clothes>\s*', '', s, 1, re.S)
    s = re.sub(r'<PropContainers>.*?</PropContainers>\s*', '', s, 1, re.S)
    car = rigid_part('data/graphics/1404_import/buildings/native/south/caravanserai/s_caravanserai.cfg')
    f = '<Files>' + file_block('caravanserai', car, KONTOR_POS, KONTOR_SCALE, 180) + '</Files>\n'
    s, n = re.subn(r'<Models>.*?</Models>\s*', lambda m: f, s, 1, re.S)
    assert n == 1
    x, _, z = KONTOR_POS
    x += 0.1                                          # the model's box runs from -3.0 to 2.8, turned round
    s = set_bounds(s, (x, 2.9, z), (3.1, 1.95, 3.1))
    open(os.path.join(MOD, DST, 'kidusi_kontor.cfg'), 'w', encoding='latin1', newline='').write(s)
    i = open(src + '.ifo', encoding='latin1').read()
    i = set_box(i, 'BoundingBox', (x, 2.9, z), (3.1, 1.95, 3.1))
    i = set_box(i, 'MeshBoundingBox', (x, 2.9, z), (3.1, 1.95, 3.1))
    i = set_box(i, 'IntersectBox', (x, 1.9, z), (2.95, 0.85, 3.05), 0)
    i = set_box(i, 'IntersectBox', (x, 3.4, z - 1.8), (2.3, 1.1, 1.1), 1)
    for name, pos in (('loadingpier_air', (x, 5.4, z)), ('loadingpier01', SHIP_POS), ('quest_spawn_0', (-2.918463, 1.514036, -0.191775))):
        i, n = re.subn(r'(<Name>%s</Name>\s*<Position>\s*<xf>)[^<]*(</xf>\s*<yf>)[^<]*(</yf>\s*<zf>)[^<]*' % name,
                       lambda k: '%s%g%s%g%s%g' % (k.group(1), pos[0], k.group(2), pos[1], k.group(3), pos[2]), i)
        assert n == 1, name
    open(os.path.join(MOD, DST, 'kidusi_kontor.ifo'), 'w', encoding='latin1', newline='').write(i)
    for ext in ('.bfg', '.fc'):
        if os.path.exists(src + ext):
            shutil.copyfile(src + ext, os.path.join(MOD, DST, 'kidusi_kontor' + ext))
    print('kontor -> kidusi_kontor.cfg')

def lighthouse():
    """Karim's lighthouse: the square stone tower of the city walls, on its platform the upper part of the round storage tower
    (cut above door and gallery) in the middle of the four corner turrets, and a fire bowl on each turret. Beacon light and fire come from the vanilla quest lighthouse. Not the lighthouse monument."""
    IA = 'data/graphics/buildings/orient/'
    src = os.path.join(VAN, 'data/dlc06/graphics/buildings/3rd_party/3rd_party_questobject/3rd_party_questobject')
    s = open(src + '.cfg', encoding='latin1').read()
    tower = rigid_part(IA + 'citywall/iaam/orient/007militar/mauerturm/mauerturm.cfg')
    lantern = rigid_part(IA + 'sbm/iaam/orient/001offenliche_gebaude/speicher/speicherturm_var02.cfg', ('Decals', 'Files'))
    cut = DST + '/rdm/karim_lighthouse_top_lod0.rdm'
    mill = 'data/graphics/buildings/orient/sbm/iaam/orient/001offenliche_gebaude/speicher/rdm/n_mill_lod0.rdm'
    d, _ = clip_rdm(open(os.path.join(MOD, mill), 'rb').read(), LH_CUT)
    tmp = os.path.join(TMP, 'cut.rdm')
    open(tmp, 'wb').write(d)
    subprocess.run(['node', os.path.join(HERE, '..', 'rdm_compact', 'rebuild.js'), tmp, os.path.join(MOD, cut)], check=True, stdout=subprocess.DEVNULL)
    c = open(os.path.join(MOD, lantern), encoding='latin1').read()
    c, n = re.subn(re.escape(mill), cut, c, 0, re.I)
    assert n == 1
    open(os.path.join(MOD, lantern), 'w', encoding='latin1', newline='').write(c)
    bowl = DST + '/temple_kit_fire_bowl_01.cfg'
    k = LH_TOP_SCALE
    parts = [('tower', tower, (0, 0, 0), 1.15), ('lantern', lantern, (-LH_AXIS[0] * k, LH_FLOOR - LH_CUT * k, -LH_AXIS[1] * k), k)]
    corners = [(a * LH_CORNER, b * LH_CORNER) for a in (-1, 1) for b in (-1, 1)]
    parts += [('bowl', bowl, (x, LH_BOWL, z), 1.0) for x, z in corners]
    s = re.sub(r'<PropContainers>.*?</PropContainers>\s*', '', s, 1, re.S)
    s, n = re.subn(r'<Models>.*?</Models>\s*', lambda m: '<Files>' + ''.join(file_block(*p) for p in parts) + '</Files>\n', s, 1, re.S)
    assert n == 1
    split = lambda tag, kind: [m for m in re.split(r'(?=<Config><ConfigType>%s</ConfigType>)' % kind, re.search(r'<%s>(.*?)</%s>' % (tag, tag), s, re.S).group(1)) if m.strip()]
    def at(b, x, y, z, scale=None):
        for a, v in (('x', x), ('y', y), ('z', z)):
            b = re.sub(r'(<Position\.%s>)[^<]*' % a, r'\g<1>%f' % v, b, 1)
        return b if scale is None else re.sub(r'(<Scale>)[^<]*', r'\g<1>%f' % scale, b, 1)
    fires, lights = split('Particles', 'PARTICLE'), split('Lights', 'LIGHT')
    assert len(fires) == 2 and len(lights) == 2
    np_ = ''.join(at(f, x, LH_BOWL + 0.08, z, 0.22) for x, z in corners for f in fires[:1])
    nl = at(lights[0], 0.7, 4.3, 0.7) + at(lights[1], -0.7, 4.3, -0.7)
    s = re.sub(r'<Particles>.*?</Particles>', lambda m: '<Particles>' + np_ + '</Particles>', s, 1, re.S)
    s = re.sub(r'<Lights>.*?</Lights>', lambda m: '<Lights>' + nl + '</Lights>', s, 1, re.S)
    s = set_bounds(s, (0, 2.3, 0), (1.3, 2.6, 1.3))
    open(os.path.join(MOD, DST, 'karim_lighthouse.cfg'), 'w', encoding='latin1', newline='').write(s)
    i = open(src + '.ifo', encoding='latin1').read()
    for b in ('BoundingBox', 'MeshBoundingBox'):
        i = set_box(i, b, (0, 2.3, 0), (1.3, 2.6, 1.3))
    i = set_box(i, 'IntersectBox', (0, 2.2, 0), (0.85, 2.25, 0.85))
    open(os.path.join(MOD, DST, 'karim_lighthouse.ifo'), 'w', encoding='latin1', newline='').write(i)
    print('lighthouse -> karim_lighthouse.cfg')

LH_CORNER, LH_BOWL = 0.55, 3.62       # middle and floor of the four corner turrets
LH_CUT, LH_AXIS = 1.55, (0.19, -0.07)  # storage tower: height of the cut, middle of its shaft (cfg space)
LH_FLOOR, LH_TOP_SCALE = 3.31, 0.75    # platform between the turrets

def camel_idles():
    """camel.cfg plays its first idle (sequence 1000); three copies start with another one, so the herd does not move in step"""
    s = open(os.path.join(MOD, DST, 'camel.cfg'), encoding='latin1').read()
    out = [DST + '/camel.cfg']
    for k in (1001, 1002, 1003):
        c = s.replace('<SequenceID>1000<', '<SequenceID>@<').replace('<SequenceID>%d<' % k, '<SequenceID>1000<').replace('<SequenceID>@<', '<SequenceID>%d<' % k)
        assert c != s and c.count('<SequenceID>1000<') == 1
        f = DST + '/camel_idle_%d.cfg' % (k - 1000)
        open(os.path.join(MOD, f), 'w', encoding='latin1', newline='').write(c)
        shutil.copyfile(os.path.join(MOD, DST, 'camel.ifo'), os.path.join(MOD, f[:-4] + '.ifo'))
        if os.path.exists(os.path.join(MOD, DST, 'camel.bfg')):
            shutil.copyfile(os.path.join(MOD, DST, 'camel.bfg'), os.path.join(MOD, f[:-4] + '.bfg'))
        out.append(f)
    return out

# Enbesa residents / workers -> the mod's Orient building-feedback inhabitants (same rigs and animations)
UNITS = {117766: 1404002040, 117767: 1404002041, 117768: 1404002042, 117769: 1404002043, 117770: 1404002044, 117771: 1404002045,
         117773: 1404002046, 117775: 1404002047, 117777: 1404002048, 117779: 1404002049, 117772: 1404002050, 117774: 1404002051,
         117776: 1404002052, 117778: 1404002053, 117780: 1404002054, 123781: 1404002055,
         123780: 1404002052}   # the police patrols walk as envoys
# walking / talking people of the island (ThirdpartyFeedback); animals stay vanilla, soldiers are deleted
FEEDBACK = [(128753, 1404008212, 'karim_fb_talk_groups'), (128749, 1404008213, 'karim_fb_patrol_single'), (128756, 1404008214, 'karim_fb_sweep_random'),
            (128752, 1404008217, 'karim_fb_fisher'),
            (128766, 1404008219, 'karim_fb_patrol_group')]

def pond_cfg():
    """the canal's water on one level mesh in the shape of the pond"""
    s = open(os.path.join(VAN, CANALS[-1]), encoding='latin1').read()
    s = re.sub(r'<PropContainers>.*?</PropContainers>\s*', '', s, 0, re.S)
    rdm = DST + '/rdm/karim_pond_water.rdm'
    os.makedirs(os.path.join(MOD, DST, 'rdm'), exist_ok=True)
    lo, hi = pond.water(os.path.join(VAN, 'data/dlc06/graphics/effects/street/irrigation_system_01/rdm/1x1_water_plane.rdm'), os.path.join(MOD, rdm))
    s, k = re.subn(r'<FileName>[^<]*1x1_water_plane\.rdm', lambda m: '<FileName>' + rdm, s)
    assert k == 1
    s = s.replace('<ADJUST_TO_TERRAIN_HEIGHT>1<', '<ADJUST_TO_TERRAIN_HEIGHT>0<')
    for pre in ('', 'Mesh'):
        for i, a in enumerate('xyz'):
            s = re.sub(r'<%sCenter\.%s>[^<]*<' % (pre, a), '<%sCenter.%s>%f<' % (pre, a, (lo[i] + hi[i]) / 2), s)
            s = re.sub(r'<%sExtent\.%s>[^<]*<' % (pre, a), '<%sExtent.%s>%f<' % (pre, a, max(0.5, (hi[i] - lo[i]) / 2)), s)
    r = '%f' % (max(hi - lo) / 2 ** 0.5)
    s = re.sub(r'<(Mesh)?Radius>[^<]*<', lambda m: '<%sRadius>%s<' % (m.group(1) or '', r), s)
    out = DST + '/karim_pond_water.cfg'
    paths.ifo(os.path.join(MOD, out[:-4] + '.ifo'), (max(-lo[0], hi[0]), 0.5, max(-lo[2], hi[2])))
    open(os.path.join(MOD, out), 'w', encoding='latin1', newline='').write(s)
    return out

TALK_GROUND = 3

def feedback(imap):
    import struct
    os.makedirs(os.path.join(MOD, DST, 'fb'), exist_ok=True)
    out = ''
    for old, new, name in FEEDBACK:
        items = ''
        files = []
        for c in variations(old):
            src = os.path.join(VAN, c)[:-4]
            base = os.path.basename(src)
            for ext in ('.cfg', '.ifo', '.bfg'):
                if os.path.exists(src + ext):
                    shutil.copyfile(src + ext, os.path.join(MOD, DST, 'fb', base + ext))
            b = bytearray(open(src + '.fc', 'rb').read())
            n = 0
            for m in re.finditer(rb'<GuidVariationList>CDATA\[', bytes(b)):
                p = m.end()
                size = struct.unpack_from('<i', b, p)[0]
                for q in range(p + 4, p + 4 + size, 8):
                    g = struct.unpack_from('<i', b, q)[0]
                    if g in UNITS:
                        struct.pack_into('<i', b, q, UNITS[g])
                        n += 1
            open(os.path.join(MOD, DST, 'fb', base + '.fc'), 'wb').write(bytes(b))
            print('feedback', base, n, 'units')
            files.append(base)
        if new == 1404008212:
            # variation TALK_GROUND: every figure on the ground below itself (mode 0 keeps the height of the group's middle)
            assert len(files) == TALK_GROUND, files
            p = os.path.join(MOD, DST, 'fb', files[0])
            files.append(files[0] + '_ground')
            for ext in ('.cfg', '.ifo', '.bfg', '.fc'):
                if os.path.exists(p + ext):
                    b = open(p + ext, 'rb').read()
                    if ext == '.fc':
                        b, k = re.subn(rb'<HeightAdaptationMode>0<', b'<HeightAdaptationMode>1<', b)
                        assert k == 13, k
                    open(p + '_ground' + ext, 'wb').write(b)
        for base in files:
            items += '''
                        <Item>
                            <Filename>%s/fb/%s.cfg</Filename>
                        </Item>''' % (DST, base)
        out += '''        <Asset>
            <BaseAssetGUID>%d</BaseAssetGUID>
            <Values>
                <Standard>
                    <GUID>%d</GUID>
                    <Name>%s</Name>
                </Standard>
                <Object>
                    <Variations>%s
                    </Variations>
                </Object>
            </Values>
        </Asset>
''' % (old, new, name, items)
        imap[str(old)] = {'new': new}
    return out

def asset_xml(guid, name, cfgs, comment=None):
    items = ''.join('''
                        <Item>
                            <Filename>%s</Filename>
                        </Item>''' % c for c in cfgs)
    return '''        <Asset>
            <Template>VisualObject</Template>
            <Values>
                <Standard>
                    <GUID>%d</GUID>
                    <Name>%s</Name>
                </Standard>
                <Mesh />
                <Object>
                    <Variations>%s
                    </Variations>
                </Object>
                <QuestObject />
                <SoundEmitter />
            </Values>
        </Asset>
''' % (guid, name, items)

def main():
    if not NOTEX:
        build_maps()
    used = json.load(open(os.path.join(OUTD, 'used_variations.json')))  # guid -> [variation indices placed]
    assets, imap, gmap = [], {}, {}
    for old, new, name, mode, payload, *rest in PLAN:
        opt = rest[0] if rest else {}
        if mode == 'delete':
            imap[str(old)] = {'delete': True}
            continue
        if mode == 'remap':
            imap[str(old)] = {'new': new, **payload}
            continue
        if mode == 'cycle':
            imap[str(old)] = {'cycle': payload}
            continue
        van = [] if mode == 'extra' else variations(old)
        if mode == 'reskin':
            cfgs = []
            for i, c in enumerate(van):
                loc = convert_cfg(c) if i in used.get(str(old), []) or len(van) == 1 else None
                cfgs.append(loc or c)
            if all(a == b for a, b in zip(cfgs, van)):
                print('  note: %s (%d) has nothing to reskin' % (name, old))
        elif mode == 'replace':
            cfgs = [payload[i % len(payload)] for i in range(max(len(van), len(payload)))]
            # first the rigid models (decks, piers), then the same list adapted to the terrain (patch_island.py picks)
            opt = {**opt, 'adapted': len(cfgs)}
            cfgs = [convert_cfg(c, rigid=True) or c for c in cfgs] + [convert_cfg(c, adapt=True) or c for c in cfgs]
        elif mode == 'extra':
            cfgs = CANALS if new == 1404008271 else [oasis_cfg(c) for c in OASIS] if new == 1404008270 else \
                [paths.cfg(n, MOD) for n in paths.AREAS] if new == 1404008272 else [pond_cfg()] if new == 1404008273 else \
                [convert_cfg(c, adapt=True) or c for c in payload]
            if new == 1404008293:
                cfgs = camel_idles()
        for c in cfgs:
            if not os.path.exists(os.path.join(MOD, c)) and not os.path.exists(os.path.join(VAN, c)):
                print('  !! cfg not found', c)
        assets.append(asset_xml(new, name, cfgs))
        if mode != 'extra':
            imap[str(old)] = {'new': new, **opt}
        gmap[str(new)] = cfgs
    # kontor, lighthouse: local cfg copies for the assets written by hand
    lighthouse()
    kontor()
    gmap['1404008201'] = [DST + '/kidusi_kontor.cfg']
    gmap['1404008204'] = [DST + '/karim_lighthouse.cfg']
    head = '''<ModOps>

    <!-- Orient copies of the scenery of Karim's island (vanilla Kidusi Anitoni, colony02_storyisland_01), placed on
         the Orient copy of that island instead of the vanilla Enbesa objects. Generated by
         .misc_data/tools/kidusi_orient/build.py; variation lists keep the vanilla order because the island stores
         variation indices. -->
    <ModOp Type="addNextSibling" GUID="101604">
'''
    fb = feedback(imap)
    xml = head + ''.join(assets) + '''    </ModOp>

    <!-- the island's strolling, talking and working people: copies of the Enbesa feedback objects whose .fc name the
         mod's Orient inhabitants (1404002040-055) instead of the Enbesa ones -->
    <ModOp Type="addNextSibling" GUID="129540">
''' + fb + '    </ModOp>\n\n</ModOps>\n'
    p = os.path.join(MOD, 'data/config/export/main/asset/assets_includes/buildings/assets_kidusi_orient.xml')
    open(p, 'w', encoding='utf-8', newline='\r\n').write(xml)
    json.dump(imap, open(os.path.join(OUTD, 'island_map.json'), 'w'), indent=1)
    json.dump(gmap, open(os.path.join(OUTD, 'guidmap.json'), 'w'), indent=1)
    json.dump({k[0] + (' (%s)' % k[1] if k[1] else ''): v for k, v in converted.items() if v}, open(os.path.join(OUTD, 'converted_cfgs.json'), 'w'), indent=1)
    print('not adapted (model with a height offset):', sorted(set(NOT_ADAPTED)))
    print(len(assets), 'assets,', sum(1 for v in converted.values() if v), 'cfg copies')
    shutil.rmtree(TMP, ignore_errors=True)

main()

# ------------------------------------------------------------------ tidy: CRLF, no leftovers of earlier runs
def tidy():
    root = os.path.join(MOD, DST)
    cfgs = [os.path.join(r, n) for r, _, ns in os.walk(root) for n in ns if n.endswith('.cfg')]
    inc = os.path.join(MOD, 'data/config/export/main/asset/assets_includes/buildings')
    use = ''.join(open(os.path.join(inc, f), encoding='utf-8-sig').read() for f in ('assets_kidusi_orient.xml', 'assets_kontor_karim.xml'))
    use = use.lower()
    todo, seen = [c for c in cfgs if os.path.relpath(c, MOD).replace('\\', '/').lower() in use], set()
    while todo:
        c = todo.pop()
        if c in seen:
            continue
        seen.add(c)
        t = open(c, encoding='latin1').read().replace('\\', '/').lower()
        todo += [d for d in cfgs if d not in seen and os.path.relpath(d, MOD).replace('\\', '/').lower() in t]
    for c in cfgs:
        if c not in seen:
            for ext in ('.cfg', '.ifo', '.bfg', '.fc'):
                if os.path.exists(c[:-4] + ext):
                    print('unused, removed', os.path.basename(c)[:-4] + ext)
                    os.remove(c[:-4] + ext)
            continue
        b = open(c, 'rb').read()
        n = b.replace(b'\r\n', b'\n').replace(b'\n', b'\r\n')
        if n != b:
            open(c, 'wb').write(n)

tidy()
