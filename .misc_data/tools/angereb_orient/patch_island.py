"""Turn the vanilla Angereb gamedata.xml into Karim's Orient island.

python patch_island.py <vanilla gamedata.xml> <out gamedata.xml> [out/island_map.json]

- objects listed in island_map.json (written by build.py) get their Orient GUID (or several in turn), variation and
  scale, or are deleted
  (ruins, quest clutter, Enbesa quest crowds); a deleted object's ID is also taken out of the object groups
- kontor and quest lighthouse become Karim's assets (cannon towers are deleted via island_map.json); everything that belonged to
  Africa_Angereb (participant 100) now belongs to Mod13 (183)
- the directly placed Enbesa residents become the mod's Orient inhabitants
- out/fit.json (fit.py): replacement models get their own model choice, turn, scale and centre so they stay inside
  the footprint of the object they replace
"""
import re, sys, json, collections, os

src, dst = sys.argv[1], sys.argv[2]
imap = json.load(open(sys.argv[3] if len(sys.argv) > 3 else __file__.replace('patch_island.py', 'out/island_map.json')))
FIT_FILE = __file__.replace('patch_island.py', 'out/fit.json')
FIT = json.load(open(FIT_FILE)) if os.path.exists(FIT_FILE) else {}   # per object: model, turn, scale, centre (fit.py)
OWNER_OLD, OWNER_NEW = '100', '183'          # ParticipantID dataset: Africa_Angereb -> Mod13
FIXED = {
    123720: 1404008201,                      # fortress kontor -> Karim's caravanserai
    119407: 1404008204,                      # quest lighthouse
    117772: 1404002050, 117774: 1404002051, 117775: 1404002047, 101966: 1404002046,   # residents -> Orient copies
}
OWNED = {1404008201, 1404008204}

t = open(src, encoding='utf-8').read()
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
stats = collections.Counter()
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
    if rule and rule.get('delete'):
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
        rule = {'new': rule['new'], 'var': f['var'], 'scale': f['scale']}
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
    pid = re.search(r'(<ParticipantID>\s*<id>)(\d+)(</id>)', b)
    if pid and (pid.group(2) == OWNER_OLD or new in OWNED):
        b = b[:pid.start(2)] + OWNER_NEW + b[pid.end(2):]
        stats['owner'] += 1
    out.append(b + t[e:last])
    last = s
out.append(t[:last])
t = ''.join(reversed(out))
# object groups / label lists: references to deleted objects
n = 0
for oid in deleted_ids:
    t, k = re.subn(r'\s*<None>%s</None>' % re.escape(oid), '', t)
    n += k
    assert oid not in t, oid
stats['group refs removed'] = n
open(dst, 'w', encoding='utf-8', newline='').write(t)
for k, v in sorted(stats.items(), key=lambda kv: str(kv[0])):
    print(v, k)
