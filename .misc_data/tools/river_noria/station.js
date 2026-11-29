// River Noria far-bank station (work area 1404004105): Enbesa's pump station riverslot_waterpump_station_01 in Orient
// dress (user, 2026-11-29: "use the canal texture and reskin the walls, replace the feedback units with orient units").
//
//   node station.js     -> data/graphics/buildings/orient/noria_river/station/
//     s_noria_river_station.cfg/.ifo/.fc   vanilla copies: own atlas, no fences/lamp, Orient workers
//     maps/s_noria_river_station_{diff,norm}_0..4.dds   the pump atlas with the station's clay (slide, basin) turned into
//                                                       the Orient canal's grey sandstone blocks
//     maps/s_noria_river_station_ground_{diff,norm,metal}_0..4.dds   the ground decal without its painted grass
// The clay fence walls (8 props) and the hanging street lamp (FILE) are removed (user: the reskinned walls looked broken
// in game, 2026-11-29; earlier tries: cream recolour, then the Small Oriental Wall texture without the stakes).
// Meshes of the station stay vanilla (their LODs share the atlas uvs). The bridge (work area path) keeps the vanilla
// atlas. Needs D:/anno_data/1800 (extracted vanilla) and C:/tools/texconv.exe.
//
// Stone: the canal tool's look (../canal_orient/stone.js DEFAULTS and colour mapping): clay share
// w = ss(5,18,a)*ss(8,22,b), L = 57 + (L-48.5)*0.6, a = 3 + (a-24.2)*0.2, b = 16 + (b-34.5)*0.35; blocks 0.25 x courses
// 0.1 staggered, joints darkened in the diffuse and carved into the normal map (R/G, gloss lowered). Here the blocks are
// laid out by WORLD position of each texel on the station mesh (vertical faces: along the face, courses by height;
// flat faces: a staggered grid), so they keep one size on the slide, the basin and the rims.
const fs = require('fs'), path = require('path'), os = require('os'), { execFileSync } = require('child_process');
const ROOT = path.resolve(__dirname, '../../..');
const VAN = 'D:/anno_data/1800/';
const TEXCONV = 'C:/tools/texconv.exe';
const PNG = require(path.join(ROOT, '.misc_data/tools/canal_orient/png.js'));
const { rgb2lab, lab2rgb } = require(path.join(ROOT, '.misc_data/tools/canal_orient/lab.js'));
const { readStruct } = require(path.join(ROOT, '.misc_data/tools/rdm_compact/rdmio.js'));
const RDM = require(path.join(ROOT, '.misc_data/tools/lighthouse_foundation/rdmedit.js'));

const SRC = 'data/dlc06/graphics/buildings/special/river_mine_colony_02/';
const STATION = 'riverslot_waterpump_station_01';
const OUT = 'data/graphics/buildings/orient/noria_river/station/';
const NAME = 's_noria_river_station';
const ATLAS = SRC + 'maps/riverslot_waterpump_01'; // _diff/_norm
const GROUND = SRC + 'maps/riverslot_waterpump_ground_02'; // the station's ground decal (768x512)
const GRASS_A = -1, DIRT_A = 3; // Lab a*: grass ~ -11, cobbles ~ 1.8, dirt ~ 4.5
const NORIA_CFG = 'data/graphics/buildings/orient/noria2/s_noria.cfg'; // source of the steel pipe block
const PIPE_AT = [0, 0.03, -0.294]; // z = -1 + 0.716 - 0.01
// Enbesa building workers -> the mod's Orient copies (units/assets_inhabitant_building_feedback.xml)
const UNITS = { 117766: 1404002040, 117767: 1404002041, 117768: 1404002042, 117769: 1404002043, 117770: 1404002044, 117771: 1404002045,
  117773: 1404002046, 117775: 1404002047, 117777: 1404002048, 117779: 1404002049, 117772: 1404002050, 117774: 1404002051, 117776: 1404002052,
  117778: 1404002053, 117780: 1404002054, 123781: 1404002055 };
const STONE = { L: 0.25, H: 0.1, jw: 0.006, jsoft: 0.006, jdark: 0.45, depth: 3, stoneL: 57, stoneA: 3, stoneB: 16, kL: 0.6, vary: 5 };

const ss = (e0, e1, x) => { const t = Math.min(1, Math.max(0, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t); };
const hash = (a, b) => { let h = (a * 374761393 + b * 668265263) | 0; h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'noria_station_'));
const texconv = args => execFileSync(TEXCONV, ['-nologo', '-y', ...args], { stdio: 'pipe' });
const ddsPng = rel => { texconv(['-ft', 'png', '-o', tmp, VAN + rel]); return PNG.decode(path.join(tmp, path.basename(rel).replace(/\.dds$/, '.png'))); };
const writeIfChanged = (file, buf) => {
  if (fs.existsSync(file) && fs.readFileSync(file).equals(buf)) return false;
  fs.mkdirSync(path.dirname(file), { recursive: true }); fs.writeFileSync(file, buf); return true;
};
function halve(img) {
  const w = img.w >> 1, h = img.h >> 1, out = PNG.create(w, h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) for (let c = 0; c < 4; c++) {
    let s = 0; for (let dy = 0; dy < 2; dy++) for (let dx = 0; dx < 2; dx++) s += img.data[((2 * y + dy) * img.w + 2 * x + dx) * 4 + c];
    out.data[(y * w + x) * 4 + c] = (s + 2) >> 2;
  }
  return out;
}
// _0.._(tiers-1) as box halvings, BC7 with full mips like vanilla (as ../canal_orient)
function writeTexture(relBase, img, tiers) {
  for (let k = 0; k < tiers; k++) {
    if (k) img = halve(img);
    const p = path.join(tmp, `t_${k}.png`); PNG.encode(p, img);
    texconv(['-sepalpha', '-f', 'BC7_UNORM', '-m', '0', '-o', tmp, p]);
    writeIfChanged(path.join(ROOT, `${relBase}_${k}.dds`), fs.readFileSync(path.join(tmp, `t_${k}.dds`)));
  }
}
const median = a => { const s = Float64Array.from(a).sort(); return s.length ? s[s.length >> 1] : 0; };

// ---------------------------------------------------------------- station atlas: clay -> canal stone by world position
function stationAtlas() {
  const diff = ddsPng(ATLAS + '_diff_0.dds'), norm = ddsPng(ATLAS + '_norm_0.dds'), N = diff.w;
  if (diff.h !== N || norm.w !== N) throw new Error('unexpected atlas size');
  const st = readStruct(VAN + SRC + 'rdm/' + STATION + '_lod0.rdm'), m = st.metas[0];
  const V = i => { const o = m.vb + i * m.stride; return { p: [0, 1, 2].map(k => RDM.half(st.b.readUInt16LE(o + k * 2))), uv: [RDM.half(st.b.readUInt16LE(o + 20)), RDM.half(st.b.readUInt16LE(o + 22))] }; };
  const idx = i => st.b.readUInt16LE(m.ib + i * 2);
  // the waterpump material is the cfg's 2nd material (index 1); index 0 is the water
  const P = new Float32Array(N * N * 3), Nn = new Float32Array(N * N * 3), done = new Uint8Array(N * N);
  let tris = 0;
  for (const inst of m.inst) {
    if (inst.mat !== 1) continue;
    for (let t = inst.start; t < inst.start + inst.count; t += 3) {
      const v = [V(idx(t)), V(idx(t + 1)), V(idx(t + 2))];
      const e1 = [0, 1, 2].map(k => v[1].p[k] - v[0].p[k]), e2 = [0, 1, 2].map(k => v[2].p[k] - v[0].p[k]);
      let n = [e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]];
      const nl = Math.hypot(...n); if (nl < 1e-9) continue; n = n.map(q => q / nl);
      const A = v.map(q => [q.uv[0] * N, q.uv[1] * N]);
      const ar = (A[1][0] - A[0][0]) * (A[2][1] - A[0][1]) - (A[1][1] - A[0][1]) * (A[2][0] - A[0][0]);
      if (Math.abs(ar) < 1e-9) continue;
      tris++;
      const x0 = Math.max(0, Math.floor(Math.min(A[0][0], A[1][0], A[2][0]))), x1 = Math.min(N - 1, Math.ceil(Math.max(A[0][0], A[1][0], A[2][0])));
      const y0 = Math.max(0, Math.floor(Math.min(A[0][1], A[1][1], A[2][1]))), y1 = Math.min(N - 1, Math.ceil(Math.max(A[0][1], A[1][1], A[2][1])));
      for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
        const px = x + 0.5, py = y + 0.5;
        const w0 = ((A[1][0] - px) * (A[2][1] - py) - (A[2][0] - px) * (A[1][1] - py)) / ar;
        const w1 = ((A[2][0] - px) * (A[0][1] - py) - (A[0][0] - px) * (A[2][1] - py)) / ar, w2 = 1 - w0 - w1;
        if (w0 < -0.02 || w1 < -0.02 || w2 < -0.02) continue; // a little conservative overlap closes seams
        const o = y * N + x; if (done[o]) continue;
        for (let k = 0; k < 3; k++) { P[o * 3 + k] = v[0].p[k] * w0 + v[1].p[k] * w1 + v[2].p[k] * w2; Nn[o * 3 + k] = n[k]; }
        done[o] = 1;
      }
    }
  }
  // block pattern per texel: joint height (-1 in a joint) and a per-block tone
  const S = STONE, height = new Float32Array(N * N), tone = new Float32Array(N * N), cell = new Int32Array(N * N).fill(-1);
  for (let o = 0; o < N * N; o++) {
    if (!done[o]) continue;
    const p = [P[o * 3], P[o * 3 + 1], P[o * 3 + 2]], n = [Nn[o * 3], Nn[o * 3 + 1], Nn[o * 3 + 2]];
    let dist, key;
    if (Math.abs(n[1]) < 0.6) { // wall: along the face, courses by height
      const th = Math.hypot(n[0], n[2]) || 1, s = (p[0] * -n[2] + p[2] * n[0]) / th;
      const cy = p[1] / S.H, course = Math.floor(cy), fy = cy - course;
      const sc = s / S.L - (((course % 2) + 2) % 2) * 0.5, blk = Math.floor(sc), fr = sc - blk;
      dist = Math.min(Math.min(fr, 1 - fr) * S.L, Math.min(fy, 1 - fy) * S.H);
      key = [blk, course];
    } else { // flat: staggered grid in x/z, blocks L x L/2
      const r = p[2] / (S.L / 2), row = Math.floor(r), fz = r - row;
      const sc = p[0] / S.L - (((row % 2) + 2) % 2) * 0.5, blk = Math.floor(sc), fr = sc - blk;
      dist = Math.min(Math.min(fr, 1 - fr) * S.L, Math.min(fz, 1 - fz) * S.L / 2);
      key = [blk + 5000, row];
    }
    const j = 1 - ss(S.jw, S.jw + S.jsoft, dist);
    height[o] = -j; tone[o] = (hash(key[0], key[1] * 7 + 3) - 0.5) * 2 * S.vary; cell[o] = key[0] * 1000 + key[1];
  }
  const out = PNG.create(N, N), nout = PNG.create(N, N), clay = new Float32Array(N * N);
  out.data.set(diff.data); nout.data.set(norm.data);
  let changed = 0;
  for (let o = 0; o < N * N; o++) {
    if (!done[o]) continue;
    const p = o * 4; let [L, a, b] = rgb2lab(diff.data[p], diff.data[p + 1], diff.data[p + 2]);
    const w = ss(5, 18, a) * ss(8, 22, b); clay[o] = w;
    if (w <= 0.001) continue;
    changed++;
    const j = -height[o];
    let sL = S.stoneL + (L - 48.5) * S.kL, sa = S.stoneA + (a - 24.2) * 0.2, sb = S.stoneB + (b - 34.5) * 0.35;
    sL = (sL + tone[o] * (1 - j)) * (1 - S.jdark * j); sb *= 1 - 0.3 * j;
    out.data.set(lab2rgb(sL * w + L * (1 - w), sa * w + a * (1 - w), sb * w + b * (1 - w)), p);
  }
  // normal: XY in R/G (B = glow mask, A = gloss), R = 127.5 - k dh/du like the canal atlas; only on clay texels
  for (let y = 1; y < N - 1; y++) for (let x = 1; x < N - 1; x++) {
    const o = y * N + x; if (!done[o] || clay[o] <= 0.001) continue;
    const h = i => done[i] && cell[i] === cell[o] || done[i] ? height[i] : height[o];
    const gx = (h(o + 1) - h(o - 1)) / 2, gy = (h(o + N) - h(o - N)) / 2, p = o * 4, w = clay[o];
    nout.data[p] = Math.max(0, Math.min(255, Math.round(norm.data[p] - S.depth * 40 * gx * w)));
    nout.data[p + 1] = Math.max(0, Math.min(255, Math.round(norm.data[p + 1] - S.depth * 40 * gy * w)));
    nout.data[p + 3] = Math.round(norm.data[p + 3] * (1 + 0.35 * height[o] * w));
  }
  // bleed the new texels 4 px into uncovered padding next to them, so filtering and mips don't pick up old clay
  let edge = done.slice();
  for (let it = 0; it < 4; it++) {
    const nd = edge.slice();
    for (let y = 1; y < N - 1; y++) for (let x = 1; x < N - 1; x++) {
      const o = y * N + x; if (edge[o]) continue;
      for (const q of [o + 1, o - 1, o + N, o - N]) if (edge[q] && clay[q] > 0.5) {
        for (let c = 0; c < 4; c++) { out.data[o * 4 + c] = out.data[q * 4 + c]; nout.data[o * 4 + c] = nout.data[q * 4 + c]; }
        clay[o] = clay[q]; nd[o] = 1; break;
      }
    }
    edge = nd;
  }
  writeTexture(OUT + 'maps/' + NAME + '_diff', out, 5);
  writeTexture(OUT + 'maps/' + NAME + '_norm', nout, 5);
  return { tris, texels: done.reduce((s, v) => s + v, 0), changed, preview: out };
}

// ---------------------------------------------------------------- ground decal: grass replaced by dirt
// As ../stonewall/ground.js: grass mask (Lab a* < GRASS_A, grown, plus small enclosed islands) filled by image quilting
// (B px blocks, K best matches, minimum-error cuts) from opaque warm dirt away from the grass (a* > DIRT_A, so the grey
// cobbles and pebbles never spread). The same source map goes through diffuse RGB, normal and metal; the diffuse
// keeps its own alpha (blend mask). 3D grass is switched off in the cfg (HasDetails 0, DetailMeshEmpty 1).
function ground() {
  const diff = ddsPng(GROUND + '_diff_0.dds'), norm = ddsPng(GROUND + '_norm_0.dds'), metal = ddsPng(GROUND + '_metal_0.dds');
  const W = diff.w, H = diff.h, N = W * H, px = diff.data;
  // (the metal map is 512x512 against 768x512: maps of another size take the source map scaled, nearest texel)
  const lab = new Float32Array(N * 3);
  for (let p = 0; p < N; p++) lab.set(rgb2lab(px[p * 4], px[p * 4 + 1], px[p * 4 + 2]), p * 3);
  const grass = new Uint8Array(N); for (let p = 0; p < N; p++) if (lab[p * 3 + 1] < GRASS_A) grass[p] = 1;
  const grow = (m, r) => { const o = new Uint8Array(N); for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { if (!m[y * W + x]) continue;
    for (let dy = -r; dy <= r; dy++) for (let dx = -r; dx <= r; dx++) { if (dx * dx + dy * dy > r * r + r) continue; const xx = x + dx, yy = y + dy; if (xx >= 0 && yy >= 0 && xx < W && yy < H) o[yy * W + xx] = 1; } } return o; };
  const hole = grow(grass, 2);
  { const seen = new Uint8Array(N); // small islands enclosed by grass
    for (let p0 = 0; p0 < N; p0++) { if (hole[p0] || seen[p0]) continue; const comp = [p0], st = [p0]; seen[p0] = 1; let edge = false;
      while (st.length) { const p = st.pop(), x = p % W, y = (p / W) | 0; if (!x || !y || x === W - 1 || y === H - 1) edge = true;
        for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const xx = x + dx, yy = y + dy; if (xx < 0 || yy < 0 || xx >= W || yy >= H) continue; const q = yy * W + xx; if (hole[q] || seen[q]) continue; seen[q] = 1; st.push(q); comp.push(q); } }
      if (!edge && comp.length < 600) for (const p of comp) hole[p] = 1; } }
  const ban = grow(hole, 2), allow = new Uint8Array(N);
  for (let p = 0; p < N; p++) allow[p] = px[p * 4 + 3] > 200 && !ban[p] && lab[p * 3 + 1] > DIRT_A ? 1 : 0;
  const B = 20, OV = 6, K = 6; let seed = 7; const rnd = () => ((seed = (seed * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff);
  const cands = []; for (let y = 0; y + B <= H; y += 2) for (let x = 0; x + B <= W; x += 2) { let ok = 1;
    for (let dy = 0; dy < B && ok; dy++) for (let dx = 0; dx < B; dx++) if (!allow[(y + dy) * W + x + dx]) { ok = 0; break; } if (ok) cands.push(y * W + x); }
  if (!cands.length) throw new Error('no dirt source blocks');
  const cur = Float32Array.from({ length: N * 3 }, (_, i) => px[Math.floor(i / 3) * 4 + i % 3]);
  const state = new Uint8Array(N); for (let p = 0; p < N; p++) state[p] = hole[p] ? 1 : 0;
  const srcOf = new Int32Array(N).fill(-1);
  let x0 = W, y0 = H, x1 = 0, y1 = 0; for (let p = 0; p < N; p++) if (hole[p]) { const x = p % W, y = (p / W) | 0; x0 = Math.min(x0, x); y0 = Math.min(y0, y); x1 = Math.max(x1, x); y1 = Math.max(y1, y); }
  for (let by = Math.max(0, y0 - OV); by <= y1; by += B - OV) for (let bx = Math.max(0, x0 - OV); bx <= x1; bx += B - OV) {
    const bw = Math.min(B, W - bx), bh = Math.min(B, H - by); let need = 0; const cons = [];
    for (let dy = 0; dy < bh; dy++) for (let dx = 0; dx < bw; dx++) { const s = state[(by + dy) * W + bx + dx]; if (s === 1) need = 1; else cons.push([dx, dy]); }
    if (!need) continue;
    const best = [];
    for (const c of cands) { if ((c % W) + bw > W || ((c / W) | 0) + bh > H) continue; let d = 0;
      for (const [dx, dy] of cons) { const a = ((by + dy) * W + bx + dx) * 3, b = (c + dy * W + dx) * 4; for (let k = 0; k < 3; k++) { const e = cur[a + k] - px[b + k]; d += e * e; } if (best.length === K && d >= best[K - 1][0]) break; }
      if (best.length < K || d < best[K - 1][0]) { best.push([d, c]); best.sort((u, v) => u[0] - v[0]); if (best.length > K) best.pop(); } }
    const c = best[(rnd() * best.length) | 0][1];
    const err = (dx, dy) => { const p = (by + dy) * W + bx + dx; if (state[p] !== 2) return 0; const a = p * 3, b = (c + dy * W + dx) * 4; let e = 0; for (let k = 0; k < 3; k++) e += (cur[a + k] - px[b + k]) ** 2; return e; };
    const cut = (len, wid, e) => { const C = [], F = []; for (let i = 0; i < len; i++) { C.push([]); F.push([]); for (let j = 0; j < wid; j++) { let m = 0, f = j; if (i) { m = Infinity; for (const jj of [j - 1, j, j + 1]) if (jj >= 0 && jj < wid && C[i - 1][jj] < m) { m = C[i - 1][jj]; f = jj; } } C[i].push(m + e(i, j)); F[i].push(f); } }
      const r = new Array(len); let j = 0; for (let jj = 1; jj < wid; jj++) if (C[len - 1][jj] < C[len - 1][j]) j = jj; for (let i = len - 1; i >= 0; i--) { r[i] = j; j = F[i][j]; } return r; };
    const ovx = Math.min(OV, bw), ovy = Math.min(OV, bh), cutL = cut(bh, ovx, (i, j) => err(j, i)), cutT = cut(bw, ovy, (i, j) => err(i, j));
    for (let dy = 0; dy < bh; dy++) for (let dx = 0; dx < bw; dx++) { const p = (by + dy) * W + bx + dx; if (state[p] === 0) continue;
      if (state[p] === 2 && ((dx < ovx && dx <= cutL[dy]) || (dy < ovy && dy <= cutT[dx]))) continue;
      const q = c + dy * W + dx; for (let k = 0; k < 3; k++) cur[p * 3 + k] = px[q * 4 + k]; srcOf[p] = q; state[p] = 2; }
  }
  const D = PNG.create(W, H); D.data.set(px);
  for (let p = 0; p < N; p++) { const q = srcOf[p]; if (q >= 0) for (let k = 0; k < 3; k++) D.data[p * 4 + k] = px[q * 4 + k]; }
  const follow = img => { // the same fill on a map of any size
    const o = PNG.create(img.w, img.h); o.data.set(img.data);
    for (let y2 = 0; y2 < img.h; y2++) for (let x2 = 0; x2 < img.w; x2++) {
      const x = Math.min(W - 1, Math.floor((x2 + 0.5) * W / img.w)), y = Math.min(H - 1, Math.floor((y2 + 0.5) * H / img.h)), q = srcOf[y * W + x];
      if (q < 0) continue;
      const qx = Math.min(img.w - 1, Math.floor(((q % W) + (x2 + 0.5) * W / img.w - x) * img.w / W)), qy = Math.min(img.h - 1, Math.floor((((q / W) | 0) + (y2 + 0.5) * H / img.h - y) * img.h / H));
      for (let k = 0; k < 4; k++) o.data[(y2 * img.w + x2) * 4 + k] = img.data[(qy * img.w + qx) * 4 + k];
    }
    return o;
  };
  const Nm = follow(norm), Mt = follow(metal);
  let left = 0; for (let p = 0; p < N; p++) if (D.data[p * 4 + 3] > 0 && rgb2lab(D.data[p * 4], D.data[p * 4 + 1], D.data[p * 4 + 2])[1] < GRASS_A) left++;
  writeTexture(OUT + 'maps/' + NAME + '_ground_diff', D, 5);
  writeTexture(OUT + 'maps/' + NAME + '_ground_norm', Nm, 5);
  writeTexture(OUT + 'maps/' + NAME + '_ground_metal', Mt, 5);
  return { grass: grass.reduce((a, b) => a + b, 0), filled: hole.reduce((a, b) => a + b, 0), left, sources: cands.length, unfilled: state.reduce((a, s) => a + (s === 1), 0), preview: D };
}

// ---------------------------------------------------------------- cfg, ifo, fc
function files() {
  let cfg = fs.readFileSync(VAN + SRC + STATION + '.cfg', 'latin1');
  const before = cfg;
  cfg = cfg.split(SRC.replace(/\//g, '/') + 'maps/riverslot_waterpump_01_diff.psd').join(OUT + 'maps/' + NAME + '_diff.png')
    .split(SRC + 'maps/riverslot_waterpump_01_norm.psd').join(OUT + 'maps/' + NAME + '_norm.png');
  // the canal connector piece (vanilla water_connector, shown once a canal is connected) -> the River Noria's steel
  // pipe (basin_building pipe_lod0 with the Noria's own block and its connected-only COLOR_TRANSFORM), run from inside
  // the basin wall (front at z -0.41) out to the station's irrigation_connector (0/0/-1): the pipe reaches 0.716 along
  // its local +z and turns down there, so yaw 180 and start at z -1 + 0.716 - 0.01
  {
    const block = (text, needle) => { // the whole MODEL <Config> around needle
      const at = text.indexOf(needle); if (at < 0) throw new Error('no ' + needle);
      const start = text.lastIndexOf('<Config>', text.lastIndexOf('<ConfigType>MODEL</ConfigType>', at));
      let d = 0; const re = /<(\/?)Config>/g; re.lastIndex = start; let m;
      while ((m = re.exec(text))) { d += m[1] ? -1 : 1; if (!d) return [start, m.index + 9]; }
      throw new Error('unclosed MODEL around ' + needle);
    };
    const [a, b] = block(cfg, 'water_connector_lod0.rdm');
    const noria = fs.readFileSync(path.join(ROOT, NORIA_CFG), 'latin1'), [c, d] = block(noria, 'pipe_lod0.rdm</FileName>');
    let pipe = noria.slice(c, d).replace(/<ADJUST_TO_TERRAIN_HEIGHT>1</g, '<ADJUST_TO_TERRAIN_HEIGHT>0<');
    const set = (k, v) => { pipe = pipe.replace(new RegExp('(<' + k.replace('.', '\\.') + '>)[^<]*(<)'), '$1' + v + '$2'); };
    set('Position.x', PIPE_AT[0]); set('Position.y', PIPE_AT[1]); set('Position.z', PIPE_AT[2]);
    set('Rotation.x', 0); set('Rotation.y', 1); set('Rotation.z', 0); set('Rotation.w', 0); set('Scale', 1);
    if (!/COLOR_TRANSFORM/.test(pipe)) throw new Error('pipe block without its COLOR_TRANSFORM');
    cfg = cfg.slice(0, a) + pipe.replace(/\r?\n/g, '\r\n') + cfg.slice(b);
  }
  // the clay fence walls (flat PROP configs) and the hanging street lamp (a FILE with a nested Transformer) go
  let nf = 0, nl = 0;
  cfg = cfg.replace(/<Config><ConfigType>PROP<\/ConfigType>\r?\n<FileName>[^<]*\\fences\\wall_fence_[^<]*<\/FileName>[\s\S]*?<\/Config>\r?\n/g, () => { nf++; return ''; });
  cfg = cfg.replace(/<Config><ConfigType>FILE<\/ConfigType>(?:(?!<ConfigType>FILE<)[\s\S])*?street_lamp_01_02\.cfg<\/FileName>[\s\S]*?<\/Config>\r?\n/, () => { nl++; return ''; });
  if (nl !== 1 || /wall_fence|street_lamp/.test(cfg)) throw new Error(`lamp/fence removal: ${nl} lamps`);
  // their earlier Orient copies (props/, rdm/) are gone with them
  for (const d of ['props', 'rdm']) fs.rmSync(path.join(ROOT, OUT + d), { recursive: true, force: true });
  const ntex = (cfg.match(new RegExp(NAME + '_(diff|norm)\\.png', 'g')) || []).length;
  if (cfg === before || !ntex || nf !== 8) throw new Error(`cfg rewrite: ${ntex} texture refs, ${nf} fences (8 expected)`);
  // ground decal: grass-free maps, no 3D grass
  for (const k of ['diff', 'norm', 'metal']) cfg = cfg.split(GROUND + '_' + k + '.psd').join(OUT + 'maps/' + NAME + '_ground_' + k + '.png');
  const ng = (cfg.match(new RegExp(NAME + '_ground_(diff|norm|metal)\\.png', 'g')) || []).length;
  const det = (cfg.match(/<HasDetails>1<\/HasDetails>/g) || []).length;
  cfg = cfg.replace(/<HasDetails>1<\/HasDetails>/g, '<HasDetails>0</HasDetails>').replace(/<DetailMeshEmpty>0<\/DetailMeshEmpty>/g, '<DetailMeshEmpty>1</DetailMeshEmpty>');
  if (ng !== 3 || det !== 1) throw new Error(`ground decal rewrite: ${ng} maps (3), ${det} HasDetails (1)`);
  if (/<!--/.test(cfg)) throw new Error('comment in cfg');
  writeIfChanged(path.join(ROOT, OUT + NAME + '.cfg'), Buffer.from(cfg, 'latin1'));
  writeIfChanged(path.join(ROOT, OUT + NAME + '.ifo'), fs.readFileSync(VAN + SRC + STATION + '.ifo'));
  // .fc: GuidVariationList CDATA = int32 byte length + (int32 guid, int32 variation) pairs
  const fc = Buffer.from(fs.readFileSync(VAN + SRC + STATION + '.fc'));
  const tag = Buffer.from('<GuidVariationList>CDATA['), seen = {};
  for (let at = fc.indexOf(tag); at >= 0; at = fc.indexOf(tag, at + 1)) {
    const o = at + tag.length, len = fc.readInt32LE(o);
    for (let i = o + 4; i + 8 <= o + 4 + len; i += 8) {
      const g = fc.readInt32LE(i);
      if (UNITS[g]) { fc.writeInt32LE(UNITS[g], i); seen[g] = (seen[g] || 0) + 1; } else seen['kept ' + g] = (seen['kept ' + g] || 0) + 1;
    }
  }
  writeIfChanged(path.join(ROOT, OUT + NAME + '.fc'), fc);
  return { texRefs: ntex, fences: nf, lamps: nl, units: seen };
}

const a = stationAtlas(), g = ground(), c = files();
if (process.argv.includes('--previews')) {
  PNG.encode(path.join(process.argv[process.argv.indexOf('--previews') + 1], 'station_atlas.png'), a.preview);
  PNG.encode(path.join(process.argv[process.argv.indexOf('--previews') + 1], 'station_ground.png'), g.preview);
}
fs.rmSync(tmp, { recursive: true, force: true });
console.log(`station atlas: ${a.tris} tris, ${a.texels} texels on the mesh, ${a.changed} clay texels -> stone`);
console.log(`ground: ${g.grass} grass px, ${g.filled} filled from ${g.sources} dirt blocks, ${g.unfilled} unfilled, ${g.left} green px left`);
console.log(`cfg: ${c.texRefs} atlas refs, ${c.fences} fence props and ${c.lamps} lamp removed; fc units: ${JSON.stringify(c.units)}`);
