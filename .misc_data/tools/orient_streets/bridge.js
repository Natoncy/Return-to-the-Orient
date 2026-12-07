// Orient fast street bridge 1404005166: Middle-Eastern skin of the Enbesa stone bridge (africa_bridge_stone_01).
// Only the diffuse changes (normal/height/metal stay vanilla, the decorated panels are flat there anyway).
// node bridge.js "<mod root>" [vanilla root, default D:/anno_data/1800] [--preview]
const fs = require('fs'), path = require('path'), os = require('os');
const { execFileSync } = require('child_process');
const PNG = require('../canal_orient/png.js');
const { rgb2lab, lab2rgb } = require('../canal_orient/lab.js');
const { render } = require('../canal_orient/render.js');
const { PARAMS } = require('./recolour.js');

const args = process.argv.slice(2).filter(a => !a.startsWith('--'));
const MOD = args[0], VAN = args[1] || 'D:/anno_data/1800', PREVIEW = process.argv.includes('--preview');
if (!MOD) { console.error('usage: node bridge.js "<mod root>" [vanilla root] [--preview]'); process.exit(1); }
const TEXCONV = 'C:/tools/texconv.exe', FILEDB = 'C:/tools/FileDBReader/FileDBReader.exe';
const SRC = 'data/dlc06/graphics/buildings/special/bridge', SRC_NAME = 'africa_bridge_stone_01';
const DST = 'data/graphics/buildings/orient/street/stone_bridge', DST_NAME = 'stone_bridge';
// The .bfg stores the texture path as UTF-16; the new one has the same length, so the file is patched in place.
const OLD_DIFF = `${SRC}/maps/${SRC_NAME}_diff.psd`, NEW_DIFF = `${DST}/maps/orient_bridge_01_diff.psd`;
if (OLD_DIFF.length !== NEW_DIFF.length) throw new Error('diffuse paths must have the same length');
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'orient_bridge_'));
const texconv = a => execFileSync(TEXCONV, ['-nologo', '-y', ...a], { stdio: 'pipe' });
const ss = (e0, e1, x) => { const t = Math.min(1, Math.max(0, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t); };
const mix = (a, b, t) => a + (b - a) * t;

// ---- palette (Lab) ----
const CREAM = [73, 3, 23];          // spandrel plaster (1404 plaster is L 67-76, a 0-5, b 24-27)
const RED = [40, 25, 21];           // brick-red stone / tiles
const DARK = [31, 14, 15];          // outlines
const OCHRE = [57, 12, 33];         // star tiles of the recess lattice
const RECESS = [43, 21, 23];        // cross tiles of the recess lattice
const LINE = [76, 3, 21];           // lattice lines

// ---- atlas layout (1280 px), from the UV islands of the bridge mesh ----
const N = 1280;
const DECK = { x0: 362, x1: 1026, y0: 988, y1: 1232 };              // cobbles + gutters of the roadway
const ARCH = [{ x0: 778, x1: 1052, y0: 15, y1: 167, open: -1 },     // arcade front, opening towards the top of the atlas
              { x0: 778, x1: 1052, y0: 168, y1: 335, open: 1 }];    // mirrored copy, opening towards the bottom
const RECESS_BOX = { x0: 778, x1: 1052, y0: 520, y1: 915 };         // wall behind the arches (two islands, rotated 90 deg)
const PLINTH = [866, 954];                                          // atlas x of its rounded-stone base course

// ---- bridge mesh from the .bfg (FileDB): 20-byte vertices = float3 pos, uint16 uv, 4 spare ----
function loadBfgMesh(bfg) {
  const f = path.join(tmp, 'm.bfg'); fs.copyFileSync(bfg, f);
  execFileSync(FILEDB, ['decompress', '-f', f, '-y'], { stdio: 'pipe' });
  const s = fs.readFileSync(path.join(tmp, 'm.xml'), 'utf8');
  const hex = t => Buffer.from(s.match(new RegExp('<' + t + '>([0-9A-Fa-f]*)</' + t + '>'))[1], 'hex');
  const V = hex('Vertices'), I = hex('Indices'), pos = [], uv = [], idx = [];
  for (let i = 0; i < V.length; i += 20) { pos.push([V.readFloatLE(i), V.readFloatLE(i + 4), V.readFloatLE(i + 8)]); uv.push([V.readUInt16LE(i + 12) / 65535, V.readUInt16LE(i + 14) / 65535]); }
  for (let i = 0; i < I.length; i += 2) idx.push(I.readUInt16LE(i));
  const nrm = pos.map(() => [0, 0, 0]);
  for (let k = 0; k < idx.length; k += 3) {
    const [a, b, c] = [idx[k], idx[k + 1], idx[k + 2]], e1 = pos[b].map((v, q) => v - pos[a][q]), e2 = pos[c].map((v, q) => v - pos[a][q]);
    const f = [e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]];
    for (const v of [a, b, c]) for (let q = 0; q < 3; q++) nrm[v][q] += f[q];
  }
  for (const n of nrm) { const l = Math.hypot(...n) || 1; for (let q = 0; q < 3; q++) n[q] /= l; }
  return { pos, uv, idx, nrm };
}

// world position per texel
function rasterUV(m) {
  const used = new Uint8Array(N * N), wp = new Float32Array(N * N * 3);
  for (let k = 0; k < m.idx.length; k += 3) {
    const id = [m.idx[k], m.idx[k + 1], m.idx[k + 2]], P = id.map(i => m.pos[i]), A = id.map(i => [m.uv[i][0] * N, m.uv[i][1] * N]);
    const ar = (A[1][0] - A[0][0]) * (A[2][1] - A[0][1]) - (A[1][1] - A[0][1]) * (A[2][0] - A[0][0]);
    if (Math.abs(ar) < 1e-9) continue;
    const x0 = Math.max(0, Math.floor(Math.min(A[0][0], A[1][0], A[2][0])) - 2), x1 = Math.min(N - 1, Math.ceil(Math.max(A[0][0], A[1][0], A[2][0])) + 2);
    const y0 = Math.max(0, Math.floor(Math.min(A[0][1], A[1][1], A[2][1])) - 2), y1 = Math.min(N - 1, Math.ceil(Math.max(A[0][1], A[1][1], A[2][1])) + 2);
    for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
      const px = x + 0.5, py = y + 0.5;
      const w0 = ((A[1][0] - px) * (A[2][1] - py) - (A[1][1] - py) * (A[2][0] - px)) / ar;
      const w1 = ((A[2][0] - px) * (A[0][1] - py) - (A[2][1] - py) * (A[0][0] - px)) / ar, w2 = 1 - w0 - w1;
      const inside = w0 >= 0 && w1 >= 0 && w2 >= 0;
      if (!inside && (Math.min(w0, w1, w2) < -0.08 || used[y * N + x])) continue;   // small gutter around islands
      const o = y * N + x; if (used[o] === 2) continue; used[o] = inside ? 2 : 1;
      for (let q = 0; q < 3; q++) wp[o * 3 + q] = w0 * P[0][q] + w1 * P[1][q] + w2 * P[2][q];
    }
  }
  return { used, wp };
}

// 8-pointed star (two squares, one turned 45 deg): < 1 inside, for a star of circumradius 1
const star8 = (x, y) => { x = Math.abs(x); y = Math.abs(y); return Math.min(Math.max(x, y) * Math.SQRT2, x + y); };

function reskin(img, R) {
  const d = img.data, lab = new Float32Array(N * N * 3), out = new Float32Array(N * N * 3);
  for (let i = 0; i < N * N; i++) lab.set(rgb2lab(d[i * 4], d[i * 4 + 1], d[i * 4 + 2]), i * 3);
  const inBox = (b, x, y) => x >= b.x0 && x < b.x1 && y >= b.y0 && y < b.y1;

  // 1. masonry: grey-brown brick and grey trim -> warm sandstone (tone curve + fixed warm tint); wood stays
  const stone = (L, a, b) => [L < 45 ? 50 + (L - 31) * 1.25 : 67.5 + (L - 45) * 0.7, 4 + (a - 2) * 0.4, 20 + (b - 9) * 0.5];
  for (let i = 0; i < N * N; i++) {
    const L = lab[i * 3], a = lab[i * 3 + 1], b = lab[i * 3 + 2], C = Math.hypot(a, b);
    const s = stone(L, Math.min(a, 4), Math.min(b, 12)), wood = ss(13, 19, C) * ss(3, 6, a);
    for (let q = 0; q < 3; q++) out[i * 3 + q] = mix(s[q], lab[i * 3 + q], wood);
  }

  // 2. roadway: same desert recolour as the fast street it continues
  {
    const p = PARAMS.stone_street;
    for (let y = DECK.y0; y < DECK.y1; y++) for (let x = DECK.x0; x < DECK.x1; x++) {
      const i = y * N + x, L = lab[i * 3], a = lab[i * 3 + 1], b = lab[i * 3 + 2];
      const C = Math.hypot(a, b), h0 = (Math.atan2(b, a) * 180 / Math.PI + 360) % 360;
      const wc = ss(1, 4, C), wh = ss(25, 50, h0) * (1 - ss(150, 190, h0)) * p.hk, h = (h0 + (p.hue - h0) * wh * wc) * Math.PI / 180;
      const wm = ss(p.moss[0], p.moss[1], C) * ss(60, 80, h0);
      const L2 = L + p.dL + p.moss[2] * wm + 4, C2 = mix(C + p.Cadd * wc, p.moss[3], wm);
      // gutters are greenish (a < 0): clamp to the warm side
      out.set([L2, Math.max(2, C2 * Math.cos(h)), Math.max(10, C2 * Math.sin(h))], i * 3);
    }
  }

  // terracotta family (plaster, zigzag paint, sticks, red strips) vs grey stone
  const terra = i => ss(0, 3, lab[i * 3 + 1]) * ss(11, 16, Math.hypot(lab[i * 3 + 1], lab[i * 3 + 2]));
  const median = v => { v.sort((p, q) => p - q); return v[v.length >> 1]; };
  // plaster grain without the painted pattern (lighter) and the timber sticks (much darker)
  const grain = (L, med) => L < med - 9 ? 0 : Math.max(-5, Math.min(2.5, L - med));
  const paint = (i, col, w) => { for (let q = 0; q < 3; q++) out[i * 3 + q] = mix(out[i * 3 + q], col[q], w); };

  // 3. arcade front: cream spandrels with a red star rosette and a red frame line, ablaq (striped) arch stones
  for (const A of ARCH) {
    const w = A.x1 - A.x0, h = A.y1 - A.y0, pl = new Float32Array(w * h), Ls = [];
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = (y + A.y0) * N + x + A.x0; pl[y * w + x] = terra(i); if (pl[y * w + x] > 0.9) Ls.push(lab[i * 3]); }
    const med = median(Ls);
    // close pinholes and drop specks, so the plaster outline is smooth (3 passes of a 5x5 mean, re-thresholded softly)
    for (let pass = 0; pass < 3; pass++) {
      const t = Float32Array.from(pl);
      for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { let sum = 0, c = 0; for (let dy = -2; dy <= 2; dy++) for (let dx = -2; dx <= 2; dx++) { const xx = x + dx, yy = y + dy; if (xx < 0 || yy < 0 || xx >= w || yy >= h) continue; sum += t[yy * w + xx]; c++; } pl[y * w + x] = ss(0.35, 0.65, sum / c); }
    }
    // distance to the nearest non-plaster texel (chamfer)
    const D = new Float32Array(w * h);
    for (let k = 0; k < w * h; k++) D[k] = pl[k] > 0.5 ? 1e6 : 0;
    const relax = (x, y, dx, dy, c) => { const xx = x + dx, yy = y + dy; const v = (xx < 0 || yy < 0 || xx >= w || yy >= h) ? 0 : D[yy * w + xx]; if (v + c < D[y * w + x]) D[y * w + x] = v + c; };
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { relax(x, y, -1, 0, 1); relax(x, y, 0, -1, 1); relax(x, y, -1, -1, 1.414); relax(x, y, 1, -1, 1.414); }
    for (let y = h - 1; y >= 0; y--) for (let x = w - 1; x >= 0; x--) { relax(x, y, 1, 0, 1); relax(x, y, 0, 1, 1); relax(x, y, 1, 1, 1.414); relax(x, y, -1, 1, 1.414); }

    // arch circle from the ring's outer edge: per column the plaster texel nearest to the opening
    const pts = [];
    for (let x = 14; x < w - 14; x++) {
      let yo = -1;
      if (A.open < 0) { for (let y = 0; y < h; y++) if (pl[y * w + x] > 0.5) { yo = y; break; } }
      else { for (let y = h - 1; y >= 0; y--) if (pl[y * w + x] > 0.5) { yo = y; break; } }
      if (yo > 6 && yo < h - 7) pts.push([x, yo]);
    }
    // algebraic circle fit: x^2 + y^2 + a x + b y + c = 0
    let S = Array.from({ length: 3 }, () => [0, 0, 0, 0]);
    for (const [x, y] of pts) { const r = [x, y, 1], z = -(x * x + y * y); for (let p = 0; p < 3; p++) { for (let q = 0; q < 3; q++) S[p][q] += r[p] * r[q]; S[p][3] += r[p] * z; } }
    for (let p = 0; p < 3; p++) { let m = p; for (let q = p + 1; q < 3; q++) if (Math.abs(S[q][p]) > Math.abs(S[m][p])) m = q; [S[p], S[m]] = [S[m], S[p]]; for (let q = 0; q < 3; q++) if (q !== p) { const f = S[q][p] / S[p][p]; for (let c = p; c < 4; c++) S[q][c] -= f * S[p][c]; } }
    const ca = S[0][3] / S[0][0], cb = S[1][3] / S[1][1], cc = S[2][3] / S[2][2];
    const cx = -ca / 2, cy = -cb / 2, rOut = Math.sqrt(cx * cx + cy * cy - cc);
    // inner radius: where the stone ends (mesh hole or dark soffit) on the centre column
    let rIn = rOut - 38;
    {
      const x = Math.round(cx); let best = null;
      for (let r = rOut - 12; r > rOut - 60; r--) { const y = Math.round(cy - A.open * r); if (y < 0 || y >= h) break; const i = (y + A.y0) * N + x + A.x0; if (R.used[i] !== 2) { best = r; break; } }
      if (best) rIn = Math.min(best, rIn);
    }
    // voussoir joints: dark radial lines in the ring, found on the angle profile of the ring's lightness
    const NA = 720, prof = new Float32Array(NA), cnt = new Float32Array(NA);
    const ang = (x, y) => Math.atan2(x - cx, -A.open * (y - cy));    // 0 at the crown
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const r = Math.hypot(x - cx, y - cy); if (r < rIn + 5 || r > rOut - 5 || pl[y * w + x] > 0.3) continue;
      if (-A.open * (y - cy) <= 0) continue;
      const k = Math.round((ang(x, y) / Math.PI + 0.5) * (NA - 1)); if (k < 0 || k >= NA) continue;
      prof[k] += lab[((y + A.y0) * N + x + A.x0) * 3]; cnt[k]++;
    }
    const valid = k => cnt[k] > 6, P = k => prof[k] / cnt[k];
    const sm = new Float32Array(NA), lo = new Float32Array(NA);
    for (let k = 0; k < NA; k++) { let s = 0, c = 0, s2 = 0, c2 = 0; for (let j = -40; j <= 40; j++) { const q = k + j; if (q < 0 || q >= NA || !valid(q)) continue; if (Math.abs(j) <= 1) { s += P(q); c++; } s2 += P(q); c2++; } sm[k] = c ? s / c : 0; lo[k] = c2 ? s2 / c2 : 0; }
    const joints = [];
    for (let k = 2; k < NA - 2; k++) {
      if (!valid(k) || sm[k] > lo[k] - 4.2) continue;
      let isMin = true; for (let j = -6; j <= 6; j++) { const q = k + j; if (q >= 0 && q < NA && valid(q) && sm[q] < sm[k]) isMin = false; }
      if (isMin && (!joints.length || k - joints[joints.length - 1] > 26)) joints.push(k);
    }
    let first = 0, last = NA - 1; while (first < NA && !valid(first)) first++; while (last > 0 && !valid(last)) last--;
    // the joints are evenly spaced: fill the ones the profile missed and continue to both ends of the arc
    let bounds = joints.slice(), regular = false;
    const gaps = joints.slice(1).map((v, k) => v - joints[k]), g = gaps.length ? median(gaps.slice()) : 0;
    if (joints.length >= 6 && g > 20) {
      bounds = [joints[0]];
      for (let k = 1; k < joints.length; k++) { const n = Math.max(1, Math.round((joints[k] - joints[k - 1]) / g)); for (let j = 1; j <= n; j++) bounds.push(Math.round(joints[k - 1] + (joints[k] - joints[k - 1]) * j / n)); }
      while (bounds[0] - g > first + g * 0.35) bounds.unshift(Math.round(bounds[0] - g));
      while (bounds[bounds.length - 1] + g < last - g * 0.35) bounds.push(Math.round(bounds[bounds.length - 1] + g));
    } else { regular = true; const n = 13; bounds = []; for (let k = 1; k < n; k++) bounds.push(Math.round(first + (last - first) * k / n)); }
    const stoneIdx = k => { let n = 0; for (const b of bounds) if (k > b) n++; return n; };
    const crown = stoneIdx(NA >> 1);
    console.log(`arch ${A.open < 0 ? 'top' : 'bottom'}: centre ${cx.toFixed(1)},${cy.toFixed(1)} r ${rIn.toFixed(1)}-${rOut.toFixed(1)}, ${bounds.length + 1} voussoirs${regular ? ' (regular fallback)' : ''}, plaster L ${med.toFixed(1)}`);

    // rosette: largest inscribed circle of each spandrel
    const stars = [];
    for (const side of [-1, 1]) {
      let best = 0, bx = 0, by = 0;
      for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if ((x - cx) * side > 0 && D[y * w + x] > best && D[y * w + x] < 1e5) { best = D[y * w + x]; bx = x; by = y; }
      stars.push({ x: bx, y: by, r: best * 0.74 });
    }

    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const i = (y + A.y0) * N + x + A.x0, k = y * w + x, wpl = pl[k];
      if (wpl > 0) {
        const g = grain(lab[i * 3], med);
        let col = [CREAM[0] + g * 1.2, CREAM[1], CREAM[2]];
        // frame line along the plaster edge
        const wl = ss(3.2, 4.2, D[k]) * (1 - ss(5.6, 6.6, D[k]));
        let keep = 1;
        for (const s of stars) {
          const f = star8((x - s.x) / s.r, (y - s.y) / s.r), e = 0.06;
          keep *= ss(1.25, 1.4, f);
          if (f < 1 + e) {
            const c = f < 0.30 ? CREAM : f < 0.40 ? DARK : f < 0.86 ? RED : DARK;
            const t = 1 - ss(1 - e, 1 + e, f);
            col = [mix(col[0], c[0] + g * 0.8, t), mix(col[1], c[1], t), mix(col[2], c[2], t)];
          }
        }
        const t = wl * keep * 0.85;
        col = [mix(col[0], RED[0] + g, t), mix(col[1], RED[1], t), mix(col[2], RED[2], t)];
        paint(i, col, wpl);
      }
      // ablaq: every second voussoir in brick red
      const r = Math.hypot(x - cx, y - cy);
      if (wpl < 0.5 && lab[i * 3] > 12 && r > rIn - 2 && r < rOut + 1.5 && -A.open * (y - cy) > 0) {
        const ka = Math.round((ang(x, y) / Math.PI + 0.5) * (NA - 1));
        if (ka >= 0 && ka < NA && (stoneIdx(ka) - crown) % 2 !== 0) {
          const t = ss(rIn - 2, rIn + 1, r) * (1 - ss(rOut - 1.5, rOut + 1.5, r)) * (1 - wpl);
          const L = out[i * 3];
          paint(i, [RED[0] + (L - 60) * 0.9 + 4, RED[1] - 3, RED[2]], t);
        }
      }
    }
  }

  // 4. wall behind the arches: star-and-cross tile lattice in red/ochre with cream lines (laid out in world space),
  //    base course of rounded stones -> sandstone
  {
    const B = RECESS_BOX, Ls = [];
    for (let y = B.y0; y < B.y1; y++) for (let x = B.x0; x < B.x1; x++) { const i = y * N + x; if (terra(i) > 0.9 && (x < PLINTH[0] || x > PLINTH[1])) Ls.push(lab[i * 3]); }
    const med = median(Ls), Pd = 0.15;
    for (let y = B.y0; y < B.y1; y++) for (let x = B.x0; x < B.x1; x++) {
      const i = y * N + x, wt = terra(i); if (wt <= 0) continue;
      const L = lab[i * 3];
      if (x >= PLINTH[0] && x <= PLINTH[1]) {            // stones, red strips, crack: sandstone, a shade darker than the trim
        const wS = ss(PLINTH[0], PLINTH[0] + 4, x) * (1 - ss(PLINTH[1] - 4, PLINTH[1], x));
        paint(i, [46 + (L - 31) * 1.1, 6, 20], wt * wS);
        if (wS >= 1) continue;
      }
      const wP = x < PLINTH[0] + 4 ? 1 - ss(PLINTH[0], PLINTH[0] + 4, x) : x > PLINTH[1] - 4 ? ss(PLINTH[1] - 4, PLINTH[1], x) : 0;
      if (wP <= 0 || !R.used[i]) { if (wP > 0) paint(i, [RECESS[0], RECESS[1], RECESS[2]], wt * wP); continue; }
      const u = R.wp[i * 3] + 0.25, v = R.wp[i * 3 + 1] - 0.32;       // lattice anchored to the pier axis and the wall top
      const fu = (u / Pd - Math.round(u / Pd)) * 2, fv = (v / Pd - Math.round(v / Pd)) * 2;   // -1..1 per cell
      const f = star8(fu, fv), g = grain(L, med);
      const lw = 0.085, line = 1 - ss(lw * 0.5, lw * 1.5, Math.abs(f - 1));
      const dot = 1 - ss(0.16, 0.24, f);
      let col = f < 1 ? OCHRE : RECESS;
      col = [mix(col[0], RECESS[0], dot) + g, mix(col[1], RECESS[1], dot), mix(col[2], RECESS[2], dot)];
      col = [mix(col[0], LINE[0] + g, line), mix(col[1], LINE[1], line), mix(col[2], LINE[2], line)];
      paint(i, col, wt * wP);
    }
  }

  for (let i = 0; i < N * N; i++) d.set(lab2rgb(out[i * 3], out[i * 3 + 1], out[i * 3 + 2]), i * 4);
  return img;
}

function halve(img) {
  const w = img.w >> 1, h = img.h >> 1, o = PNG.create(w, h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) for (let c = 0; c < 4; c++) {
    let s = 0;
    for (let dy = 0; dy < 2; dy++) for (let dx = 0; dx < 2; dx++) s += img.data[((2 * y + dy) * img.w + 2 * x + dx) * 4 + c];
    o.data[(y * w + x) * 4 + c] = (s + 2) >> 2;
  }
  return o;
}

// ---- build ----
const srcDir = path.join(VAN, SRC), outDir = path.join(MOD, DST), mapDir = path.join(outDir, 'maps');
fs.mkdirSync(mapDir, { recursive: true });
texconv(['-ft', 'png', '-o', tmp, path.join(srcDir, 'maps', SRC_NAME + '_diff_0.dds')]);
const srcPng = path.join(tmp, SRC_NAME + '_diff_0.png');
const mesh = loadBfgMesh(path.join(srcDir, SRC_NAME + '.bfg'));
let img = PNG.decode(srcPng);
if (img.w !== N || img.h !== N) throw new Error('unexpected atlas size ' + img.w);
const full = reskin(img, rasterUV(mesh));

const base = path.basename(NEW_DIFF, '.psd');
for (let k = 0, im = full; k < 5; k++) {      // _0.._4 like vanilla, each a box halving, BC7 with full mips
  if (k) im = halve(im);
  const p = path.join(tmp, `${base}_${k}.png`);
  PNG.encode(p, im);
  texconv(['-sepalpha', '-f', 'BC7_UNORM', '-m', '0', '-o', mapDir, p]);
}

// cfg: only the diffuse path changes; ifo unchanged
const cfg = fs.readFileSync(path.join(srcDir, SRC_NAME + '.cfg'), 'latin1');
if (!cfg.includes(OLD_DIFF)) throw new Error('diffuse path not found in cfg');
fs.writeFileSync(path.join(outDir, DST_NAME + '.cfg'), cfg.split(OLD_DIFF).join(NEW_DIFF), 'latin1');
fs.copyFileSync(path.join(srcDir, SRC_NAME + '.ifo'), path.join(outDir, DST_NAME + '.ifo'));

// bfg: diffuse path (UTF-16) and the embedded 32 px DXT5 thumbnail of the diffuse, both patched in place
{
  const bfg = fs.readFileSync(path.join(srcDir, SRC_NAME + '.bfg'));
  const from = Buffer.from(OLD_DIFF, 'utf16le'), at = bfg.indexOf(from);
  if (at < 0 || bfg.indexOf(from, at + 2) >= 0) throw new Error('diffuse path not found exactly once in bfg');
  Buffer.from(NEW_DIFF, 'utf16le').copy(bfg, at);
  const T = 32, f = N / T, th = PNG.create(T, T);
  for (let y = 0; y < T; y++) for (let x = 0; x < T; x++) for (let c = 0; c < 4; c++) {
    let s = 0; for (let dy = 0; dy < f; dy++) for (let dx = 0; dx < f; dx++) s += full.data[((y * f + dy) * N + x * f + dx) * 4 + c];
    th.data[(y * T + x) * 4 + c] = Math.round(s / f / f);
  }
  const strip = (file, fmt) => { texconv(['-f', fmt, '-m', '4', '-o', tmp, file]); return fs.readFileSync(file.replace(/\.png$/, '.dds')).subarray(128); };
  PNG.encode(path.join(tmp, 'thumb.png'), th);
  const neu = strip(path.join(tmp, 'thumb.png'), 'DXT5');
  if (neu.length !== 1360) throw new Error('thumbnail size ' + neu.length);
  // FileDB attribute = [size][id][content]; DiffAlphaData (1360 bytes) follows MaxUV (two floats 1.0), GlossMetalData (680) comes next
  const anchor = bfg.indexOf(Buffer.from('0000803F0000803F', 'hex'), at);
  if (anchor < 0) throw new Error('MaxUV not found');
  const off = anchor + 16;
  if (bfg.readUInt32LE(anchor - 8) !== 8 || bfg.readUInt32LE(anchor + 8) !== 1360) throw new Error('unexpected FileDB layout after MaxUV');
  neu.copy(bfg, off);
  if (bfg.readUInt32LE(off + 1360) !== 680) throw new Error('thumbnail attribute size mismatch');
  fs.writeFileSync(path.join(outDir, DST_NAME + '.bfg'), bfg);
}
console.log('bridge', DST_NAME);

if (PREVIEW) {
  const sand = [196, 170, 126], here = __dirname;
  const shot = (tex, file) => {
    const items = []; for (let k = -2; k <= 2; k++) items.push({ mesh, tex, t: [k * 1.5, 0, 0] });
    render(items, { w: 900, h: 620, ss: 2, scale: 190, yaw: 35, pitch: 22, center: [0, -0.75, 0], bg: sand }, file);
  };
  shot(PNG.decode(srcPng), path.join(tmp, 'a.png')); shot(full, path.join(tmp, 'b.png'));
  const a = PNG.decode(path.join(tmp, 'a.png')), b = PNG.decode(path.join(tmp, 'b.png')), o = PNG.create(a.w * 2 + 6, a.h);
  o.data.fill(255);
  for (let y = 0; y < a.h; y++) for (let x = 0; x < a.w; x++) for (let c = 0; c < 3; c++) { o.data[(y * o.w + x) * 4 + c] = a.data[(y * a.w + x) * 4 + c]; o.data[(y * o.w + x + a.w + 6) * 4 + c] = b.data[(y * b.w + x) * 4 + c]; }
  PNG.encode(path.join(here, 'preview_stone_bridge.png'), o, false);
}
fs.rmSync(tmp, { recursive: true, force: true });
