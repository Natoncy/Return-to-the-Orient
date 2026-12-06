// Which of our assets need a localization, and do they have one in all 13 languages?
// An asset "needs" a text when
//   A. its template (resolved through BaseAssetGUID) is localized in vanilla (rate = vanilla assets of that template with a texts entry),
//   B. it is referenced through a tag whose vanilla targets (almost) always have a text (shown in the UI: menus, product lists, ...),
//   C. it carries its own <Text><LocaText> node,
//   D. a text or infotip names it with AssetData(GUID),
//   E. it is no asset at all but a pure text line referenced from a GUID tag (InfoDescription, FluffText, ...).
// Assets with a TextOverride are skipped (their override target is checked instead).
// usage: node locaneed.js <out dir>   (needs xt/S3.xml from chain.sh)
const fs = require('fs'), path = require('path');
const SCR = process.argv[2];
const R = 'C:/Users/maxim/Documents/Anno 1800/mods/[Addon] Return to the Orient';
const VAN = 'D:/anno_data/1800/data/config/export/main/asset/assets.xml';
const VGUI = 'D:/anno_data/1800/data/config/gui';
const LANGS = ['english', 'german', 'french', 'italian', 'spanish', 'polish', 'russian', 'japanese', 'korean', 'chinese', 'taiwanese', 'portuguese', 'brazilian'];
const strip = t => t.replace(/<!--[\s\S]*?-->/g, m => m.replace(/[^\n]/g, ' '));
const rel = f => path.relative(R, f).split(path.sep).join('/');

function assets(txt) {
  const out = []; const re = /<(\/?)Asset>/g; let depth = 0, start = -1, m;
  while ((m = re.exec(txt))) {
    if (!m[1]) { if (depth++ === 0) start = m.index; }
    else if (--depth === 0) {
      const body = txt.slice(start, re.lastIndex);
      const std = (/<Standard>([\s\S]*?)<\/Standard>/.exec(body) || [])[1] || '';
      const g = (/<GUID>(\d+)<\/GUID>/.exec(std) || [])[1];
      if (!g) continue;
      out.push({
        guid: g, name: (/<Name>([^<]*)<\/Name>/.exec(std) || [])[1] || '', body, at: start,
        tpl: (/^<Asset>\s*<Template>([^<]+)<\/Template>/.exec(body) || [])[1] || '',
        base: (/^<Asset>\s*<BaseAssetGUID>(\d+)<\/BaseAssetGUID>/.exec(body) || [])[1] || ''
      });
    }
  }
  return out;
}
const van = assets(fs.readFileSync(VAN, 'utf8'));
const fin = assets(fs.readFileSync(path.join(SCR, 'xt/S3.xml'), 'utf8'));
const V = new Map(van.map(a => [a.guid, a]));
const D = new Map(fin.map(a => [a.guid, a]));

// ---- texts: vanilla + every loaded texts_<lang>.xml in the repo
const lineIds = f => { const s = new Set(); if (fs.existsSync(f)) for (const m of strip(fs.readFileSync(f, 'utf8')).matchAll(/<Text>\s*<GUID>(\d+)<\/GUID>\s*<Text>([\s\S]*?)<\/Text>/g)) if (m[2].trim()) s.add(m[1]); return s; };
const VT = lineIds(path.join(VGUI, 'texts_english.xml'));
const files = [];
(function w(d) { for (const e of fs.readdirSync(d, { withFileTypes: true })) { if (e.name.startsWith('.') || e.name.startsWith('-')) continue; const p = path.join(d, e.name); if (e.isDirectory()) w(p); else if (/\.xml$/i.test(e.name) && !/[\\/]data[\\/]sound[\\/]/i.test(p)) files.push(p); } })(R);
const MT = {}; const textSrc = new Map();
for (const l of LANGS) MT[l] = new Set();
for (const f of files) { const m = /texts_(\w+)\.xml$/i.exec(f); if (!m || !MT[m[1].toLowerCase()]) continue; for (const g of lineIds(f)) { MT[m[1].toLowerCase()].add(g); if (m[1].toLowerCase() === 'english') textSrc.set(g, rel(f)); } }
const hasText = (g, l) => MT[l].has(g) || VT.has(g);

// ---- vanilla statistics
const tplOf = (a, map, seen = new Set()) => { while (a && !a.tpl && a.base && !seen.has(a.base)) { seen.add(a.base); a = map(a.base); } return a ? a.tpl : ''; };
const vmap = g => V.get(g);
const tplStat = new Map();
for (const a of van) { const t = tplOf(a, vmap) || '?'; const s = tplStat.get(t) || { n: 0, t: 0 }; s.n++; if (VT.has(a.guid)) s.t++; tplStat.set(t, s); }
const tagStat = new Map();
for (const a of van) for (const m of a.body.matchAll(/<([A-Za-z_]\w*)>(\d{3,})<\/\1>/g)) {
  if (m[2] === a.guid || !V.has(m[2])) continue;
  const s = tagStat.get(m[1]) || { n: 0, t: 0 }; s.n++; if (VT.has(m[2])) s.t++; tagStat.set(m[1], s);
}
const SHOWN = new Set([...tagStat].filter(([t, s]) => s.n >= 20 && s.t / s.n >= 0.98).map(([t]) => t));
['GUID', 'Asset', 'BaseAssetGUID', 'TextOverride'].forEach(t => SHOWN.delete(t));
fs.writeFileSync(path.join(SCR, 'locatags.txt'), [...tagStat].sort((a, b) => b[1].n - a[1].n).map(([t, s]) => `${t}\t${s.n}\t${(s.t / s.n).toFixed(3)}${SHOWN.has(t) ? '\tSHOWN' : ''}`).join('\n'));

// ---- our source assets (incl. conditional and test submods)
const ours = f => { const r = rel(f); return /^(data|Natoncy_[^/]+|shared_\w+\/(Natoncy|Intetsch)_[^/]+)\//.test(r); };
const src = new Map(); const refs = new Map(); const assetData = new Map();
const addRef = (g, s) => { if (!refs.has(g)) refs.set(g, new Set()); refs.get(g).add(s); };
for (const f of files) {
  if (!ours(f)) continue;
  const t = strip(fs.readFileSync(f, 'utf8'));
  for (const m of t.matchAll(/AssetData\(\s*(\d+)\s*\)\s*(?:Text|Name)\b/g)) { if (!assetData.has(m[1])) assetData.set(m[1], rel(f)); }
  for (const m of t.matchAll(/AssetData\(\s*(\d+)\s*\)/g)) addRef(m[1], 'AssetData()');
  if (/texts_\w+\.xml$/i.test(f)) continue;
  for (const a of assets(t)) {
    a.file = rel(f); a.line = t.slice(0, a.at).split('\n').length;
    const own = a.body;
    a.override = (/<Text>\s*(?:<LocaText>[\s\S]*?<\/LocaText>\s*)?<TextOverride>(\d+)<\/TextOverride>/.exec(own) || /<TextOverride>(\d+)<\/TextOverride>/.exec(own) || [])[1] || '';
    a.loca = /<LocaText>/.test(own);
    if (!src.has(a.guid)) src.set(a.guid, a);
  }
  for (const m of t.matchAll(/<([A-Za-z_]\w*)>(\d{6,})<\/\1>/g)) {
    if (m[1] === 'GUID' && /<Standard>\s*$/.test(t.slice(Math.max(0, m.index - 40), m.index))) continue; // own definition
    addRef(m[2], m[1]);
  }
}
const smap = g => src.get(g) || D.get(g) || V.get(g);

const need = []; // {guid, why[], a}
const isAsset = g => src.has(g) || D.has(g) || V.has(g);
for (const [g, a] of src) {
  if (V.has(g)) continue;                       // vanilla asset replaced/patched as a whole
  const tpl = tplOf(a, smap) || '?';
  const st = tplStat.get(tpl) || { n: 0, t: 0 };
  const rate = st.n ? st.t / st.n : 0;
  const why = [];
  const anyRef = [...(refs.get(g) || [])];
  a.hidden = false; a.weak = false;
  if (st.n >= 3 && rate >= 0.95) why.push(`template ${(rate * 100).toFixed(0)}%`);
  else if (st.n >= 3 && rate >= 0.5) {          // mostly localized: hidden helpers (referenced by nothing) are listed apart
    why.push(`template ${(rate * 100).toFixed(0)}%`);
    if (!anyRef.filter(t => t !== 'AssetData()').length) a.hidden = true;
  } else if (st.n === 0 && a.loca) why.push('mod template, LocaText node');
  const shown = anyRef.filter(t => SHOWN.has(t));
  if (shown.length && !(st.n >= 3 && rate === 0)) why.push('ref <' + shown.join('>,<') + '>');
  if (a.loca && !why.length) { why.push('LocaText node only'); a.weak = true; }
  if (assetData.has(g)) why.push('AssetData() in ' + assetData.get(g));
  a.rtpl = tpl; a.rate = rate; a.why = why;
  if (why.length) need.push(a);
}
const out = [];
const miss = a => LANGS.filter(l => !hasText(a.guid, l));
// 1. needed + missing
const byTpl = new Map(); const hidden = [], weak = [];
let skippedOverride = 0;
for (const a of need) {
  if (a.override) { skippedOverride++; continue; }
  const m = miss(a); if (!m.length) continue;
  if (!a.hidden && !a.weak && !byTpl.has(a.rtpl)) byTpl.set(a.rtpl, []);
  (a.hidden ? hidden : a.weak ? weak : byTpl.get(a.rtpl)).push(`   ${a.guid} ${a.name}  [${a.why.join('; ')}]  missing: ${m.length === 13 ? 'ALL' : m.join(',')}  ${a.file}:${a.line}`);
}
out.push(`our assets: ${src.size}, need a text: ${need.length} (${skippedOverride} use TextOverride)`);
out.push(`\n## assets that need a text and lack one: ${[...byTpl.values()].reduce((s, l) => s + l.length, 0)}`);
for (const [t, l] of [...byTpl].sort((a, b) => b[1].length - a[1].length)) {
  const s = tplStat.get(t) || { n: 0, t: 0 };
  out.push(`# ${t} (vanilla ${s.t}/${s.n} localized): ${l.length}`, ...l);
}
out.push(`\n## no text, mostly-localized template, but referenced by nothing (fake main factories, infotip helpers): ${hidden.length}`, ...hidden);
out.push(`\n## no text, only an empty LocaText node, template rarely localized in vanilla (as the vanilla World's Fair SA pools): ${weak.length}`, ...weak);
// 2. TextOverride targets
out.push('\n## TextOverride targets without a text');
for (const [g, a] of src) if (a.override) { const m = LANGS.filter(l => !hasText(a.override, l)); if (m.length) out.push(`   ${g} ${a.name} -> ${a.override} missing: ${m.length === 13 ? 'ALL' : m.join(',')}${isAsset(a.override) ? '' : ' (no asset either)'}  ${a.file}:${a.line}`); }
// 3. pure text lines referenced from our source
out.push('\n## text-only references (no asset) from our source without a text in every language');
const TXT_TAGS = new Set(fs.readFileSync(path.join(SCR, 'guidtags.txt'), 'utf8').split('\n'));
for (const [g, tags] of refs) {
  if (isAsset(g)) continue;
  if (!MT.english.has(g) && !VT.has(g)) continue;         // undefined everywhere: srccheck reports it
  const m = LANGS.filter(l => !hasText(g, l)); if (m.length) out.push(`   ${g} <${[...tags].join('>,<')}> missing: ${m.join(',')}`);
}
// 4. AssetData() refs
out.push('\n## AssetData(GUID) in our texts/infotips pointing at nothing or at an asset without a text');
for (const [g, f] of assetData) {
  if (!isAsset(g)) { out.push(`   ${g} not an asset  (${f})`); continue; }
  const a = src.get(g); if (a && a.override) continue;
  const m = LANGS.filter(l => !hasText(g, l)); if (m.length) out.push(`   ${g} ${(smap(g) || {}).name} missing: ${m.length === 13 ? 'ALL' : m.join(',')}  (${f})`);
}
// 5. overview per template
out.push('\n## our templates: vanilla rate | ours with text / total (english)');
const ov = new Map();
for (const [g, a] of src) { if (V.has(g)) continue; const t = a.rtpl || '?'; const o = ov.get(t) || { n: 0, t: 0, ovr: 0, ex: [] }; o.n++; if (a.override) o.ovr++; else if (hasText(g, 'english')) o.t++; else if (o.ex.length < 6) o.ex.push(g); ov.set(t, o); }
for (const [t, o] of [...ov].sort((a, b) => ((tplStat.get(b[0]) || { n: 1, t: 0 }).t / (tplStat.get(b[0]) || { n: 1 }).n) - ((tplStat.get(a[0]) || { n: 1, t: 0 }).t / (tplStat.get(a[0]) || { n: 1 }).n))) {
  const s = tplStat.get(t) || { n: 0, t: 0 };
  out.push(`${(s.n ? s.t / s.n * 100 : 0).toFixed(0).padStart(3)}% (${s.t}/${s.n})  ${t}: ${o.t}/${o.n}${o.ovr ? ` (+${o.ovr} override)` : ''}${o.t + o.ovr < o.n ? '   without: ' + o.ex.join(' ') + (o.n - o.t - o.ovr > o.ex.length ? ' …' : '') : ''}`);
}
fs.writeFileSync(path.join(SCR, 'locaneed.txt'), out.join('\n'));
console.log(out.join('\n'));
