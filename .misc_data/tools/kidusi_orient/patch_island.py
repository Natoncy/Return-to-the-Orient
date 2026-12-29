"""Turn the vanilla Kidusi Anitoni gamedata.xml into Karim's Orient island.

python patch_island.py <vanilla gamedata.xml> <out gamedata.xml> [out/island_map.json]

- objects listed in island_map.json (written by build.py) get their Orient GUID, variation and scale, or are deleted
  (tombs, priests, hidden quest props); a deleted object's ID is also taken out of the object groups
- kontor and quest lighthouse become Karim's assets; everything that belonged to Africa_Kidusi (participant 99) now
  belongs to Event_character_01_Arctic (41)
- the directly placed Enbesa residents become the mod's Orient inhabitants
- out/fit.json (fit.py): replacement models get their own model choice, turn, scale and centre so they stay inside
  the footprint of the object they replace
- extras.json: new objects, cloned from a placed object of the same kind (key "like"), set on the terrain height
    pos = model origin, center = middle of the model's box, pier = [u, v] in the frame of the harbour office (rel = turn
    against it); y = fixed height for things on decks
- edits.json: placed objects to delete or move, by object ID
- ground.py: the filled excavation and the level plateau go into the gameplay height map (reskin_terrain.py does the same in
  the rd3d); what is buried by it, the library's belongings and what stood where the oasis is now are deleted by position
- oasis.py: noria, canals, farms, fields, warehouses; written for the mirrored island (pos_m / deg_m)
- replaced buildings use the terrain-adapted half of their variation list where they stand on the ground, the rigid
  half on decks and terraces
"""
import re, sys, json, collections, os, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oasis

src, dst = sys.argv[1], sys.argv[2]
imap = json.load(open(sys.argv[3] if len(sys.argv) > 3 else __file__.replace('patch_island.py', 'out/island_map.json')))
FIT_FILE = __file__.replace('patch_island.py', 'out/fit.json')
FIT = json.load(open(FIT_FILE)) if os.path.exists(FIT_FILE) else {}   # per object: model, turn, scale, centre (fit.py)
OWNER_OLD, OWNER_NEW = '99', '41'           # ParticipantID dataset: Africa_Kidusi -> Event_character_01_Arctic
FIXED = {
    119404: 1404008201,                      # monastery kontor -> Karim's caravanserai
    129034: 1404008204,                      # quest lighthouse
    # residents and the one harbour worker -> Orient copies (same rigs and sequences, build.py UNITS)
    117774: 1404002051, 117775: 1404002047, 117776: 1404002052, 117777: 1404002048, 117778: 1404002053, 117767: 1404002041,
}
OWNED = {1404008201, 1404008204}
HERE = os.path.dirname(os.path.abspath(__file__))
EDITS = json.load(open(os.path.join(HERE, 'edits.json')))
DELETE = {i for d in EDITS['delete'] for i in d['ids']}
MOVE = {m['id']: m for m in EDITS['move'] if 'id' in m}
ADAPT = set(EDITS['adapt'])   # on the ground although a corner stands higher than ON_GROUND
BBOX = json.load(open(os.path.join(HERE, 'out/bbox.json')))
GMAP = json.load(open(os.path.join(HERE, 'out/guidmap.json')))
PIER, PIER_ROT = (132.1549, 71.324646), 2 * math.asin(0.39227596)      # position and turn of the harbour office
def pier(p):
    c, s = math.cos(PIER_ROT), math.sin(PIER_ROT)
    return PIER[0] + p[0] * c - p[1] * s, PIER[1] - p[0] * s - p[1] * c
GROUND = np.load(os.path.join(HERE, 'out/ground.npz'))
ON_GROUND = 0.45             # a building whose base is nowhere higher than this above the ground adapts to it
used = set()
def QMUL(a, b):
    ax, ay, az, aw = a; bx, by, bz, bw = b
    return (aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz)

t = open(src, encoding='utf-8').read()
# height map of the game objects on the new ground
hm = re.search(r'<HeightMap>\s*<Width>(\d+)</Width>\s*<Height>\d+</Height>\s*<HeightMap>([^<]*)', t)
HW = int(hm.group(1))
RAW = [int(v) for v in hm.group(2).split()]
raised = 0
for iz, ix in zip(*np.nonzero(GROUND['N'] != GROUND['H'])):
    RAW[iz * HW + ix] = round(float(GROUND['N'][iz, ix]) * 128)
    raised += 1
HV = [(v - 65536 if v > 32767 else v) / 128 for v in RAW]
t = t[:hm.start(2)] + ' '.join(map(str, RAW)) + t[hm.end(2):]
def ground(x, z):
    fx, fz = x * 2, z * 2
    i, j = int(fx), int(fz)
    a, b = fx - i, fz - j
    h = lambda p, q: HV[q * HW + p]
    return (h(i, j) * (1 - a) + h(i + 1, j) * a) * (1 - b) + (h(i, j + 1) * (1 - a) + h(i + 1, j + 1) * a) * b
def corners(cfg, x, z, th, s):
    b = BBOX[cfg]
    for bx in (b['x0'], (b['x0'] + b['x1']) / 2, b['x1']):
        for bz in (b['z0'], (b['z0'] + b['z1']) / 2, b['z1']):
            yield x + s * (bx * math.cos(th) + bz * math.sin(th)), z + s * (-bx * math.sin(th) + bz * math.cos(th))
src_t = t                    # the input with the new height map; the block offsets below belong to it
tok = re.compile(r'<None>|<None\s*/>|</None>')
starts = [m.start() for m in re.finditer(r'<None>\s*<guid>\d+</guid>', t)]
blocks = []
for s in starts:
    depth = 0
    for m in tok.finditer(t, s):
        g = m.group(0)
        if g == '<None>':
            depth += 1
        elif g == '</None>':
            depth -= 1
            if depth == 0:
                blocks.append((s, m.end()))
                break
assert len(blocks) == len(starts)
KEEP = {1001475}                                              # paths: nothing to see
TOPS = json.load(open(os.path.join(HERE, 'out/tops.json')))    # object ID -> top of its box, tops.js
def swallowed(b, guid, oid):
    p = re.search(r'<Position>([^<]*)<', b)
    if not p or guid in KEEP:
        return None
    x, y, z = map(float, p.group(1).split())
    if 99.5 < x < 121.5 and 103.5 < z < 119.5:
        return 'library'
    if oasis.at(int(192 - x), int(z)) != '_':
        return 'in the oasis'
    if not (0 < x < 191 and 0 < z < 191) or GROUND['share'][round(z * 2), round(x * 2)] < 0.3:
        return None
    return 'buried' if TOPS.get(oid, y) < ground(x, z) + 0.12 else None
stats = collections.Counter()
stats['height map vertices changed'] = raised
cycle_n = collections.Counter()
deleted_ids = []
out = []
last = len(t)
for s, e in reversed(blocks):
    b = t[s:e]
    guid = int(re.search(r'<guid>(\d+)</guid>', b).group(1))
    oid = re.search(r'<ID>(-?\d+)</ID>', b).group(1)
    rule = imap.get(str(guid))
    new = None
    why = None if oid in DELETE or oid in MOVE or rule and rule.get('delete') else swallowed(b, guid, oid)
    if why:
        stats['deleted: ' + why] += 1
    if oid in DELETE or why or rule and rule.get('delete'):
        used.add(oid)
        deleted_ids.append(oid)
        stats['deleted'] += 1
        # drop the block together with the whitespace before it
        ws = len(t[:s]) - len(t[:s].rstrip())
        out.append(t[e:last])
        last = s - ws
        continue
    if rule and 'cycle' in rule:
        # several replacements in turn (each [guid, variation]), in file order
        pick = rule['cycle'][cycle_n[guid] % len(rule['cycle'])]
        cycle_n[guid] += 1
        rule = {'new': pick[0], 'var': pick[1]}
    f = FIT.get(oid) if rule else None
    if f:
        rule = {'new': rule['new'], 'var': f['var'], 'scale': f['scale'], **({'adapted': rule['adapted']} if 'adapted' in rule else {})}
    if rule:
        new = rule['new']
        var = int((re.search(r'<Variation>(\d+)</Variation>', b) or [0, 0])[1])
        scale = rule.get('scale_by_var', {}).get(str(var), rule.get('scale'))
        if 'var' in rule:
            if '<Variation>' in b:
                b = re.sub(r'<Variation>\d+</Variation>', '<Variation>%d</Variation>' % rule['var'], b, 1)
            else:
                b = re.sub(r'(</ID>)(\s*)', lambda m: m.group(1) + m.group(2) + '<Variation>%d</Variation>' % rule['var'] + m.group(2), b, 1)
        if scale is not None:
            has = re.search(r'\s*<Scale>[^<]*</Scale>', b)
            if scale == 1.0:
                if has:
                    b = b[:has.start()] + b[has.end():]
            elif has:
                b = re.sub(r'<Scale>[^<]*</Scale>', '<Scale>%s</Scale>' % scale, b, 1)
            else:
                b = re.sub(r'(\s*)(<Orientation>)', lambda m: m.group(1) + '<Scale>%s</Scale>' % scale + m.group(1) + m.group(2), b, 1)
            stats['rescaled'] += 1
        if 'adapted' in rule:
            x, y, z = f['pos'] if f else map(float, re.search(r'<Position>([^<]*)<', b).group(1).split())
            d = f['dir'] if f else float((re.search(r'<Direction>([^<]*)<', b) or [0, 0])[1])
            v = rule.get('var', var)
            over = max(y - ground(*c) for c in corners(GMAP[str(new)][v], x, z, -d, scale or 1))
            if over < ON_GROUND or oid in ADAPT:
                used |= {oid} & ADAPT
                nv = v + rule['adapted']
                b = re.sub(r'<Variation>\d+</Variation>', '<Variation>%d</Variation>' % nv, b, 1) if '<Variation>' in b else \
                    re.sub(r'(</ID>)(\s*)', lambda m: m.group(1) + m.group(2) + '<Variation>%d</Variation>' % nv + m.group(2), b, 1)
                stats['on the ground, adapted'] += 1
            else:
                stats['on a deck or terrace, rigid'] += 1
                print('rigid', oid, os.path.basename(GMAP[str(new)][v]), [round(q, 1) for q in (x, y, z)], 'up to %.2f above the ground' % over)
        if f:
            num = lambda v: ' '.join(repr(float(x)) for x in v)
            b, k1 = re.subn(r'<Position>[^<]*</Position>', '<Position>%s</Position>' % num(f['pos']), b, 1)
            b, k2 = re.subn(r'<Orientation>[^<]*</Orientation>', '<Orientation>%s</Orientation>' % num(f['q']), b, 1)
            assert k1 == 1 and k2 == 1, oid
            if '<Direction>' in b:
                b = re.sub(r'<Direction>[^<]*</Direction>', '<Direction>%r</Direction>' % f['dir'], b, 1)
            else:   # FileDB leaves out a Direction of 0
                b = re.sub(r'(</Position>)(\s*)', lambda m: m.group(1) + m.group(2) + '<Direction>%r</Direction>' % f['dir'] + m.group(2), b, 1)
            stats['fitted'] += 1
    elif guid in FIXED:
        new = FIXED[guid]
    if new is not None:
        b = b.replace('<guid>%d</guid>' % guid, '<guid>%d</guid>' % new, 1)
        stats['guid %d -> %d' % (guid, new)] += 1
    if oid in MOVE:
        mv = MOVE[oid]
        x, z = pier(mv['pier'])
        b, k = re.subn(r'(<Position>)\S+( \S+) \S+(</Position>)', lambda m: '%s%.5f%s %.5f%s' % (m.group(1), x, m.group(2), z, m.group(3)), b, 1)
        assert k == 1
        if 'lean' in mv:
            # flat model with its long side on x: local -x end up on the walkway, local +x end (towards -v) down in the water
            yaw, a = math.atan2(-math.cos(PIER_ROT), math.sin(PIER_ROT)), math.radians(mv['lean'])
            q1, q2 = (0, math.sin(yaw / 2), 0, math.cos(yaw / 2)), (0, 0, math.sin(-a / 2), math.cos(-a / 2))
            q = QMUL(q1, q2)
            b, k = re.subn(r'(<Position>\S+ )\S+( \S+</Position>)', lambda m: '%s%.5f%s' % (m.group(1), mv['y'], m.group(2)), b, 1)
            b, k2 = re.subn(r'<Orientation>[^<]*<', '<Orientation>%s<' % ' '.join('%.8f' % c for c in q), b, 1)
            b, k3 = re.subn(r'<Direction>[^<]*<', '<Direction>%.6f<' % (-yaw % (2 * math.pi)), b, 1)
            assert k == k2 == k3 == 1
        used.add(oid)
    pid = re.search(r'(<ParticipantID>\s*<id>)(\d+)(</id>)', b)
    if pid and (pid.group(2) == OWNER_OLD or new in OWNED):
        b = b[:pid.start(2)] + OWNER_NEW + b[pid.end(2):]
        stats['owner'] += 1
    out.append(b + t[e:last])
    last = s
out.append(t[:last])
t = ''.join(reversed(out))
# object groups / label lists: references to deleted objects
gone, n = set(deleted_ids), 0
def ref(m):
    global n
    n += m.group(1) in gone
    return '' if m.group(1) in gone else m.group(0)
t = re.sub(r'\s*<None>(-?\d+)</None>', ref, t)
assert not gone & set(re.findall(r'-?\d{15,}', t))
stats['group refs removed'] = n
assert used >= DELETE | set(MOVE) | ADAPT, (DELETE | set(MOVE) | ADAPT) - used
# new objects
EXTRA_FILE = __file__.replace('patch_island.py', 'extras.json')
EXTRAS = [e for e in json.load(open(EXTRA_FILE)) if 'guid' in e] + oasis.objects()
ids = [int(x) for x in re.findall(r'<ID>(-?\d+)</ID>', src_t)]
U = lambda v: v & 0xFFFFFFFFFFFFFFFF
low = max(U(i) & 0xFFFFFFFF for i in ids)
high = {}   # sector -> upper 32 bits of a game object that stands in it
def sector(x, z):
    return int(z // 64) * 3 + int(x // 64)
for s, e in blocks:
    b = src_t[s:e]
    i, p = re.search(r'<ID>(-?\d+)</ID>', b), re.search(r'<Position>([^<]*)</Position>', b)
    if i and p and U(int(i.group(1))) >> 60 == 8:
        x, _, z = map(float, p.group(1).split())
        if ((U(int(i.group(1))) >> 48) & 0xFFF) == 4 * sector(x, z):
            high.setdefault(sector(x, z), U(int(i.group(1))) >> 32)
def outer(text, guid):
    s = text.index('<guid>%d</guid>' % guid)
    s = text.rindex('<None>', 0, s)
    depth = 0
    for m in tok.finditer(text, s):
        depth += {'<None>': 1, '</None>': -1}.get(m.group(0), 0)
        if depth == 0:
            return s, m.end()
PLACE = {m.group(1): m.start() for m in re.finditer(r'<ID>(-?\d+)</ID>', t)}
INSERT = []
for ex in EXTRAS:
    s, e = outer(src_t, ex['like'])
    b = src_t[s:e]
    d = math.radians(ex.get('deg', 0))
    if 'pier' in ex:
        x, z = pier(ex['pier'])
        d = -PIER_ROT + math.radians(ex['rel'])
    elif 'pos_m' in ex:
        x, z = 192 - ex['pos_m'][0], ex['pos_m'][1]
        d = -math.radians(ex['deg_m'])
    elif 'center' in ex:
        bb = BBOX[GMAP[str(ex['guid'])][ex.get('var', 0)]]
        cx, cz = (bb['x0'] + bb['x1']) / 2 * ex['scale'], (bb['z0'] + bb['z1']) / 2 * ex['scale']
        x = ex['center'][0] - (cx * math.cos(d) - cz * math.sin(d))
        z = ex['center'][1] - (cx * math.sin(d) + cz * math.cos(d))
    else:
        x, z = ex['pos']
    d %= 2 * math.pi
    y = ex['y'] if 'y' in ex else ground(x, z) + ex.get('dy', 0)
    low += 1
    oid = (high[sector(x, z)] << 32) | low
    oid -= 1 << 64
    assert oid not in ids
    b = b.replace('<guid>%d</guid>' % ex['like'], '<guid>%d</guid>' % ex['guid'], 1)
    b = re.sub(r'<ID>-?\d+</ID>', '<ID>%d</ID>' % oid, b, 1)
    b = re.sub(r'\s*<(Variation|ObjectFolderID|Direction)>[^<]*</\1>', '', b)
    b = re.sub(r'\s*<Scale>[^<]*</Scale>', '', b, 1)
    tail = lambda tag, v: lambda m: m.group(1) + m.group(2) + '<%s>%s</%s>' % (tag, v, tag) + m.group(2)
    if ex.get('var'):
        b = re.sub(r'(</ID>)(\s*)', tail('Variation', ex['var']), b, 1)
    b, k1 = re.subn(r'<Position>[^<]*</Position>', '<Position>%.5f %.5f %.5f</Position>' % (x, y, z), b, 1)
    if d:
        b = re.sub(r'(</Position>)(\s*)', tail('Direction', '%.6f' % d), b, 1)
    b, k2 = re.subn(r'(\s*)<Orientation>[^<]*</Orientation>', lambda m: (m.group(1) + '<Scale>%s</Scale>' % ex['scale'] if ex.get('scale', 1) != 1 else '')
                    + m.group(1) + '<Orientation>0 %.7f 0 %.7f</Orientation>' % (-math.sin(d / 2), math.cos(d / 2)), b, 1)
    assert k1 == 1 and k2 == 1
    # next to the first object of the output that sits in the same bucket (the clone source may be gone or renamed)
    k = starts.index(s)
    near = (re.search(r'<ID>(-?\d+)</ID>', src_t[slice(*blocks[j])]) for d_ in range(len(blocks)) for j in {k + d_, k - d_} if 0 <= j < len(blocks))
    i = next(PLACE[m.group(1)] for m in near if m and m.group(1) in PLACE)
    INSERT.append((t.rindex('<None>', 0, i), b + '\n                  '))
    stats['new objects'] += 1
parts, last = [], 0
for i, b in sorted(INSERT, key=lambda v: v[0]):
    parts += [t[last:i], b]
    last = i
t = ''.join(parts) + t[last:]
# runtime grass and pebbles: the desert set of all other Orient islands
t, k = re.subn(r'(<VegetationPropSetName>)Colony02(</VegetationPropSetName>)', r'\1DLC10_Scenario02\2', t)
assert k == 1, 'VegetationPropSetName'
open(dst, 'w', encoding='utf-8', newline='').write(t)
for k, v in sorted(stats.items(), key=lambda kv: str(kv[0])):
    print(v, k)
