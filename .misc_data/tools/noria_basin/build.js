// Noria (1404000212, data/graphics/buildings/orient/noria2/s_noria.cfg): water outlet made of Enbesa Water Pump parts.
//
//   node build.js            -> writes noria2/rdm/s_noria_{basin,basin_water,spout,canal_pipe,canal_pipe_water}_lod0.rdm,
//                               rewrites the outlet MODEL / PARTICLE blocks of s_noria.cfg and moves the
//                               irrigation_connector dummy in s_noria.ifo. Re-runnable: it first removes what it added
//                               (and the two DLC10 metal pipes it replaced).
//
// Layout (Noria local frame, footprint x -2..2, z -3..3, house wall on the -x side at x WALL_X, z 0.77..2.55):
//   - round basin (pump main mesh, Meta 113) half inside the house wall, centred on the wall's blind arch, skinned
//     with the Orient canal's stone blocks (its uvs are re-mapped onto the canal atlas), with its water disc (pump water Meta 173, the part over the basin);
//   - a short piece of the pump's wooden connector trough sticking out of the wall above it (the trough's framed
//     pouring end; basin, water and trough are all cut off inside the wall, the house being an open passage), a water strip in it, and an always-on falling stream + foam (the particles the pump uses where its
//     trough pours into the canal);
//   - the whole connector trough from the basin rim to the canal tile, with water strip, stream and foam, shown only
//     while a canal is connected (condition 67108864, VISIBILITY_TRANSFORM like the vanilla pump).
// The connector dummy sits on the tile in front of the basin (CONNECTOR), one tile centre outside the BuildBlocker.
//
// All Noria materials use ADJUST_TO_TERRAIN_HEIGHT 1, which drops a MODEL's transform Y, so every piece is baked into
// its mesh at its final place (identity transforms). The pump's connector piece keeps its vanilla placement relative
// to the basin (basin centre -> connector dummy 1.0), squeezed along its length to the 0.78 available here.
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '../../..');
const RDM = require('../lighthouse_foundation/rdmedit.js');
const { readStruct } = require('../rdm_compact/rdmio.js');
const VAN = 'D:/anno_data/1800/data/';
const PUMP_RDM = VAN + 'dlc06/graphics/buildings/special/river_mine_colony_02/rdm/';
const DIR = path.join(ROOT, 'data/graphics/buildings/orient/noria2');
const REL = 'data/graphics/buildings/orient/noria2/rdm/';

// ---- layout ----
const WALL_X = -1.71;                         // house wall, outer face (flat, the arch is painted)
// The house is an open passage: the wall's inner face is at x -1.52 near the floor and leans further in higher up
// (-1.46 at y 0.55). Whatever reaches through it shows inside the archway, so every piece on the wall ends here.
const WALL_CLIP = -1.57;
const C = { x: -1.72, z: 1.5 };               // basin centre: on the wall, centre of the connector tile
const CONNECTOR = { x: -2.5, z: 1.5 };        // irrigation_connector dummy = where the canal trough ends
const SPOUT = { out: 0.16, y: 0.55, tilt: 8, scale: 0.9 }; // stub: length outside the wall, centre height, drop (deg)
const WATER_YL = -0.02;                       // water strip height inside the trough (trough-local; floor -0.058, rim 0.069)
const WATER_HW = 0.082;                       // strip half width (the trough's inner half width is 0.079)
const STREAM_S = 0.08, FOAM_S = 0.055;        // always-on stream / foam particle scale (the vanilla canal ones are 0.1 / 0.07)

// ---- vanilla pump frame (riverslot_waterpump_main_01.cfg) ----
const B0Z = 0.015;                            // basin centre z in the pump mesh (x 0)
const BASIN_WATER_Y = 0.19;
const CONN_T = { p: [0, 0.138145, 0.656897], q: [-0.029208, -0.706520, -0.028748, -0.706509], s: 0.9 }; // water_connector
const V_STREAM = { p: [-0.002763, 0.087327, 0.964030], q: [0, -0.707107, 0, 0.707107], s: 0.1 };
const V_FOAM = { p: [0.000506, -0.138709, 1.032599], q: [0, -0.509867, 0, 0.860253], s: 0.07 };

// ---- math ----
const qrot = (q, v) => { const [x, y, z, w] = q, tx = 2 * (y * v[2] - z * v[1]), ty = 2 * (z * v[0] - x * v[2]), tz = 2 * (x * v[1] - y * v[0]); return [v[0] + w * tx + (y * tz - z * ty), v[1] + w * ty + (z * tx - x * tz), v[2] + w * tz + (x * ty - y * tx)]; };
const qmul = (a, b) => [a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1], a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0], a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3], a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2]];
// pump frame -> Noria frame: quarter turn about +Y taking the pump's +z (towards its canal) to the Noria's -x
const MAPQ = [0, -Math.SQRT1_2, 0, Math.SQRT1_2];
const mapR = v => [-v[2], v[1], v[0]];
const mapP = p => [C.x - (p[2] - B0Z), p[1], C.z + p[0]];

// ---- vertex records (24 bytes: P4h N4b G4b B4b T2h) ----
const dec = (r, o) => [0, 1, 2].map(k => r[o + k] / 255 * 2 - 1);
function enc(r, o, v) {
  const l = Math.hypot(...v) || 1;
  for (let k = 0; k < 3; k++) r[o + k] = Math.max(0, Math.min(255, Math.round((v[k] / l + 1) / 2 * 255)));
  r[o + 3] = r[o + 2] < 128 ? 1 : 0;          // z-sign flag
}
function moved(rec, pos, rot) {
  const r = Buffer.from(rec);
  RDM.setP(r, pos);
  for (const o of [8, 12, 16]) enc(r, o, rot(dec(rec, o)));
  return r;
}
function recordsOf(file, metaIndex) {
  const st = readStruct(file), m = st.metas[metaIndex];
  if (m.stride !== 24) throw new Error('stride ' + m.stride);
  const verts = [...Array(m.vcount)].map((_, i) => Buffer.from(st.b.subarray(m.vb + i * 24, m.vb + i * 24 + 24)));
  const idx = [...Array(m.icount)].map((_, i) => m.isize === 2 ? st.b.readUInt16LE(m.ib + i * 2) : st.b.readUInt32LE(m.ib + i * 4));
  return { verts, idx };
}
// keep only the given triangles, drop unused vertices and triangles that collapsed
function compact(verts, tris) {
  const out = [], idx = [], remap = new Map();
  const key = v => v.subarray(0, 6).toString('hex');
  for (const t of tris) {
    if (new Set(t.map(i => key(verts[i]))).size < 3) continue;
    for (const i of t) { if (!remap.has(i)) { remap.set(i, out.length); out.push(verts[i]); } idx.push(remap.get(i)); }
  }
  return { verts: out, idx };
}
// cut a piece off at the plane x = WALL_CLIP, keeping the outside (smaller x); cut edges get interpolated records
function clipAtWall({ verts, idx }) {
  const mix = (a, b, t) => {
    const r = Buffer.from(a), pa = RDM.P(a), pb = RDM.P(b), ua = RDM.UV(a), ub = RDM.UV(b);
    RDM.setP(r, pa.map((x, k) => x + (pb[k] - x) * t));
    for (const o of [8, 12, 16]) { const va = dec(a, o), vb = dec(b, o); enc(r, o, va.map((x, k) => x + (vb[k] - x) * t)); }
    RDM.setUV(r, [ua[0] + (ub[0] - ua[0]) * t, ua[1] + (ub[1] - ua[1]) * t]);
    return r;
  };
  const out = [], oi = [], seen = new Map();
  const put = r => { const k = r.toString('hex'); if (!seen.has(k)) { seen.set(k, out.length); out.push(r); } return seen.get(k); };
  let cut = 0;
  for (const t of triList(idx)) {
    const poly = t.map(i => verts[i]), res = [];
    for (let k = 0; k < 3; k++) {
      const a = poly[k], b = poly[(k + 1) % 3], xa = RDM.P(a)[0], xb = RDM.P(b)[0];
      if (xa <= WALL_CLIP) res.push(a);
      if ((xa <= WALL_CLIP) !== (xb <= WALL_CLIP)) res.push(mix(a, b, (WALL_CLIP - xa) / (xb - xa)));
    }
    if (res.length !== 3 || res.some((r, k) => r !== poly[k])) cut++;
    for (let k = 1; k + 1 < res.length; k++) {
      const tri = [res[0], res[k], res[k + 1]].map(put);
      if (new Set(tri.map(i => out[i].subarray(0, 6).toString('hex'))).size === 3) oi.push(...tri);
    }
  }
  return Object.assign(compact(out, triList(oi)), { cut });
}
const triList = idx => [...Array(idx.length / 3)].map((_, i) => [idx[i * 3], idx[i * 3 + 1], idx[i * 3 + 2]]);

const TEMPLATE = PUMP_RDM + 'water_connector_lod0.rdm'; // single Meta, single instance: the container every piece is written into
function writeRdm(name, { verts, idx }) {
  // winding must agree with the stored normals
  let bad = 0;
  for (const t of triList(idx)) {
    const [a, b, c] = t.map(i => RDM.P(verts[i])), n = RDM.triN(a, b, c), vn = t.map(i => dec(verts[i], 8)).reduce((s, v) => s.map((x, k) => x + v[k]), [0, 0, 0]);
    if (n[0] * vn[0] + n[1] * vn[1] + n[2] * vn[2] < 0) bad++;
  }
  if (bad) throw new Error(`${name}: ${bad} triangles wound against their normals`);
  const M = RDM.load(TEMPLATE);
  M.verts = verts; M.idx = idx;
  const out = path.join(DIR, 'rdm', name);
  RDM.save(M, out);
  const lo = [Infinity, Infinity, Infinity], hi = [-Infinity, -Infinity, -Infinity];
  for (const v of verts) RDM.P(v).forEach((q, k) => { lo[k] = Math.min(lo[k], q); hi[k] = Math.max(hi[k], q); });
  const b = fs.readFileSync(out);
  [...lo, ...hi].forEach((v, k) => b.writeFloatLE(v, M.m.entry + 28 + k * 4));
  fs.writeFileSync(out, b);
  console.log('   bounds', lo.map(v => v.toFixed(3)).join(' '), '..', hi.map(v => v.toFixed(3)).join(' '));
  return { lo, hi };
}

// ---- pieces ----
const main = PUMP_RDM + 'riverslot_waterpump_main_01_lod0.rdm';
// basin = Meta 113 of the pump's main mesh (140 vertices around the origin, y 0..0.23)
// It gets the Orient canal's stone: every triangle is re-mapped onto strips of the canal atlas
// (canal_system_orient_diff/norm, 431 px per unit, 4 coping blocks per tile; strips of irrigation_channel_short_01).
// The pump basin is two mirrored halves that meet at the front (angle 90 deg in the pump frame, where its canal is)
// and at a flat, wall-less side at the back (-118..-62 deg, inside the house wall here): one canal tile per half,
// so a joint sits on the front seam and the blocks are symmetric about it.
const CANAL_UV = {
  rim: { u0: 0.5545, u1: 0.7650, vIn: 0.6928, vOut: 0.7055 },   // rimtop_R: coping blocks, inner .. outer edge
  wall: { u0: 0.0160, u1: 0.2262, vTop: 0.7068, vBot: 0.7385 }, // outerwall_R: two clean staggered courses
  floor: { u: 0.115, v: 0.885, k: 0.2108 },                      // the dry canal bed
};
const BASIN_H = 0.229, RIM_SPLIT = 0.31, HALF = [-62, 90];      // rim height, inner/outer rim radius limit, half A's angles
const basinSrc = recordsOf(main, 113);
function canalSkinned(src) {
  const sub = (a, b) => a.map((x, k) => x - b[k]), cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const verts = [], idx = [];
  let tChk = 0, bChk = 0, nChk = 0;
  for (const t of triList(src.idx)) {
    const P = t.map(i => RDM.P(src.verts[i])), n = cross(sub(P[1], P[0]), sub(P[2], P[0])), nl = Math.hypot(...n);
    if (nl < 1e-9) continue;
    const c = [0, 1, 2].map(k => (P[0][k] + P[1][k] + P[2][k]) / 3), cr = Math.hypot(c[0], c[2] - B0Z) || 1;
    const radial = (n[0] * c[0] + n[2] * (c[2] - B0Z)) / cr / nl;
    const cls = n[1] / nl > 0.7 ? (c[1] > 0.2 ? 'rim' : 'floor') : radial > 0 ? 'outer' : 'inner';
    // along the canal: 0 at the back, 1 at the front seam, in either half
    const deg = p => Math.atan2(p[2] - B0Z, p[0]) * 180 / Math.PI, cd = deg(c), halfA = cd >= -90 && cd <= 90;
    const along = p => { let d = deg(p); if (!halfA && d < 90) d += 360; const s = halfA ? (d - HALF[0]) / (HALF[1] - HALF[0]) : (2 * HALF[1] - HALF[0] - d) / (HALF[1] - HALF[0]); return Math.min(1, Math.max(0, s)); };
    const uv = P.map(p => {
      if (cls === 'floor') return [CANAL_UV.floor.u + p[0] * CANAL_UV.floor.k, CANAL_UV.floor.v + (p[2] - B0Z) * CANAL_UV.floor.k];
      const S = cls === 'rim' ? CANAL_UV.rim : CANAL_UV.wall, u = S.u0 + along(p) * (S.u1 - S.u0);
      if (cls === 'rim') return [u, Math.hypot(p[0], p[2] - B0Z) < RIM_SPLIT ? S.vIn : S.vOut];
      return [u, S.vTop + (BASIN_H - p[1]) / BASIN_H * (S.vBot - S.vTop)];
    });
    // tangent basis as vanilla stores it: T = -dP/du, B = -dP/dv
    const e1 = sub(P[1], P[0]), e2 = sub(P[2], P[0]), a1 = sub(uv[1], uv[0]), a2 = sub(uv[2], uv[0]), det = a1[0] * a2[1] - a2[0] * a1[1];
    let T = null, B = null;
    if (Math.abs(det) > 1e-12) { T = e1.map((x, k) => -(x * a2[1] - e2[k] * a1[1]) / det); B = e1.map((x, k) => -(e2[k] * a1[0] - x * a2[0]) / det); }
    // the same rule on the mesh's own uvs must give its stored basis (checked on the way)
    const o1 = sub(RDM.UV(src.verts[t[1]]), RDM.UV(src.verts[t[0]])), o2 = sub(RDM.UV(src.verts[t[2]]), RDM.UV(src.verts[t[0]])), od = o1[0] * o2[1] - o2[0] * o1[1];
    if (Math.abs(od) > 1e-9) {
      const oT = e1.map((x, k) => -(x * o2[1] - e2[k] * o1[1]) / od), oB = e1.map((x, k) => -(e2[k] * o1[0] - x * o2[0]) / od);
      const sT = dec(src.verts[t[0]], 12), sB = dec(src.verts[t[0]], 16), dotn = (a, b) => (a[0] * b[0] + a[1] * b[1] + a[2] * b[2]) / (Math.hypot(...a) * Math.hypot(...b) || 1);
      tChk += dotn(oT, sT); bChk += dotn(oB, sB); nChk++;
    }
    t.forEach((i, k) => {
      const r = Buffer.from(src.verts[i]);
      RDM.setUV(r, uv[k]);
      if (T && Math.hypot(...T) > 1e-9 && Math.hypot(...B) > 1e-9) { enc(r, 12, T); enc(r, 16, B); }
      idx.push(verts.length); verts.push(r);
    });
  }
  console.log(`basin: ${idx.length / 3} triangles on the canal atlas; stored tangent vs -dP/du ${(tChk / nChk).toFixed(2)}, bitangent vs -dP/dv ${(bChk / nChk).toFixed(2)} (1 = same rule)`);
  return { verts, idx };
}
const basinSkin = canalSkinned(basinSrc);
const basin = { verts: basinSkin.verts.map(v => moved(v, mapP(RDM.P(v)), mapR)), idx: basinSkin.idx };

// water: Meta 173 holds all the pump's water; the disc over the basin is the part with z > -0.3
const waterSrc = recordsOf(main, 173);
const disc = compact(waterSrc.verts, triList(waterSrc.idx).filter(t => t.every(i => RDM.P(waterSrc.verts[i])[2] > -0.3)));
const WATER_TMPL = waterSrc.verts[23];        // disc centre: normal straight up
// a water strip: 4 corners already in the Noria frame, rot = how the pump-frame tangent basis got there
function strip(corners, rot) {
  const verts = corners.map((p, k) => { const r = moved(WATER_TMPL, p, rot); RDM.setUV(r, [0.535 + (k === 1 || k === 2 ? 0.05 : 0), 0.6 + (k >= 2 ? 0.25 : 0)]); return r; });
  let idx = [0, 1, 2, 0, 2, 3];
  const n = RDM.triN(...[0, 1, 2].map(i => corners[i]));
  if (n[1] < 0) idx = [0, 2, 1, 0, 3, 2];
  return { verts, idx };
}
const join = (...parts) => { const verts = [], idx = []; for (const p of parts) { const o = verts.length; verts.push(...p.verts); idx.push(...p.idx.map(i => i + o)); } return { verts, idx }; };

const conn = recordsOf(TEMPLATE, 0);
// spout: the trough's framed pouring end (local x -0.38) pokes out of the wall, the rest is cut off 0.2 inside it
const tilt = SPOUT.tilt * Math.PI / 180, A = [Math.cos(tilt), Math.sin(tilt), 0], U = [-Math.sin(tilt), Math.cos(tilt), 0];
const spoutR = v => [A[0] * v[0] + U[0] * v[1], A[1] * v[0] + U[1] * v[1], v[2]];
const TIP = [WALL_X - SPOUT.out, SPOUT.y - Math.sin(tilt) * SPOUT.out, C.z];
const spoutP = l => { const r = spoutR([(l[0] + 0.38) * SPOUT.scale, l[1] * SPOUT.scale, l[2] * SPOUT.scale]); return [TIP[0] + r[0], TIP[1] + r[1], TIP[2] + r[2]]; };
const spout = clipAtWall({ verts: conn.verts.map(v => moved(v, spoutP(RDM.P(v)), spoutR)), idx: conn.idx });
const spoutWater = strip([[-0.378, -WATER_HW], [0, -WATER_HW], [0, WATER_HW], [-0.378, WATER_HW]].map(([x, z]) => spoutP([x, WATER_YL, z])), v => spoutR(mapR(v)));

// canal trough: vanilla placement next to the basin, squeezed along its length so it ends on the connector dummy
const connV = l => { const r = qrot(CONN_T.q, l.map(x => x * CONN_T.s)); return r.map((x, k) => x + CONN_T.p[k]); };
const zs = conn.verts.map(v => connV(RDM.P(v))[2]), Z0 = Math.min(...zs), Z1 = Math.max(...zs);
const END_Z = B0Z + (C.x - CONNECTOR.x);      // pump-frame z that lands on the connector
const K = (END_Z - Z0) / (Z1 - Z0);
const squeeze = p => [p[0], p[1], Z0 + (p[2] - Z0) * K];
const pipeP = l => mapP(squeeze(connV(l))), pipeR = v => mapR(qrot(CONN_T.q, v));
const pipe = { verts: conn.verts.map(v => moved(v, pipeP(RDM.P(v)), pipeR)), idx: conn.idx };
const pipeWater = strip([[-0.378, -WATER_HW], [0.378, -WATER_HW], [0.378, WATER_HW], [-0.378, WATER_HW]].map(([x, z]) => pipeP([x, WATER_YL, z])), pipeR);

console.log(`canal trough: pump z ${Z0.toFixed(3)}..${Z1.toFixed(3)} squeezed x${K.toFixed(3)} -> Noria x ${mapP([0, 0, Z0])[0].toFixed(3)}..${mapP(squeeze([0, 0, Z1]))[0].toFixed(3)}`);
writeRdm('s_noria_basin_lod0.rdm', clipAtWall(basin));
writeRdm('s_noria_basin_water_lod0.rdm', clipAtWall(join({ verts: disc.verts.map(v => moved(v, mapP(RDM.P(v)), mapR)), idx: disc.idx }, spoutWater)));
writeRdm('s_noria_spout_lod0.rdm', spout);
writeRdm('s_noria_canal_pipe_lod0.rdm', pipe);
writeRdm('s_noria_canal_pipe_water_lod0.rdm', pipeWater);

// ---- particles ----
// stream: starts on the water strip just behind the spout's tip and falls towards -x (waterfall_falling_white_new drops
// 7.3 units and steps 0.3 forward at scale 1); foam: its sprites sit 2.19 units above its origin
const streamAt = spoutP([-0.36, WATER_YL, 0]);
const P_STREAM = { p: streamAt, q: [0, 1, 0, 0], s: STREAM_S };
const P_FOAM = { p: [streamAt[0] - 0.35 * STREAM_S, BASIN_WATER_Y + 0.018 - 2.19 * FOAM_S, C.z], q: [0, 0, 0, 1], s: FOAM_S };
const viaPump = v => ({ p: mapP(squeeze(v.p)), q: qmul(MAPQ, v.q), s: v.s });
const P_CSTREAM = viaPump(V_STREAM), P_CFOAM = viaPump(V_FOAM);

// ---- cfg ----
const N = '\r\n', f6 = v => (Math.abs(v) < 5e-7 ? 0 : v).toFixed(6);
const orient = (T, t) => [`${t}<Config>`, `${t}\t<ConfigType>ORIENTATION_TRANSFORM</ConfigType>`, `${t}\t<Conditions>0</Conditions>`,
  ...['x', 'y', 'z'].map((a, k) => `${t}\t<Position.${a}>${f6(T.p[k])}</Position.${a}>`), ...['x', 'y', 'z', 'w'].map((a, k) => `${t}\t<Rotation.${a}>${f6(T.q[k])}</Rotation.${a}>`),
  `${t}\t<Scale>${f6(T.s)}</Scale>`, `${t}</Config>`];
const connected = t => [`${t}<Config>`, `${t}\t<ConfigType>VISIBILITY_TRANSFORM</ConfigType>`, `${t}\t<Conditions>67108864</Conditions>`, `${t}\t<AnimationTime>2.000000</AnimationTime>`, `${t}\t<AnimationMode>1</AnimationMode>`, `${t}</Config>`];
const IDENT = { p: [0, 0, 0], q: [0, 0, 0, 1], s: 1 };
const lodInfos = ['\t\t\t<MaterialLODInfos>', ...Array(5).fill(['\t\t\t\t<i>', '\t\t\t\t\t<Indices>', '\t\t\t\t\t\t<i>0</i>', '\t\t\t\t\t</Indices>', '\t\t\t\t</i>']).flat(), '\t\t\t</MaterialLODInfos>'];
const PUMP_MAPS = 'data/dlc06/graphics/buildings/special/river_mine_colony_02/maps/riverslot_waterpump_01';
// the vanilla pump's "waterpump" material, terrain-adapted like the rest of the Noria
const WOOD = `<ConfigType>MATERIAL</ConfigType>
<Name>waterpump</Name>
<ShaderID>8</ShaderID>
<VertexFormat>P4h_N4b_G4b_B4b_T2h</VertexFormat>
<NumBonesPerVertex>0</NumBonesPerVertex>
<METALLIC_TEX_ENABLED>1</METALLIC_TEX_ENABLED>
<cModelMetallicTex>${PUMP_MAPS}_metal.psd</cModelMetallicTex>
<cUseTerrainTinting>0</cUseTerrainTinting>
<SEPARATE_AO_TEXTURE>0</SEPARATE_AO_TEXTURE>
<cSeparateAOTex>data/graphics/effects/default_model_mask.png</cSeparateAOTex>
<Common>Common</Common>
<DIFFUSE_ENABLED>1</DIFFUSE_ENABLED>
<cModelDiffTex>${PUMP_MAPS}_diff.psd</cModelDiffTex>
<NORMAL_ENABLED>1</NORMAL_ENABLED>
<cModelNormalTex>${PUMP_MAPS}_norm.psd</cModelNormalTex>
<cDiffuseColor.r>1.000000</cDiffuseColor.r>
<cDiffuseColor.g>1.000000</cDiffuseColor.g>
<cDiffuseColor.b>1.000000</cDiffuseColor.b>
<cTexScrollSpeed>0.000000</cTexScrollSpeed>
<DYE_MASK_ENABLED>0</DYE_MASK_ENABLED>
<HEIGHT_MAP_ENABLED>0</HEIGHT_MAP_ENABLED>
<cHeightMap>data/graphics/effects/default_height.png</cHeightMap>
<cParallaxScale>1.000000</cParallaxScale>
<PARALLAX_MAPPING_ENABLED>1</PARALLAX_MAPPING_ENABLED>
<SELF_SHADOWING_ENABLED>0</SELF_SHADOWING_ENABLED>
<WATER_CUTOUT_ENABLED>0</WATER_CUTOUT_ENABLED>
<TerrainAdaption>TerrainAdaption</TerrainAdaption>
<ADJUST_TO_TERRAIN_HEIGHT>1</ADJUST_TO_TERRAIN_HEIGHT>
<VERTEX_COLORED_TERRAIN_ADAPTION>0</VERTEX_COLORED_TERRAIN_ADAPTION>
<ABSOLUTE_TERRAIN_ADAPTION>0</ABSOLUTE_TERRAIN_ADAPTION>
<Environment>Environment</Environment>
<cUseLocalEnvironmentBox>1</cUseLocalEnvironmentBox>
<cEnvironmentBoundingBox.x>0.000000</cEnvironmentBoundingBox.x>
<cEnvironmentBoundingBox.y>0.000000</cEnvironmentBoundingBox.y>
<cEnvironmentBoundingBox.z>0.000000</cEnvironmentBoundingBox.z>
<cEnvironmentBoundingBox.w>4.000000</cEnvironmentBoundingBox.w>
<Glow>Glow</Glow>
<GLOW_ENABLED>1</GLOW_ENABLED>
<cEmissiveColor.r>2.000000</cEmissiveColor.r>
<cEmissiveColor.g>2.000000</cEmissiveColor.g>
<cEmissiveColor.b>2.000000</cEmissiveColor.b>
<NIGHT_GLOW_ENABLED>0</NIGHT_GLOW_ENABLED>
<WindRipples>WindRipples</WindRipples>
<WIND_RIPPLES_ENABLED>0</WIND_RIPPLES_ENABLED>
<cWindRippleTex>data/graphics/effects/cloth/clothripple01_1404.psd</cWindRippleTex>
<cWindRippleTiling>0.200000</cWindRippleTiling>
<cWindRippleSpeed>1.000000</cWindRippleSpeed>
<cWindRippleNormalIntensity>0.200000</cWindRippleNormalIntensity>
<cWindRippleMeshIntensity>0.200000</cWindRippleMeshIntensity>
<DisableReviveDistance>0</DisableReviveDistance>`.split('\n').map(l => '\t\t\t\t\t' + l);

const { blocksOf, relist, OUTLET, DLC10_PIPE } = require('./cfglist.js');
const ours = b => OUTLET.test(b) || DLC10_PIPE.test(b);

const cfgFile = path.join(DIR, 's_noria.cfg');
let cfg = fs.readFileSync(cfgFile, 'latin1');
// the water material of the Noria's own pool, so the basin water looks the same
const pool = blocksOf(cfg, 'Models').blocks.find(b => b.text.includes('s_noria_waterpool_water.rdm'));
const WATER = pool.text.match(/<Materials>\s*<Config>([\s\S]*?)<\/Config>\s*<\/Materials>/)[1].trim().split(/\r?\n/).map(l => '\t\t\t\t\t' + l.trim());

function model(name, file, material, transformers) {
  return ['<Config>', '\t\t\t<ConfigType>MODEL</ConfigType>', '\t\t\t<IgnoreRuinState>0</IgnoreRuinState>', `\t\t\t<FileName>${REL}${file}</FileName>`, ...lodInfos, `\t\t\t<Name>${name}</Name>`,
    '\t\t\t<Transformer>', ...transformers, '\t\t\t</Transformer>', '\t\t\t<Materials>', '\t\t\t\t<Config>', ...material, '\t\t\t\t</Config>', '\t\t\t</Materials>', '\t\t</Config>'].join(N);
}
function particle(name, file, T, o) {
  return ['<Config>', '\t\t\t<ConfigType>PARTICLE</ConfigType>', '\t\t\t<Transformer>', ...orient(T, '\t\t\t\t'), ...(o.connected ? connected('\t\t\t\t') : []), '\t\t\t</Transformer>',
    `\t\t\t<Name>${name}</Name>`, `\t\t\t<FileName>data\\graphics\\effects\\particles\\water\\${file}</FileName>`, '\t\t\t<TimeScale>1.000000</TimeScale>', '\t\t\t<WindImpact>0.000000</WindImpact>',
    '\t\t\t<ReceiveShadows>0</ReceiveShadows>', '\t\t\t<SoftParticlesEnabled>1</SoftParticlesEnabled>', '\t\t\t<EarlyPass>0</EarlyPass>', '\t\t\t<IsEmitterBound>1</IsEmitterBound>', '\t\t\t<UseDepthBias>0</UseDepthBias>',
    '\t\t\t<AdaptTerrainHeight>1</AdaptTerrainHeight>', '\t\t\t<DelayFadeOut>0</DelayFadeOut>', '\t\t\t<AlwaysVisible>0</AlwaysVisible>', '\t\t\t<DarkenAtNight>1</DarkenAtNight>',
    '\t\t\t<Color>', ...['x', 'y', 'z'].map(a => `\t\t\t\t<${a}>${f6(o.color)}</${a}>`), '\t\t\t</Color>', `\t\t\t<Alpha>${f6(o.alpha)}</Alpha>`, '\t\t\t<TextureAtlas></TextureAtlas>', '\t\t</Config>'].join(N);
}
// the Orient canal's stone material (first material of a canal piece), for the basin
const CANAL_CFG = path.join(ROOT, 'data/graphics/buildings/orient/canal/irrigation_channel_short_01.cfg');
const STONE = fs.readFileSync(CANAL_CFG, 'latin1').match(/<Materials>\s*<Config>([\s\S]*?)<\/Config>/)[1].trim().split(/\r?\n/).map(l => '\t\t\t\t\t' + l.trim());
if (!STONE.some(l => l.includes('canal_system_orient_diff')) || !STONE.some(l => l.includes('<ADJUST_TO_TERRAIN_HEIGHT>1<'))) throw new Error('unexpected canal material');
const still = orient(IDENT, '\t\t\t\t');
let r = relist(cfg, 'Models', ours, [
  model('basin', 's_noria_basin_lod0.rdm', STONE, still),
  model('basin_water', 's_noria_basin_water_lod0.rdm', WATER, still),
  model('basin_spout', 's_noria_spout_lod0.rdm', WOOD, still),
  model('canal_pipe', 's_noria_canal_pipe_lod0.rdm', WOOD, [...still, ...connected('\t\t\t\t')]),
  model('canal_pipe_water', 's_noria_canal_pipe_water_lod0.rdm', WATER, [...still, ...connected('\t\t\t\t')]),
].map(b => '\t\t' + b), N + N);
console.log('models replaced:', r.removed);
cfg = r.text;
r = relist(cfg, 'Particles', ours, [
  particle('basin_stream', 'waterfall_falling_white_new.rdp', P_STREAM, { color: 2.813, alpha: 0.5 }),
  particle('basin_foam', 'waterfall_bottom_foam.rdp', P_FOAM, { color: 1.895, alpha: 1 }),
  particle('canal_stream', 'waterfall_falling_white_new.rdp', P_CSTREAM, { color: 2.813, alpha: 0.5, connected: true }),
  particle('canal_foam', 'waterfall_bottom_foam.rdp', P_CFOAM, { color: 1.895, alpha: 1, connected: true }),
].map(b => '\t\t' + b), N);
console.log('particles replaced:', r.removed);
fs.writeFileSync(cfgFile, r.text, 'latin1');
for (const [n, T] of Object.entries({ basin_stream: P_STREAM, basin_foam: P_FOAM, canal_stream: P_CSTREAM, canal_foam: P_CFOAM })) console.log('  ', n, T.p.map(v => v.toFixed(3)).join(' '), 'q', T.q.map(v => v.toFixed(3)).join(' '), 's', T.s);

// ---- ifo: connector on the tile in front of the basin ----
const ifoFile = path.join(DIR, 's_noria.ifo');
let ifo = fs.readFileSync(ifoFile, 'latin1'), hit = 0;
ifo = ifo.replace(/(<Name>irrigation_connector<\/Name>\s*<Position>\s*<xf>)[^<]*(<\/xf>\s*<yf>[^<]*<\/yf>\s*<zf>)[^<]*(<\/zf>)/, (w, a, b, c) => { hit++; return a + CONNECTOR.x + b + CONNECTOR.z + c; });
if (hit !== 1) throw new Error('irrigation_connector not found');
fs.writeFileSync(ifoFile, ifo, 'latin1');
console.log(`connector -> ${CONNECTOR.x} / ${CONNECTOR.z}`);
