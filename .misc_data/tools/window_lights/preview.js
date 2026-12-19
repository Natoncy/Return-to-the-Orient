// node preview.js <modRoot> <cacheDir> <regex>...  -> <cacheDir>/preview_<name>.png for each matching cfg in report.json
// Top-down height map of the building (brighter = higher), glow windows yellow, existing lights cyan, new lights red (ring = range).
// Also prints how many building triangles a ray from each new light hits going away from its window (odd = probably inside).
const fs = require('fs'), path = require('path');
const { analyse } = require('./lib.js'); const { encode } = require('../rdm_compact/pngtool.js');
const [modRoot, cache, ...res] = process.argv.slice(2);
const report = JSON.parse(fs.readFileSync(path.join(cache, 'report.json')));
function hits(tris, o, d) { let n = 0;
  for (const t of tris) { const e1 = t.p[1].map((v, k) => v - t.p[0][k]), e2 = t.p[2].map((v, k) => v - t.p[0][k]);
    const h = [d[1] * e2[2] - d[2] * e2[1], d[2] * e2[0] - d[0] * e2[2], d[0] * e2[1] - d[1] * e2[0]], det = e1[0] * h[0] + e1[1] * h[1] + e1[2] * h[2]; if (Math.abs(det) < 1e-12) continue;
    const s = o.map((v, k) => v - t.p[0][k]), u = (s[0] * h[0] + s[1] * h[1] + s[2] * h[2]) / det; if (u < 0 || u > 1) continue;
    const q = [s[1] * e1[2] - s[2] * e1[1], s[2] * e1[0] - s[0] * e1[2], s[0] * e1[1] - s[1] * e1[0]], v = (d[0] * q[0] + d[1] * q[1] + d[2] * q[2]) / det; if (v < 0 || u + v > 1) continue;
    if ((e2[0] * q[0] + e2[1] * q[1] + e2[2] * q[2]) / det > 1e-4) n++; }
  return n; }
let odd = 0, all = 0;
for (const r of report) {
  if (!r.lights || !r.lights.length) continue;
  const draw = res.some(x => new RegExp(x).test(r.f));
  const a = analyse(modRoot, path.join(modRoot, r.f), cache);
  const up = r.lights.map(l => hits(a.tris, l.p, [0, 1, 0]));           // roof above the light?
  const out = r.lights.map(l => { let b = null; for (const p of a.patches) { const d = Math.hypot(...p.c.map((v, k) => v - l.p[k])); if (!b || d < b.d) b = { d, p }; } const h = Math.hypot(b.p.n[0], b.p.n[2]); return hits(a.tris, l.p, [b.p.n[0] / h, 0, b.p.n[2] / h]); });
  all += r.lights.length; const bad = out.filter(v => v % 2).length; odd += bad;
  if (bad || draw) console.log(`${r.f.replace('data/graphics/', '')}: outward hits ${out.join(',')} | above ${up.join(',')}`);
  if (!draw) continue;
  const S = 60, pad = 1.5, x0 = a.lo[0] - pad, z0 = a.lo[2] - pad, W = Math.ceil((a.hi[0] - a.lo[0] + 2 * pad) * S), H = Math.ceil((a.hi[2] - a.lo[2] + 2 * pad) * S);
  const hm = new Float32Array(W * H).fill(-1e9);
  for (const t of a.tris) { const P = t.p.map(p => [(p[0] - x0) * S, (p[2] - z0) * S, p[1]]);
    const xa = Math.max(0, Math.floor(Math.min(P[0][0], P[1][0], P[2][0]))), xb = Math.min(W - 1, Math.ceil(Math.max(P[0][0], P[1][0], P[2][0])));
    const ya = Math.max(0, Math.floor(Math.min(P[0][1], P[1][1], P[2][1]))), yb = Math.min(H - 1, Math.ceil(Math.max(P[0][1], P[1][1], P[2][1])));
    const d = (P[1][0] - P[0][0]) * (P[2][1] - P[0][1]) - (P[2][0] - P[0][0]) * (P[1][1] - P[0][1]); if (Math.abs(d) < 1e-9) continue;
    for (let y = ya; y <= yb; y++) for (let x = xa; x <= xb; x++) { const px = x + .5, py = y + .5;
      const l1 = ((P[1][0] - px) * (P[2][1] - py) - (P[2][0] - px) * (P[1][1] - py)) / d, l2 = ((P[2][0] - px) * (P[0][1] - py) - (P[0][0] - px) * (P[2][1] - py)) / d, l3 = 1 - l1 - l2;
      if (l1 < -1e-3 || l2 < -1e-3 || l3 < -1e-3) continue; const h = l1 * P[0][2] + l2 * P[1][2] + l3 * P[2][2]; if (h > hm[y * W + x]) hm[y * W + x] = h; } }
  const px = Buffer.alloc(W * H * 3), span = Math.max(0.5, a.hi[1] - a.lo[1]);
  for (let i = 0; i < W * H; i++) { const v = hm[i] < -1e8 ? 20 : 60 + Math.round(150 * (hm[i] - a.lo[1]) / span); px[i * 3] = px[i * 3 + 1] = px[i * 3 + 2] = v; }
  const dot = (p, c, rad) => { const cx = (p[0] - x0) * S, cy = (p[2] - z0) * S; for (let y = Math.floor(cy - rad); y <= cy + rad; y++) for (let x = Math.floor(cx - rad); x <= cx + rad; x++) if (x >= 0 && y >= 0 && x < W && y < H && Math.hypot(x - cx, y - cy) <= rad) c.forEach((v, k) => px[(y * W + x) * 3 + k] = v); };
  const ring = (p, c, rad) => { const cx = (p[0] - x0) * S, cy = (p[2] - z0) * S; for (let t = 0; t < 720; t++) { const x = Math.round(cx + rad * Math.cos(t * Math.PI / 360)), y = Math.round(cy + rad * Math.sin(t * Math.PI / 360)); if (x >= 0 && y >= 0 && x < W && y < H) c.forEach((v, k) => px[(y * W + x) * 3 + k] = v); } };
  for (const p of a.patches) dot(p.c, p.area >= 0.03 ? [255, 220, 0] : [150, 130, 0], p.area >= 0.03 ? 3 : 2);
  const own = new Set(r.lights.map(l => l.p.map(v => v.toFixed(2)).join()));
  for (const l of a.lights) if (!own.has(l.p.map(v => v.toFixed(2)).join())) dot(l.p, [0, 220, 255], 4);
  for (const l of r.lights) { dot(l.p, [255, 40, 40], 4); ring(l.p, [255, 40, 40], 1.3 * S); }
  const out2 = path.join(cache, 'preview_' + path.basename(r.f, '.cfg') + '.png'); encode(out2, W, H, 3, px); console.log('  ->', out2);
}
console.log(`${odd} of ${all} lights have an odd outward hit count`);
