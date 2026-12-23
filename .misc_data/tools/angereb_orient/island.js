// Whole-island preview: every placed object of an island gamedata (objects.json from objects.py) is loaded from its
// cfg at its Position / Orientation / Scale / Variation and drawn over the terrain with the ornament_icons renderer.
// usage: node island.js <modRoot> <objects.json> <guidmap.json> <out.png> [jsonOptions]
//   guidmap.json: { "<guid>": ["cfg of variation 0", ...] }
//   options: size (px, 1400), ss (2), el (48), az (135 = in-game north up for Rotation90 0), region [x0,z0,x1,z1],
//            mapimage (terrain colour, path), only [guid...], skip [guid...], noTerrain, exposure
const fs = require('fs'), path = require('path');
const OI = path.join(__dirname, '..', 'ornament_icons');
const { loadScene, apply, compose, IDENT, qrot } = require(path.join(OI, 'scene.js'));
const RR = require(path.join(OI, 'render.js'));
const { decode } = require(path.join(OI, 'png.js'));
RR.decalFlip.v = true;

const [modRoot, objFile, mapFile, outFile, optJson] = process.argv.slice(2);
const O = optJson ? JSON.parse(optJson) : {};
const objects = JSON.parse(fs.readFileSync(objFile, 'utf8'));
const gmap = JSON.parse(fs.readFileSync(mapFile, 'utf8'));
const hfile = objFile.replace(/\.json$/, '_height.json');
const H = fs.existsSync(hfile) ? JSON.parse(fs.readFileSync(hfile, 'utf8')) : null;

const cache = new Map();
function sceneOf(cfg) {
  if (!cache.has(cfg)) {
    let s = null;
    try { s = loadScene(modRoot, cfg, IDENT, { extraRoots: O.extraRoots || [] }); } catch (e) { console.log('  failed', cfg, e.message); }
    cache.set(cfg, s);
  }
  return cache.get(cfg);
}
const applyN = (T, n) => { const r = qrot(T.q, [n[0] / T.s[0], n[1] / T.s[1], n[2] / T.s[2]]); const l = Math.hypot(...r) || 1; return r.map(x => x / l); };

const tris = [], decals = [];
let placed = 0, missing = new Map();
const only = O.only && new Set(O.only.map(String)), skip = new Set((O.skip || []).map(String));
const reg = O.region;
for (const o of objects) {
  const g = String(o.guid);
  if (only && !only.has(g)) continue;
  if (skip.has(g)) continue;
  const list = gmap[g];
  if (!list || !list.length || !o.pos) { if (!list) missing.set(g, (missing.get(g) || 0) + 1); continue; }
  if (reg && (o.pos[0] < reg[0] - 12 || o.pos[0] > reg[2] + 12 || o.pos[2] < reg[1] - 12 || o.pos[2] > reg[3] + 12)) continue;
  const cfg = list[Math.min(o.var || 0, list.length - 1)];
  const sc = sceneOf(cfg);
  if (!sc) continue;
  const q = o.q || [0, Math.sin(-o.dir / 2), 0, Math.cos(-o.dir / 2)];
  const T = { p: o.pos, q, s: o.scale || [1, 1, 1] };
  for (const t of sc.tris) tris.push({ v: t.v.map(v => apply(T, v)), n: t.n && t.n.map(n => applyN(T, n)), uv: t.uv, mat: t.mat, src: t.src });
  for (const d of sc.decals) decals.push({ ...d, T: compose(T, d.T) });
  placed++;
}
console.log('placed', placed, 'tris', tris.length, 'decals', decals.length, 'cfgs', cache.size);
if (missing.size) console.log('no cfg for', [...missing].map(([g, n]) => g + 'x' + n).join(' '));

// terrain
if (H && !O.noTerrain) {
  const W = (H.w - 1) / 2;
  const img = O.mapimage ? decode(O.mapimage) : null;
  const mat = { tex: img, color: img ? [1, 1, 1] : [0.76, 0.66, 0.5] };
  const hy = (ix, iz) => H.y[iz * H.w + ix];
  const x0 = reg ? Math.max(0, Math.floor(reg[0]) - 6) : 0, x1 = reg ? Math.min(W, Math.ceil(reg[2]) + 6) : W;
  const z0 = reg ? Math.max(0, Math.floor(reg[1]) - 6) : 0, z1 = reg ? Math.min(W, Math.ceil(reg[3]) + 6) : W;
  const st = 0.5;
  for (let z = z0; z < z1; z += st) for (let x = x0; x < x1; x += st) {
    const P = [[x, z], [x + st, z], [x + st, z + st], [x, z + st]].map(([a, b]) => [a, Math.max(hy(a * 2, b * 2), O.seaFloor ?? -0.6), b]);
    const uv = P.map(p => [p[0] / W, 1 - p[2] / W]);
    tris.push({ v: [P[0], P[1], P[2]], uv: [uv[0], uv[1], uv[2]], mat, n: null });
    tris.push({ v: [P[0], P[2], P[3]], uv: [uv[0], uv[2], uv[3]], mat, n: null });
  }
}

const size = O.size || 1400, SS = O.ss || 2, el = O.el ?? 48, az = O.az ?? 135;
const cam = RR.camera(el, az);
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
// framing from the region corners (mirrored x, like the renderer)
let pts;
if (reg) pts = [[reg[0], 0, reg[1]], [reg[2], 0, reg[1]], [reg[2], 0, reg[3]], [reg[0], 0, reg[3]], [reg[0], 12, reg[1]], [reg[2], 12, reg[3]], [reg[2], 12, reg[1]], [reg[0], 12, reg[3]]];
else { pts = []; for (let i = 0; i < tris.length; i += 7) pts.push(tris[i].v[0]); }
let a0 = Infinity, a1 = -Infinity, b0 = Infinity, b1 = -Infinity;
for (const p of pts) { const q = [-p[0], p[1], p[2]]; const x = dot(q, cam.right), y = dot(q, cam.up); a0 = Math.min(a0, x); a1 = Math.max(a1, x); b0 = Math.min(b0, y); b1 = Math.max(b1, y); }
const k = Math.min((size - 8) / (a1 - a0), (size - 8) / (b1 - b0));
const view = { k, cx: (a0 + a1) / 2, bottomY: b0, bottom: size - 4 - ((size - 8) - (b1 - b0) * k) / 2 };
const A = (O.sunAz ?? 285) * Math.PI / 180, E = (O.sunEl ?? 45) * Math.PI / 180, SUN = [Math.cos(E) * Math.sin(A), Math.sin(E), Math.cos(E) * Math.cos(A)];
const t0 = Date.now();
const r = RR.render({ tris, decals, sprites: [] }, { el, az, mirror: true, light: SUN, amb: 0.42, dif: 0.8, size, ss: SS, view, groundClip: -50, smSize: 4096, skyColor: [0.85, 0.92, 1.1], sunColor: [1.1, 1.0, 0.88], waterColor: [52, 92, 104, 255] });
const ex = O.exposure ?? 1;
RR.toPng(outFile, r.img, size, c => c.map(v => 255 * Math.pow(Math.max(0, v * ex) / 255, 0.9)));
console.log('rendered', outFile, ((Date.now() - t0) / 1000).toFixed(1) + 's');
