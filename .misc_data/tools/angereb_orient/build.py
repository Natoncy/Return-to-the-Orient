"""Orient skin for Karim's fortress island (vanilla Angereb, colony02_storyisland_02) in the Orient session.

python build.py "<mod root>" <vanilla assets dir> [--notex]

  vanilla assets dir: one <guid>.xml per vanilla asset placed on the island (cut out of assets.xml).

Writes
  data/graphics/buildings/orient/angereb/        recoloured maps + copies of the vanilla cfg/ifo/bfg/fc that use them
  assets_includes/buildings/assets_angereb_orient.xml   VisualObject copies (variation order = vanilla order)
  out/island_map.json     old guid -> {new, scale, delete} for patch_island.py
  out/guidmap.json        guid -> cfg list for island.js (preview)
Meshes, normals and props stay vanilla. ONLY=<regex> rebuilds only the matching local maps.
"""
import os, re, sys, json, subprocess, shutil, tempfile, hashlib
import numpy as np
from PIL import Image
import xml.etree.ElementTree as ET

MOD = sys.argv[1]
VA = sys.argv[2]
NOTEX = '--notex' in sys.argv
VAN = 'D:/anno_data/1800'
DST = 'data/graphics/buildings/orient/angereb'
HERE = os.path.dirname(os.path.abspath(__file__))
OUTD = os.path.join(HERE, 'out')
os.makedirs(OUTD, exist_ok=True)
os.makedirs(os.path.join(MOD, DST, 'maps'), exist_ok=True)
TMP = tempfile.mkdtemp(prefix='angereb_')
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

def depot(rgb, alpha):
    """Enbesa harbour depot: the red-brown band behind the straw zigzag becomes sandstone, the white band cream and
    the near-black thatch and posts a sun-bleached palm brown. Door planks (yellower, hue > 58) and straw stay."""
    lab = rgb2lab(rgb)
    L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
    ch = np.hypot(a, b)
    h = np.degrees(np.arctan2(b, a)) % 360
    band = (ss(20, 30, ch) * (1 - ss(48, 58, h)))[..., None]
    lab = np.stack([56 + (L - 40) * 0.5, 5 + a * 0.06, 21 + b * 0.04], -1) * band + lab * (1 - band)
    # the straw zigzag on the band (rows 52-63 % of the atlas, left three quarters): tone on tone, a shade lighter
    H, W = L.shape
    yy, xx = np.mgrid[0:H, 0:W]
    zone = (yy > 0.52 * H) & (yy < 0.635 * H) & (xx < 0.76 * W)
    zig = (ss(22, 32, ch) * ss(60, 70, h) * (1 - ss(100, 110, h)) * zone * (1 - band[..., 0]))[..., None]
    lab = np.stack([62 + (L - 60) * 0.3, 0 * a + 5, 0 * b + 22], -1) * zig + lab * (1 - zig)
    L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
    ch = np.hypot(a, b)
    dark = ((1 - ss(30, 42, L)) * (1 - ss(10, 18, ch)) * (1 - band[..., 0]))[..., None]
    lab = np.stack([L * 1.3 + 9, a + 4, b + 12], -1) * dark + lab * (1 - dark)
    white = (ss(58, 70, L) * (1 - ss(8, 14, ch)))[..., None]
    lab = np.stack([L * 0.97 + 1, a + 2, b + 9], -1) * white + lab * (1 - white)
    return lab2rgb(warm(lab))

def warm_only(rgb, alpha):
    return lab2rgb(warm(rgb2lab(rgb)))

F = 'dlc06/graphics/buildings/storytelling/fortress/maps/'
T = 'dlc06/graphics/buildings/storytelling/temple/maps/'
# vanilla map (under data/, no extension) -> (local map, recolour)
MAPS = {
    F + '3rd_party_03_walls_diff': ('ang_walls_diff', stone(9, 4, 23)),
    F + '3rd_party_03_module_01_dif': ('ang_module_diff', stone(9, 4, 23)),
    F + '3rd_party_03_module_01_top_dif': ('ang_top_diff', stone(8, 4, 22)),
    F + '3rd_party_03_module_01_top_02_dif': ('ang_top_02_diff', stone(8, 4, 22)),
    F + '3rd_party_03_paved_ground_diff': ('ang_paving_diff', stone(8, 4, 21)),
    F + '3rd_party_03_paved_ground_02_diff': ('ang_paving_02_diff', stone(8, 4, 21)),
    F + '3rd_party_03_atlas_diff': ('ang_atlas_diff', stone(8, 4, 22)),
    F + '3rd_party_04_module_01_diff': ('ang_module_04_diff', stone(8, 4, 23)),
    F + '3rd_party_07_platform_walls_diff': ('ang_platform_walls_diff', stone(14, 4, 22)),
    F + '3rd_party_07_prison_diff': ('ang_house_diff', stone(12, 3.5, 24)),
    F + '3rd_party_07_prison_pattern_diff': ('ang_house_pattern_diff', stone(12, 3.5, 24)),
    F + '3rd_party_07_entrance_diff': ('ang_entrance_diff', stone(10, 4, 23, keep=(10, 18))),
    T + 'cultural_01_module_01_diff': ('ang_temple_diff', stone(9, 4, 22, keep=(12, 22))),
    'dlc06/graphics/buildings/public/cultural_01/cultural_01_module_01/maps/cultural_01_module_01_diff': ('ang_temple_diff', None),
    T + 'templekit_ground_tileable_01_diff': ('ang_temple_ground_diff', stone(8, 4, 21)),
    # what is left of the Enbesa look: harbour depots, hut parts of the fortress houses, market huts, well
    'dlc06/graphics/buildings/special/harbor_01_colony02/maps/harbor_01_colony_01_diff': ('ang_depot_diff', depot),
    'dlc06/graphics/buildings/residence/residence_colony02_tier01/maps/residence_colony02_01_diff': ('ang_hut_diff', enbesa),
    'dlc06/graphics/buildings/production/production_colony02_25/maps/production_colony02_25_diff': ('ang_market_hut_diff', enbesa),
    'dlc06/graphics/buildings/production/production_colony02_03/maps/production_colony_02_03_diff': ('ang_clay_hut_diff', enbesa),
    'graphics/buildings/public/logistic_01/maps/sunshades_diff_v2': ('ang_sunshades_v2_diff', warm_only),
    'graphics/buildings/public/logistic_01/maps/sunshades_diff': ('ang_sunshades_diff', warm_only),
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

CANNON_PROP = re.compile(r'<Config><ConfigType>PROP</ConfigType>(?:(?!</Config>).)*?props.weapons.cannon[^<]*\.prp(?:(?!</Config>).)*?</Config>\s*', re.S | re.I)

def convert_cfg(rel, depth=0, rigid=False):
    """Copy a cfg (mod first, else vanilla) next to the local maps if it (or a nested cfg) uses one of MAPS, a cool
    dye or a cannon prop. rigid: also switch terrain adaption off (ADJUST_TO_TERRAIN_HEIGHT / AdaptTerrainHeight 0),
    for the mod's buildable models that stand on the fortress terraces here: adapted, they melt onto the slope
    under the platform. The baked meshes ([[terrain_bake]]) are correct without adaption too.
    Returns the local rel path, or None when the original file can stay."""
    key = norm(rel)
    if (key, rigid) in converted:
        return converted[(key, rigid)]
    converted[(key, rigid)] = None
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
    s, k = CANNON_PROP.subn('', s)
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
        loc = convert_cfg(m.group(2), depth + 1, rigid)
        if not loc:
            return m.group(0)
        n += 1
        return m.group(1) + loc.replace('/', '\\') + m.group(3)
    s = re.sub(r'(<FileName>)([^<]+\.cfg)(</FileName>)', sub, s, flags=re.I)
    if not n:
        return None
    base = os.path.basename(key)[:-4]
    if base in sources and sources[base] != key:
        base = base + '_' + hashlib.md5(key.encode()).hexdigest()[:4]
    sources[base] = key
    out = DST + '/' + base + '.cfg'
    open(os.path.join(MOD, out), 'w', encoding='latin1', newline='').write(s)
    for ext in ('.ifo', '.bfg', '.fc'):
        f = src[:-4] + ext
        if os.path.exists(f):
            shutil.copyfile(f, os.path.join(MOD, DST, base + ext))
    converted[(key, rigid)] = out
    return out

# ------------------------------------------------------------------ what happens to which vanilla object
def variations(guid):
    r = ET.parse(os.path.join(VA, '%d.xml' % guid)).getroot()
    return [e.text for e in r.findall('Values/Object/Variations/Item/Filename')]

N = '1404_import/buildings/residence/south/nomad_house/s_nomad_house_0%d.cfg'
A = '1404_import/buildings/residence/south/ambassador/s_ambassador_house_0%d.cfg'
FAC = '1404_import/buildings/factory/south/'
G = lambda p: 'data/graphics/' + p
# vanilla guid -> (new guid, name, mode, payload)
#   reskin: same cfgs with local maps        replace: list of mod cfgs (cycled over the vanilla variation count)
#   keep: untouched      delete: removed from the island      remap: other existing guid
PLAN = [
    (119917, 1404008230, 'fortress_walls_orient', 'reskin', None),
    (120215, 1404008231, 'fortress_walls_02_orient', 'reskin', None),
    (120239, 1404008232, 'fortress_walls_battlements_orient', 'reskin', None),
    (119922, 1404008233, 'fortress_towers_orient', 'reskin', None),
    (120243, 1404008234, 'fortress_platforms_02_orient', 'reskin', None),
    (119918, 1404008235, 'fortress_platforms_orient', 'reskin', None),
    (123868, 1404008236, 'fortress_large_platforms_orient', 'reskin', None),
    (122913, 1404008237, 'fortress_harbor_platform_orient', 'reskin', None),
    (122840, 1404008238, 'fortress_pillars_orient', 'reskin', None),
    (119919, 1404008239, 'fortress_walls_broken_orient', 'reskin', None),
    (120251, 1404008240, 'fortress_walls_broken_02_orient', 'reskin', None),
    (119920, 1404008241, 'fortress_floor_orient', 'reskin', None),
    (123224, 1404008242, 'fortress_houses_orient', 'reskin', None),
    (119951, 1404008243, 'fortress_buildings_02_orient', 'reskin', None),
    (122364, 1404008244, 'fortress_buildings_02_pattern_orient', 'reskin', None),
    (119934, 1404008245, 'fortress_buildings_doors_orient', 'reskin', None),
    (120263, 1404008246, 'temple_walls_orient', 'reskin', None),
    (120260, 1404008247, 'temple_platforms_orient', 'reskin', None),
    (120259, 1404008248, 'temple_pillars_orient', 'reskin', None),
    (120253, 1404008249, 'temple_battlements_round_orient', 'reskin', None),
    (120261, 1404008250, 'temple_stairs_orient', 'reskin', None),
    (120255, 1404008251, 'temple_stones_orient', 'reskin', None),
    (120257, 1404008252, 'temple_fire_bowl_orient', 'reskin', None),
    (101177, 1404008253, 'kontor_tent_02_karim_orient', 'reskin', None),
    (101600, 1404008254, 'kontor_cloth_hanging_karim_orient', 'reskin', None),
    (100860, 1404008255, 'market_tent_karim_orient', 'reskin', None),
    # quest objects that stay, as plain scenery
    (120479, 1404008260, 'karim_market_stalls', 'reskin', None),
    (120980, 1404008261, 'karim_ceramic_stall', 'reskin', None),
    (120983, 1404008262, 'karim_tapestry_workshop', 'reskin', None),
    (120984, 1404008263, 'karim_dyeing_vats', 'reskin', None),
    (120985, 1404008264, 'karim_harbor_stalls', 'reskin', None),
    (120987, 1404008265, 'karim_shipyard', 'reskin', None),
    (120988, 1404008266, 'karim_harbor_master_building', 'reskin', None),
    (120989, 1404008267, 'karim_heroes_house', 'reskin', None),
    (120993, 1404008268, 'karim_village_well', 'reskin', None),
    (120995, 1404008269, 'karim_market_canopies_01', 'reskin', None),
    (123366, 1404008270, 'karim_market_canopies_02', 'reskin', None),
    (123367, 1404008271, 'karim_market_canopies_03', 'reskin', None),
    (123368, 1404008272, 'karim_market_canopies_04', 'reskin', None),
    (123369, 1404008273, 'karim_market_canopies_05', 'reskin', None),
    (124010, 1404008274, 'karim_market_canopies_06', 'reskin', None),
    (123403, 1404008275, 'karim_ceramics_crate', 'reskin', None),
    (123539, 1404008276, 'karim_tools_crate', 'reskin', None),
    (123544, 1404008277, 'karim_carpets_crate', 'reskin', None),
    (123562, 1404008278, 'karim_artefacts_stall', 'reskin', None),
    (120999, 1404008279, 'karim_main_castle', 'reskin', None),
    (122966, 1404008280, 'karim_palace', 'reskin', None),
    (124527, 1404008281, 'karim_fortress_door', 'reskin', None),
    # Enbesa houses -> the mod's nomad / envoy houses, workshops and market building
    (120297, 1404008290, 'karim_nomad_houses', 'replace', [G(N % i) for i in (1, 2, 3, 4)]),
    (123307, 1404008291, 'karim_envoy_houses', 'replace', [G(A % i) for i in (1, 2, 3, 4)]),
    (123785, 1404008292, 'karim_workshops', 'replace', [G(FAC + 'carpet_workshop/s_carpet_workshop.cfg'), G(FAC + 'confectioner/s_confectioner.cfg'),
                                                     G('buildings/orient/final_orient_07/final_orient_07.cfg'), G(FAC + 'mosaic_workshop/s_mosaic_workshop.cfg'),
                                                     G(FAC + 'perfumery/s_perfumery.cfg'), G(FAC + 'roast_house/s_roast_house.cfg'),
                                                     G('buildings/orient/final_orient_08/final_orient_08.cfg')]),
    (123705, 1404008293, 'karim_spice_farm', 'replace', [G('1404_import/buildings/farm/north/spice_farm/n_spice_farm.cfg')]),
    (123719, 1404008294, 'karim_market_building', 'replace', [G('1404_import/buildings/public/south/oriental_market_building/s_oriental_market_building_01.cfg'),
                                                           G('1404_import/buildings/public/south/oriental_market_building/s_oriental_market_building_02.cfg')]),
    (120345, 1404008295, 'karim_harbour_tower', 'replace', [G('buildings/orient/sbm/iaam/orient/005kustengebaude/hafenturm/hafenturm.cfg')], {'scale': 1.0}),
    (123380, 1404008296, 'karim_tents', 'replace', [G('buildings/orient/tent03/s_tent03.cfg'), G('buildings/orient/tent04/s_tent04.cfg'), G('buildings/orient/tent05/s_tent05.cfg')], {'scale': 1.0}),
    (101574, 1404008297, 'karim_ships_static', 'ships', None, {'scale_by_var': {'0': 0.4}}),
    (122976, 1404008256, 'karim_harbor_depot', 'reskin', None),
    # European cast-iron lamps -> the Enbesa wooden ones the rest of the island uses
    (114222, 123379, None, 'remap', {'var': 3, 'scale': 1.0}),
    (100689, 1404008913, None, 'remap', {}),
    # ruins, quest clutter and the Enbesa-dressed quest crowds
    *[(g, None, None, 'delete', None) for g in (120991, 120996, 123739, 123740, 120998, 123741, 123742, 123077, 123078, 123756, 124516, 124517,
                                               124518, 124519, 124520, 124521, 124522, 124525, 120997, 124523, 124524, 124526, 120981, 120982,
                                               120990, 120992, 120994, 121000, 121001, 121002,
                                               80071, 80091)],   # Enbesa murmur voices and music
    # the 75 Enbesa police guards on walls and squares -> nomad and envoy men in turn (user, 2026-12-22). Only these
    # Orient inhabitants have the guards' standing sequence 4000 (and all but one of the police sequences).
    (123780, None, None, 'cycle', [[1404002047, 0], [1404002052, 0], [1404002047, 1], [1404002052, 1]]),
    # no cannons or military gear (user, 2026-12-22): cannon props, cannon / gun towers, soldiers and their patrols
    *[(g, None, None, 'delete', None) for g in (100720, 123074, 123075, 102449, 120986, 123076, 124528, 124529, 123779, 128762, 129331)],
]
DHOW = G('vehicle/orient/orient_cargo_ship/orient_cargo_ship.cfg')
BAGHLAH = G('vehicle/orient/orient_baghlah/orient_baghlah.cfg')

def balanced(s, pos):
    """Span of the innermost <Config>...</Config> block that encloses pos."""
    stack = []
    for m in re.finditer(r'<Config>|</Config>', s):
        if m.group(0) == '<Config>':
            stack.append(m.start())
        else:
            a = stack.pop()
            if a <= pos < m.end():
                return a, m.end()
    raise RuntimeError('no enclosing config')

def kontor():
    """Karim's harbour office: the fortress kontor's cfg/ifo (loading pier dummies, props, flags) with the Enbesa
    kontor mesh swapped for the mod's 1404 caravanserai."""
    src = os.path.join(VAN, 'data/dlc06/graphics/buildings/storytelling/fortress/fortress_kontor')
    s = open(src + '.cfg', encoding='latin1').read()
    a, b = balanced(s, s.index('kontor_02_colony02_lod0.rdm'))
    tr = re.search(r'<Transformer>.*?</Transformer>', s[a:b], re.S).group(0)
    tr = re.sub(r'<Scale>[^<]*</Scale>', '<Scale>%f</Scale>' % KONTOR_SCALE, tr)
    s = s[:a] + s[b:]
    car = convert_cfg('data/graphics/1404_import/buildings/native/south/caravanserai/s_caravanserai.cfg', rigid=True)
    f = ('<Config><ConfigType>FILE</ConfigType>\n' + tr + '\n<Name></Name>\n<FileName>' + car.replace('/', '\\') + '</FileName>\n'
         '<AdaptTerrainHeight>0</AdaptTerrainHeight>\n</Config>\n')
    s = s.replace('<Files>', '<Files>' + f, 1)
    open(os.path.join(MOD, DST, 'angereb_kontor.cfg'), 'w', encoding='latin1', newline='').write(s)
    for ext in ('.ifo', '.bfg', '.fc'):
        if os.path.exists(src + ext):
            shutil.copyfile(src + ext, os.path.join(MOD, DST, 'angereb_kontor' + ext))
    print('kontor -> angereb_kontor.cfg')

KONTOR_SCALE = 0.8

# Enbesa residents / workers -> the mod's Orient building-feedback inhabitants (same rigs and animations)
UNITS = {117766: 1404002040, 117767: 1404002041, 117768: 1404002042, 117769: 1404002043, 117770: 1404002044, 117771: 1404002045,
         117773: 1404002046, 117775: 1404002047, 117777: 1404002048, 117779: 1404002049, 117772: 1404002050, 117774: 1404002051,
         117776: 1404002052, 117778: 1404002053, 117780: 1404002054, 123781: 1404002055,
         123780: 1404002052}   # the police patrols walk as envoys
# walking / talking people of the island (ThirdpartyFeedback); animals stay vanilla, soldiers are deleted
FEEDBACK = [(128753, 1404008212, 'karim_fb_talk_groups'), (128749, 1404008213, 'karim_fb_patrol_single'), (128756, 1404008214, 'karim_fb_sweep_random'),
            (128759, 1404008215, 'karim_fb_vendor_random'), (128764, 1404008216, 'karim_fb_transport_box'), (128752, 1404008217, 'karim_fb_fisher'),
            (128757, 1404008218, 'karim_fb_shovel_random'), (128765, 1404008219, 'karim_fb_patrol_guard')]

def feedback(imap):
    import struct
    os.makedirs(os.path.join(MOD, DST, 'fb'), exist_ok=True)
    out = ''
    for old, new, name in FEEDBACK:
        items = ''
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
        van = variations(old)
        if mode == 'reskin':
            cfgs = []
            for i, c in enumerate(van):
                loc = convert_cfg(c) if i in used.get(str(old), []) or len(van) == 1 else None
                cfgs.append(loc or c)
            if all(a == b for a, b in zip(cfgs, van)):
                print('  note: %s (%d) has nothing to reskin' % (name, old))
        elif mode == 'replace':
            cfgs = [payload[i % len(payload)] for i in range(len(van))]
            cfgs = [convert_cfg(c, rigid=True) or c for c in cfgs]
        elif mode == 'ships':
            # every ship at anchor is a Dhow: no warships
            cfgs = [DHOW for c in van]
        for c in cfgs:
            if not os.path.exists(os.path.join(MOD, c)) and not os.path.exists(os.path.join(VAN, c)):
                print('  !! cfg not found', c)
        assets.append(asset_xml(new, name, cfgs))
        imap[str(old)] = {'new': new, **opt}
        gmap[str(new)] = cfgs
    # kontor, lighthouse, defence towers: local cfg copies for the assets written by hand
    print('lighthouse ->', convert_cfg('data/dlc06/graphics/buildings/3rd_party/3rd_party_questobject/3rd_party_questobject.cfg'))
    kontor()
    gmap['1404008201'] = [DST + '/angereb_kontor.cfg']
    gmap['1404008204'] = [DST + '/3rd_party_questobject.cfg']
    head = '''<ModOps>

    <!-- Orient copies of the scenery of Karim's fortress island (vanilla Angereb, colony02_storyisland_02), placed on
         the Orient copy of that island instead of the vanilla Enbesa objects. Generated by
         .misc_data/tools/angereb_orient/build.py; variation lists keep the vanilla order because the island stores
         variation indices. -->
    <ModOp Type="addNextSibling" GUID="101604">
'''
    fb = feedback(imap)
    xml = head + ''.join(assets) + '''    </ModOp>

    <!-- the island's strolling, talking and working people: copies of the Enbesa feedback objects whose .fc name the
         mod's Orient inhabitants (1404002040-055) instead of the Enbesa ones -->
    <ModOp Type="addNextSibling" GUID="129540">
''' + fb + '    </ModOp>\n\n</ModOps>\n'
    p = os.path.join(MOD, 'data/config/export/main/asset/assets_includes/buildings/assets_angereb_orient.xml')
    open(p, 'w', encoding='utf-8', newline='\r\n').write(xml)
    json.dump(imap, open(os.path.join(OUTD, 'island_map.json'), 'w'), indent=1)
    json.dump(gmap, open(os.path.join(OUTD, 'guidmap.json'), 'w'), indent=1)
    json.dump({k[0] + (' (rigid)' if k[1] else ''): v for k, v in converted.items() if v}, open(os.path.join(OUTD, 'converted_cfgs.json'), 'w'), indent=1)
    print(len(assets), 'assets,', sum(1 for v in converted.values() if v), 'cfg copies')
    shutil.rmtree(TMP, ignore_errors=True)

main()
