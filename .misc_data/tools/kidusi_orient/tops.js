// Top of every placed object of the vanilla island, for "is it buried by the new ground" (patch_island.py).
// node tops.js <modRoot> <objects.json> <guidmap.json> <out.json>    objects without a model are left out
const fs = require('fs'), path = require('path');
const { loadScene, apply, IDENT } = require(path.join(__dirname, '..', 'ornament_icons', 'scene.js'));
const [modRoot, objFile, mapFile, outFile] = process.argv.slice(2);
const objects = JSON.parse(fs.readFileSync(objFile)), gmap = JSON.parse(fs.readFileSync(mapFile));
const cache = {}, out = {};
const load = c => { if (!(c in cache)) { try { cache[c] = loadScene(modRoot, c, IDENT, {}).tris.flatMap(t => t.v); } catch (e) { cache[c] = []; } } return cache[c]; };
for (const o of objects) {
  const l = gmap[o.guid];
  if (!o.pos || !l || !l.length) continue;
  const T = { p: o.pos, q: o.q || [0, Math.sin(-o.dir / 2), 0, Math.cos(-o.dir / 2)], s: o.scale || [1, 1, 1] };
  let y = -1e9;
  for (const v of load(l[Math.min(o.var || 0, l.length - 1)])) y = Math.max(y, apply(T, v)[1]);
  if (y > -1e8) out[o.id] = +y.toFixed(2);
}
fs.writeFileSync(outFile, JSON.stringify(out));
console.log('tops of', Object.keys(out).length, 'objects');
