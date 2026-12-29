"""Fit every replacement model into the footprint of the Enbesa object it replaces.

python fit.py <vanilla objects.json>     (objects.py dump of the vanilla gamedata; needs out/bbox.json from bbox.js,
                                           out/old_variations.json, out/guidmap.json, out/island_map.json)
Writes out/fit.json: object ID -> {var, scale, q [x,y,z,w], dir, pos} for patch_island.py.

Like Angereb, the island uses miniature huts (0.7-1.7 wide); the mod's buildable houses are ~3 wide. Dropped in at the
old scale they hung over the terraces and cut into their neighbours (seen in game 2026-12-22). For each object the
candidate model and a 0 / 90 degree turn are chosen that cover most of the old footprint box when scaled uniformly to
fit inside it; the box centres are aligned. Near-equal candidates rotate for variety.
"""
import json, math, sys, os, collections
HERE = os.path.dirname(os.path.abspath(__file__))
O = lambda f: os.path.join(HERE, 'out', f)
objs = json.load(open(sys.argv[1]))
bbox = json.load(open(O('bbox.json')))
oldvar = json.load(open(O('old_variations.json')))
gmap = json.load(open(O('guidmap.json')))
imap = json.load(open(O('island_map.json')))

def qmul(a, b):
    ax, ay, az, aw = a; bx, by, bz, bw = b
    return [aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz]
def qrot(q, v):
    qx, qy, qz, qw = q; vx, vy, vz = v
    tx, ty, tz = 2 * (qy * vz - qz * vy), 2 * (qz * vx - qx * vz), 2 * (qx * vy - qy * vx)
    return [vx + qw * tx + (qy * tz - qz * ty), vy + qw * ty + (qz * tx - qx * tz), vz + qw * tz + (qx * ty - qy * tx)]
def box(cfg, turn):
    b = bbox[cfg]
    if turn:   # +90 deg about y: (x, z) -> (z, -x)
        return b['z0'], b['z1'], -b['x1'], -b['x0']
    return b['x0'], b['x1'], b['z0'], b['z1']

OVER = 1.12   # the old boxes are walls without eaves; a little overhang is fine
fit, stats, pick_n = {}, collections.defaultdict(list), collections.Counter()
for o in objs:
    g = str(o['guid'])
    if g not in oldvar or g not in imap or 'new' not in imap[g]:
        continue
    new = str(imap[g]['new'])
    old_cfg = oldvar[g][o['var'] or 0]
    if old_cfg not in bbox:
        print('no box for', old_cfg); continue
    ob = bbox[old_cfg]
    s_old = o['scale'][0]
    Wo, Do = (ob['x1'] - ob['x0']) * s_old, (ob['z1'] - ob['z0']) * s_old
    co = [(ob['x0'] + ob['x1']) / 2 * s_old, 0, (ob['z0'] + ob['z1']) / 2 * s_old]
    cands = []
    for vi, cfg in enumerate(gmap[new][:imap[g].get('adapted')]):      # the terrain-adapted twins follow behind
        if cfg not in bbox or cfg in [c[3] for c in cands]:
            continue
        for turn in (0, 1):
            x0, x1, z0, z1 = box(cfg, turn)
            s = min(Wo / (x1 - x0), Do / (z1 - z0)) * OVER
            s = min(s, 0.62)                          # people and the caravanserai stand here at 0.55
            cover = s * s * (x1 - x0) * (z1 - z0) / (Wo * Do)
            cover -= max(0.0, 0.45 - s) * 4           # toy houses look wrong next to them
            cands.append((cover, vi, turn, cfg, s, ((x0 + x1) / 2, (z0 + z1) / 2)))
    best = max(c[0] for c in cands)
    good = sorted((c for c in cands if c[0] >= best - 0.18), key=lambda c: (c[1], c[2]))
    cover, vi, turn, cfg, s, cn = good[pick_n[g] % len(good)]
    pick_n[g] += 1
    q = o['q'] or [0, math.sin(-o['dir'] / 2), 0, math.cos(-o['dir'] / 2)]
    d = qrot(q, [co[0] - s * cn[0], 0, co[2] - s * cn[1]])
    pos = [o['pos'][0] + d[0], o['pos'][1] + d[1], o['pos'][2] + d[2]]
    a = math.pi / 2 if turn else 0
    q2 = qmul(q, [0, math.sin(a / 2), 0, math.cos(a / 2)])
    fit[o['id']] = dict(var=vi, scale=round(s, 4), q=[round(x, 7) for x in q2], dir=round((o['dir'] - a) % (2 * math.pi), 6), pos=[round(x, 5) for x in pos])
    stats[new].append((s, cover))
json.dump(fit, open(O('fit.json'), 'w'), indent=0)
for new, v in stats.items():
    ss = sorted(x[0] for x in v)
    print(new, len(v), 'objects  scale min %.2f median %.2f max %.2f   mean cover %.0f%%' % (ss[0], ss[len(ss) // 2], ss[-1], 100 * sum(x[1] for x in v) / len(v)))
