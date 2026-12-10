// Canal water inlets of the mod's Watered consumers, in the look of the Noria's outlet (../noria_basin):
// a round stone basin on the building wall, skinned with the Orient canal's stones. The water arrives the way it does
// at the vanilla Enbesa fire station (institution_colony02_02): two pieces of the pump's wooden trough, a vertical one
// standing in the canal and a horizontal one from its top over the basin, a stream pouring from it and foam where it
// lands. Conditions as in that vanilla cfg:
//   - the wood shows while a canal is connected (VISIBILITY_TRANSFORM 67108864);
//   - the basin water, the trough water, the stream and the foam show only while the building gets water (4096),
//     so a connected but dry canal leaves the basin empty.
//
//   node build.js [acid|fire|bath ...] -> writes <building>/rdm/outlet_{basin,basin_water,trough,trough_water}_lod0.rdm,
//                                      swaps the two metal pipes (bath_house/rdm/pipe_b1_lod0.rdm) in the cfg for the
//                                      new MODEL blocks and adds the two particles. Re-runnable.
//
// Each building is measured, not hand-placed: rays towards the building find the wall (first hit, ignoring the pipes and
// this outlet) at three lateral offsets and three heights. The basin sits on that wall facing its normal (the fire
// station is turned about 15 degrees). The trough runs straight along the connector axis, at most 0.1 to the side,
// from the connector to a point over the basin that keeps clear of the wall. The connector dummies are not moved.
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '../../..');
const RDM = require('../lighthouse_foundation/rdmedit.js');
const { readStruct } = require('../rdm_compact/rdmio.js');
const { loadScene, IDENT } = require('../ornament_icons/scene.js');
const { relist, blocksOf } = require('../noria_basin/cfglist.js');
const VAN = 'D:/anno_data/1800/data/';
const PUMP_RDM = VAN + 'dlc06/graphics/buildings/special/river_mine_colony_02/rdm/';
const BLD = 'data/graphics/buildings/orient/';

const BUILDINGS = {
  acid: { dir: 'heavy_orient_04', cfg: 'heavy_orient_04' },          // Acid Plant 1404000883
  fire: { dir: 'emergency_station', cfg: 's_emergency_station' },     // Fire Department 1404000376
  // Bath House 1404000149: the connector is at the corner where the dome hall's front face (with the door, z 2.246)
  // turns into its 45-degree side face, flat from the front corner (-0.40, 2.246) to (-0.755, 1.891), where the recessed
  // wing wall (z 1.891) starts. The basin fills that inside corner (user sketch 2026-12-10): its rim runs from the front
  // corner round to the wing wall's first pillar. That pillar is only 0.15 thick with the arcade passage behind it, and
  // the arch opens at about x -1.05, so the basin ends at x -0.98 and cuts only 0.07 into it. Hence 0.97 size, centre
  // placed by hand, facing the corner's bisector; the side face is still measured (clip + trough clearance).
  bath: {
    dir: 'bath_house', cfg: 's_bath_house', wall: { from: [-1.002, 2.493], dir: [Math.SQRT1_2, -Math.SQRT1_2], half: 0.15 },
    basinScale: 0.97, basin: { at: [-0.63, 1.97], facing: [-0.383, 0.924], clips: [{ p: [-0.755, 1.891], n: [0, 1], depth: 0.07 }] },
  },
};

// ---- layout ----
const OUT_OF_WALL = 0.01;   // basin centre in front of the wall face (Noria: -1.72 vs wall -1.71)
const CLIP_IN = 0.14;       // basin and water are cut off this far inside the wall (Noria: WALL_CLIP -1.57 vs -1.71)
const WATER_YL = -0.02, WATER_HW = 0.082;
const BASIN_RIM_Y = 0.229, BASIN_WATER_Y = 0.19, BASIN_INNER_R = 0.29;
const POUR_R = 0.15;        // the stream lands this far from the basin centre (towards the canal) when nothing is in the way
const WALL_GAP = 0.03;      // the trough's corners stay this far in front of the wall
const MAX_SHIFT = 0.1;      // trough line at most this far beside the connector (vanilla: 0.11); the canal is 0.36 wide inside

// ---- the vanilla Enbesa fire station's pieces (institution_colony02_02.cfg, connector at 3.026 / -0.020, canal +x) ----
const S = 0.777151;                                               // both trough pieces
const Q_TILT = [0, 0, 0.019177, 0.999884];                        // horizontal piece: its canal end 2.2 deg up
const Q_VERT = [0, 0, -0.696, 0.719];                             // vertical piece: local -x (framed end) up
const VERT_A = 2.826 - 3.026, VERT_BOTTOM = -0.311;               // vertical piece: along the axis, lower end (in the canal bed)
const OUTER_A = 2.562 + 0.38 * S - 3.026;                         // horizontal piece: its canal end (-0.17)
const Q_STREAM = [0.193, 0.980, 0.008, -0.041], P_SCALE = 0.103323;
const FOAM_BACK = 0.2;                                            // foam this far from the stream towards the building
const STREAM = { file: 'waterfall_falling_white_new.rdp', color: 1.958, alpha: 0.72 };
const FOAM = { file: 'waterfall_bottom_foam.rdp', color: 2.875, alpha: 0.47 };

// ---- what this script owns in a cfg, and what it replaces ----
const OURS = /[\\/]outlet_(basin|basin_water|trough|trough_water)_lod0\.rdm|<Name>canal_outlet_(stream|foam)<\/Name>/;
const OLD_PIPE = /bath_house[\\/]rdm[\\/]pipe_b1_lod0\.rdm/;
const CONNECTED = 67108864, WATERED = 4096;

// ---- vanilla pump frame (riverslot_waterpump_main_01.cfg) ----
const B0Z = 0.015;

// ---- math ----
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const sub = (a, b) => a.map((x, k) => x - b[k]), cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const qrot = (q, v) => { const [x, y, z, w] = q, tx = 2 * (y * v[2] - z * v[1]), ty = 2 * (z * v[0] - x * v[2]), tz = 2 * (x * v[1] - y * v[0]); return [v[0] + w * tx + (y * tz - z * ty), v[1] + w * ty + (z * tx - x * tz), v[2] + w * tz + (x * ty - y * tx)]; };
// pump frame -> canonical frame: basin centre at the origin, the canal towards -x, the wall at +x (the Noria's layout)
const canP = p => [-(p[2] - B0Z), p[1], p[0]];
const canR = v => [-v[2], v[1], v[0]];
// rotation about +Y by a (standard q v q*): x -> (cos a, 0, -sin a)
const rotY = a => v => [v[0] * Math.cos(a) + v[2] * Math.sin(a), v[1], -v[0] * Math.sin(a) + v[2] * Math.cos(a)];

// ---- vertex records (24 bytes: P4h N4b G4b B4b T2h) ----
const dec = (r, o) => [0, 1, 2].map(k => r[o + k] / 255 * 2 - 1);
function enc(r, o, v) {
  const l = Math.hypot(...v) || 1;
  for (let k = 0; k < 3; k++) r[o + k] = Math.max(0, Math.min(255, Math.round((v[k] / l + 1) / 2 * 255)));
  r[o + 3] = r[o + 2] < 128 ? 1 : 0;
}
function moved(rec, pos, rot) {
  const r = Buffer.from(rec);
  RDM.setP(r, pos);
  for (const o of [8, 12, 16]) enc(r, o, rot(dec(rec, o)));
  return r;
}
const triList = idx => [...Array(idx.length / 3)].map((_, i) => [idx[i * 3], idx[i * 3 + 1], idx[i * 3 + 2]]);
function recordsOf(file, metaIndex) {
  const st = readStruct(file), m = st.metas[metaIndex];
  if (m.stride !== 24) throw new Error('stride ' + m.stride);
  const verts = [...Array(m.vcount)].map((_, i) => Buffer.from(st.b.subarray(m.vb + i * 24, m.vb + i * 24 + 24)));
  const idx = [...Array(m.icount)].map((_, i) => m.isize === 2 ? st.b.readUInt16LE(m.ib + i * 2) : st.b.readUInt32LE(m.ib + i * 4));
  return { verts, idx };
}
function compact(verts, tris) {
  const out = [], idx = [], remap = new Map();
  const key = v => v.subarray(0, 6).toString('hex');
  for (const t of tris) {
    if (new Set(t.map(i => key(verts[i]))).size < 3) continue;
    for (const i of t) { if (!remap.has(i)) { remap.set(i, out.length); out.push(verts[i]); } idx.push(remap.get(i)); }
  }
  return { verts: out, idx };
}
// keep the part where f(p) <= 0; cut edges get interpolated records
function clip({ verts, idx }, f) {
  const mix = (a, b, t) => {
    const r = Buffer.from(a), pa = RDM.P(a), pb = RDM.P(b), ua = RDM.UV(a), ub = RDM.UV(b);
    RDM.setP(r, pa.map((x, k) => x + (pb[k] - x) * t));
    for (const o of [8, 12, 16]) { const va = dec(a, o), vb = dec(b, o); enc(r, o, va.map((x, k) => x + (vb[k] - x) * t)); }
    RDM.setUV(r, [ua[0] + (ub[0] - ua[0]) * t, ua[1] + (ub[1] - ua[1]) * t]);
    return r;
  };
  const out = [], oi = [], seen = new Map();
  const put = r => { const k = r.toString('hex'); if (!seen.has(k)) { seen.set(k, out.length); out.push(r); } return seen.get(k); };
  for (const t of triList(idx)) {
    const poly = t.map(i => verts[i]), res = [];
    for (let k = 0; k < 3; k++) {
      const a = poly[k], b = poly[(k + 1) % 3], fa = f(RDM.P(a)), fb = f(RDM.P(b));
      if (fa <= 0) res.push(a);
      if ((fa <= 0) !== (fb <= 0)) res.push(mix(a, b, fa / (fa - fb)));
    }
    for (let k = 1; k + 1 < res.length; k++) {
      const tri = [res[0], res[k], res[k + 1]].map(put);
      if (new Set(tri.map(i => out[i].subarray(0, 6).toString('hex'))).size === 3) oi.push(...tri);
    }
  }
  return compact(out, triList(oi));
}
const join = (...parts) => { const verts = [], idx = []; for (const p of parts) { const o = verts.length; verts.push(...p.verts); idx.push(...p.idx.map(i => i + o)); } return { verts, idx }; };

const TEMPLATE = PUMP_RDM + 'water_connector_lod0.rdm';
function writeRdm(file, { verts, idx }) {
  let bad = 0;
  for (const t of triList(idx)) {
    const [a, b, c] = t.map(i => RDM.P(verts[i])), n = RDM.triN(a, b, c), vn = t.map(i => dec(verts[i], 8)).reduce((s, v) => s.map((x, k) => x + v[k]), [0, 0, 0]);
    if (dot(n, vn) < 0) bad++;
  }
  if (bad) throw new Error(`${file}: ${bad} triangles wound against their normals`);
  const M = RDM.load(TEMPLATE);
  M.verts = verts; M.idx = idx;
  RDM.save(M, file);
  const lo = [Infinity, Infinity, Infinity], hi = [-Infinity, -Infinity, -Infinity];
  for (const v of verts) RDM.P(v).forEach((q, k) => { lo[k] = Math.min(lo[k], q); hi[k] = Math.max(hi[k], q); });
  const b = fs.readFileSync(file);
  [...lo, ...hi].forEach((v, k) => b.writeFloatLE(v, M.m.entry + 28 + k * 4));
  fs.writeFileSync(file, b);
  console.log(`   ${path.basename(file)}: ${idx.length / 3} tris, bounds ${lo.map(v => v.toFixed(2)).join(' ')} .. ${hi.map(v => v.toFixed(2)).join(' ')}`);
}

// ---- source pieces (pump frame) ----
const main = PUMP_RDM + 'riverslot_waterpump_main_01_lod0.rdm';
// the basin re-mapped onto the Orient canal atlas: the same mapping as ../noria_basin/build.js
const CANAL_UV = {
  rim: { u0: 0.5545, u1: 0.7650, vIn: 0.6928, vOut: 0.7055 },
  wall: { u0: 0.0160, u1: 0.2262, vTop: 0.7068, vBot: 0.7385 },
  floor: { u: 0.115, v: 0.885, k: 0.2108 },
};
const BASIN_H = 0.229, RIM_SPLIT = 0.31, HALF = [-62, 90];
function canalSkinned(src) {
  const verts = [], idx = [];
  for (const t of triList(src.idx)) {
    const P = t.map(i => RDM.P(src.verts[i])), n = cross(sub(P[1], P[0]), sub(P[2], P[0])), nl = Math.hypot(...n);
    if (nl < 1e-9) continue;
    const c = [0, 1, 2].map(k => (P[0][k] + P[1][k] + P[2][k]) / 3), cr = Math.hypot(c[0], c[2] - B0Z) || 1;
    const radial = (n[0] * c[0] + n[2] * (c[2] - B0Z)) / cr / nl;
    const cls = n[1] / nl > 0.7 ? (c[1] > 0.2 ? 'rim' : 'floor') : radial > 0 ? 'outer' : 'inner';
    const deg = p => Math.atan2(p[2] - B0Z, p[0]) * 180 / Math.PI, cd = deg(c), halfA = cd >= -90 && cd <= 90;
    const along = p => { let d = deg(p); if (!halfA && d < 90) d += 360; const s = halfA ? (d - HALF[0]) / (HALF[1] - HALF[0]) : (2 * HALF[1] - HALF[0] - d) / (HALF[1] - HALF[0]); return Math.min(1, Math.max(0, s)); };
    const uv = P.map(p => {
      if (cls === 'floor') return [CANAL_UV.floor.u + p[0] * CANAL_UV.floor.k, CANAL_UV.floor.v + (p[2] - B0Z) * CANAL_UV.floor.k];
      const S = cls === 'rim' ? CANAL_UV.rim : CANAL_UV.wall, u = S.u0 + along(p) * (S.u1 - S.u0);
      if (cls === 'rim') return [u, Math.hypot(p[0], p[2] - B0Z) < RIM_SPLIT ? S.vIn : S.vOut];
      return [u, S.vTop + (BASIN_H - p[1]) / BASIN_H * (S.vBot - S.vTop)];
    });
    const e1 = sub(P[1], P[0]), e2 = sub(P[2], P[0]), a1 = sub(uv[1], uv[0]), a2 = sub(uv[2], uv[0]), det = a1[0] * a2[1] - a2[0] * a1[1];
    let T = null, B = null;
    if (Math.abs(det) > 1e-12) { T = e1.map((x, k) => -(x * a2[1] - e2[k] * a1[1]) / det); B = e1.map((x, k) => -(e2[k] * a1[0] - x * a2[0]) / det); }
    t.forEach((i, k) => {
      const r = Buffer.from(src.verts[i]);
      RDM.setUV(r, uv[k]);
      if (T && Math.hypot(...T) > 1e-9 && Math.hypot(...B) > 1e-9) { enc(r, 12, T); enc(r, 16, B); }
      idx.push(verts.length); verts.push(r);
    });
  }
  return { verts, idx };
}
const basinSrc = canalSkinned(recordsOf(main, 113));
const waterSrc = recordsOf(main, 173);
const disc = compact(waterSrc.verts, triList(waterSrc.idx).filter(t => t.every(i => RDM.P(waterSrc.verts[i])[2] > -0.3)));
const WATER_TMPL = waterSrc.verts[23];
const conn = recordsOf(TEMPLATE, 0);                // local x -0.38..0.38 (framed pouring end at -x), y ±0.069, z ±0.105
const CONN_HALF = 0.38, CONN_HY = 0.069, CONN_HZ = 0.105;
const qmul = (a, b) => [a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1], a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0], a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3], a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2]];
function strip(corners, rot) {
  const verts = corners.map((p, k) => { const r = moved(WATER_TMPL, p, rot); RDM.setUV(r, [0.535 + (k === 1 || k === 2 ? 0.05 : 0), 0.6 + (k >= 2 ? 0.25 : 0)]); return r; });
  let idx = [0, 1, 2, 0, 2, 3];
  if (RDM.triN(...[0, 1, 2].map(i => corners[i]))[1] < 0) idx = [0, 2, 1, 0, 3, 2];
  return { verts, idx };
}

// ---- cfg text ----
const f6 = v => (Math.abs(v) < 5e-7 ? 0 : v).toFixed(6);
const lodInfos = ['\t\t\t<MaterialLODInfos>', ...Array(5).fill(['\t\t\t\t<i>', '\t\t\t\t\t<Indices>', '\t\t\t\t\t\t<i>0</i>', '\t\t\t\t\t</Indices>', '\t\t\t\t</i>']).flat(), '\t\t\t</MaterialLODInfos>'];
const still = t => [`${t}<Config>`, `${t}\t<ConfigType>ORIENTATION_TRANSFORM</ConfigType>`, `${t}\t<Conditions>0</Conditions>`,
  ...['x', 'y', 'z'].map(a => `${t}\t<Position.${a}>0.000000</Position.${a}>`), ...['x', 'y', 'z'].map(a => `${t}\t<Rotation.${a}>0.000000</Rotation.${a}>`),
  `${t}\t<Rotation.w>1.000000</Rotation.w>`, `${t}\t<Scale>1.000000</Scale>`, `${t}</Config>`];
const visible = (t, cond) => [`${t}<Config>`, `${t}\t<ConfigType>VISIBILITY_TRANSFORM</ConfigType>`, `${t}\t<Conditions>${cond}</Conditions>`, `${t}\t<AnimationTime>2.000000</AnimationTime>`, `${t}\t<AnimationMode>1</AnimationMode>`, `${t}</Config>`];
const orient = (T, t) => [`${t}<Config>`, `${t}\t<ConfigType>ORIENTATION_TRANSFORM</ConfigType>`, `${t}\t<Conditions>0</Conditions>`,
  ...['x', 'y', 'z'].map((a, k) => `${t}\t<Position.${a}>${f6(T.p[k])}</Position.${a}>`), ...['x', 'y', 'z', 'w'].map((a, k) => `${t}\t<Rotation.${a}>${f6(T.q[k])}</Rotation.${a}>`),
  `${t}\t<Scale>${f6(T.s)}</Scale>`, `${t}</Config>`];
// the vanilla fire station's stream / foam into its basin, but terrain-adapted like the rest of these buildings
function particle(name, P, T, N) {
  return ['<Config>', '\t\t\t<ConfigType>PARTICLE</ConfigType>', '\t\t\t<Transformer>', ...orient(T, '\t\t\t\t'), ...visible('\t\t\t\t', WATERED), '\t\t\t</Transformer>',
    `\t\t\t<Name>${name}</Name>`, `\t\t\t<FileName>data\\graphics\\effects\\particles\\water\\${P.file}</FileName>`, '\t\t\t<TimeScale>1.000000</TimeScale>', '\t\t\t<WindImpact>0.000000</WindImpact>',
    '\t\t\t<ReceiveShadows>0</ReceiveShadows>', '\t\t\t<SoftParticlesEnabled>0</SoftParticlesEnabled>', '\t\t\t<EarlyPass>0</EarlyPass>', '\t\t\t<IsEmitterBound>1</IsEmitterBound>', '\t\t\t<UseDepthBias>0</UseDepthBias>',
    '\t\t\t<AdaptTerrainHeight>1</AdaptTerrainHeight>', '\t\t\t<DelayFadeOut>0</DelayFadeOut>', '\t\t\t<AlwaysVisible>0</AlwaysVisible>', '\t\t\t<DarkenAtNight>1</DarkenAtNight>',
    '\t\t\t<Color>', ...['x', 'y', 'z'].map(a => `\t\t\t\t<${a}>${f6(P.color)}</${a}>`), '\t\t\t</Color>', `\t\t\t<Alpha>${f6(P.alpha)}</Alpha>`, '\t\t\t<TextureAtlas></TextureAtlas>', '\t\t</Config>'].join(N);
}
const indent = s => s.trim().split(/\r?\n/).map(l => '\t\t\t\t\t' + l.trim());
// materials: the Orient canal's stone, the Noria pool's water, the vanilla pump's wood (all ADJUST_TO_TERRAIN_HEIGHT 1)
const CANAL_CFG = path.join(ROOT, BLD, 'canal/irrigation_channel_short_01.cfg');
const STONE = indent(fs.readFileSync(CANAL_CFG, 'latin1').match(/<Materials>\s*<Config>([\s\S]*?)<\/Config>/)[1]);
if (!STONE.some(l => l.includes('canal_system_orient_diff'))) throw new Error('unexpected canal material');
const NORIA_CFG = fs.readFileSync(path.join(ROOT, BLD, 'noria2/s_noria.cfg'), 'latin1');
const pool = blocksOf(NORIA_CFG, 'Models').blocks.find(b => b.text.includes('s_noria_waterpool_water.rdm'));
const WATER = indent(pool.text.match(/<Materials>\s*<Config>([\s\S]*?)<\/Config>\s*<\/Materials>/)[1]);
const spoutBlock = blocksOf(NORIA_CFG, 'Models').blocks.find(b => b.text.includes('s_noria_spout_lod0.rdm'));
const WOOD = indent(spoutBlock.text.match(/<Materials>\s*<Config>([\s\S]*?)<\/Config>\s*<\/Materials>/)[1]);
if (!WOOD.some(l => l.includes('riverslot_waterpump_01_diff'))) throw new Error('unexpected pump material');
function model(name, file, material, transformers, N) {
  return ['<Config>', '\t\t\t<ConfigType>MODEL</ConfigType>', '\t\t\t<IgnoreRuinState>0</IgnoreRuinState>', `\t\t\t<FileName>${file}</FileName>`, ...lodInfos, `\t\t\t<Name>${name}</Name>`,
    '\t\t\t<Transformer>', ...transformers, '\t\t\t</Transformer>', '\t\t\t<Materials>', '\t\t\t\t<Config>', ...material, '\t\t\t\t</Config>', '\t\t\t</Materials>', '\t\t</Config>'].join(N);
}

// ---- measuring the wall ----
function ifoInfo(ifoText) {
  const m = ifoText.match(/<Name>watersupply_connector<\/Name>\s*<Position>\s*<xf>([^<]*)<\/xf>\s*<yf>[^<]*<\/yf>\s*<zf>([^<]*)<\/zf>/);
  if (!m) throw new Error('no watersupply_connector');
  const bb = ifoText.match(/<BuildBlocker>([\s\S]*?)<\/BuildBlocker>/)[1];
  const xs = [...bb.matchAll(/<xf>([^<]*)</g)].map(x => +x[1]), zs = [...bb.matchAll(/<zf>([^<]*)</g)].map(x => +x[1]);
  const c = [+m[1], 0, +m[2]], fp = { x0: Math.min(...xs), x1: Math.max(...xs), z0: Math.min(...zs), z1: Math.max(...zs) };
  // outward axis: the blocker edge the connector lies beyond
  const out = c[2] > fp.z1 ? [0, 0, 1] : c[2] < fp.z0 ? [0, 0, -1] : c[0] > fp.x1 ? [1, 0, 0] : c[0] < fp.x0 ? [-1, 0, 0] : null;
  if (!out) throw new Error('connector inside the BuildBlocker');
  return { c, out, fp };
}
// rays from o along d (into the building) at three lateral offsets and three heights; the wall's mid hit point and
// its outward normal
function measureWall(cfgRel, o, d, half) {
  const scene = loadScene(ROOT, cfgRel, IDENT, { skipModel: (n, f) => OURS.test(f) || OLD_PIPE.test(f) });
  const lat = [-d[2], 0, d[0]];
  const hit = q => {
    let best = Infinity, src = '';
    for (const t of scene.tris) {
      const [a, b, cc] = t.v, e1 = sub(b, a), e2 = sub(cc, a), p = cross(d, e2), det = dot(e1, p);
      if (Math.abs(det) < 1e-9) continue;
      const tv = sub(q, a), u = dot(tv, p) / det; if (u < 0 || u > 1) continue;
      const r = cross(tv, e1), v = dot(d, r) / det; if (v < 0 || u + v > 1) continue;
      const tt = dot(e2, r) / det; if (tt > 0 && tt < best) { best = tt; src = path.basename(t.src || ''); }
    }
    return { t: best, src };
  };
  const at = {};
  for (const off of [-half, 0, half]) {
    const hs = [0.3, 0.5, 0.7].map(y => hit([o[0] + lat[0] * off, y, o[2] + lat[2] * off]));
    if (hs.some(h => !isFinite(h.t))) throw new Error('no wall at offset ' + off);
    const t = hs.reduce((s, h) => s + h.t, 0) / hs.length;
    at[off] = { t, p: [o[0] + lat[0] * off + d[0] * t, 0, o[2] + lat[2] * off + d[2] * t], src: hs.map(h => h.src), spread: Math.max(...hs.map(h => h.t)) - Math.min(...hs.map(h => h.t)) };
  }
  const w = sub(at[half].p, at[-half].p);
  let n = [w[2], 0, -w[0]]; const nl = Math.hypot(...n); n = n.map(x => x / nl);
  if (dot(n, d) > 0) n = n.map(x => -x);
  const bend = dot(sub(at[0].p, at[-half].p), n);   // the mid hit should lie on the line through the outer two
  return { p: at[0].p, t: at[0].t, n, bend, spread: Math.max(...Object.values(at).map(a => a.spread)), src: [...new Set(Object.values(at).flatMap(a => a.src))] };
}

// ---- one building ----
const add = (a, b) => a.map((x, k) => x + b[k]), mul = (a, s) => a.map(x => x * s);
function build(key) {
  const B = BUILDINGS[key], dir = path.join(ROOT, BLD, B.dir), cfgRel = `${BLD}${B.dir}/${B.cfg}.cfg`;
  const { c, out } = ifoInfo(fs.readFileSync(path.join(dir, B.cfg + '.ifo'), 'latin1'));
  const o = B.wall ? [B.wall.from[0], 0, B.wall.from[1]] : c, d = B.wall ? [B.wall.dir[0], 0, B.wall.dir[1]] : mul(out, -1);
  const W = measureWall(cfgRel, o, d, B.wall ? B.wall.half : 0.35);
  console.log(`${key}: connector ${c[0]}/${c[2]} out ${out.join(',')}; wall hit ${W.p[0].toFixed(3)}/${W.p[2].toFixed(3)} (${W.src.join(', ')}), normal ${W.n.map(v => v.toFixed(3)).join(' ')}, bend ${W.bend.toFixed(3)}, lean ${W.spread.toFixed(3)}`);
  if (Math.abs(W.bend) > 0.03 || W.spread > 0.05) throw new Error(key + ': the wall is not flat enough for the basin');

  // ---- basin + water disc: on the wall, facing its normal, cut off CLIP_IN inside it ----
  // (or, with B.basin, at a given centre and facing, cut by the measured wall and by B.basin.clips as well)
  const BB = B.basin || {};
  const C = BB.at ? [BB.at[0], 0, BB.at[1]] : add(W.p, mul(W.n, OUT_OF_WALL));
  const face = BB.facing ? [BB.facing[0], 0, BB.facing[1]] : W.n;
  const Rp = rotY(Math.atan2(face[2], -face[0]));
  const bs = B.basinScale || 1;                                 // plan scale of the basin (height kept)
  const atC = p => { const q = canP(p), r = Rp([q[0] * bs, q[1], q[2] * bs]); return [C[0] + r[0], r[1], C[2] + r[2]]; };
  const planes = [{ p: W.p, n: W.n, depth: CLIP_IN }, ...(BB.clips || []).map(k => ({ p: [k.p[0], 0, k.p[1]], n: [k.n[0], 0, k.n[1]], depth: k.depth }))];
  const cutAll = mesh => planes.reduce((m, P) => clip(m, p => dot(sub(p, P.p), mul(P.n, -1)) - P.depth), mesh);
  const basin = cutAll({ verts: basinSrc.verts.map(v => moved(v, atC(RDM.P(v)), x => Rp(canR(x)))), idx: basinSrc.idx });
  const water = cutAll({ verts: disc.verts.map(v => moved(v, atC(RDM.P(v)), x => Rp(canR(x)))), idx: disc.idx });

  // ---- trough: the vanilla fire station's frame (x along the canal axis, outwards; z sideways), origin on the connector ----
  const ang = Math.atan2(-out[2], out[0]), Rf = rotY(ang), Qf = [0, Math.sin(ang / 2), 0, Math.cos(ang / 2)];
  const latV = Rf([0, 0, 1]), rel = sub(C, c), aC = dot(rel, out), lC = dot(rel, latV);
  const shift = Math.max(-MAX_SHIFT, Math.min(MAX_SHIFT, lC)), lRel = lC - shift;
  const toB = v => add(add(c, mul(latV, shift)), Rf(v));
  // pouring end: POUR_R from the basin centre towards the canal, moved out until the trough's corners clear the wall
  const hw = CONN_HZ * S;
  const wallGap = aE => Math.min(...[-hw, hw].map(l => dot(sub(toB([aE, 0, l]), W.p), W.n)));
  const pr = POUR_R * bs, inner = BASIN_INNER_R * bs;
  let aB = aC + Math.sqrt(Math.max(0, pr * pr - lRel * lRel));
  while (wallGap(aB) < WALL_GAP) aB += 0.005;
  const pourR = Math.hypot(aB - aC, lRel);
  if (pourR > inner - 0.03) throw new Error(`${key}: the stream would land ${pourR.toFixed(2)} from the basin centre`);
  // horizontal piece: framed end at aB, canal end at OUTER_A, its bottom just on the basin rim (vanilla tilt)
  const cosT = qrot(Q_TILT, [1, 0, 0])[0], kh = (OUTER_A - aB) / (2 * CONN_HALF * S * cosT), aMid = (aB + OUTER_A) / 2;
  const hLocal = (l, y0) => { const v = qrot(Q_TILT, [l[0] * kh * S, l[1] * S, l[2] * S]); return [v[0] + aMid, v[1] + y0, v[2]]; };
  const yH = BASIN_RIM_Y + 0.006 - Math.min(...conn.verts.map(v => hLocal(RDM.P(v), 0)[1]));
  const H = l => toB(hLocal(l, yH)), HR = v => Rf(qrot(Q_TILT, v));
  const horiz = { verts: conn.verts.map(v => moved(v, H(RDM.P(v)), HR)), idx: conn.idx };
  const topY = Math.max(...horiz.verts.map(v => RDM.P(v)[1]));
  // vertical piece: in the canal next to its end wall, from the horizontal piece's top down to the vanilla depth
  const cosV = Math.abs(qrot(Q_VERT, [1, 0, 0])[1]), kv = (topY - VERT_BOTTOM) / (2 * CONN_HALF * S * cosV);
  const vLocal = l => { const v = qrot(Q_VERT, [l[0] * kv * S, l[1] * S, l[2] * S]); return [v[0] + VERT_A, v[1] + (topY + VERT_BOTTOM) / 2, v[2]]; };
  const vert = { verts: conn.verts.map(v => moved(v, toB(vLocal(RDM.P(v))), x => Rf(qrot(Q_VERT, x)))), idx: conn.idx };
  const trough = join(horiz, vert);
  const troughWater = strip([[-0.378, -WATER_HW], [0.378, -WATER_HW], [0.378, WATER_HW], [-0.378, WATER_HW]].map(([x, z]) => H([x, WATER_YL, z])), HR);
  // stream from the pouring end, foam where it lands (vanilla rotation, scale and spacing)
  const streamAt = H([-CONN_HALF + 0.01, WATER_YL, 0]);
  const foamAt = add(streamAt, Rf([-FOAM_BACK, 0, 0])); foamAt[1] = BASIN_WATER_Y + 0.018 - 2.19 * P_SCALE;
  const foamR = Math.hypot(foamAt[0] - C[0], foamAt[2] - C[2]);
  if (foamR > inner) throw new Error(`${key}: the foam would sit ${foamR.toFixed(2)} from the basin centre`);
  const qP = qmul(Qf, Q_STREAM);
  console.log(`   basin centre ${C[0].toFixed(3)}/${C[2].toFixed(3)}; trough ${shift.toFixed(2)} beside the connector, pouring end ${(-aB).toFixed(3)} from it (stream lands ${pourR.toFixed(2)} from the basin centre, foam ${foamR.toFixed(2)}), length x${kh.toFixed(2)}, top ${topY.toFixed(3)}, upright x${kv.toFixed(2)}`);

  const relDir = `${BLD}${B.dir}/rdm/`, files = {};
  for (const [name, mesh] of Object.entries({ outlet_basin: basin, outlet_basin_water: water, outlet_trough: trough, outlet_trough_water: troughWater })) {
    files[name] = relDir + name + '_lod0.rdm';
    writeRdm(path.join(ROOT, files[name]), mesh);
  }
  // ---- cfg: drop the two metal pipes (and an earlier run's blocks), add the outlet ----
  const cfgFile = path.join(ROOT, cfgRel);
  const cfg = fs.readFileSync(cfgFile, 'latin1'), N = cfg.includes('\r\n') ? '\r\n' : '\n';
  const t4 = '\t\t\t\t', ST = still(t4);
  let r = relist(cfg, 'Models', b => OURS.test(b) || OLD_PIPE.test(b), [
    model('canal_outlet_basin', files.outlet_basin, STONE, ST, N),
    model('canal_outlet_basin_water', files.outlet_basin_water, WATER, [...ST, ...visible(t4, WATERED)], N),
    model('canal_outlet_trough', files.outlet_trough, WOOD, [...ST, ...visible(t4, CONNECTED)], N),
    model('canal_outlet_trough_water', files.outlet_trough_water, WATER, [...ST, ...visible(t4, WATERED)], N),
  ].map(b => '\t\t' + b), N);
  const removed = r.removed;
  r = relist(r.text, 'Particles', b => OURS.test(b), [
    particle('canal_outlet_stream', STREAM, { p: streamAt, q: qP, s: P_SCALE }, N),
    particle('canal_outlet_foam', FOAM, { p: foamAt, q: qP, s: P_SCALE }, N),
  ].map(b => '\t\t' + b), N);
  fs.writeFileSync(cfgFile, r.text, 'latin1');
  console.log(`   ${B.cfg}.cfg: ${removed} model blocks and ${r.removed} particles replaced`);
}

const keys = process.argv.slice(2).length ? process.argv.slice(2) : Object.keys(BUILDINGS);
for (const k of keys) { if (!BUILDINGS[k]) throw new Error('unknown building ' + k); build(k); }
