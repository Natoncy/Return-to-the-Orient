// Copies work/stage/data/graphics/vehicle/orient/orient_baghlah into the mod (cwd = work/) and writes the hull rdm's
// real bounding box into its Meta entry (rdm4-bin writes garbage there). The sinking model (baghlah_death_*) is
// Intetsch's and is never copied from the stage: fit_death.js installs it.
// The XML side (asset, pools, shipyard, triggers, texts) lives in the mod and is not touched.
const fs = require('fs'), path = require('path');
const MOD = path.resolve(__dirname, '../../..').replace(/\\/g, '/') + '/';
const STAGE = process.cwd().replace(/\\/g, '/') + '/stage/';
const G = 'data/graphics/vehicle/orient/orient_baghlah/';
function half(h) { const s = h & 0x8000 ? -1 : 1, e = (h >> 10) & 31, f = h & 1023; return e === 0 ? s * f * Math.pow(2, -24) : s * Math.pow(2, e - 15) * (1 + f / 1024); }
// only for P4h_N4b_G4b_B4b_T2h[_I4b]
function fixModelRdm(file, tbn) {
  const b = fs.readFileSync(file), u32 = o => b.readUInt32LE(o), meta = u32(32), vb = u32(meta + 12), n = u32(vb - 8), st = u32(vb - 4);
  if (st !== 24 && st !== 28) throw new Error(file + ' stride ' + st);
  const mn = [1e9, 1e9, 1e9], mx = [-1e9, -1e9, -1e9];
  for (let i = 0; i < n; i++) {
    const v = vb + i * st;
    for (let k = 0; k < 3; k++) { const x = half(b.readUInt16LE(v + k * 2)); mn[k] = Math.min(mn[k], x); mx[k] = Math.max(mx[k], x); }
    if (tbn) { for (let k = 0; k < 3; k++) b[v + 16 + k] = 255 - b[v + 16 + k]; for (const o of [8, 12, 16]) b[v + o + 3] = b[v + o + 2] < 128 ? 1 : 0; }
  }
  [...mn, ...mx].forEach((x, k) => b.writeFloatLE(x, meta + 28 + k * 4));
  fs.writeFileSync(file, b);
  return [mn, mx].map(a => a.map(x => x.toFixed(2)).join(' ')).join(' | ');
}
function copyTree(rel) {
  for (const e of fs.readdirSync(STAGE + rel, { withFileTypes: true })) {
    if (e.isDirectory()) copyTree(rel + e.name + '/');
    else if (/^baghlah_death_/.test(e.name)) continue; // Intetsch's sinking model; fit_death.js installs it
    else { fs.mkdirSync(MOD + rel, { recursive: true }); fs.copyFileSync(STAGE + rel + e.name, MOD + rel + e.name); }
  }
}
copyTree(G);
console.log('hull bbox ', fixModelRdm(MOD + G + 'rdm/baghlah_lod0.rdm', false));
console.log('installed ' + G + '  (icon: node ../../ornament_icons/render_ships.js --only orient_baghlah --install)');
