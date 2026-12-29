// Footprint boxes of cfgs: node bbox.js <modRoot> <list.json (array of cfg paths)> <out.json>
// Box = x/z range of all model + cloth vertices higher than 0.3 above the origin (ground planes, decals and props
// are ignored), in the cfg's local space; plus the full height.
const fs = require('fs'), path = require('path');
const { loadScene, IDENT } = require(path.join(__dirname, '..', 'ornament_icons', 'scene.js'));
const [modRoot, listFile, outFile] = process.argv.slice(2);
const out = {};
for (const cfg of JSON.parse(fs.readFileSync(listFile, 'utf8'))) {
  let sc; try { sc = loadScene(modRoot, cfg, IDENT, { noProps: true }); } catch (e) { console.log('failed', cfg, e.message); continue; }
  let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity, y1 = -Infinity, n = 0;
  for (const t of sc.tris) for (const v of t.v) { if (v[1] < 0.3) continue; n++; x0 = Math.min(x0, v[0]); x1 = Math.max(x1, v[0]); z0 = Math.min(z0, v[2]); z1 = Math.max(z1, v[2]); y1 = Math.max(y1, v[1]); }
  if (n) out[cfg] = { x0, x1, z0, z1, y1 };
}
fs.writeFileSync(outFile, JSON.stringify(out, null, 1));
console.log(Object.keys(out).length, 'boxes');
