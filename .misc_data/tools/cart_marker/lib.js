// Shared pieces: .ifo reading, the cart model, the obstacle grid, the top-down rasteriser and the marker search.
const fs = require('fs'), path = require('path');
const MOD = path.resolve(__dirname, '../../..');
const S = require('../ornament_icons/scene.js');
const { decode, encode } = require('../ornament_icons/png.js');

// every folder in the repo that the game loads as a mod: the main mod and its (nested) shared submods
function dataRoots() {
  const out = [];
  const walk = (d, depth) => {
    if (fs.existsSync(path.join(d, 'modinfo.json')) && fs.existsSync(path.join(d, 'data'))) out.push(d);
    if (depth < 3) for (const e of fs.readdirSync(d, { withFileTypes: true })) if (e.isDirectory() && !/^(\.|data$)/.test(e.name)) walk(path.join(d, e.name), depth + 1);
  };
  walk(MOD, 0);
  return out;
}

// ---------- .ifo ----------
function readIfo(file) {
  const s = fs.readFileSync(file, 'utf8');
  // several BuildBlockers (Kontor: land part + pier): the largest one is the footprint the cart leaves through
  const polys = [...s.matchAll(/<BuildBlocker>([\s\S]*?)<\/BuildBlocker>/g)].map(bb => [...bb[1].matchAll(/<Position>\s*<xf>([^<]*)<\/xf>\s*<zf>([^<]*)<\/zf>/g)].map(m => [+m[1], +m[2]])).filter(p => p.length >= 3);
  polys.sort((a, b) => Math.abs(polyArea(b)) - Math.abs(polyArea(a)));
  const dummies = [...s.matchAll(/<Dummy>\s*<Name>([^<]*)<\/Name>([\s\S]*?)<\/Dummy>/g)].map(m => {
    const g = t => { const r = m[2].match(new RegExp(`<${t}>\\s*<xf>([^<]*)</xf>\\s*<yf>([^<]*)</yf>\\s*<zf>([^<]*)</zf>(?:\\s*<wf>([^<]*)</wf>)?`)); return r ? r.slice(1).filter(x => x !== undefined).map(Number) : null; };
    return { name: m[1], p: g('Position'), q: g('Rotation') };
  });
  const spawn = dummies.filter(d => /^transporter_spawn/i.test(d.name));
  // footprint = the blocker the marker stands in (silver mine: the first, small one), else the largest
  const sp = spawn[0] && spawn[0].p, poly = (sp && polys.find(p => inPoly(p, sp[0], sp[2]))) || polys[0] || [];
  return { poly, polys, dummies, spawn };
}
const polyArea = p => { let a = 0; for (let i = 0; i < p.length; i++) { const [x0, z0] = p[i], [x1, z1] = p[(i + 1) % p.length]; a += x0 * z1 - x1 * z0; } return a / 2; };
function inPoly(p, x, z) { let c = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) { const [xi, zi] = p[i], [xj, zj] = p[j]; if ((zi > z) !== (zj > z) && x < (xj - xi) * (z - zi) / (zj - zi) + xi) c = !c; } return c; }
// edges with outward normals
function edges(poly) {
  const sgn = polyArea(poly) > 0 ? 1 : -1, out = [];
  for (let i = 0; i < poly.length; i++) {
    const a = poly[i], b = poly[(i + 1) % poly.length], dx = b[0] - a[0], dz = b[1] - a[1], len = Math.hypot(dx, dz);
    if (len < 1e-6) continue;
    out.push({ a, b, len, t: [dx / len, dz / len], n: [sgn * dz / len, -sgn * dx / len] });
  }
  return out;
}
// distance from a point to the nearest edge (positive inside) and that edge
function nearestEdge(poly, x, z) {
  let best = null;
  for (const e of edges(poly)) {
    const u = Math.max(0, Math.min(e.len, (x - e.a[0]) * e.t[0] + (z - e.a[1]) * e.t[1]));
    const d = Math.hypot(x - e.a[0] - u * e.t[0], z - e.a[1] - u * e.t[1]);
    if (!best || d < best.d - 1e-9) best = { d, e, u };
  }
  return { ...best, inside: inPoly(poly, x, z) };
}

// ---------- cart (Orient factory transporter: donkey cart with the dromedary) ----------
// Built by hand from economy_market_horse_carriage_02.cfg: the cfg pins DISTANCESCALE to 1.3 (about each model's own
// origin), the camel sits at x 0.645 with scale 2.86. The driver is bone-linked and left out. The cart faces +x.
function loadCart() {
  const R = S.makeResolver(MOD);
  const cfg = S.parseXml(fs.readFileSync(path.join(MOD, 'data/graphics/vehicle/orient/economy_market_horse_carriage_02/economy_market_horse_carriage_02.cfg'), 'utf8'));
  const models = S.configs(cfg.children.find(c => c.tag === 'Config'), 'Models');
  const tris = [];
  const add = (m, xf) => {
    const fn = S.val(m, 'FileName'), prims = R.mesh(fn);
    const ml = S.configs(m, 'Materials')[0];
    const tex = ml ? R.texture(S.val(ml, 'cModelDiffTex')) : null;
    for (const p of prims || []) for (let i = 0; i + 2 < p.idx.length; i += 3) {
      const k = [p.idx[i], p.idx[i + 1], p.idx[i + 2]];
      tris.push({ v: k.map(j => xf(p.pos[j])), uv: p.uv ? k.map(j => p.uv[j]) : null, mat: { tex, color: [1, 1, 1] } });
    }
  };
  for (const m of models) {
    const fn = (S.val(m, 'FileName') || '').toLowerCase();
    const px = +(S.val(S.kid(S.kid(m, 'Transformer'), 'Config'), 'Position.x', 0)), py = +(S.val(S.kid(S.kid(m, 'Transformer'), 'Config'), 'Position.y', 0));
    if (/carriage_02_lod0|cargo_lod0/.test(fn)) add(m, v => [px + v[0] * 1.3, py + v[1] * 1.3, v[2] * 1.3]);
    else if (/dromedary/.test(fn)) {
      // bind pose stands along z: turn the head to +x
      const prims = R.mesh(fn); let hz = 0, n = 0;
      for (const p of prims) for (const v of p.pos) if (v[1] > 0.36) { hz += v[2]; n++; }
      const s = hz / n < 0 ? -1 : 1, sc = 2.86;
      add(m, v => [px + s * v[2] * sc, py + v[1] * sc, -s * v[0] * sc]);
    }
  }
  // The engine draws vehicles at half their cfg size: in the user's in-game screenshot (Kaftan Tailor, 2026-12-19)
  // cart plus camel measure 1.35 tiles, the cfg rig 2.7.
  const WORLD = 0.5;
  for (const t of tris) t.v = t.v.map(v => v.map(c => c * WORLD));
  const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
  for (const t of tris) for (const v of t.v) for (let k = 0; k < 3; k++) { lo[k] = Math.min(lo[k], v[k]); hi[k] = Math.max(hi[k], v[k]); }
  // top-down height profile on a grid (u along the cart, w across): the cart's outline and how tall it is where
  const res = 0.05, box = { rear: lo[0] - 0.03, front: hi[0] + 0.03, half: Math.max(-lo[2], hi[2]) + 0.03, top: hi[1] };
  const nu = Math.ceil((box.front - box.rear) / res), nw = Math.ceil(2 * box.half / res), h = new Float32Array(nu * nw);
  for (const t of tris) {
    const [a, b, c] = t.v, e = Math.max(Math.hypot(b[0] - a[0], b[2] - a[2], b[1] - a[1]), Math.hypot(c[0] - a[0], c[2] - a[2], c[1] - a[1]), Math.hypot(c[0] - b[0], c[2] - b[2], c[1] - b[1]));
    const N = Math.max(1, Math.ceil(e / (res * 0.6)));
    for (let i = 0; i <= N; i++) for (let j = 0; j <= N - i; j++) {
      const w1 = i / N, w2 = j / N, w0 = 1 - w1 - w2;
      const iu = Math.floor((w0 * a[0] + w1 * b[0] + w2 * c[0] - box.rear) / res), iw = Math.floor((w0 * a[2] + w1 * b[2] + w2 * c[2] + box.half) / res), y = w0 * a[1] + w1 * b[1] + w2 * c[1];
      if (iu >= 0 && iw >= 0 && iu < nu && iw < nw && y > h[iu * nw + iw]) h[iu * nw + iw] = y;
    }
  }
  const across = new Float32Array(nw); // tallest part per lane, for the way out
  for (let iu = 0; iu < nu; iu++) for (let iw = 0; iw < nw; iw++) across[iw] = Math.max(across[iw], h[iu * nw + iw]);
  const heightAt = (u, w, ext) => {
    const iw = Math.floor((w + box.half) / res); if (iw < 0 || iw >= nw) return 0;
    if (u >= box.front) return u <= ext ? across[iw] : 0;
    const iu = Math.floor((u - box.rear) / res); return iu < 0 ? 0 : h[iu * nw + iw];
  };
  return { tris, lo, hi, box, res, heightAt };
}
// place cart tris at p with heading h (unit vector in xz the cart's +x points to)
const placeCart = (cart, p, h) => cart.tris.map(t => ({ ...t, v: t.v.map(v => [p[0] + v[0] * h[0] - v[2] * h[1], v[1], p[1] + v[0] * h[1] + v[2] * h[0]]) }));

// ---------- texture sampling ----------
function texel(t, u, v) {
  u -= Math.floor(u); v -= Math.floor(v);
  const x = Math.min(t.w - 1, Math.floor(u * t.w)), y = Math.min(t.h - 1, Math.floor(v * t.h)), o = (y * t.w + x) * t.ch;
  return [t.px[o], t.px[o + 1], t.px[o + 2], t.ch === 4 ? t.px[o + 3] : 255];
}

// ---------- obstacle grid ----------
// minH: lowest surface at or above band[0] (what the cart would run into); low: kerbs, carpets and steps below that
// (LOW..band[0]); top: highest surface
const LOW = 0.06;
function buildGrid(tris, bounds, res, band) {
  const [x0, x1, z0, z1] = bounds, W = Math.ceil((x1 - x0) / res), H = Math.ceil((z1 - z0) / res);
  const minH = new Float32Array(W * H).fill(Infinity), low = new Uint8Array(W * H), top = new Float32Array(W * H);
  const step = res * 0.7;
  for (const t of tris) {
    const [a, b, c] = t.v;
    if (Math.max(a[1], b[1], c[1]) < LOW) continue;
    const e = Math.max(Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]), Math.hypot(c[0] - a[0], c[1] - a[1], c[2] - a[2]), Math.hypot(c[0] - b[0], c[1] - b[1], c[2] - b[2]));
    const N = Math.max(1, Math.ceil(e / step)), tex = t.mat && t.mat.tex && t.mat.tex.ch === 4 && t.uv ? t.mat.tex : null;
    for (let i = 0; i <= N; i++) for (let j = 0; j <= N - i; j++) {
      const w1 = i / N, w2 = j / N, w0 = 1 - w1 - w2;
      const x = w0 * a[0] + w1 * b[0] + w2 * c[0], y = w0 * a[1] + w1 * b[1] + w2 * c[1], z = w0 * a[2] + w1 * b[2] + w2 * c[2];
      if (y < LOW) continue;
      const gx = Math.floor((x - x0) / res), gz = Math.floor((z - z0) / res);
      if (gx < 0 || gz < 0 || gx >= W || gz >= H) continue;
      if (tex && texel(tex, w0 * t.uv[0][0] + w1 * t.uv[1][0] + w2 * t.uv[2][0], w0 * t.uv[0][1] + w1 * t.uv[1][1] + w2 * t.uv[2][1])[3] < 128) continue;
      const k = gz * W + gx;
      if (y < band[0]) low[k] = 1; else if (y < minH[k]) minH[k] = y;
      if (y > top[k]) top[k] = y;
    }
  }
  return { minH, low, top, W, H, x0, z0, res };
}
// what the cart meets at p with heading h: share of its outline that runs into geometry (clip), stands on kerbs or
// carpets (low) or is hidden under something higher (cover). ext > front adds the way out to the footprint edge.
const blockedAt = (G, cart, p, h, u, w, ext) => {
  const ch = cart.heightAt(u, w, ext); if (ch <= 0) return -1;
  const x = p[0] + u * h[0] - w * h[1], z = p[1] + u * h[1] + w * h[0];
  const gx = Math.floor((x - G.x0) / G.res), gz = Math.floor((z - G.z0) / G.res);
  if (gx < 0 || gz < 0 || gx >= G.W || gz >= G.H) return 0;
  const k = gz * G.W + gx;
  return G.minH[k] < ch ? 1 : (G.top[k] > ch ? 2 : 0) | (G.low[k] ? 4 : 0);
};
function cartScore(G, cart, p, h, ext = 0) {
  let n = 0, clip = 0, cover = 0, low = 0;
  const st = G.res, b = cart.box;
  for (let u = b.rear + st / 2; u < Math.max(b.front, ext); u += st) for (let w = -b.half + st / 2; w < b.half; w += st) {
    const r = blockedAt(G, cart, p, h, u, w, ext); if (r < 0) continue;
    n++;
    if (r === 1) clip++; else { if (r & 2) cover++; if (r & 4) low++; }
  }
  return { clip: clip / n, cover: cover / n, low: low / n };
}

// ---------- top-down rasteriser (+x right, +z up: the in-game handedness) ----------
function makeView(bounds, k) { const [x0, x1, z0, z1] = bounds; return { x0, z1, k, W: Math.round((x1 - x0) * k), H: Math.round((z1 - z0) * k) }; }
const SUN = (() => { const v = [0.5, 0.78, 0.38], l = Math.hypot(...v); return v.map(x => x / l); })();
function rasterTop(tris, V, opt = {}) {
  const { W, H, k } = V, col = new Float32Array(W * H * 3), hgt = new Float32Array(W * H).fill(-1e9);
  for (const t of tris) {
    const P = t.v.map(v => [(v[0] - V.x0) * k, (V.z1 - v[2]) * k, v[1]]);
    const [a, b, c] = P, area = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]);
    if (Math.abs(area) < 1e-9) continue;
    const e1 = [t.v[1][0] - t.v[0][0], t.v[1][1] - t.v[0][1], t.v[1][2] - t.v[0][2]], e2 = [t.v[2][0] - t.v[0][0], t.v[2][1] - t.v[0][1], t.v[2][2] - t.v[0][2]];
    let n = [e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]]; const nl = Math.hypot(...n) || 1; n = n.map(x => x / nl); if (n[1] < 0) n = n.map(x => -x);
    const lam = 0.5 + 0.6 * Math.max(0, n[0] * SUN[0] + n[1] * SUN[1] + n[2] * SUN[2]);
    const tex = t.mat && t.mat.tex && t.uv ? t.mat.tex : null, mc = (t.mat && t.mat.color) || [1, 1, 1];
    const xa = Math.max(0, Math.floor(Math.min(a[0], b[0], c[0]))), xb = Math.min(W - 1, Math.ceil(Math.max(a[0], b[0], c[0])));
    const ya = Math.max(0, Math.floor(Math.min(a[1], b[1], c[1]))), yb = Math.min(H - 1, Math.ceil(Math.max(a[1], b[1], c[1])));
    for (let y = ya; y <= yb; y++) for (let x = xa; x <= xb; x++) {
      const px = x + 0.5, py = y + 0.5;
      const w0 = ((b[0] - px) * (c[1] - py) - (c[0] - px) * (b[1] - py)) / area, w1 = ((c[0] - px) * (a[1] - py) - (a[0] - px) * (c[1] - py)) / area, w2 = 1 - w0 - w1;
      if (w0 < -1e-6 || w1 < -1e-6 || w2 < -1e-6) continue;
      const h = w0 * a[2] + w1 * b[2] + w2 * c[2], i = y * W + x;
      if (h <= hgt[i] || h < (opt.groundClip ?? -0.01)) continue;
      let cl = [190, 190, 190, 255];
      if (tex) { cl = texel(tex, w0 * t.uv[0][0] + w1 * t.uv[1][0] + w2 * t.uv[2][0], w0 * t.uv[0][1] + w1 * t.uv[1][1] + w2 * t.uv[2][1]); if (tex.ch === 4 && cl[3] < 128) continue; }
      else if (t.mat && t.mat.water) cl = [70, 110, 125, 255];
      hgt[i] = h;
      for (let q = 0; q < 3; q++) col[i * 3 + q] = cl[q] * mc[q] * lam;
    }
  }
  return { col, hgt };
}
// ground decals (u along +x, v along -z), alpha blended onto img (Float32 RGB)
function drawDecals(decals, V, img) {
  const { W, H, k } = V;
  for (const d of decals) {
    const c = [[-d.hx, -d.hz], [d.hx, -d.hz], [d.hx, d.hz], [-d.hx, d.hz]].map(([x, z]) => S.apply(d.T, [x, 0, z]));
    const uv = [[0, 0], [1, 0], [1, 1], [0, 1]];
    for (const [i0, i1, i2] of [[0, 1, 2], [0, 2, 3]]) {
      const P = [c[i0], c[i1], c[i2]].map(v => [(v[0] - V.x0) * k, (V.z1 - v[2]) * k]), U = [uv[i0], uv[i1], uv[i2]];
      const [a, b, cc] = P, area = (b[0] - a[0]) * (cc[1] - a[1]) - (cc[0] - a[0]) * (b[1] - a[1]);
      if (Math.abs(area) < 1e-9) continue;
      const xa = Math.max(0, Math.floor(Math.min(a[0], b[0], cc[0]))), xb = Math.min(W - 1, Math.ceil(Math.max(a[0], b[0], cc[0])));
      const ya = Math.max(0, Math.floor(Math.min(a[1], b[1], cc[1]))), yb = Math.min(H - 1, Math.ceil(Math.max(a[1], b[1], cc[1])));
      for (let y = ya; y <= yb; y++) for (let x = xa; x <= xb; x++) {
        const px = x + 0.5, py = y + 0.5;
        const w0 = ((b[0] - px) * (cc[1] - py) - (cc[0] - px) * (b[1] - py)) / area, w1 = ((cc[0] - px) * (a[1] - py) - (a[0] - px) * (cc[1] - py)) / area, w2 = 1 - w0 - w1;
        if (w0 < -1e-6 || w1 < -1e-6 || w2 < -1e-6) continue;
        const u = w0 * U[0][0] + w1 * U[1][0] + w2 * U[2][0], v = w0 * U[0][1] + w1 * U[1][1] + w2 * U[2][1];
        const t = texel(d.tex, Math.min(0.9999, Math.max(0, u)), Math.min(0.9999, Math.max(0, v))), al = t[3] / 255, i = (y * W + x) * 3;
        for (let q = 0; q < 3; q++) img[i + q] = img[i + q] * (1 - al) + t[q] * 0.92 * al;
      }
    }
  }
}
// heightfield sun shadow: 1 = lit
function shadow(hgt, V, base) {
  const { W, H, k } = V, out = new Float32Array(W * H).fill(1);
  const hl = Math.hypot(SUN[0], SUN[2]), dx = SUN[0] / hl, dy = -SUN[2] / hl, rise = SUN[1] / hl / k; // per pixel step toward the sun
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const h0 = Math.max(base, hgt[y * W + x]);
    for (let s = 2; s < 4.5 * k; s += 1.5) {
      const xx = Math.round(x + dx * s), yy = Math.round(y + dy * s);
      if (xx < 0 || yy < 0 || xx >= W || yy >= H) break;
      if (hgt[yy * W + xx] > h0 + rise * s + 0.04) { out[y * W + x] = 0; break; }
    }
  }
  return out;
}

// ---------- overlay drawing on a Float32 RGB image ----------
function blend(img, W, H, x, y, c, a) { x = Math.round(x); y = Math.round(y); if (x < 0 || y < 0 || x >= W || y >= H) return; const i = (y * W + x) * 3; for (let q = 0; q < 3; q++) img[i + q] = img[i + q] * (1 - a) + c[q] * a; }
function line(img, W, H, x0, y0, x1, y1, c, w = 1, a = 1, dash = 0) {
  const len = Math.hypot(x1 - x0, y1 - y0), n = Math.max(1, Math.ceil(len * 1.5)), r = (w - 1) / 2;
  const seen = new Set();
  for (let i = 0; i <= n; i++) {
    const t = i / n; if (dash && Math.floor(t * len / dash) % 2) continue;
    const cx = x0 + (x1 - x0) * t, cy = y0 + (y1 - y0) * t;
    for (let yy = Math.floor(cy - r); yy <= Math.ceil(cy + r); yy++) for (let xx = Math.floor(cx - r); xx <= Math.ceil(cx + r); xx++) {
      if (Math.hypot(xx - cx, yy - cy) > r + 0.5) continue;
      const key = yy * 65536 + xx; if (seen.has(key)) continue; seen.add(key);
      blend(img, W, H, xx, yy, c, a);
    }
  }
}
function disc(img, W, H, cx, cy, r, c, a = 1, ring = 0) {
  for (let y = Math.floor(cy - r - 1); y <= cy + r + 1; y++) for (let x = Math.floor(cx - r - 1); x <= cx + r + 1; x++) {
    const d = Math.hypot(x - cx, y - cy); if (d > r + 0.5 || (ring && d < r - ring)) continue;
    blend(img, W, H, x, y, c, a);
  }
}
function savePng(file, img, W, H, ss = 1) {
  const w = Math.floor(W / ss), h = Math.floor(H / ss), px = Buffer.alloc(w * h * 3);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) for (let q = 0; q < 3; q++) {
    let s = 0; for (let j = 0; j < ss; j++) for (let i = 0; i < ss; i++) s += img[((y * ss + j) * W + x * ss + i) * 3 + q];
    px[(y * w + x) * 3 + q] = Math.max(0, Math.min(255, Math.round(s / (ss * ss))));
  }
  encode(file, w, h, 3, px);
  return { w, h };
}
module.exports = { MOD, S, dataRoots, decode, encode, readIfo, edges, nearestEdge, inPoly, polyArea, loadCart, placeCart, buildGrid, cartScore, blockedAt, makeView, rasterTop, drawDecals, shadow, blend, line, disc, savePng, texel, SUN };
