"""Dump the placed objects of an island gamedata.xml as JSON.
usage: python objects.py <gamedata.xml> <out.json>
Each entry: guid, id, var, pos [x,y,z], dir, scale, q [x,y,z,w] (Mesh/Orientation), pid (participant)."""
import re, sys, json, struct
t = open(sys.argv[1], encoding='utf-8').read()
out = []
starts = [m.start() for m in re.finditer(r'<None>\s*<guid>\d+</guid>', t)]
for k, s in enumerate(starts):
    e = starts[k + 1] if k + 1 < len(starts) else min(len(t), s + 6000)
    b = t[s:e]
    def f(tag, cast=str, default=None):
        m = re.search(r'<%s>([^<]*)</%s>' % (tag, tag), b)
        return cast(m.group(1)) if m else default
    vec = lambda v: [float(x) for x in v.split()]
    def scl(v):
        v = v.strip()
        if re.fullmatch(r'[0-9A-Fa-f]{24}', v):
            return list(struct.unpack('<3f', bytes.fromhex(v)))
        x = float(v)
        return [x, x, x]
    pid = re.search(r'<ParticipantID>\s*<id>(\d+)</id>', b)
    out.append(dict(guid=f('guid', int), id=f('ID'), var=f('Variation', int, 0), pos=f('Position', vec),
                    dir=f('Direction', float, 0.0), scale=f('Scale', scl, [1.0, 1.0, 1.0]), q=f('Orientation', vec),
                    pid=int(pid.group(1)) if pid else None))
json.dump(out, open(sys.argv[2], 'w'))
print(len(out), 'objects')
# heightmap
m = re.search(r'<HeightMap>\s*<Width>(\d+)</Width>\s*<Height>(\d+)</Height>\s*<HeightMap>([^<]*)', t)
if m:
    w, h = int(m.group(1)), int(m.group(2))
    vals = [int(x) for x in m.group(3).split()]
    vals = [(v - 65536 if v > 32767 else v) / 128 for v in vals]
    json.dump(dict(w=w, h=h, y=[round(v, 3) for v in vals]), open(sys.argv[2].replace('.json', '_height.json'), 'w'))
    print('heightmap', w, h, min(vals), max(vals))
