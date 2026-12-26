"""python install.py <work dir>: mesh, material, lights, walk areas and worshippers of the prayer hall -> s_sultan_mosque.{cfg,ifo,fc}.
Safe to run again: earlier entries of this script are replaced. <work dir> holds interior.npz and s_sultan_mosque_lod0.rdm."""
import sys, os, re, numpy as np, rdmio
HERE = os.path.dirname(os.path.abspath(__file__)); REL = 'data/graphics/1404_import/buildings/public/south/sultan_mosque/'
DIR = os.path.normpath(os.path.join(HERE, *['..'] * 3, REL)) + os.sep; S = 's_sultan_mosque'; H = S + '_hall'
# walkable for feedback units and for the player in first person: x0, x1, z0, z1 on the vanilla 0.25 grid; every one overlaps or touches the next
MID = [(-.25, .25, -.5, .75), (-1, 1, -.25, .25), (-1, 1, .5, 4.75), (-1, .5, 4.75, 5.5)]
SIDE = [(1.75, 2, -.5, -.25), (2.5, 2.75, -.5, -.25), (1.75, 2.75, -.25, .25), (2, 2.5, .25, .75),            # arcade and side doors
        (1.75, 2.5, .5, 5.5), (2.5, 2.75, .75, 1.25), (2.5, 3, 2, 2.25), (2.5, 3, 3.75, 4), (2.5, 3, 4.75, 5.5),  # aisle
        (1, 1.75, .75, 1), (1, 1.75, 2, 4)]                                                 # nave to aisle
AREAS = MID + SIDE + [(-b, -a, c, d) for a, b, c, d in SIDE] + [(-1.75, -1, 4.75, 5.25), (1.25, 1.75, 4.75, 5.25)]    # the minbar stands on the right
PRAY = [(s * x, z) for z in (4.55, 3.95) for x in (.3, .75) for s in (-1, 1)] + [(s * 2.0, z) for z in (2.65, 3.35) for s in (-1, 1)] + [(0, 5.15)]
LIGHTS = [('big', 0, 1.25, 2.99)] + [('small', x, 1.3, z) for x, z in ((-2.2, 2.99), (2.2, 2.99), (0, 1.0), (0, 4.98), (-2.27, .95), (2.27, .95), (-2.27, 5.06), (2.27, 5.06))]
SIZE = dict(big=(2.6, 1.3), small=(1.5, .9))                                                                     # range, brightness
def read(p): return open(p, 'rb').read()
def save(p, b, log=[]):
    assert b'\r\n' in b and not re.search(rb'(?<!\r)\n', b), 'line ends of ' + p
    open(p, 'wb').write(b)
crlf = lambda s: s.replace('\r', '').replace('\n', '\r\n').encode('ascii')
def once(b, old, new): assert b.count(old) == 1, (b.count(old), old); return b.replace(old, new)
def cfg():
    p = DIR + S + '.cfg'; b = read(p)
    b = re.sub(rb'\t\t<Config>\r\n\t\t\t<ConfigType>MODEL</ConfigType>(?:(?!<ConfigType>MODEL).)*?<Name>prayer_hall</Name>.*?\r\n\t\t</Config>\r\n', b'', b, flags=re.S)
    b = re.sub(rb'\t\t<Config>\r\n\t\t\t<ConfigType>FILE</ConfigType>(?:(?!<ConfigType>FILE).)*?<Name>hall_light_\d+</Name>.*?\r\n\t\t</Config>\r\n', b'', b, flags=re.S)
    k = b.index(b'<Models>'); models = b[k:b.index(b'</Models>')].decode(); one = re.search(r'\t\t<Config>\r\n\t\t\t<ConfigType>MODEL.*?\r\n\t\t</Config>\r\n', models, re.S).group(0)
    assert one.count('<Config>') == 3 and one.count('</Config>') == 3
    for a, c in ((f'rdm/{S}_lod0.rdm', f'rdm/{H}_lod0.rdm'), ('<Name></Name>', '<Name>prayer_hall</Name>'), ('<cParallaxScale>1.000000<', f'<cParallaxScale>{rdmio.SCALE:.6f}<'), ('<HEIGHT_MAP_ENABLED>0<', '<HEIGHT_MAP_ENABLED>1<'), ('<cHeightMap></cHeightMap>', f'<cHeightMap>{REL}maps/{H}_height.png</cHeightMap>'), *((f'maps/{S}_{t}.png', f'maps/{H}_{t}.png') for t in ('diff', 'norm', 'metal', 'mask'))): assert one.count(a) == 1, a; one = one.replace(a, c)
    assert '<PARALLAX_MAPPING_ENABLED>1<' in one and '<SELF_SHADOWING_ENABLED>1<' in one
    b = once(b, b'\r\n\t</Models>', b'\r\n' + one.encode() + b'\t</Models>'); f = ''
    for i, (kind, x, y, z) in enumerate(LIGHTS): f += f'''\t\t<Config>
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
    save(p, once(b, b'\r\n\t</Files>', b'\r\n' + crlf(f) + b'\t</Files>'))
def lights():
    """always-on point lights after vanilla props/lights/ambient_fire.cfg, with a calm flicker"""
    v = lambda t, k, x: f'<{k}>{x:.6f}</{k}>\n'
    for kind, (r, a) in SIZE.items():
        s = '<Config><ConfigType>MAIN</ConfigType>\n<RenderPropertyFlags>134348928</RenderPropertyFlags>\n'
        for k, x in (('Center', 0), ('Extent', r)): s += ''.join(v(0, f'{k}.{c}', x) for c in 'xyz')
        s += v(0, 'Radius', r * 3 ** .5) + v(0, 'Mass', 1) + v(0, 'Drag', 1) + ''.join(v(0, f'{k}.{c}', 0) for k in ('MeshCenter', 'MeshExtent') for c in 'xyz') + v(0, 'MeshRadius', 0)
        s += '<Lights><Config><ConfigType>LIGHT</ConfigType>\n<Transformer><Config><ConfigType>ORIENTATION_TRANSFORM</ConfigType>\n<Conditions>0</Conditions>\n' + ''.join(v(0, f'Position.{c}', 0) for c in 'xyz') + ''.join(v(0, f'Rotation.{c}', c == 'w') for c in 'xyzw') + v(0, 'Scale', 1) + '</Config>\n</Transformer>\n<Type>0</Type>\n<Name></Name>\n'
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
    known = [mine(r) for r in AREAS]; b = BLOCK.sub(lambda m: b'' if corners(m.group(0).decode()) in known else m.group(0), b); last = list(BLOCK.finditer(b))[-1].end()
    t = ''.join('\t<FeedbackBlocker>\n\n' + ''.join(f'\t\t<Position>\n\t\t\t<xf>{g(q[i])}</xf>\n\t\t\t<zf>{g(q[i + 1])}</zf>\n\t\t</Position>\n\n' for i in range(0, 8, 2)) + '\t</FeedbackBlocker>\n\n' for q in known)
    save(p, b[:last] + crlf(t) + b[last:])
def fc():
    p = DIR + S + '.fc'; b = read(p); b = re.sub(rb'<i><hasValue>1</hasValue>\r\n<Name>grandmosque_prayer_hall_\d+</Name>.*?</i>\r\n', b'', b, flags=re.S)
    k = b.index(b'<Name>grandmosque_prayer</Name>'); e = b.index(b'</Dummies>', k); ids = [int(x) for x in re.findall(rb'<Id>(\d+)</Id>', b)]; n = max(ids); t = ''
    for i, (x, z) in enumerate(PRAY): t += f'<i><hasValue>1</hasValue>\n<Name>grandmosque_prayer_hall_{i}</Name>\n<Position><x>{x:.6f}</x>\n<y>0.020000</y>\n<z>{z:.6f}</z>\n</Position>\n<Orientation><w>0.707107</w>\n<x>0.000000</x>\n<y>-0.707107</y>\n<z>0.000000</z>\n</Orientation>\n<Extents><x>0.100000</x>\n<y>0.100000</y>\n<z>0.100000</z>\n</Extents>\n<RotationY>1.570796</RotationY>\n<Id>{n + 1 + i}</Id>\n<HeightAdaptationMode>1</HeightAdaptationMode>\n</i>\n'
    b = b[:e] + crlf(t) + b[e:]; b, c = re.subn(rb'<IdCounter>\d+</IdCounter>', b'<IdCounter>%d</IdCounter>' % (n + len(PRAY)), b); assert c == 1, c; open(p, 'wb').write(b)
def check(W, lo=.06, hi=.42, q=.02):
    """walk areas and worshippers against everything between shin and head height; every area must be reachable from the courtyard"""
    z, o = np.load(W + '/interior.npz'), rdmio.load(W + f'/{S}_lod0.rdm'); X, Z = np.arange(-4, 4, q), np.arange(-6, 7, q); occ = np.zeros((len(Z), len(X)), bool)
    for P, I in ((z['P'], z['I']), (o['P'], o['I'])):
        T = P[I]; T = T[(T[..., 1].max(1) > lo) & (T[..., 1].min(1) < hi)]
        for y in np.arange(lo, hi, .03):                                            # outline of every triangle at this height
            a = T[(T[..., 1].max(1) > y) & (T[..., 1].min(1) < y)]
            for t in a:
                s = [t[i] + (t[j] - t[i]) * (y - t[i, 1]) / (t[j, 1] - t[i, 1]) for i, j in ((0, 1), (1, 2), (2, 0)) if (t[i, 1] > y) != (t[j, 1] > y)]
                w = np.linspace(s[0], s[1], int(np.abs(s[1] - s[0]).max() / (q / 2)) + 2); i, j = ((w[:, 2] + 6) / q).astype(int), ((w[:, 0] + 4) / q).astype(int); k = (i >= 0) & (i < len(Z)) & (j >= 0) & (j < len(X)); occ[i[k], j[k]] = True
    CX, CZ = np.meshgrid(X + q / 2, Z + q / 2); old = [corners(m.group(0).decode()) for m in BLOCK.finditer(read(DIR + S + '.ifo'))]; walk = np.zeros_like(occ); hits = {}
    for c in old:
        inside = np.zeros_like(occ); n = len(c) // 2
        for i in range(n): (x0, z0), (x1, z1) = c[2 * i:2 * i + 2], c[2 * (i + 1) % (2 * n):][:2]; inside ^= ((z0 > CZ) != (z1 > CZ)) & (CX < (x1 - x0) * (CZ - z0) / ((z1 - z0) or 1e-9) + x0)
        walk |= inside; h = inside & occ & (CZ > -.5)
        if h.any(): hits[tuple(c)] = sorted({(round(float(x), 1), round(float(y), 1)) for x, y in zip(CX[h], CZ[h])})[:8]
    reach = np.zeros_like(occ); reach[int(4 / q), int(4 / q)] = True                     # courtyard centre (0, -2)
    while True:
        g = reach.copy(); g[1:] |= reach[:-1]; g[:-1] |= reach[1:]; g[:, 1:] |= reach[:, :-1]; g[:, :-1] |= reach[:, 1:]; g &= walk
        if (g == reach).all(): break
        reach = g
    near = lambda x, z: np.hypot(CX[occ] - x, CZ[occ] - z).min(); hall = walk & (CZ > .4) & (np.abs(CX) < 3.4) & (CZ < 6)
    print(f'{len(old)} walk areas, hall {hall.sum() * q * q:.1f} tiles walkable, not reachable from the courtyard: {(walk & ~reach & (CZ > -.5) & (np.abs(CX) < 3.4) & (CZ < 6)).sum()} cells'); print('areas cut by geometry:', hits or 'none'); print('nearest obstacle to a worshipper: %.2f' % min(near(*w) for w in PRAY))
    from PIL import Image
    im = np.full(occ.shape + (3,), 235, np.uint8); im[walk] = (150, 215, 150); im[occ] = (60, 40, 40)
    for x, w in PRAY: i, j = int((w + 6) / q), int((x + 4) / q); im[i - 3:i + 4, j - 3:j + 4] = (200, 40, 40)
    Image.fromarray(im[::-1]).resize((im.shape[1] * 2, im.shape[0] * 2), 0).save(W + '/walk.png'); return hits
if __name__ == '__main__':
    W = sys.argv[1]
    if len(sys.argv) < 3:
        z = np.load(W + '/interior.npz'); rdmio.write(DIR + f'rdm/{H}_lod0.rdm', rdmio.load(W + f'/{S}_lod0.rdm'), z['P'], z['N'], z['A'], z['I']); cfg(); lights(); ifo(); fc()
    check(W)
