// node build.js <modRoot> <cacheDir> [--apply] [--only <regex>]
// Night-only point lights (vanilla light props as FILE entries) in front of the larger glow-mask windows.
const fs = require('fs'), path = require('path');
const { analyse, blocked } = require('./lib.js');
const args = process.argv.slice(2), modRoot = args[0], cache = args[1];
const APPLY = args.includes('--apply'), only = args.includes('--only') ? new RegExp(args[args.indexOf('--only') + 1]) : null;

const MIN_AREA = 0.03;        // tile², "larger window"
const HOUSE_MIN = 0.012;      // residences always get their biggest window if nothing reaches MIN_AREA
const BRIGHT_AREA = 0.15;     // from here on the brighter prop
const SPACING = 1.3;          // between two lights (= range of street_lamp_01)
const NEAR_EXISTING = 1.0;    // a window this close to a light the cfg already has is left alone
const TILES_PER_LIGHT = 4.5, MAX_LIGHTS = 10;
const PROP = { normal: 'data/graphics/props/lights/street_lamp_01.cfg', bright: 'data/graphics/props/lights/street_lamp_01_bright.cfg' };
const PROP_Y = 0.470082;      // the light sits this high inside both props
const SCOPE = /^data\/graphics\/(buildings|1404_import)\//;
const SKIP = /scholar_residences\//; // vanilla per-instance channel masks, lights already on the estates
const HOUSE = /\/residence\/|nomad_house/;
const NAME = 'window_light_';

const files = [];
(function walk(d) { for (const e of fs.readdirSync(path.join(modRoot, d), { withFileTypes: true })) { const r = d + '/' + e.name; if (e.isDirectory()) walk(r); else if (/\.cfg$/i.test(e.name)) files.push(r); } })('data/graphics');
// cfgs that a ui cfg (world map) pulls in keep their hands off
const uiRefs = new Set();
for (const f of files) if (/^data\/graphics\/ui\//.test(f)) for (const m of fs.readFileSync(path.join(modRoot, f), 'latin1').matchAll(/<FileName>([^<]+\.cfg)<\/FileName>/gi)) uiRefs.add(m[1].replace(/\\/g, '/').toLowerCase());

// remove FILE configs named window_light_* (ours, from an earlier run)
function strip(t) {
  const re = /[ \t]*<Config>\s*<ConfigType>FILE<\/ConfigType>/g; let m, out = '', last = 0;
  while ((m = re.exec(t))) {
    let depth = 0, end = -1; const tag = /<Config>|<\/Config>/g; tag.lastIndex = m.index; let k;
    while ((k = tag.exec(t))) { depth += k[0] === '<Config>' ? 1 : -1; if (!depth) { end = tag.lastIndex; break; } }
    if (end < 0) break;
    if (new RegExp('<Name>' + NAME).test(t.slice(m.index, end))) { const nl = t.slice(end).match(/^[ \t]*\r?\n/); out += t.slice(last, m.index); last = end + (nl ? nl[0].length : 0); }
    re.lastIndex = end;
  }
  return out + t.slice(last);
}
const f6 = v => v.toFixed(6);
function fileBlock(l, i, adapt, nl, ind) {
  const L = [
    '<Config>', '\t<ConfigType>FILE</ConfigType>', '\t<Transformer>', '\t\t<Config>', '\t\t\t<ConfigType>ORIENTATION_TRANSFORM</ConfigType>', '\t\t\t<Conditions>0</Conditions>',
    `\t\t\t<Position.x>${f6(l.p[0])}</Position.x>`, `\t\t\t<Position.y>${f6(l.p[1] - PROP_Y)}</Position.y>`, `\t\t\t<Position.z>${f6(l.p[2])}</Position.z>`,
    '\t\t\t<Rotation.x>0.000000</Rotation.x>', '\t\t\t<Rotation.y>0.000000</Rotation.y>', '\t\t\t<Rotation.z>0.000000</Rotation.z>', '\t\t\t<Rotation.w>1.000000</Rotation.w>', '\t\t\t<Scale>1.000000</Scale>',
    '\t\t</Config>', '\t</Transformer>', `\t<Name>${NAME}${String(i + 1).padStart(2, '0')}</Name>`, `\t<FileName>${PROP[l.kind]}</FileName>`, `\t<AdaptTerrainHeight>${adapt}</AdaptTerrainHeight>`, '</Config>'];
  return L.map(s => ind + s).join(nl) + nl;
}
function insert(t, blocks, nl) {
  const open = t.match(/<Files\s*\/>|<Files>\s*<\/Files>/);
  if (open) return t.slice(0, open.index) + '<Files>' + nl + blocks + '\t</Files>' + t.slice(open.index + open[0].length);
  const close = t.lastIndexOf('</Files>');
  if (close >= 0) { const ls = t.lastIndexOf('\n', close) + 1; const own = /^[ \t]*$/.test(t.slice(ls, close)), head = own ? ls : close; return t.slice(0, head).replace(/(\r?\n)(?:[ \t]*\r?\n)+$/, '$1') + (own ? '' : nl) + blocks + t.slice(head); }
  const at = t.search(/[ \t]*<Models>/); const pos = at >= 0 ? at : t.lastIndexOf('</Config>');
  return t.slice(0, pos) + '\t<Files>' + nl + blocks + '\t</Files>' + nl + t.slice(pos);
}

const report = []; let total = 0, changed = 0;
for (const f of files) {
  if (!SCOPE.test(f) || SKIP.test(f) || (only && !only.test(f))) continue;
  const full = path.join(modRoot, f); const orig = fs.readFileSync(full, 'latin1');
  if (!/<NIGHT_GLOW_ENABLED>\s*1/.test(orig)) continue;
  if (uiRefs.has(f.toLowerCase())) { report.push({ f, note: 'skipped: used by a ui cfg' }); continue; }
  const text = strip(orig);
  const tmp = path.join(cache, 'stripped.cfg'); fs.writeFileSync(tmp, text, 'latin1');
  let a; try { a = analyse(modRoot, tmp, cache); } catch (e) { report.push({ f, note: 'error ' + e.message }); continue; }
  const ok = p => p.all >= 0.5 && Math.abs(p.n[1]) < 0.6;
  let cand = a.patches.filter(p => ok(p) && p.area >= MIN_AREA);
  if (!cand.length && HOUSE.test(f)) cand = a.patches.filter(p => ok(p) && p.area >= HOUSE_MIN).slice(0, 1);
  const cap = Math.max(1, Math.min(MAX_LIGHTS, Math.round((a.hi[0] - a.lo[0]) * (a.hi[2] - a.lo[2]) / TILES_PER_LIGHT)));
  const dist = (p, q) => Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]);
  const picked = []; let nearExisting = 0, hidden = 0;
  for (const p of cand) {
    if (picked.length >= cap) break;
    if (a.lights.some(l => dist(l.p, p.c) < NEAR_EXISTING)) { nearExisting++; continue; }
    const h = Math.hypot(p.n[0], p.n[2]), n = [p.n[0] / h, 0, p.n[2] / h];
    const base = [p.c[0], p.c[1] - 0.1 * p.h, p.c[2]], from = base.map((v, k) => v + n[k] * 0.02);
    let pos = null;
    for (const d of [Math.min(0.3, 0.1 + 0.25 * Math.sqrt(p.area)), 0.07]) { const q = base.map((v, k) => v + n[k] * d); if (!blocked(a.tris, from, q)) { pos = q; break; } }
    if (!pos) { hidden++; continue; }
    if (picked.some(l => dist(l.p, pos) < SPACING)) continue;
    picked.push({ p: pos, kind: p.area >= BRIGHT_AREA ? 'bright' : 'normal', area: p.area, win: p.c });
  }
  const adapt = /<ADJUST_TO_TERRAIN_HEIGHT>\s*1/.test(text) ? 1 : 0;
  const nl = /\r\n/.test(orig) ? '\r\n' : '\n';
  let next = text;
  if (picked.length) next = insert(text, picked.map((l, i) => fileBlock(l, i, adapt, nl, '\t\t')).join(''), nl);
  report.push({ f, candidates: cand.length, cap, existing: a.lights.length, nearExisting, hidden, lights: picked.map(l => ({ kind: l.kind, area: +l.area.toFixed(3), p: l.p.map(v => +v.toFixed(2)) })) });
  total += picked.length;
  if (next !== orig) { changed++; if (APPLY) fs.writeFileSync(full, next, 'latin1'); }
}
fs.writeFileSync(path.join(cache, 'report.json'), JSON.stringify(report, null, 1));
for (const r of report) if (r.note || r.lights.length || r.candidates) console.log(`${r.f.replace('data/graphics/', '')}: ${r.note || `${r.lights.length} lights (${r.lights.filter(l => l.kind === 'bright').length} bright) of ${r.candidates} windows, cap ${r.cap}${r.nearExisting ? ', ' + r.nearExisting + ' already lit' : ''}${r.hidden ? ', ' + r.hidden + ' blocked' : ''}`}`);
console.log(`\n${total} lights in ${report.filter(r => r.lights && r.lights.length).length} cfgs; ${changed} files ${APPLY ? 'written' : 'would change (dry run)'}`);
