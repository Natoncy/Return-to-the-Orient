// Fits a sinking model (skinned rdm + animation rdm) to the Baghlah hull and installs it into the mod.
//   node fit_death.js <death.rdm> <anim.rdm> [--scale 1.3] [--mirror-z] [--check-only]
// Intetsch's 1404 sinking model (2026-12-07) came at the 1404 scale and mirrored across z, so it was installed with
//   node fit_death.js <his death rdm> <his anim rdm> --scale 1.3 --mirror-z
// Steps: rdm4-bin → glTF; every transform conjugated with T = diag(s, s, ±s) (mesh, bind matrices, nodes, keys;
// winding reversed when mirrored); mesh + skin moved off the 'armature' node (else rdm4 adds a bone); rdm4-bin → rdm;
// real bounding box into the Meta entry; tangent frame rewritten to vanilla's (G = -dP/du, B = -dP/dv, see
// frigate_destructio.rdm). Prints how far the result is from the hull (mean nearest-vertex distance, ~0.01 = fits).
const fs = require('fs'), path = require('path'), os = require('os'), { execFileSync } = require('child_process');
const RDM4 = 'C:/tools/rdm4-bin.exe';
const MOD = path.resolve(__dirname, '../../..');
const G = path.join(MOD, 'data/graphics/vehicle/orient/orient_baghlah');
const argv = process.argv.slice(2), flag = f => argv.includes(f);
const [srcRdm, srcAnim] = argv.filter(a => !a.startsWith('--') && !/^[\d.]+$/.test(a));
const K = argv.includes('--scale') ? +argv[argv.indexOf('--scale') + 1] : 1, MZ = flag('--mirror-z') ? -1 : 1;
if (!srcRdm || !srcAnim) { console.log('usage: node fit_death.js <death.rdm> <anim.rdm> [--scale 1.3] [--mirror-z] [--check-only]'); process.exit(1); }
const W = fs.mkdtempSync(path.join(os.tmpdir(), 'baghlah_death_'));
const rdm4 = (...a) => { fs.mkdirSync(a[a.indexOf('-o') + 1], { recursive: true }); return execFileSync(RDM4, [...a, '--force'], { stdio: 'pipe' }); };

// ---- glTF helpers
function loadGltf(dir) {
  const g = JSON.parse(fs.readFileSync(path.join(dir, 'out.gltf')));
  const bufs = g.buffers.map(b => fs.readFileSync(path.join(dir, b.uri)));
  const view = acc => {
    const a = g.accessors[acc], bv = g.bufferViews[a.bufferView];
    const n = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 }[a.type], sz = { 5126: 4, 5125: 4, 5123: 2, 5121: 1 }[a.componentType];
    const st = bv.byteStride || n * sz, off = (bv.byteOffset || 0) + (a.byteOffset || 0), b = bufs[bv.buffer];
    const rd = { 5126: o => b.readFloatLE(o), 5125: o => b.readUInt32LE(o), 5121: o => b[o] }[a.componentType];
    const wr = { 5126: (o, v) => b.writeFloatLE(v, o), 5125: (o, v) => b.writeUInt32LE(v, o) }[a.componentType];
    return { a, n, get: (i, k) => rd(off + i * st + k * sz), set: (i, k, v) => wr(off + i * st + k * sz, v) };
  };
  return { g, bufs, view };
}
function positions(dir) { const { g, view } = loadGltf(dir); const v = view(g.meshes[0].primitives[0].attributes.POSITION); return Array.from({ length: v.a.count }, (_, i) => [0, 1, 2].map(k => v.get(i, k))); }

// ---- 1. rdm → glTF, transform, glTF → rdm
rdm4('-i', srcRdm, '-o', path.join(W, 'src'), '-s', '-m', srcAnim, '-a', '-e', 'gltf');
const { g, bufs, view } = loadGltf(path.join(W, 'src'));
const done = new Set();
const mapAcc = (acc, f) => { if (done.has(acc)) return; done.add(acc); const v = view(acc); for (let i = 0; i < v.a.count; i++) { const e = []; for (let k = 0; k < v.n; k++) e.push(v.get(i, k)); f(e).forEach((x, k) => v.set(i, k, x)); } };
const vec = t => [K * t[0], K * t[1], MZ * K * t[2]];
const quat = q => MZ < 0 ? [-q[0], -q[1], q[2], q[3]] : q;
for (const p of g.meshes[0].primitives) {
  mapAcc(p.attributes.POSITION, vec);
  mapAcc(p.attributes.NORMAL, n => [n[0], n[1], MZ * n[2]]);
  if (p.attributes.TANGENT != null) mapAcc(p.attributes.TANGENT, t => [t[0], t[1], MZ * t[2], MZ * t[3]]);
  if (MZ < 0) { const iv = view(p.indices); for (let i = 0; i < iv.a.count; i += 3) { const b = iv.get(i + 1, 0); iv.set(i + 1, 0, iv.get(i + 2, 0)); iv.set(i + 2, 0, b); } }
  const pa = g.accessors[p.attributes.POSITION];
  if (pa.min && !done.has('mm' + p.attributes.POSITION)) { done.add('mm' + p.attributes.POSITION); const mn = vec(pa.min), mx = vec(pa.max); pa.min = mn.map((x, k) => Math.min(x, mx[k])); pa.max = mn.map((x, k) => Math.max(x, mx[k])); }
}
for (const n of g.nodes) {
  if (n.rotation) n.rotation = quat(n.rotation);
  if (n.translation) n.translation = vec(n.translation);
  if (n.scale && n.scale.some(s => Math.abs(s - 1) > 1e-6)) throw new Error('node scale on ' + n.name);
}
const D = [K, K, MZ * K]; // column-major M' = T M T^-1
mapAcc(g.skins[0].inverseBindMatrices, m => m.map((x, i) => { const c = Math.floor(i / 4), r = i % 4; return x * (r < 3 ? D[r] : 1) / (c < 3 ? D[c] : 1); }));
for (const an of g.animations) for (const ch of an.channels) {
  const out = an.samplers[ch.sampler].output;
  if (ch.target.path === 'rotation') mapAcc(out, quat); else if (ch.target.path === 'translation') mapAcc(out, vec);
  else throw new Error('animation channel ' + ch.target.path);
}
const arm = g.nodes.findIndex(n => n.name === 'armature'), root = g.nodes[arm].children[0];
if (arm !== g.nodes.length - 1) throw new Error('armature is not the last node');
Object.assign(g.nodes[root], { mesh: g.nodes[arm].mesh, skin: g.nodes[arm].skin });
g.nodes.pop(); g.scenes[g.scene || 0].nodes = [root];
fs.mkdirSync(path.join(W, 'fit'), { recursive: true });
g.buffers.forEach((b, i) => fs.writeFileSync(path.join(W, 'fit', b.uri), bufs[i]));
fs.writeFileSync(path.join(W, 'fit/out.gltf'), JSON.stringify(g));
rdm4('-i', path.join(W, 'fit/out.gltf'), '-o', path.join(W, 'rdm'), '-g', 'P4h_N4b_G4b_B4b_T2h_I4b', '-s', '-a', '--no_transform');

// ---- 2. bounding box + vanilla tangent frame (P4h_N4b_G4b_B4b_T2h_I4b, rdm4 layout)
function half(h) { const s = h & 0x8000 ? -1 : 1, e = (h >> 10) & 31, f = h & 1023; return e === 0 ? s * f * Math.pow(2, -24) : s * Math.pow(2, e - 15) * (1 + f / 1024); }
const outRdm = path.join(W, 'rdm/out.rdm'), b = fs.readFileSync(outRdm);
const meta = b.readUInt32LE(32), vb = b.readUInt32LE(meta + 12), n = b.readUInt32LE(vb - 8), st = b.readUInt32LE(vb - 4);
if (st !== 28) throw new Error('stride ' + st);
const ib = vb + n * st, ic = b.readUInt32LE(ib), isz = b.readUInt32LE(ib + 4);
const P = [], N = [], UV = [];
for (let i = 0; i < n; i++) { const o = vb + i * st; P.push([0, 1, 2].map(k => half(b.readUInt16LE(o + k * 2)))); N.push([0, 1, 2].map(k => b[o + 8 + k] / 127.5 - 1)); UV.push([half(b.readUInt16LE(o + 20)), half(b.readUInt16LE(o + 22))]); }
const mn = [0, 1, 2].map(k => Math.min(...P.map(p => p[k]))), mx = [0, 1, 2].map(k => Math.max(...P.map(p => p[k])));
[...mn, ...mx].forEach((x, k) => b.writeFloatLE(x, meta + 28 + k * 4));
const T = P.map(() => [0, 0, 0]), B = P.map(() => [0, 0, 0]);
for (let t = 0; t < ic; t += 3) {
  const id = [0, 1, 2].map(k => isz === 2 ? b.readUInt16LE(ib + 8 + (t + k) * 2) : b.readUInt32LE(ib + 8 + (t + k) * 4)), [a, c, d] = id;
  const e1 = P[c].map((x, k) => x - P[a][k]), e2 = P[d].map((x, k) => x - P[a][k]);
  const du1 = UV[c][0] - UV[a][0], dv1 = UV[c][1] - UV[a][1], du2 = UV[d][0] - UV[a][0], dv2 = UV[d][1] - UV[a][1], r = du1 * dv2 - du2 * dv1;
  if (Math.abs(r) < 1e-10) continue;
  const area = Math.hypot(e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]);
  const du = e1.map((x, k) => (x * dv2 - e2[k] * dv1) / r), dv = e1.map((x, k) => (e2[k] * du1 - x * du2) / r), lu = Math.hypot(...du) || 1, lv = Math.hypot(...dv) || 1;
  for (const v of id) for (let k = 0; k < 3; k++) { T[v][k] -= du[k] / lu * area; B[v][k] -= dv[k] / lv * area; }
}
const unit = a => { const l = Math.hypot(...a); return l > 1e-12 ? a.map(x => x / l) : null; };
const ortho = (v, nn) => { const d = v[0] * nn[0] + v[1] * nn[1] + v[2] * nn[2]; return unit(v.map((x, k) => x - d * nn[k])); };
for (let i = 0; i < n; i++) { // vertices only in zero-area triangles get any frame; they are never drawn
  const nn = unit(N[i]) || [0, 1, 0], ref = Math.abs(nn[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0];
  const t = ortho(T[i], nn) || ortho(ref, nn), bb = ortho(B[i], nn) || unit([nn[1] * t[2] - nn[2] * t[1], nn[2] * t[0] - nn[0] * t[2], nn[0] * t[1] - nn[1] * t[0]]);
  const o = vb + i * st;
  for (const [off, v] of [[12, t], [16, bb]]) for (let k = 0; k < 3; k++) b[o + off + k] = Math.max(0, Math.min(255, Math.round((v[k] + 1) * 127.5)));
  for (const off of [8, 12, 16]) b[o + off + 3] = b[o + off + 2] < 128 ? 1 : 0;
}
fs.writeFileSync(outRdm, b);

// ---- 3. compare with the hull, install
rdm4('-i', path.join(G, 'rdm/baghlah_lod0.rdm'), '-o', path.join(W, 'hull'), '-e', 'gltf');
const H = positions(path.join(W, 'hull')), grid = new Map(), key = p => p.map(x => Math.round(x / 0.1)).join(',');
H.forEach(p => { const k = key(p); (grid.get(k) || grid.set(k, []).get(k)).push(p); });
let sum = 0, cnt = 0;
for (let i = 0; i < n; i += 3) {
  const q = P[i], c = q.map(x => Math.round(x / 0.1)); let best = 0.3;
  for (let dx = -2; dx <= 2; dx++) for (let dy = -2; dy <= 2; dy++) for (let dz = -2; dz <= 2; dz++) for (const p of grid.get([c[0] + dx, c[1] + dy, c[2] + dz].join(',')) || []) best = Math.min(best, Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]));
  sum += best; cnt++;
}
console.log('death extents ' + mn.map(x => x.toFixed(2)).join(' ') + ' | ' + mx.map(x => x.toFixed(2)).join(' '));
console.log('mean distance to the hull ' + (sum / cnt).toFixed(3) + ' m (about 0.01 = fits; 0.04+ = wrong scale or mirrored)');
if (flag('--check-only')) { console.log('check only, nothing installed: ' + W); process.exit(0); }
fs.copyFileSync(outRdm, path.join(G, 'rdm/baghlah_death_lod0.rdm'));
fs.copyFileSync(path.join(W, 'rdm/anim_0.rdm'), path.join(G, 'anims/baghlah_death_01.rdm'));
fs.rmSync(W, { recursive: true, force: true });
console.log('installed rdm/baghlah_death_lod0.rdm + anims/baghlah_death_01.rdm');
