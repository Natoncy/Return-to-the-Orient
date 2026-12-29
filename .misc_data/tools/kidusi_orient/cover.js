// HISTORY: made cover.json once, from the cover asset 1404008263 that no longer exists. Kept to show where the numbers come from.
// Raise-the-pit helper: node cover.js <modRoot> <cover.cfg (preview stand-in)> <objects.json> <guidmap.json> <out.json> <extraRoot>
// Writes { cover: {"ix,iz": y} } = surface of the excavation cover at every height-map vertex (0.5 units) and
// { box: {id: [x0,y0,z0,x1,y1,z1]} } = world box of every placed object (meshes only).
const fs = require('fs'), path = require('path');
const { loadScene, apply, IDENT } = require(path.join(__dirname, '..', 'ornament_icons', 'scene.js'));
const [modRoot, coverCfg, objFile, mapFile, outFile, extra] = process.argv.slice(2);
const objects = JSON.parse(fs.readFileSync(objFile)), gmap = JSON.parse(fs.readFileSync(mapFile));
const cache = {};
const load = c => cache[c] !== undefined ? cache[c] : (cache[c] = (() => { try { return loadScene(modRoot, c, IDENT, { extraRoots: [extra] }); } catch (e) { return null; } })());
const TT = o => ({ p: o.pos, q: o.q || [0, Math.sin(-o.dir / 2), 0, Math.cos(-o.dir / 2)], s: o.scale || [1, 1, 1] });
const cover = {}, box = {};
for (const o of objects) {
  if (!o.pos) continue;
  const isCover = o.guid === 1404008263;
  const l = gmap[o.guid]; if (!l && !isCover) continue;
  const sc = load(isCover ? coverCfg : l[Math.min(o.var || 0, l.length - 1)]); if (!sc) continue;
  const T = TT(o), b = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9];
  for (const t of sc.tris) {
    const v = t.v.map(p => apply(T, p));
    for (const p of v) for (let k = 0; k < 3; k++) { b[k] = Math.min(b[k], p[k]); b[k + 3] = Math.max(b[k + 3], p[k]); }
    if (!isCover || !/dirtplane/i.test(String(t.src || ''))) continue;
    const xs = v.map(p => p[0] * 2), zs = v.map(p => p[2] * 2);
    const d = (zs[1] - zs[2]) * (xs[0] - xs[2]) + (xs[2] - xs[1]) * (zs[0] - zs[2]); if (Math.abs(d) < 1e-9) continue;
    for (let i = Math.ceil(Math.min(...xs)); i <= Math.max(...xs); i++) for (let j = Math.ceil(Math.min(...zs)); j <= Math.max(...zs); j++) {
      const a = ((zs[1] - zs[2]) * (i - xs[2]) + (xs[2] - xs[1]) * (j - zs[2])) / d, c = ((zs[2] - zs[0]) * (i - xs[2]) + (xs[0] - xs[2]) * (j - zs[2])) / d;
      if (a < -1e-6 || c < -1e-6 || a + c > 1 + 1e-6) continue;
      const y = a * v[0][1] + c * v[1][1] + (1 - a - c) * v[2][1], k = i + ',' + j;
      if (!(k in cover) || cover[k] < y) cover[k] = y;
    }
  }
  if (b[0] < 1e8) box[o.id] = b.map(x => +x.toFixed(2));
}
fs.writeFileSync(outFile, JSON.stringify({ cover, box }));
console.log('cover vertices', Object.keys(cover).length, 'boxes', Object.keys(box).length);
