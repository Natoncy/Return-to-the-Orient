// node survey.js <modRoot> <cacheDir> [pathFilter]  -> glow patches per cfg (area in tile², largest first)
const fs = require('fs'), path = require('path');
const { analyse } = require('./lib.js');
const [modRoot, cache, filt] = process.argv.slice(2);
const files = [];
(function walk(d) { for (const e of fs.readdirSync(path.join(modRoot, d), { withFileTypes: true })) { const r = d + '/' + e.name; if (e.isDirectory()) walk(r); else if (/\.cfg$/i.test(e.name) && (!filt || new RegExp(filt).test(r))) files.push(r); } })('data/graphics');
const out = [];
for (const f of files) {
  const full = path.join(modRoot, f); if (!/<NIGHT_GLOW_ENABLED>1/.test(fs.readFileSync(full, 'latin1'))) continue;
  let a; try { a = analyse(modRoot, full, cache); } catch (e) { console.error('ERR', f, e.message); continue; }
  out.push({ f, size: a.hi.map((v, k) => +(v - a.lo[k]).toFixed(2)), lights: a.lights.length, patches: a.patches.map(p => ({ a: +p.area.toFixed(4), c: p.c.map(v => +v.toFixed(2)), n: p.n.map(v => +v.toFixed(2)), all: +p.all.toFixed(2), h: +p.h.toFixed(2), w: +p.wdt.toFixed(2) })) });
}
fs.writeFileSync(path.join(cache, 'survey.json'), JSON.stringify(out));
for (const o of out) console.log(`${o.f.replace('data/graphics/', '')}  size ${o.size} lights ${o.lights} patches ${o.patches.length} top: ${o.patches.slice(0, 6).map(p => p.a.toFixed(3) + (p.all < .5 ? '*' : '')).join(' ')}`);
