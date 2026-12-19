// Glow-mask windows of a cfg as 3D patches, and the lights the cfg already has.
const fs = require('fs'), path = require('path');
const NG = require('../night_glow/lib.js');
const VANILLA = 'D:/anno_data/1800';

const kid = (n, tag) => n.kids.find(k => k.tag === tag);
const val = (n, tag) => { const k = kid(n, tag); return k ? k.text.trim() : undefined; };
function* configs(n) { for (const k of n.kids) { if (k.tag === 'Config') yield k; yield* configs(k); } }
const norm = p => p.replace(/\\/g, '/');
function resolve(modRoot, rel) { rel = norm(rel); for (const r of [modRoot, VANILLA]) { const f = path.join(r, rel); if (fs.existsSync(f)) return f; } return null; }

// first ORIENTATION_TRANSFORM of a node -> {p, q, s}
function orientation(c) {
  const t = kid(c, 'Transformer'); const o = { p: [0, 0, 0], q: [0, 0, 0, 1], s: 1 };
  if (t) for (const k of t.kids) if (k.tag === 'Config' && val(k, 'ConfigType') === 'ORIENTATION_TRANSFORM') {
    o.p = ['x', 'y', 'z'].map(a => +val(k, 'Position.' + a) || 0);
    o.q = ['x', 'y', 'z', 'w'].map(a => +val(k, 'Rotation.' + a) || 0); if (!o.q.some(v => v)) o.q = [0, 0, 0, 1];
    const l = Math.hypot(...o.q); o.q = o.q.map(v => v / l);
    o.s = +val(k, 'Scale') || 1; break;
  }
  return o;
}
function rot(q, v) { // q v q*
  const [x, y, z, w] = q, [a, b, c] = v;
  const tx = 2 * (y * c - z * b), ty = 2 * (z * a - x * c), tz = 2 * (x * b - y * a);
  return [a + w * tx + (y * tz - z * ty), b + w * ty + (z * tx - x * tz), c + w * tz + (x * ty - y * tx)];
}
const apply = (o, v) => rot(o.q, v.map(k => k * o.s)).map((k, i) => k + o.p[i]);

const lightCache = {};
function lightsOf(modRoot, tree) { // own LIGHT configs + lights of FILE sub-cfgs (one level), in cfg space
  const out = [];
  for (const c of configs(tree)) {
    const type = val(c, 'ConfigType');
    if (type === 'LIGHT') { const o = orientation(c); out.push({ p: o.p, range: +val(c, 'Range') || 0, src: 'LIGHT' }); }
    if (type === 'FILE') {
      const fn = val(c, 'FileName'); if (!fn || !/\.cfg$/i.test(fn)) continue;
      const key = norm(fn).toLowerCase();
      if (!(key in lightCache)) { const f = resolve(modRoot, fn); lightCache[key] = f ? lightsOf(modRoot, NG.parseXml(fs.readFileSync(f, 'latin1'))).filter(l => l.src === 'LIGHT') : []; }
      const o = orientation(c);
      for (const l of lightCache[key]) out.push({ p: apply(o, l.p), range: l.range * o.s, src: path.basename(key, '.cfg'), name: val(c, 'Name') || '' });
    }
  }
  return out;
}

// cfg -> { tris (cfg space, all models), patches, lights }
function analyse(modRoot, cfgFile, cacheDir, opt = {}) {
  const STEP = opt.step || 0.035, LINK = opt.link || 0.075, LIT = opt.lit || 60;
  const tree = NG.parseXml(fs.readFileSync(cfgFile, 'latin1'));
  const tris = [], pts = [];
  for (const c of configs(tree)) {
    if (val(c, 'ConfigType') !== 'MODEL') continue;
    const rdmRel = val(c, 'FileName'); const rdm = rdmRel && resolve(modRoot, rdmRel); if (!rdm) continue;
    const o = orientation(c);
    const mats = []; const ml = kid(c, 'Materials');
    if (ml) for (const m of ml.kids) if (m.tag === 'Config') mats.push({ ng: val(m, 'NIGHT_GLOW_ENABLED') === '1' && val(m, 'GLOW_ENABLED') === '1', map: val(m, 'cNightGlowMap') });
    let slots = null; const li = kid(c, 'MaterialLODInfos');
    if (li && li.kids[0]) { const ix = kid(li.kids[0], 'Indices'); if (ix) slots = ix.kids.map(k => +k.text.trim()); }
    const masks = mats.map(m => {
      if (!m.ng || !m.map) return null;
      const base = norm(m.map).replace(/\.(psd|png|tga)$/i, '');
      const d = resolve(modRoot, base + '_1.dds') || resolve(modRoot, base + '_0.dds');
      return d ? NG.ddsToPng(d, cacheDir) : null;
    });
    let raw; try { raw = NG.rdmTris(rdm); } catch (e) { continue; }
    for (const t of raw) {
      const p = t.p.map(v => apply(o, v)), n = rot(o.q, t.n), area = t.area * o.s * o.s;
      tris.push({ p, n });
      const mi = slots ? slots[t.mat] : t.mat, im = masks[mi]; if (!im) continue;
      const edge = Math.max(...[0, 1, 2].map(i => Math.hypot(...p[i].map((v, k) => v - p[(i + 1) % 3][k]))));
      const N = Math.max(1, Math.min(60, Math.ceil(edge / STEP))), w = area / (N * (N + 1) / 2 + 0) ;
      let cnt = 0; const local = [];
      for (let i = 0; i < N; i++) for (let j = 0; j < N - i; j++) {
        const a = (i + 1 / 3) / N, b = (j + 1 / 3) / N, cc = 1 - a - b; cnt++;
        const u = a * t.uv[0][0] + b * t.uv[1][0] + cc * t.uv[2][0], v = a * t.uv[0][1] + b * t.uv[1][1] + cc * t.uv[2][1];
        const x = Math.floor(((u % 1) + 1) % 1 * im.w), y = Math.floor(((v % 1) + 1) % 1 * im.h), q = (y * im.w + x) * im.ch;
        const mn = Math.min(im.px[q], im.px[q + 1], im.px[q + 2]), mx = Math.max(im.px[q], im.px[q + 1], im.px[q + 2]);
        if (mx < LIT) continue;
        local.push({ p: [0, 1, 2].map(k => a * p[0][k] + b * p[1][k] + cc * p[2][k]), n, all: mn >= LIT ? 1 : 0 });
      }
      for (const q of local) { q.w = area / cnt; pts.push(q); }
    }
  }
  // union-find over lit samples: near and facing the same way
  const par = pts.map((_, i) => i); const find = i => { while (par[i] !== i) i = par[i] = par[par[i]]; return i; };
  const grid = new Map(), key = p => p.map(v => Math.floor(v / LINK)).join();
  pts.forEach((q, i) => { const k = key(q.p); (grid.get(k) || grid.set(k, []).get(k)).push(i); });
  pts.forEach((q, i) => {
    const c = q.p.map(v => Math.floor(v / LINK));
    for (let dx = -1; dx <= 1; dx++) for (let dy = -1; dy <= 1; dy++) for (let dz = -1; dz <= 1; dz++) {
      const g = grid.get([c[0] + dx, c[1] + dy, c[2] + dz].join()); if (!g) continue;
      for (const j of g) { if (j <= i) continue; const r = pts[j];
        if (Math.hypot(q.p[0] - r.p[0], q.p[1] - r.p[1], q.p[2] - r.p[2]) > LINK) continue;
        if (q.n[0] * r.n[0] + q.n[1] * r.n[1] + q.n[2] * r.n[2] < 0.6) continue;
        const a = find(i), b = find(j); if (a !== b) par[a] = b; }
    }
  });
  const groups = new Map();
  pts.forEach((q, i) => { const r = find(i); (groups.get(r) || groups.set(r, []).get(r)).push(q); });
  const patches = [];
  for (const g of groups.values()) {
    let W = 0; const c = [0, 0, 0], n = [0, 0, 0]; let all = 0;
    for (const q of g) { W += q.w; all += q.w * q.all; for (let k = 0; k < 3; k++) { c[k] += q.w * q.p[k]; n[k] += q.w * q.n[k]; } }
    const l = Math.hypot(...n) || 1;
    const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
    for (const q of g) for (let k = 0; k < 3; k++) { lo[k] = Math.min(lo[k], q.p[k]); hi[k] = Math.max(hi[k], q.p[k]); }
    patches.push({ area: W, c: c.map(v => v / W), n: n.map(v => v / l), all: all / W, h: hi[1] - lo[1], wdt: Math.hypot(hi[0] - lo[0], hi[2] - lo[2]), lo, hi });
  }
  patches.sort((a, b) => b.area - a.area);
  let lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
  for (const t of tris) for (const p of t.p) for (let k = 0; k < 3; k++) { lo[k] = Math.min(lo[k], p[k]); hi[k] = Math.max(hi[k], p[k]); }
  return { tree, tris, patches, lights: lightsOf(modRoot, tree), lo, hi };
}

// does the segment a->b hit a triangle?
function blocked(tris, a, b) {
  const d = b.map((v, k) => v - a[k]);
  for (const t of tris) {
    const e1 = t.p[1].map((v, k) => v - t.p[0][k]), e2 = t.p[2].map((v, k) => v - t.p[0][k]);
    const h = [d[1] * e2[2] - d[2] * e2[1], d[2] * e2[0] - d[0] * e2[2], d[0] * e2[1] - d[1] * e2[0]];
    const det = e1[0] * h[0] + e1[1] * h[1] + e1[2] * h[2]; if (Math.abs(det) < 1e-12) continue;
    const s = a.map((v, k) => v - t.p[0][k]), u = (s[0] * h[0] + s[1] * h[1] + s[2] * h[2]) / det; if (u < 0 || u > 1) continue;
    const q = [s[1] * e1[2] - s[2] * e1[1], s[2] * e1[0] - s[0] * e1[2], s[0] * e1[1] - s[1] * e1[0]];
    const v = (d[0] * q[0] + d[1] * q[1] + d[2] * q[2]) / det; if (v < 0 || u + v > 1) continue;
    const tt = (e2[0] * q[0] + e2[1] * q[1] + e2[2] * q[2]) / det; if (tt > 0 && tt < 1) return true;
  }
  return false;
}
module.exports = { analyse, blocked, resolve, norm, VANILLA, kid, val, configs };
