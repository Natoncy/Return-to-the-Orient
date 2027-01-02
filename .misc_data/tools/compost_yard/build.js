// Builds the small compost yard (3x3) from the vanilla Hacienda fertiliser works (4x3): no silos, no long conveyor,
// scaled 0.92, own ground decal, moved props, people and boxes. See README.md.
// Usage: node build.js <vanillaRoot> <dir with the four decoded ground PNGs> <workDir for the new ground PNGs>
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');
const { readStruct } = require('../rdm_compact/rdmio.js'), { decode, encode } = require('../rdm_compact/pngtool.js');
const [VAN, SRC, WORK] = process.argv.slice(2), ROOT = path.resolve(__dirname, '../../..');
const VD = 'data/dlc10/graphics/buildings/special/hacienda/fertilizer_module', REL = 'data/graphics/buildings/colony01/compost_yard', NAME = 'compost_yard_01';
const OUT = path.join(ROOT, REL); for (const d of ['rdm', 'maps']) fs.mkdirSync(path.join(OUT, d), { recursive: true }); fs.mkdirSync(WORK, { recursive: true });
const S = 0.92, CX = -0.29, CZ = 0.03, X = x => (x - CX) * S, Z = z => (z - CZ) * S;
const half = h => { const s = h >> 15, e = (h >> 10) & 31, m = h & 1023, v = e ? (1 + m / 1024) * 2 ** (e - 15) : m / 1024 * 2 ** -14; return s ? -v : v; };
const f6 = v => (Object.is(v, -0) ? 0 : v).toFixed(6);

// ---- meshes: drop whole connected pieces ----
const drop = (lo, hi) =>
  (lo[0] < -1.245 && lo[2] > -0.05) ||                                             // silos and their legs
  (lo[0] >= -1.63 && hi[0] <= -1.40 && lo[2] > -0.9) ||                            // conveyor to the silos
  (lo[1] > 0.7 && hi[0] < -0.6 && lo[2] > 0.83 && hi[2] < 0.91) ||                 // pipe from the silos to the roof
  (lo[0] >= 0.7 && hi[0] > 1.0 && lo[2] > 1.1);                                    // cable and post by the barrels
for (const lod of [0, 1, 2]) {
  const st = readStruct(path.join(VAN, VD, `rdm/fertilizer_module_01_lod${lod}.rdm`)), m = st.metas[0], b = Buffer.from(st.b);
  const P = i => [0, 2, 4].map(k => half(b.readUInt16LE(m.vb + i * m.stride + k))), I = k => b.readUInt16LE(m.ib + 2 * k);
  let gone = 0, left = 0;
  for (const ins of m.inst) {
    const ids = new Map(), par = [], id = i => { const k = P(i).map(v => v.toFixed(3)).join(); if (!ids.has(k)) { ids.set(k, par.length); par.push(par.length); } return ids.get(k); };
    const fd = x => { while (par[x] !== x) x = par[x] = par[par[x]]; return x; };
    for (let k = ins.start; k < ins.start + ins.count; k += 3) { const a = id(I(k)); for (const j of [1, 2]) par[fd(id(I(k + j)))] = fd(a); }
    const box = {};
    for (let k = ins.start; k < ins.start + ins.count; k++) { const c = fd(id(I(k))), p = P(I(k)), o = box[c] ??= { lo: [9, 9, 9], hi: [-9, -9, -9] }; p.forEach((v, q) => { o.lo[q] = Math.min(o.lo[q], v); o.hi[q] = Math.max(o.hi[q], v); }); }
    const kill = new Set();
    for (let k = ins.start; k < ins.start + ins.count; k += 3) { const o = box[fd(id(I(k)))]; if (drop(o.lo, o.hi)) kill.add(k); else left++; }
    for (const k of kill) { const v = I(k); b.writeUInt16LE(v, m.ib + 2 * k + 2); b.writeUInt16LE(v, m.ib + 2 * k + 4); gone++; }
  }
  // bounding box of what stays
  const lo = [9, 9, 9], hi = [-9, -9, -9];
  for (let k = 0; k < m.icount; k += 3) if (I(k) !== I(k + 1)) for (const j of [0, 1, 2]) P(I(k + j)).forEach((v, q) => { lo[q] = Math.min(lo[q], v); hi[q] = Math.max(hi[q], v); });
  [...lo, ...hi].forEach((v, q) => b.writeFloatLE(v, m.entry + 28 + 4 * q));
  const tmp = path.join(WORK, `t${lod}.rdm`); fs.writeFileSync(tmp, b);
  process.stdout.write(`lod${lod}: -${gone} +${left} x ${lo[0].toFixed(2)}..${hi[0].toFixed(2)} z ${lo[2].toFixed(2)}..${hi[2].toFixed(2)} y ..${hi[1].toFixed(2)}  ` + execFileSync(process.execPath, [path.join(__dirname, '../rdm_compact/rebuild.js'), tmp, path.join(OUT, `rdm/${NAME}_lod${lod}.rdm`)], { env: { ...process.env, ZERO: 'off' } }));
  fixMaterialPointers(st.b, m, path.join(OUT, `rdm/${NAME}_lod${lod}.rdm`));
}
// rebuild.js looks for pointers on 4-byte steps, but this file's material blocks sit at odd offsets: follow the structure instead
function fixMaterialPointers(o, m, file) {
  const n = fs.readFileSync(file), d = n.length - o.length, u = k => o.readUInt32LE(k), table = u(36), tail = m.ib + m.icount * 2;
  const put = k => n.writeUInt32LE(u(k) + d, k < tail ? k : k + d);
  put(36);
  for (let i = 0; i < u(table - 8); i++) { const e = table + i * 28; put(e); put(u(e)); put(u(e) + 4); }
  fs.writeFileSync(file, n);
}

// ---- ground: vanilla picture moved with the model, brick rim put back on all four sides ----
for (const k of ['diff', 'norm', 'metal', 'height']) {
  const t = decode(path.join(SRC, `ground_fertilizer_module_01_${k}_0.png`)), N = 1024, px = Buffer.alloc(N * N * 4);
  const smp = (wx, wz, c) => { // world -> vanilla texture (u along z, v along x)
    const u = Math.min(t.w - 1.001, Math.max(0, (wz + 1.5) / 3 * t.w - .5)), v = Math.min(t.h - 1.001, Math.max(0, (wx + 2) / 4 * t.h - .5)), a = u | 0, b = v | 0, fu = u - a, fv = v - b, g = (x, y) => c < t.ch ? t.px[(y * t.w + x) * t.ch + c] : 255;
    return (g(a, b) * (1 - fu) + g(a + 1, b) * fu) * (1 - fv) + (g(a, b + 1) * (1 - fu) + g(a + 1, b + 1) * fu) * fv;
  };
  const RIM = 0.17, F = 0.07, mirror = w => Math.abs(w) > 1.3 ? Math.sign(w) * (2.6 - Math.abs(w)) : w, edge = (w, h, H) => w < 0 ? w + h - H : w - h + H; // distance from the nearest edge kept
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const wz = (x + .5) / N * 3 - 1.5, wx = (y + .5) / N * 3 - 1.5, d = Math.min(1.5 - Math.abs(wx), 1.5 - Math.abs(wz));
    const w = Math.max(0, Math.min(1, (d - RIM) / F)), nearX = 1.5 - Math.abs(wx) < 1.5 - Math.abs(wz);
    for (let c = 0; c < 4; c++) {
      const inner = smp(wx / S + CX, mirror(wz / S + CZ), c), rim = w < 1 ? (nearX ? smp(edge(wx, 1.5, 2), wz, c) : smp(wx, wz, c)) : 0;
      px[(y * N + x) * 4 + c] = Math.round(inner * w + rim * (1 - w));
    }
  }
  encode(path.join(WORK, `${NAME}_ground_${k}.png`), N, N, 4, px);
}

// ---- cfg ----
const NL = '\r\n', rd = f => fs.readFileSync(path.join(VAN, VD, f), 'latin1').replace(/\r\n/g, '\n');
const wr = (f, s) => fs.writeFileSync(path.join(OUT, f), s.replace(/\n/g, NL), 'latin1');
let c = rd('fertilizer_module_01.cfg');
const sect = (tag, fn) => { const a = c.indexOf(`<${tag}><Config>`), e = c.indexOf(`</${tag}>`, a); if (a < 0) throw Error(tag); c = c.slice(0, a) + `<${tag}>` + fn(c.slice(a + tag.length + 2, e)) + c.slice(e); };
const split = (s, type) => s.split(new RegExp(`(?=<Config><ConfigType>${type}</ConfigType>)`)).filter(x => x.trim());
const setv = (s, k, v) => s.replace(new RegExp(`<${k.replace('.', '\\.')}>[^<]*<`), `<${k}>${f6(v)}<`);
const getv = (s, k) => +s.match(new RegExp(`<${k.replace('.', '\\.')}>([^<]*)<`))[1];
const move = s => setv(setv(setv(s, 'Position.x', X(getv(s, 'Position.x'))), 'Position.y', getv(s, 'Position.y') * S), 'Position.z', Z(getv(s, 'Position.z')));
const near = (s, x, z) => Math.hypot(getv(s, 'Position.x') - x, getv(s, 'Position.z') - z) < 0.3;
sect('Files', s => split(s, 'FILE').filter(f => !near(f, -1.82, 0.05)).map(move).join(''));
const xf = `<Transformer><Config><ConfigType>ORIENTATION_TRANSFORM</ConfigType>\n<Conditions>0</Conditions>\n<Position.x>${f6(X(0))}</Position.x>\n<Position.y>0.000000</Position.y>\n<Position.z>${f6(Z(0))}</Position.z>\n<Rotation.x>0.000000</Rotation.x>\n<Rotation.y>0.000000</Rotation.y>\n<Rotation.z>0.000000</Rotation.z>\n<Rotation.w>1.000000</Rotation.w>\n<Scale>${f6(S)}</Scale>\n</Config>\n</Transformer>\n`;
sect('Models', s => split(s, 'MODEL').map(m => m.replace(/<Transformer>[\s\S]*?<\/Transformer>\n/, '').replace('<ConfigType>MODEL</ConfigType>\n', '<ConfigType>MODEL</ConfigType>\n' + xf)
  .replace(/[^>]*fertilizer_module_01_lod0\.rdm/, `${REL.replace(/\//g, '\\')}\\rdm\\${NAME}_lod0.rdm`)).join(''));
sect('Particles', s => split(s, 'PARTICLE').filter(p => getv(p, 'Position.x') > -2).map(p => setv(move(p), 'Scale', getv(p, 'Scale') * S)).join(''));
const prop = ([f, x, z, yaw = 0, s = 1, y = 0]) => `<Config><ConfigType>PROP</ConfigType>\n<FileName>${f}</FileName>\n<Position.x>${f6(x)}</Position.x>\n<Position.y>${f6(y)}</Position.y>\n<Position.z>${f6(z)}</Position.z>\n<Rotation.x>0.000000</Rotation.x>\n<Rotation.y>${f6(Math.sin(yaw * Math.PI / 360))}</Rotation.y>\n<Rotation.z>0.000000</Rotation.z>\n<Rotation.w>${f6(Math.cos(yaw * Math.PI / 360))}</Rotation.w>\n<Scale.x>${f6(s)}</Scale.x>\n<Scale.y>${f6(s)}</Scale.y>\n<Scale.z>${f6(s)}</Scale.z>\n</Config>\n`;
const cont = (n, l) => `<Config><ConfigType>PROPCONTAINER</ConfigType>\n<Name>${n}</Name>\n<VariationEnabled>0</VariationEnabled>\n<VariationProbability>100</VariationProbability>\n<AllowYScale>0</AllowYScale>\n<Props>${l.map(prop).join('')}</Props>\n</Config>\n`;
const lay = require('./layout.json');
sect('PropContainers', s => cont('props', lay.props) + cont('plants', lay.plants) + cont('lamps', [
  ['data/graphics/props/lamps/electric_wall_lamp_01.prp', X(0.738967), Z(1.094972), 0, 0.8, 0.679345 * S], ['data/graphics/props/lamps/electric_lamp_01.prp', X(-0.635364), Z(-1.163985)]]));
sect('Decals', s => s.replace(/data\/dlc10[^<]*ground_fertilizer_module_01_(diff|norm|metal|height)\.psd/g, (_, k) => `${REL}/maps/${NAME}_ground_${k}.psd`)
  .replace(/<Extents\.z>[^<]*/, '<Extents.z>1.500000').replace('<HasDetails>1', '<HasDetails>0').replace('<DetailMeshEmpty>0', '<DetailMeshEmpty>1'));
const B = { 'Center.x': 0, 'Center.y': .6, 'Center.z': 0, 'Extent.x': 1.6, 'Extent.y': 1.2, 'Extent.z': 1.6, Radius: 2.6, 'MeshCenter.x': 0, 'MeshCenter.y': .45, 'MeshCenter.z': 0, 'MeshExtent.x': 1.5, 'MeshExtent.y': .6, 'MeshExtent.z': 1.5, MeshRadius: 2.2 };
for (const [k, v] of Object.entries(B)) c = setv(c, k, v);
wr(NAME + '.cfg', c);

// ---- fc: same people, moved with the model; places that lost their spot get a new one (layout.json, final coordinates) ----
let fc = rd('fertilizer_module_01.fc').length && fs.readFileSync(path.join(VAN, VD, 'fertilizer_module_01.fc'), 'latin1');
const q = a => [Math.cos(a * Math.PI / 360), Math.sin(a * Math.PI / 360)], seen = new Set();
fc = fc.replace(/(<Name>([^<]+)<\/Name>\s*<Position><x>)([^<]+)(<\/x>\s*<y>)([^<]+)(<\/y>\s*<z>)([^<]+)(<\/z>)([\s\S]*?<\/Orientation>)([\s\S]*?<RotationY>)([^<]+)/g, (_, a, n, x, b1, y, b2, z, b3, ori, mid, ry) => {
  const o = lay.people[n]; if (o) seen.add(n);
  const p = o ? [o[0], o[1], o[2]] : [X(+x), +y * S, Z(+z)];
  if (o && o[3] !== undefined) { const [w, s] = q(o[3]); let k = 0; ori = ori.replace(/>(-?\d[\d.]*)</g, () => `>${f6([w, 0, s, 0][k++])}<`); ry = f6(((-o[3] * Math.PI / 180) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI)); }
  if (Math.abs(p[0]) > 1.5 || Math.abs(p[2]) > 1.5) console.log('  outside the plot:', n, p);
  return a + f6(p[0]) + b1 + f6(p[1]) + b2 + f6(p[2]) + b3 + ori + mid + ry;
});
for (const n of Object.keys(lay.people)) if (!seen.has(n)) throw Error('no dummy ' + n);
fc = fc.replace(/(<BBoxCenter>[\s\S]*?<xf>)[^<]*([\s\S]*?<zf>)[^<]*/, '$10$20').replace(/(<BBoxXExtents>[\s\S]*?<xf>)[^<]*/, '$11.5').replace(/(<BBoxZExtents>[\s\S]*?<zf>)[^<]*/, '$11.5');
fs.writeFileSync(path.join(OUT, NAME + '.fc'), fc, 'latin1');

// ---- ifo ----
const v3 = (t, p, k) => `<${t}>\n      <xf>${p[0]}</xf>\n      <yf>${p[1]}</yf>\n      <zf>${p[2]}</zf>${k ?? ''}\n    </${t}>`;
const box = (tag, n, p, e) => `  <${tag}>\n    <Name>${n}</Name>\n    ${v3('Position', p)}\n    ${v3('Rotation', [0, 0, 0], '\n      <wf>1</wf>')}\n    ${v3('Extents', e)}\n  </${tag}>\n`;
const poly = (tag, [x0, z0, x1, z1]) => `  <${tag}>\n` + [[x0, z1], [x1, z1], [x1, z0], [x0, z0]].map(([x, z]) => `    <Position>\n      <xf>${x}</xf>\n      <zf>${z}</zf>\n    </Position>\n`).join('') + `  </${tag}>\n`;
const seq = rd('fertilizer_module_01.ifo').match(/  <Sequence>[\s\S]*<\/Sequence>\n/)[0];
wr(NAME + '.ifo', '<Info>\n' + box('BoundingBox', 'BoundingBox', [0, 0.6, 0], [1.6, 1.2, 1.6]) + box('MeshBoundingBox', 'MeshBoundingBox', [0, 0.45, 0], [1.5, 0.6, 1.5]) + '  <DisableFeedbackArea>0</DisableFeedbackArea>\n'
  + lay.hit.map((h, i) => box('IntersectBox', 'Hitbox' + (i + 1), h.slice(0, 3), h.slice(3))).join('')
  + lay.dummies.map(d => box('Dummy', d[0], d.slice(1, 4), d[4] ? [d[4], d[4], d[4]] : [0.1, 0.1, 0.1])).join('') + seq
  + poly('BuildBlocker', [-1.5, -1.5, 1.5, 1.5]) + lay.walk.map(r => poly('FeedbackBlocker', r)).join('') + '</Info>\n');
