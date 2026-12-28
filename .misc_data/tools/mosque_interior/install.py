"""python install.py <work dir>: mesh, material, lights, candle flames, walk areas and worshippers of the prayer hall, water in the courtyard basin -> s_sultan_mosque.{cfg,ifo,fc} and, with a crowd, s_sultan_mosque_pilgrimage.{cfg,ifo,fc}.
Safe to run again: earlier entries of this script are replaced. <work dir> holds interior.npz and s_sultan_mosque_lod0.rdm."""
import struct, sys, os, re, math, shutil, numpy as np, rdmio
HERE = os.path.dirname(os.path.abspath(__file__)); REL = 'data/graphics/1404_import/buildings/public/south/sultan_mosque/'
DIR = os.path.normpath(os.path.join(HERE, *['..'] * 3, REL)) + os.sep; S = 's_sultan_mosque'; H = S + '_hall'
FOUNTAIN = os.path.normpath(DIR + '../../../ornament/south/fountain_01/s_fountain_01.cfg')                          # its water material is used for the basin
# walkable for feedback units and for the player in first person: x0, x1, z0, z1 on the vanilla 0.25 grid; every one overlaps or touches the next
MID = [(-.25, .25, -.5, 1.5), (-1, 1, -.25, .25), (-1, .5, 1.5, 2), (-1, 1, 2, 4.75), (-1, .5, 4.75, 5.5),
       (-.5, .5, .75, 1.25), (-1, -.5, .5, 1.5), (.5, 1, .5, 1.5)]                          # beside the kursi, between the columns of the dikka, below its wings
SIDE = [(1.75, 2, -.5, -.25), (2.5, 2.75, -.5, -.25), (1.75, 2.75, -.25, .25), (2, 2.5, .25, .75),            # arcade and side doors
        (1.75, 2.5, .5, 5.5), (2.5, 2.75, .75, 1.25), (2.5, 3, 2, 2.25), (2.5, 3, 3.75, 4), (2.5, 3, 4.75, 5.5),  # aisle
        (1, 1.75, .75, 1), (1, 1.75, 2, 4)]                                                 # nave to aisle
AREAS = MID + SIDE + [(-b, -a, c, d) for a, b, c, d in SIDE] + [(-1.75, -1, 4.75, 5.25), (1.25, 1.75, 4.75, 5.25)]    # the minbar stands on the right
OLD = [(-.25, .25, -.5, .75), (-1, 1, .5, 4.75), (-1, 1, 1.5, 4.75), (.5, 1, .5, 1)]                                        # areas of earlier versions, removed from the .ifo
RUG = lambda i, j: ((i + .5) * 6 / 14, .64 + (j + .5) * (5.53 - .64) / 8)                     # centre of a prayer rug of the carpet (model.py), i from the middle to the side, j from the door
PRAY = [(s * x, z) for j in (6, 5) for i in (0, 1) for x, z in (RUG(i, j),) for s in (-1, 1)] + [(s * x, z) for j in (3, 4) for x, z in (RUG(4, j),) for s in (-1, 1)] + [(0, RUG(0, 7)[1])]                   # the front one on the axis of the mihrab, between two rugs (user)
BENCH = dict(top=.0975, seat=(.378, .461), half=.172, at=.082, sit=.368)     # benches on the step round the courtyard fountain, one per side: height above the step, front and back edge and seats as distance from the axis / from the middle of the side; sit = feet of the people (washclip.py)
STEP, FX, FZ = .117, 0, -3.0117                                              # top of the step, axis of the fountain
SEATS = [(0, 1), (2, -1), (3, 1), (5, -1)]     # side, left or right seat: taken ones, the other eight stay free (user: half of the eight before)
# the crowded version for pilgrimages (user, 2026-12-28): <mosque>_pilgrimage.{cfg,ifo,fc}; spots that touch anything solid are dropped by clear()
CROWD = '_pilgrimage'
CROWD_HALL = [(s * x, z) for j in range(6, 0, -1) for i in range(7) if (i, j) != (0, 1) for x, z in (RUG(i, j),) for s in (-1, 1)] + [PRAY[-1]]     # every rug but the row at the doors and the way in; the front row is the leader's
ROWS = [-1.10 - .61 * k for k in range(8)]
CROWD_YARD = [(s * (.45 + .43 * i), z) for z in ROWS for i in range(6) for s in (-1, 1) if not (i == 5 and -2.4 < z < -1.6)]                          # rows; the axis and the side gates stay free
CROWD_ARCADE = [(s * 3.42, z) for z in ROWS[3:] for s in (-1, 1)] + [(s * (1.31 + .43 * i), -6.12) for i in range(4) for s in (-1, 1)]               # under the arcades
LIGHTS = [('big', 0, 1.25, 2.99)] + [('small', 0, 1.7, 1.0)] + [('small', x, 1.3, z) for x, z in ((-2.2, 2.99), (2.2, 2.99), (0, 4.98), (-2.27, .95), (2.27, .95), (-2.27, 5.06), (2.27, 5.06))]
CANDLES = [('candle', s * .62, .70, 5.62) for s in (-1, 1)]                               # tops of the two candles, model.py
SIZE = dict(big=(2.6, 1.3), small=(1.5, .9), candle=(.8, .6))                                                                     # range, brightness
def read(p): return open(p, 'rb').read()
def save(p, b, log=[]):
    assert b'\r\n' in b and not re.search(rb'(?<!\r)\n', b), 'line ends of ' + p
    open(p, 'wb').write(b)
crlf = lambda s: s.replace('\r', '').replace('\n', '\r\n').encode('ascii')
def once(b, old, new): assert b.count(old) == 1, (b.count(old), old); return b.replace(old, new)
def cfg():
    p = DIR + S + '.cfg'; b = read(p)
    b = re.sub(rb'\t\t<Config>\r\n\t\t\t<ConfigType>MODEL</ConfigType>(?:(?!<ConfigType>MODEL).)*?<Name>(?:prayer_hall|basin_rim|basin_water|shoe_racks)</Name>.*?\r\n\t\t</Config>\r\n', b'', b, flags=re.S)
    b = re.sub(rb'\t\t<Config>\r\n\t\t\t<ConfigType>FILE</ConfigType>(?:(?!<ConfigType>FILE).)*?<Name>hall_light_\d+</Name>.*?\r\n\t\t</Config>\r\n', b'', b, flags=re.S)
    k = b.index(b'<Models>'); models = b[k:b.index(b'</Models>')].decode(); one = re.search(r'\t\t<Config>\r\n\t\t\t<ConfigType>MODEL.*?\r\n\t\t</Config>\r\n', models, re.S).group(0)
    assert one.count('<Config>') == 3 and one.count('</Config>') == 3
    rim = one.replace(f'rdm/{S}_lod0.rdm', f'rdm/{S}_basin_lod0.rdm').replace('<Name></Name>', '<Name>basin_rim</Name>', 1)        # the mosque's own stone
    w = re.search(r'\t\t<Config>\n\t\t\t<ConfigType>MODEL</ConfigType>(?:(?!<ConfigType>MODEL).)*?fountain_01_water\.rdm.*?\n\t\t</Config>\n', read(FOUNTAIN).decode().replace('\r', ''), re.S).group(0)
    water = re.sub(r'<FileName>[^<]*', f'<FileName>{REL}rdm/{S}_basin_water_lod0.rdm', w, count=1).replace('<Name></Name>', '<Name>basin_water</Name>', 1); assert water.count('<Config>') == 3 and '<ShaderID>7<' in water
    for a, c in ((f'rdm/{S}_lod0.rdm', f'rdm/{H}_lod0.rdm'), ('<Name></Name>', '<Name>prayer_hall</Name>'), ('<cParallaxScale>1.000000<', f'<cParallaxScale>{rdmio.SCALE:.6f}<'), ('<HEIGHT_MAP_ENABLED>0<', '<HEIGHT_MAP_ENABLED>1<'), ('<cHeightMap></cHeightMap>', f'<cHeightMap>{REL}maps/{H}_height.png</cHeightMap>'), *((f'maps/{S}_{t}.png', f'maps/{H}_{t}.png') for t in ('diff', 'norm', 'metal', 'mask'))): assert one.count(a) == 1, a; one = one.replace(a, c)
    assert '<PARALLAX_MAPPING_ENABLED>1<' in one and '<SELF_SHADOWING_ENABLED>1<' in one
    b = once(b, b'\r\n\t</Models>', b'\r\n' + (one + rim).encode() + crlf(water) + b'\t</Models>'); f = ''
    for i, (kind, x, y, z) in enumerate(LIGHTS + CANDLES): f += f'''\t\t<Config>
\t\t\t<ConfigType>FILE</ConfigType>
\t\t\t<Transformer>
\t\t\t\t<Config>
\t\t\t\t\t<ConfigType>ORIENTATION_TRANSFORM</ConfigType>
\t\t\t\t\t<Conditions>0</Conditions>
\t\t\t\t\t<Position.x>{x:.6f}</Position.x>
\t\t\t\t\t<Position.y>{y:.6f}</Position.y>
\t\t\t\t\t<Position.z>{z:.6f}</Position.z>
\t\t\t\t\t<Rotation.x>0.000000</Rotation.x>
\t\t\t\t\t<Rotation.y>0.000000</Rotation.y>
\t\t\t\t\t<Rotation.z>0.000000</Rotation.z>
\t\t\t\t\t<Rotation.w>1.000000</Rotation.w>
\t\t\t\t\t<Scale>1.000000</Scale>
\t\t\t\t</Config>
\t\t\t</Transformer>
\t\t\t<Name>hall_light_{i + 1:02d}</Name>
\t\t\t<FileName>{REL}{H}_light_{kind}.cfg</FileName>
\t\t\t<AdaptTerrainHeight>1</AdaptTerrainHeight>
\t\t</Config>
'''
    b = once(b, b'\r\n\t</Files>', b'\r\n' + crlf(f) + b'\t</Files>')
    b = re.sub(rb'(<Particles>).*?(\r\n    </Particles>)', rb'\1\r\n\2', b, count=1, flags=re.S)                 # the mosque itself has none
    q = re.search(r'\n        <Config>\n            <ConfigType>PARTICLE.*?\n        </Config>', read(FOUNTAIN).decode().replace('\r', ''), re.S).group(0); assert q.count('<Config>') == 2 and 'water_fountain01.rdp' in q
    for t, v in (('Scale', SPRAY[0]), ('Position.y', SPRAY[1]), ('Position.z', -3.0117), ('TimeScale', SPRAY[2])): q, n = re.subn(f'<{t}>[^<]*', f'<{t}>{v:.6f}', q); assert n == 1, t
    save(p, once(b, b'\r\n    </Particles>', crlf(q.replace('<Name></Name>', '<Name>basin_spray</Name>')) + b'\r\n    </Particles>'))
SPRAY = .075, .276 - 2.2 * .075, 2.6      # scale, height, speed: the drops show from 2.2 on, which is where the jet must leave the water (as in vanilla); roof at .99
FIRE = (('smoke_fog_steam/smoke_light_small_01_loop', -.012, .10, (1, 1, 1), .5), ('fire_explosion/fire_moveable_01', .008, .07, (2.117647, 1.623529, .114706), .48))
def particles():
    """flame and smoke of the Enbesa market torch (dlc06 street_lamp_02_01.cfg) in candle size; that one burns at night only, this one always"""
    s = '<Particles>'
    for name, y, k, c, a in FIRE:
        s += f'<Config><ConfigType>PARTICLE</ConfigType>\n<Transformer><Config><ConfigType>ORIENTATION_TRANSFORM</ConfigType>\n<Conditions>0</Conditions>\n<Position.x>0.000000</Position.x>\n<Position.y>{y:.6f}</Position.y>\n<Position.z>0.000000</Position.z>\n' + ''.join(f'<Rotation.{q}>{float(q == "w"):.6f}</Rotation.{q}>\n' for q in 'xyzw')
        s += f'<Scale>{k:.6f}</Scale>\n</Config>\n</Transformer>\n<Name></Name>\n<FileName>data/graphics/effects/particles/{name}.rdp</FileName>\n<TimeScale>2.000000</TimeScale>\n<WindImpact>0.000000</WindImpact>\n<ReceiveShadows>0</ReceiveShadows>\n<SoftParticlesEnabled>0</SoftParticlesEnabled>\n<EarlyPass>0</EarlyPass>\n<IsEmitterBound>1</IsEmitterBound>\n<UseDepthBias>0</UseDepthBias>\n<AdaptTerrainHeight>0</AdaptTerrainHeight>\n<DelayFadeOut>0</DelayFadeOut>\n<AlwaysVisible>0</AlwaysVisible>\n<DarkenAtNight>1</DarkenAtNight>\n'
        s += '<Color>' + ''.join(f'<{q}>{x:.6f}</{q}>\n' for q, x in zip('xyz', c)) + f'</Color>\n<Alpha>{a:.6f}</Alpha>\n<TextureAtlas></TextureAtlas>\n</Config>\n'
    return s + '</Particles>\n'
def basin(W):
    """inner stone rim and water of the washing basin in the courtyard: a hexagon round (0, -3.012) whose shell is open at the top; benches and taps round it"""
    a = np.arange(7) * math.pi / 3; R, Y = .2688, .2981; ring = lambda r, y: np.c_[r * np.cos(a), np.full(7, y), -3.0117 + r * np.sin(a)]; P, N, UV, I = [], [], [], []; n = 0
    for lo, hi, k in ((ring(R, Y), ring(.236, Y), 0), (ring(.236, Y), ring(.236, .25), 1)):
        for i in range(6):
            m = (a[i] + a[i + 1]) / 2; nn = [[0, 1, 0], [-math.cos(m), 0, -math.sin(m)]][k]; q = np.array([lo[i], lo[i + 1], hi[i + 1], hi[i]]); P.append(q); N.append([nn] * 4); u = .2009 + .0215 * (i % 3); UV.append([(u, (.3640, .3602)[k]), (u + .0149, (.3640, .3602)[k]), (u + .0137, (.3602, .3570)[k]), (u + .0012, (.3602, .3570)[k])])
            t = [[0, 1, 2], [0, 2, 3]]; f = np.cross(q[1] - q[0], q[2] - q[0]) @ nn > 0; I += [[n + j for j in (x if f else x[::-1])] for x in t]; n += 4
    def quad(q, nn, uv):
        nonlocal n, I
        q = np.array(q, float); P.append(q); N.append([nn] * 4); UV.append(uv); f = np.cross(q[1] - q[0], q[2] - q[0]) @ nn > 0; I += [[n + j for j in (x if f else x[::-1])] for x in ([0, 1, 2], [0, 2, 3])]; n += 4
    def box(side, out, along, up, skin, faces='tbslr'):
        """block on one side of the fountain: distance from the axis, along the side, height; faces top, underside, outer, inner, both ends"""
        m = math.pi / 6 + side * math.pi / 3; e, t = np.array([math.cos(m), 0, math.sin(m)]), np.array([-math.sin(m), 0, math.cos(m)]); at = lambda o, l, y: [FX, y, FZ] + e * o + t * l; o, l, y = out, along, up; u0, v0, ku, kv = skin; up_ = np.array([0., 1, 0])
        def face(c, nn, w, h): quad(c, nn, [(u0, v0), (u0, v0 + w * kv), (u0 + h * ku, v0 + w * kv), (u0 + h * ku, v0)])
        L, O, Y = l[1] - l[0], o[1] - o[0], y[1] - y[0]
        if 't' in faces: face([at(o[0], l[0], y[1]), at(o[0], l[1], y[1]), at(o[1], l[1], y[1]), at(o[1], l[0], y[1])], up_, L, O)
        if 'b' in faces: face([at(o[0], l[0], y[0]), at(o[0], l[1], y[0]), at(o[1], l[1], y[0]), at(o[1], l[0], y[0])], -up_, L, O)
        if 's' in faces:
            for x, s in ((o[1], 1), (o[0], -1)): face([at(x, l[0], y[0]), at(x, l[1], y[0]), at(x, l[1], y[1]), at(x, l[0], y[1])], e * s, L, Y)
        for x, s, k in ((l[1], 1, 'l'), (l[0], -1, 'r')):
            if k in faces: face([at(o[0], x, y[0]), at(o[1], x, y[0]), at(o[1], x, y[1]), at(o[0], x, y[1])], t * s, O, Y)
    B = BENCH; o0, o1 = B['seat']; top = STEP + B['top']
    for k in range(6):
        stone = lambda i: (.798 + .012 * ((k + i) % 4), .704 + .004 * k, .0886, .177); brass = (.700, .02 + .02 * k, .10, .20)      # plain sandstone and gold of the mosque's texture, square texels
        box(k, (o0, o1), (-B['half'], B['half']), (top - .018, top), stone(0))
        for i, l in enumerate((-.118, .118)): box(k, (o0 + .012, o1 - .012), (l - .018, l + .018), (STEP - .004, top - .018), stone(i + 1), 'slr')
        for l in (-B['at'], B['at']):                                                              # tap: pipe, outlet, handle
            box(k, (.246, .318), (l - .004, l + .004), (.268, .276), brass); box(k, (.310, .318), (l - .004, l + .004), (.258, .268), brass, 'bslr')
            box(k, (.291, .297), (l - .003, l + .003), (.276, .284), brass, 'slr'); box(k, (.291, .297), (l - .010, l + .010), (.284, .288), brass)
    frame = rdmio.load(W + f'/{S}_lod0.rdm'); rdmio.write(DIR + f'rdm/{S}_basin_lod0.rdm', frame, np.concatenate(P), np.concatenate(N).astype(float), np.concatenate(UV), np.array(I), True)
    rows = [ring(r, .276)[:6] for r in (.08, .16, .238)]; P = np.r_[[[0, .276, -3.0117]], np.concatenate(rows)]; I = [[0, 1 + i, 1 + (i + 1) % 6] for i in range(6)]
    for k in range(2): I += [t for i in range(6) for p, q in [(1 + 6 * k + i, 1 + 6 * k + (i + 1) % 6)] for t in ([p, p + 6, q + 6], [p, q + 6, q])]
    I = np.array(I); g = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]])[:, 1] < 0; I[g] = I[g][:, ::-1]
    rdmio.write(DIR + f'rdm/{S}_basin_water_lod0.rdm', frame, P, np.tile([0., 1, 0], (len(P), 1)), .5 + (P[:, [0, 2]] + [0, 3.0117]) * 2, I, True)
def lights():
    """always-on point lights after vanilla props/lights/ambient_fire.cfg, with a calm flicker"""
    v = lambda t, k, x: f'<{k}>{x:.6f}</{k}>\n'
    for kind, (r, a) in SIZE.items():
        s = '<Config><ConfigType>MAIN</ConfigType>\n<RenderPropertyFlags>134348928</RenderPropertyFlags>\n'
        for k, x in (('Center', 0), ('Extent', r)): s += ''.join(v(0, f'{k}.{c}', x) for c in 'xyz')
        s += v(0, 'Radius', r * 3 ** .5) + v(0, 'Mass', 1) + v(0, 'Drag', 1) + ''.join(v(0, f'{k}.{c}', 0) for k in ('MeshCenter', 'MeshExtent') for c in 'xyz') + v(0, 'MeshRadius', 0) + (particles() if kind == 'candle' else '')
        s += '<Lights><Config><ConfigType>LIGHT</ConfigType>\n<Transformer><Config><ConfigType>ORIENTATION_TRANSFORM</ConfigType>\n<Conditions>0</Conditions>\n' + ''.join(v(0, f'Position.{c}', .06 * (c == 'y' and kind == 'candle')) for c in 'xyz') + ''.join(v(0, f'Rotation.{c}', c == 'w') for c in 'xyzw') + v(0, 'Scale', 1) + '</Config>\n</Transformer>\n<Type>0</Type>\n<Name></Name>\n'
        s += ''.join(v(0, f'Diffuse.{c}', x) for c, x in zip('rgba', (1, 1, 1, a))) + v(0, 'Range', r) + v(0, 'Falloff', 2) + v(0, 'Theta', .5) + v(0, 'Phi', .8) + '<CastShadows>0</CastShadows>\n' + v(0, 'Volume', 0) + v(0, 'GraphDuration', 4) + '<ColorGraph>'
        for t, q in ((0, .70), (.17, .75), (.35, .70), (.55, .74), (.74, .69), (.88, .74), (1, .70)): s += '<i>' + v(0, 't', t) + ''.join(v(0, f'c.{c}', x) for c, x in zip('rgba', (1, .80, .54, q))) + '</i>\n'
        s += '</ColorGraph>\n<LightTexture></LightTexture>\n<ClusteredShading>1</ClusteredShading>\n<BaseOffset>0.000000</BaseOffset>\n<TextureVolume>0</TextureVolume>\n<LensFlare>0</LensFlare>\n<AdaptTerrainHeight>0</AdaptTerrainHeight>\n</Config>\n</Lights>\n</Config>\n'
        save(DIR + f'{H}_light_{kind}.cfg', crlf(s))
        box = lambda n, e: f'  <{n}>\n    <Name>{n}</Name>\n    <Position>\n      <xf>0</xf>\n      <yf>0</yf>\n      <zf>0</zf>\n    </Position>\n    <Rotation>\n      <xf>0</xf>\n      <yf>0</yf>\n      <zf>0</zf>\n      <wf>1</wf>\n    </Rotation>\n    <Extents>\n      <xf>{e}</xf>\n      <yf>{e}</yf>\n      <zf>{e}</zf>\n    </Extents>\n  </{n}>\n'
        save(DIR + f'{H}_light_{kind}.ifo', crlf('<Info>\n' + box('BoundingBox', 1) + box('MeshBoundingBox', 0) + '  <DisableFeedbackArea>0</DisableFeedbackArea>\n</Info>\n'))
BLOCK = re.compile(rb'\t<FeedbackBlocker>.*?</FeedbackBlocker>\r\n(?:\r\n)?', re.S)
corners = lambda t: [float(x) for x in re.findall(r'<[xz]f>([^<]*)', t)]
def ifo():
    p = DIR + S + '.ifo'; b = read(p); g = lambda x: f'{x:g}'; mine = lambda r: [r[0], r[2], r[0], r[3], r[1], r[3], r[1], r[2]]
    known = [mine(r) for r in AREAS]; gone = known + [mine(r) for r in OLD]; b = BLOCK.sub(lambda m: b'' if corners(m.group(0).decode()) in gone else m.group(0), b); last = list(BLOCK.finditer(b))[-1].end()
    t = ''.join('\t<FeedbackBlocker>\n\n' + ''.join(f'\t\t<Position>\n\t\t\t<xf>{g(q[i])}</xf>\n\t\t\t<zf>{g(q[i + 1])}</zf>\n\t\t</Position>\n\n' for i in range(0, 8, 2)) + '\t</FeedbackBlocker>\n\n' for q in known)
    save(p, b[:last] + crlf(t) + b[last:])
WASH, WASHER = b'grandmosque_wash', 1404002076                             # people on the benches, washclip.py
ARCADE = b'grandmosque_arcade'
HALL, BAREFOOT = b'grandmosque_hall', {1404002047: 1404002070, 1404002048: 1404002071, 1404002052: 1404002072, 1404002053: 1404002073}     # assets_inhabitant_building_feedback.xml, barefoot.py
def seats():
    """where the feet of the people on the benches stand, looking at the fountain"""
    out = []
    for k, s in SEATS: m = math.pi / 6 + k * math.pi / 3; d, l = BENCH['sit'], s * BENCH['at']; out.append((FX + math.cos(m) * d - math.sin(m) * l, STEP, FZ + math.sin(m) * d + math.cos(m) * l, (m + math.pi) % (2 * math.pi)))
    return out
def fc(crowd=None):
    """worshippers of the hall and people washing at the fountain: a group and an actor each, copied from the ones in the courtyard, with units of their own. Names must run <group>_0, _1, ..., else the units all stand on the first dummy. crowd: spots of the hall, the courtyard and the arcades for the crowded version, a file of its own made from the finished normal one"""
    p = DIR + S + '.fc'; b = read(p); PR, I0 = b'grandmosque_prayer', b'<i><hasValue>1</hasValue>\r\n'
    b = re.sub(I0 + rb'<Name>' + PR + rb'_(?:hall_\d+|1[89]|[2-9]\d)</Name>.*?</i>\r\n', b'', b, flags=re.S)                                             # earlier versions: in the group of the courtyard
    IMAM = b'grandmosque_imam'                                                                   # the lone man in the middle of the courtyard: removed (user)
    def actors(b):
        """(start, end) of every actor"""
        s = [m.start() for m in re.finditer(I0 + rb'<AssetVariationList>', b)]; return list(zip(s, s[1:] + [b.index(b'</FeedbackConfigs>')]))
    def drop(b, groups):
        """without the groups, their actors and their names"""
        for g in groups: b = re.sub(I0 + rb'<Name>' + g + rb'</Name>\r\n<Groups>.*?</Dummies>\r\n<Id>\d+</Id>\r\n</i>\r\n', b'', b, flags=re.S); b = b.replace(b'<i>%s (-1)</i>\r\n' % g, b'')
        for i, j in reversed(actors(b)):
            if any(b'<MultiplyActorByDummyCount>%s<' % g in b[i:j] for g in groups): b = b[:i] + b[j:]
        return b
    b = drop(b, (HALL, WASH, IMAM))
    (i, j), = [(i, j) for i, j in actors(b) if b'<MultiplyActorByDummyCount>%s<' % PR in b[i:j]]; model = b[i:j]; first = re.search(rb'<DummyId>(\d+)</DummyId>', model).group(1); assert set(re.findall(rb'<DummyId>(\d+)</DummyId>', model)) == {first}
    def add(b, group, spots, change):
        """spots: x, y, z and the direction the people look in, as angle from +x towards +z; change: turns a copy of the courtyard actor into the new one"""
        n = max(int(x) for x in re.findall(rb'<Id>(\d+)</Id>', b)); t = ''; last = n + len(spots) + 1; g = group.decode()
        for i, (x, y, z, a) in enumerate(spots): t += f'<i><hasValue>1</hasValue>\n<Name>{g}_{i}</Name>\n<Position><x>{x:.6f}</x>\n<y>{y:.6f}</y>\n<z>{z:.6f}</z>\n</Position>\n<Orientation><w>{math.cos(a / 2):.6f}</w>\n<x>0.000000</x>\n<y>{-math.sin(a / 2):.6f}</y>\n<z>0.000000</z>\n</Orientation>\n<Extents><x>0.100000</x>\n<y>0.100000</y>\n<z>0.100000</z>\n</Extents>\n<RotationY>{a % (2 * math.pi):.6f}</RotationY>\n<Id>{n + 1 + i}</Id>\n<HeightAdaptationMode>1</HeightAdaptationMode>\n</i>\n'
        e = b.index(b'</Groups>\r\n<Dummies></Dummies>\r\n<Id>'); b = b[:e] + crlf(f'<i><hasValue>1</hasValue>\n<Name>{g}</Name>\n<Groups></Groups>\n<Dummies>{t}</Dummies>\n<Id>{last}</Id>\n</i>\n') + b[e:]
        a = change(model.replace(PR, group).replace(b'<DummyId>%s<' % first, b'<DummyId>%d<' % (n + 1))); e = b.index(b'</FeedbackConfigs>'); b = b[:e] + a + b[e:]; e = b.index(b'</ActorNames>'); return b[:e] + b'<i>%s (-1)</i>\r\n' % group + b[e:], last
    def barefoot(a):
        for u, v in BAREFOOT.items(): u, v = struct.pack('<i', u), struct.pack('<i', v); assert a.count(u) == 1, u; a = a.replace(u, v)
        return a
    def washing(a):
        """one unit type; washes once or twice (3000), then rests for a while (1000); not all at the same time"""
        a, c = re.subn(rb'(<GuidVariationList>CDATA\[).*?(\]</GuidVariationList>)', lambda m: m.group(1) + struct.pack('<3i', 8, WASHER, -1) + m.group(2), a, flags=re.S); assert c == 1; T = lambda v, lo, hi, tl, th: crlf(f'<m_IdleSequenceID>{v}</m_IdleSequenceID>\n<MinPlayCount>{lo}</MinPlayCount>\n<MinPlayTime>{tl}</MinPlayTime>\n<MaxPlayCount>{hi}</MaxPlayCount>\n<MaxPlayTime>{th}</MaxPlayTime>\n')
        for u, v in ((T(1021, 2, 3, 0, 0), T(3000, 1, 2, 0, 0)), (T(1000, 1, 0, 1500, 3000), T(1000, 1, 0, 1500, 7000)), (T(1000, 1, 0, 500, 2000), T(1000, 1, 0, 500, 7000))): assert a.count(u) == 8, u; a = a.replace(u, v)
        return a
    look = lambda spots, y=0: [(x, y, z, math.pi / 2) for x, z in spots]; hall, yard, arcade = crowd or (PRAY, None, None)
    if crowd: b = drop(b, (PR, ARCADE)); b, last = add(b, PR, look(yard), lambda a: a); b, last = add(b, ARCADE, look(arcade), lambda a: a)
    b, last = add(b, HALL, look(hall, .02), barefoot); b, last = add(b, WASH, seats(), washing)
    for g, c in ((PR, len(yard) if crowd else 18), (HALL, len(hall)), (WASH, len(SEATS))) + (((ARCADE, len(arcade)),) if crowd else ()): assert [int(x) for x in re.findall(rb'<Name>' + g + rb'_(\d+)</Name>', b)] == list(range(c)), g
    b, c = re.subn(rb'<IdCounter>\d+</IdCounter>', b'<IdCounter>%d</IdCounter>' % last, b); assert c == 1, c; open(DIR + S + (CROWD if crowd else '') + '.fc', 'wb').write(b)
def solid(W, lo=.06, hi=.42, q=.02):
    """grid of everything between shin and head height"""
    z, o = np.load(W + '/interior.npz'), rdmio.load(W + f'/{S}_lod0.rdm'); X, Z = np.arange(-4, 4, q), np.arange(-7, 7, q); occ = np.zeros((len(Z), len(X)), bool)
    for P, I in ((z['P'], z['I']), (o['P'], o['I'])):
        T = P[I]; T = T[(T[..., 1].max(1) > lo) & (T[..., 1].min(1) < hi)]
        for y in np.arange(lo, hi, .03):                                            # outline of every triangle at this height
            a = T[(T[..., 1].max(1) > y) & (T[..., 1].min(1) < y)]
            for t in a:
                s = [t[i] + (t[j] - t[i]) * (y - t[i, 1]) / (t[j, 1] - t[i, 1]) for i, j in ((0, 1), (1, 2), (2, 0)) if (t[i, 1] > y) != (t[j, 1] > y)]
                w = np.linspace(s[0], s[1], int(np.abs(s[1] - s[0]).max() / (q / 2)) + 2); i, j = ((w[:, 2] + 7) / q).astype(int), ((w[:, 0] + 4) / q).astype(int); k = (i >= 0) & (i < len(Z)) & (j >= 0) & (j < len(X)); occ[i[k], j[k]] = True
    CX, CZ = np.meshgrid(X + q / 2, Z + q / 2); return occ, CX, CZ
def flood(free, q=.02):
    """cells connected with the courtyard at (0, -2)"""
    reach = np.zeros_like(free); reach[int(5 / q), int(4 / q)] = True
    while True:
        g = reach.copy(); g[1:] |= reach[:-1]; g[:-1] |= reach[1:]; g[:, 1:] |= reach[:, :-1]; g[:, :-1] |= reach[:, 1:]; g &= free
        if (g == reach).all(): return reach
        reach = g
def clear(W):
    """the crowd without everybody who would touch something while bowing (.08 to each side, .06 back, .11 forward, plus some air)"""
    occ, CX, CZ = solid(W); free = flood(~occ); ok = lambda x, z: free[(np.abs(CX - x) < .13) & (CZ > z - .09) & (CZ < z + .17)].all(); out = [[p for p in g if ok(*p)] for g in (CROWD_HALL, CROWD_YARD, CROWD_ARCADE)]
    print('pilgrimage crowd: hall %d of %d, courtyard %d of %d, arcades %d of %d' % tuple(x for a, b in zip(out, (CROWD_HALL, CROWD_YARD, CROWD_ARCADE)) for x in (len(a), len(b)))); return out
def check(W, q=.02):
    """walk areas and worshippers against everything between shin and head height; every area must be reachable from the courtyard"""
    occ, CX, CZ = solid(W); old = [corners(m.group(0).decode()) for m in BLOCK.finditer(read(DIR + S + '.ifo'))]; walk = np.zeros_like(occ); hits = {}
    for c in old:
        inside = np.zeros_like(occ); n = len(c) // 2
        for i in range(n): (x0, z0), (x1, z1) = c[2 * i:2 * i + 2], c[2 * (i + 1) % (2 * n):][:2]; inside ^= ((z0 > CZ) != (z1 > CZ)) & (CX < (x1 - x0) * (CZ - z0) / ((z1 - z0) or 1e-9) + x0)
        walk |= inside; h = inside & occ & (CZ > -.5)
        if h.any(): hits[tuple(c)] = sorted({(round(float(x), 1), round(float(y), 1)) for x, y in zip(CX[h], CZ[h])})[:8]
    reach = flood(walk)
    near = lambda x, z: np.hypot(CX[occ] - x, CZ[occ] - z).min(); hall = walk & (CZ > .4) & (np.abs(CX) < 3.4) & (CZ < 6)
    print(f'{len(old)} walk areas, hall {hall.sum() * q * q:.1f} tiles walkable, not reachable from the courtyard: {(walk & ~reach & (CZ > -.5) & (np.abs(CX) < 3.4) & (CZ < 6)).sum()} cells'); print('areas cut by geometry:', hits or 'none'); print('nearest obstacle to a worshipper: %.2f' % min(near(*w) for w in PRAY))
    from PIL import Image
    im = np.full(occ.shape + (3,), 235, np.uint8); im[walk] = (150, 215, 150); im[occ] = (60, 40, 40)
    for x, w in PRAY: i, j = int((w + 7) / q), int((x + 4) / q); im[i - 3:i + 4, j - 3:j + 4] = (200, 40, 40)
    Image.fromarray(im[::-1]).resize((im.shape[1] * 2, im.shape[0] * 2), 0).save(W + '/walk.png'); return hits
if __name__ == '__main__':
    W = sys.argv[1]
    if len(sys.argv) < 3:
        z = np.load(W + '/interior.npz'); rdmio.write(DIR + f'rdm/{H}_lod0.rdm', rdmio.load(W + f'/{S}_lod0.rdm'), z['P'], z['N'], z['A'], z['I'])
        cfg(); lights(); basin(W); ifo(); fc(); fc(clear(W))
        for e in ('.cfg', '.ifo'): shutil.copyfile(DIR + S + e, DIR + S + CROWD + e)
    check(W)
