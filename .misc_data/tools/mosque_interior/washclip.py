"""python washclip.py <work dir>: the clip of the people on the benches round the courtyard fountain -> units/orient/1404/wash/: the clip and one unit file per body.
Legs and rest pose of the vanilla clip m_normal_sit_still_01; body and arms are posed here: hands under the tap, face, left and right forearm, back to rest.
Model space of a unit: +x forward, +y up, +z its left; 1 = 2 units of the building at scale .5. Needs C:/tools/rdm4-bin.exe and the extracted vanilla files."""
import glob, json, re, shutil, struct, subprocess, sys, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); MOD = os.path.normpath(HERE + '/../../..'); U = MOD + '/data/graphics/units/orient/1404/'
STILL = 'D:/anno_data/1800/data/graphics/units/inhabitants/shared_animations/normal/sitdown/m_normal_sit_still_01.rdm'
TAP = np.array([.104, .250, .0]); FPS = 20; LEAN = 24
F = {5126: '<f4', 5123: '<u2', 5121: 'u1', 5125: '<u4'}; NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
def qm(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float); return np.r_[a[3] * b[:3] + b[3] * a[:3] + np.cross(a[:3], b[:3]), a[3] * b[3] - a[:3] @ b[:3]]
qc = lambda q: np.asarray(q) * [-1, -1, -1, 1]
def qr(q, v): u = np.asarray(q)[:3]; t = 2 * np.cross(u, v); return v + q[3] * t + np.cross(u, t)
def axis(v, deg): a = np.radians(deg) / 2; return np.r_[np.array(v, float) * np.sin(a), np.cos(a)]
def arc(a, b):
    """shortest rotation from direction a to b"""
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b); q = np.r_[np.cross(a, b), 1 + a @ b]; return q / np.linalg.norm(q)
def mix(a, b, w): b = b if a @ b >= 0 else -b; q = a * (1 - w) + b * w; return q / np.linalg.norm(q)
class Rig:
    def __init__(s, p):
        b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = s.j = json.loads(b[20:20 + n]); s.bin = b[28 + n:]; N = j['nodes']; s.name = [x.get('name') for x in N]; s.id = {x: i for i, x in enumerate(s.name)}; s.par = [-1] * len(N)
        for i, x in enumerate(N):
            for c in x.get('children', []): s.par[c] = i
        s.r = np.array([x.get('rotation', [0, 0, 0, 1]) for x in N], float); s.t = np.array([x.get('translation', [0, 0, 0]) for x in N], float)
        for c in j['animations'][0]['channels']:                                                                     # first key of the rest clip
            v = s.acc(j['animations'][0]['samplers'][c['sampler']]['output'])[0]; getattr(s, c['target']['path'][0])[c['target']['node']] = v if c['target']['path'] in ('rotation', 'translation') else 0
        s.order = []; s.walk(s.id['Bip01'])
    def walk(s, i): s.order.append(i); [s.walk(c) for c in s.j['nodes'][i].get('children', [])]
    def acc(s, i):
        a = s.j['accessors'][i]; v = s.j['bufferViews'][a['bufferView']]; d = np.dtype(F[a['componentType']]); n = NC[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride', 0) or n * d.itemsize
        return np.stack([np.frombuffer(s.bin, d, n, o + k * st) for k in range(a['count'])]).astype(float)
    def fk(s, r):
        R, Q = {}, {}
        for i in s.order:
            p = s.par[i]
            if p in R: R[i] = qm(R[p], r[i]); Q[i] = Q[p] + qr(R[p], s.t[i])
            else: R[i], Q[i] = r[i], s.t[i]
        return R, Q
    def turn(s, r, bone, q):
        """turns a bone by a world rotation; its children follow"""
        i = s.id['Bip01 ' + bone]; R, _ = s.fk(r); r = r.copy(); r[i] = qm(qc(R[s.par[i]]), qm(q, R[i])); return r
    def reach(s, r, side, goal, w):
        """two-bone reach of a hand, elbow down and outwards; w = share of the reach against the rest pose"""
        k = 1 if side == 'L' else -1; n = [s.id[f'Bip01 {side} {b}'] for b in ('UpperArm', 'Forearm', 'Hand')]; q = r; R, Q = s.fk(r); S, E, H = (Q[i] for i in n); a, b = np.linalg.norm(E - S), np.linalg.norm(H - E)
        d = goal - S; l = min(np.linalg.norm(d), (a + b) * .995); d = d / np.linalg.norm(d); x = (a * a - b * b + l * l) / (2 * l); h = np.sqrt(max(a * a - x * x, 0)); pole = np.array([-.15, -1, .55 * k]); pole -= d * (pole @ d); pole /= np.linalg.norm(pole)
        q = s.turn(q, f'{side} UpperArm', arc(E - S, d * x + pole * h)); _, Q = s.fk(q); q = s.turn(q, f'{side} Forearm', arc(Q[n[2]] - Q[n[1]], S + d * l - Q[n[1]])); out = r.copy()
        for i in n[:2]: out[i] = mix(r[i], q[i], w)
        return out
ease = lambda x: (lambda c: c * c * (3 - 2 * c))(np.clip(x, 0, 1))
# seconds: start of each part, the last value is the end of the clip
REST, HANDS, FACE, RINSE, LEFT, RIGHT, LAST, BACK, END = 0, 1.0, 3.6, 6.0, 7.2, 9.7, 12.2, 13.2, 14.4
def pose(s, t):
    go = ease(t / HANDS) * (1 - ease((t - BACK) / (END - BACK))); face = ease((t - FACE + .5) / .8) * (1 - ease((t - RINSE + .5) / .8)); lf = ease((t - LEFT) / .5) * (1 - ease((t - RIGHT + .4) / .5)); rf = ease((t - RIGHT) / .5) * (1 - ease((t - LAST + .4) / .5))
    r = s.turn(s.r, 'Spine1', axis((0, 0, 1), -LEAN * go + 7 * face)); r = s.turn(r, 'Head', axis((0, 0, 1), -10 * go - 8 * face)); r = s.turn(r, 'Neck', axis((0, 1, 0), 6 * (rf - lf)))
    _, Q = s.fk(r); f = Q[s.id['Bip01 Head']] + [.068, -.022, 0]; rub = np.sin(2 * np.pi * 1.6 * t); goal = {}
    for side, k in (('L', 1), ('R', -1)): goal[side] = (TAP + [.010 * k * rub, .006 * rub * k, .017 * k]) * (1 - face) + (f + [0, .016 * np.sin(2 * np.pi * 1.1 * t), .022 * k]) * face
    for w, a, b, k in ((lf, 'L', 'R', 1), (rf, 'R', 'L', -1)):                                    # arm a under the tap, hand b strokes it
        if w <= 0: continue
        goal[a] = goal[a] * (1 - w) + (TAP + [.012, .012, .035 * k]) * w; q = s.reach(r, a, goal[a], go); _, P = s.fk(q); h, e = P[s.id[f'Bip01 {a} Hand']], P[s.id[f'Bip01 {a} Forearm']]; g = .5 - .5 * np.cos(2 * np.pi * .8 * (t - (LEFT if a == 'L' else RIGHT)))
        goal[b] = goal[b] * (1 - w) + (h + (e - h) * .75 * g + [.004, .026, -.012 * k]) * w
    for side in 'LR': r = s.reach(r, side, goal[side], go)
    return r
def glb(s, keys, times, path):
    j = json.loads(json.dumps(s.j)); data = [s.bin]; off = len(s.bin); arm = s.id.get('armature')
    def add(a, kind):
        nonlocal off
        pad = -off % 4; data.append(b'\0' * pad); off += pad; b = np.asarray(a, '<f4').tobytes(); j['bufferViews'].append(dict(buffer=0, byteOffset=off, byteLength=len(b))); data.append(b); off += len(b); x = dict(bufferView=len(j['bufferViews']) - 1, componentType=5126, count=len(a), type=kind)
        if kind == 'SCALAR': x.update(min=[float(min(a))], max=[float(max(a))])
        j['accessors'].append(x); return len(j['accessors']) - 1
    ti = add(times, 'SCALAR'); an = dict(name='clip', channels=[], samplers=[])
    for i in s.order:
        q = keys[:, i].copy()
        for k in range(1, len(q)): q[k] *= 1 if q[k] @ q[k - 1] >= 0 else -1
        for p, v, kind in (('rotation', q, 'VEC4'), ('translation', np.tile(s.t[i], (len(q), 1)), 'VEC3')): an['samplers'].append(dict(input=ti, output=add(v, kind), interpolation='LINEAR')); an['channels'].append(dict(sampler=len(an['samplers']) - 1, target=dict(node=i, path=p)))
    j['animations'] = [an]
    if arm is not None: kids = j['nodes'][arm].pop('children', []); j['nodes'][arm]['name'] = 'mesh'; j['scenes'][0]['nodes'] = [arm] + kids                # else rdm4 writes a 32nd track
    b = b''.join(data); b += b'\0' * (-len(b) % 4); j['buffers'] = [dict(byteLength=len(b))]; t = json.dumps(j).encode(); t += b' ' * (-len(t) % 4); open(path, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(t) + len(b)) + struct.pack('<I4s', len(t), b'JSON') + t + struct.pack('<I4s', len(b), b'BIN\0') + b)
def units(still, wash):
    """copies of the four men with normal build whose sequence 1000 = sitting still and 3000 = washing (new sequence numbers do not work in the game); lengths in ms"""
    out = []
    for f in sorted(glob.glob(glob.escape(MOD) + '/data/graphics/units/orient/inhabitants/residents/residence_colony_02_tier_0[12]_normal_m_0[12]/*.cfg')):
        b = open(f, 'rb').read(); body = re.search(rb'1404/(\w+)/maps/', b).group(1).decode(); a0 = b.index(b'<Animations>'); a1 = b.index(b'</Animations>', a0); n = b[a0:a1].count(b'ANIMATION</ConfigType>'); new = b''
        for k, (seq, clip, ms) in enumerate(((1000, STILL.split('1800/')[1], still), (3000, 'data/graphics/units/orient/1404/wash/anim/wash_seated.rdm', wash))):
            new += b'<Config><ConfigType>ANIMATION</ConfigType>\r\n<FileName>%s</FileName>\r\n<LoopCount>0</LoopCount>\r\n<Scale>1.000000</Scale>\r\n</Config>\r\n' % clip.replace('/', '\\').encode()
            b, c = re.subn(rb'(<SequenceID>%d</SequenceID>\r\n.*?)<Track>.*?</Track>\r\n(?=</Config>)' % seq, lambda m: m.group(1) + b'<Track><TrackID>1</TrackID>\r\n<TrackElement><Type>0</Type>\r\n<StartTime>0</StartTime>\r\n<EndTime>%d</EndTime>\r\n<ModelID>0</ModelID>\r\n<AnimationID>%d</AnimationID>\r\n</TrackElement>\r\n</Track>\r\n' % (ms, n + k), b, count=1, flags=re.S); assert c == 1, (f, seq)
        b = b[:a1] + new + b[a1:]; g = U + 'wash/' + body; open(g + '.cfg', 'wb').write(b); shutil.copyfile(f[:-4] + '.ifo', g + '.ifo'); out.append(body)
    assert out == ['nomad01', 'nomad02', 'envoy01', 'envoy02'], out; return out
RDM4 = lambda *a: subprocess.run(['C:/tools/rdm4-bin.exe', *a, '--force'], check=True, capture_output=True)
if __name__ == '__main__':
    W = sys.argv[1] + '/wash'; os.makedirs(W, exist_ok=True); body = U + 'nomad01/rdm/nomad01_t1_normal_m_01.rdm'; RDM4('-i', body, '-s', '-a', '-m', STILL, '-o', W + '/still.glb'); s = Rig(W + '/still.glb')
    n = int(round(END * FPS)); times = np.arange(n + 1) / FPS; keys = np.array([pose(s, t) for t in times]); glb(s, keys, times, W + '/clip.glb'); RDM4('-i', W + '/clip.glb', '-s', '-a', '--no_transform', '-g', 'P4h_N4b_G4b_B4b_T2h_I4b', '-o', W)
    b = open(W + '/anim_0.rdm', 'rb').read(); assert b'armature' not in b and b.count(b'Bip01') >= 29; os.makedirs(U + 'wash/anim', exist_ok=True); open(U + 'wash/anim/wash_seated.rdm', 'wb').write(b)
    RDM4('-i', body, '-s', '-a', '-m', U + 'wash/anim/wash_seated.rdm', '-o', W + '/out.glb'); print(len(b), 'bytes,', END, 's,', len(times), 'keys')                      # out.glb: what the game gets, for previews
    print(*units(6666, int(END * 1000)))
