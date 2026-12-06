// GUID checks the other scripts do not cover.
//  1. definitions: every <Asset> in source (GUID anywhere inside <Standard>), doubled GUIDs, our GUIDs outside 1404xxxxxx / 1400201xxx,
//     our definitions that hit a vanilla GUID, assets without a GUID
//  2. ModOp targets: GUID="a,b" attributes and [Tag='123'] predicates in Path/Content/Condition (incl. conditional ModOps the loader skips)
//  3. GUID-like numbers in texts, infotips and lua: AssetData(123), 1404xxxxxx anywhere
//  4. .fc GuidVariationList (binary CDATA int32 list)
// usage: node guidextra.js <out dir>   (needs xt/S3.xml)
const fs = require('fs'), path = require('path');
const SCR = process.argv[2];
const R = 'C:/Users/maxim/Documents/Anno 1800/mods/[Addon] Return to the Orient';
const VAN = 'D:/anno_data/1800/data/config/export/main/asset/assets.xml';
const VTXT = 'D:/anno_data/1800/data/config/gui/texts_english.xml';
const strip = t => t.replace(/<!--[\s\S]*?-->/g, m => m.replace(/[^\n]/g, ' '));
const rel = f => path.relative(R, f).split(path.sep).join('/');
const lineOf = (t, i) => t.slice(0, i).split('\n').length;
const ours = r => /^(data|Natoncy_[^/]+|shared_\w+\/(Natoncy|Intetsch)_[^/]+)\//.test(r);

const defsIn = txt => {
  const s = new Set();
  for (const m of txt.matchAll(/<Standard>([\s\S]*?)<\/Standard>/g)) { const g = /<GUID>(\d+)<\/GUID>/.exec(m[1]); if (g) s.add(g[1]); }
  for (const m of txt.matchAll(/<Group>\s*<GUID>(\d+)<\/GUID>/g)) s.add(m[1]);
  return s;
};
const VA = defsIn(fs.readFileSync(VAN, 'utf8'));
const S3 = defsIn(fs.readFileSync(path.join(SCR, 'xt/S3.xml'), 'utf8'));
const VT = new Set(); for (const m of fs.readFileSync(VTXT, 'utf8').matchAll(/<GUID>(\d+)<\/GUID>/g)) VT.add(m[1]);

const files = [];
(function w(d) { for (const e of fs.readdirSync(d, { withFileTypes: true })) { if (e.name.startsWith('.') || e.name.startsWith('-')) continue; const p = path.join(d, e.name); if (e.isDirectory()) w(p); else if (/\.(xml|lua|fc)$/i.test(e.name) && !/[\\/]data[\\/]sound[\\/]/i.test(p)) files.push(p); } })(R);

// ---- 1. definitions
const defs = new Map(), MT = new Set(), noGuid = [];
const cache = new Map();
for (const f of files) {
  if (/\.fc$/i.test(f)) continue;
  const t = strip(fs.readFileSync(f, 'utf8')); cache.set(f, t);
  if (/texts_\w+\.xml$/i.test(f)) { for (const m of t.matchAll(/<Text>\s*<GUID>(\d+)<\/GUID>/g)) MT.add(m[1]); continue; }
  if (/\.lua$/i.test(f)) continue;
  const re = /<(\/?)Asset>/g; let depth = 0, st = -1, m;
  while ((m = re.exec(t))) {
    if (!m[1]) { if (depth++ === 0) st = m.index; } else if (--depth === 0) {
      const b = t.slice(st, re.lastIndex);
      if (!/<Values>/.test(b)) continue;                       // <Asset>123</Asset> list items
      const std = (/<Standard>([\s\S]*?)<\/Standard>/.exec(b) || [])[1];
      const g = std && (/<GUID>(\d+)<\/GUID>/.exec(std) || [])[1];
      if (!g) { noGuid.push(`${rel(f)}:${lineOf(t, st)}`); continue; }
      // the ModOp this asset sits in
      const mo = t.lastIndexOf('<ModOp', st); const tag = mo >= 0 ? t.slice(mo, t.indexOf('>', mo) + 1) : '';
      if (!defs.has(g)) defs.set(g, []);
      defs.get(g).push({ at: `${rel(f)}:${lineOf(t, st)}`, ours: ours(rel(f)), type: (/Type\s*=\s*["'](\w+)/.exec(tag) || [])[1] || '', cond: (/Condition\s*=\s*"([^"]*)"/.exec(tag) || [])[1] || '' });
    }
  }
  for (const m of t.matchAll(/<Group>\s*<GUID>(\d+)<\/GUID>/g)) { if (!defs.has(m[1])) defs.set(m[1], []); }
}
const known = g => S3.has(g) || defs.has(g) || VT.has(g) || MT.has(g) || VA.has(g);
const out = [];
const dup = [...defs].filter(([g, l]) => l.length > 1);
out.push(`source asset definitions: ${[...defs].filter(([g, l]) => l.length).length} (ours ${[...defs].filter(([g, l]) => l.some(d => d.ours)).length})`);
out.push(`\n## GUIDs defined more than once in source: ${dup.length}`, ...dup.map(([g, l]) => `   ${g}: ${l.map(d => d.at + (d.cond ? ` [${d.cond}]` : '')).join(' | ')}`));
const vanHit = [...defs].filter(([g, l]) => VA.has(g) && l.length);
out.push(`\n## source assets that carry a vanilla GUID (fine only for replace ModOps): ${vanHit.length}`, ...vanHit.map(([g, l]) => `   ${g}: ${l.map(d => `${d.at} Type=${d.type}`).join(' | ')}`));
const range = [...defs].filter(([g, l]) => l.some(d => d.ours) && !VA.has(g) && !/^(1404\d{6}|1400201\d{3})$/.test(g));
out.push(`\n## our assets outside 1404xxxxxx (Natoncy) / 1400201xxx (Intetsch): ${range.length}`, ...range.map(([g, l]) => `   ${g}: ${l[0].at}`));
out.push(`\n## <Asset> blocks with Values but no Standard/GUID: ${noGuid.length}`, ...noGuid.map(x => '   ' + x));
const condOnly = [...defs].filter(([g, l]) => l.length && !S3.has(g));
out.push(`\n## defined in source but not in the patched result (conditional, test submod or not loaded): ${condOnly.length}`);
const byWhy = new Map(); for (const [g, l] of condOnly) { const k = l[0].cond || ('(no Condition) ' + l[0].at.replace(/\/data\/.*/, '')); if (!byWhy.has(k)) byWhy.set(k, []); byWhy.get(k).push(g); }
for (const [k, l] of byWhy) out.push(`   ${k}: ${l.length}: ${l.slice(0, 12).join(' ')}${l.length > 12 ? ' …' : ''}`);

// ---- 2. ModOp targets
const badT = new Map();
for (const [f, t] of cache) {
  const r = rel(f); if (!ours(r) || !/\.xml$/i.test(f) || /texts_\w+\.xml$/i.test(f)) continue;
  for (const m of t.matchAll(/<(ModOp|Group|Include)\b[^>]*>/g)) {
    const tag = m[0]; const cond = (/Condition\s*=\s*"([^"]*)"/.exec(tag) || [])[1] || '';
    const nums = [];
    const ga = /\bGUID\s*=\s*["']([\d,\s]+)["']/.exec(tag); if (ga) nums.push(...ga[1].split(',').map(s => s.trim()).filter(Boolean));
    for (const a of tag.matchAll(/\b(?:Path|Content|Condition)\s*=\s*"([^"]*)"/g)) for (const n of a[1].matchAll(/=\s*'(\d{5,})'/g)) nums.push(n[1]);
    for (const n of nums) if (!known(n)) { const k = n; if (!badT.has(k)) badT.set(k, []); badT.get(k).push(`${r}:${lineOf(t, m.index)}${cond ? ` [${cond}]` : ''}`); }
  }
}
out.push(`\n## ModOp GUID="…" / Path predicates naming a GUID that nothing defines: ${badT.size}`);
for (const [g, l] of [...badT].sort()) out.push(`   ${g}: ${l.slice(0, 3).join(' | ')}${l.length > 3 ? ` (+${l.length - 3})` : ''}`);

// ---- 3. texts, infotips, lua
const badX = new Map();
const add = (g, w) => { if (!badX.has(g)) badX.set(g, new Set()); badX.get(g).add(w); };
for (const [f, t] of cache) {
  const r = rel(f); if (!ours(r)) continue;
  for (const m of t.matchAll(/AssetData\(\s*(\d+)\s*\)/g)) if (!known(m[1])) add(m[1], `${r}:${lineOf(t, m.index)} AssetData()`);
  for (const m of t.matchAll(/(?<![\d.])(1404\d{6})(?![\d.])/g)) if (!known(m[1]) && !badT.has(m[1])) add(m[1], `${r}:${lineOf(t, m.index)}`);
  if (/\.lua$/i.test(f)) for (const m of t.matchAll(/(?<![\d.\w])(\d{6,10})(?![\d.\w])/g)) if (!known(m[1])) add(m[1], `${r}:${lineOf(t, m.index)} lua`);
}
out.push(`\n## AssetData(GUID) / 1404xxxxxx numbers anywhere in our xml, texts, infotips, lua that nothing defines: ${badX.size}`);
for (const [g, l] of [...badX].sort()) out.push(`   ${g}: ${[...l].slice(0, 3).join(' | ')}${l.size > 3 ? ` (+${l.size - 3})` : ''}`);

// ---- 4. .fc GuidVariationList
const fcBad = new Map(); let fcN = 0, fcLists = 0; const fcSeen = new Map();
for (const f of files) {
  if (!/\.fc$/i.test(f)) continue; fcN++;
  const b = fs.readFileSync(f); const key = Buffer.from('<GuidVariationList>CDATA[');
  let i = 0;
  while ((i = b.indexOf(key, i)) >= 0) {
    i += key.length; const len = b.readUInt32LE(i); fcLists++;
    if (len % 8 || len > 8192) { if (!fcBad.has('odd list length ' + len)) fcBad.set('odd list length ' + len, []); fcBad.get('odd list length ' + len).push(rel(f)); continue; }
    for (let k = 0; k < len; k += 8) { const v = b.readInt32LE(i + 4 + k); if (v <= 0) continue; /* pairs: GUID, variation */ const g = String(v); fcSeen.set(g, (fcSeen.get(g) || 0) + 1); if (!S3.has(g) && !defs.has(g) && !VA.has(g)) { if (!fcBad.has(g)) fcBad.set(g, []); if (!fcBad.get(g).includes(rel(f))) fcBad.get(g).push(rel(f)); } }
  }
}
out.push(`\n## .fc GuidVariationList entries that are no asset: ${fcBad.size}   (${fcN} .fc files, ${fcLists} lists, ${fcSeen.size} distinct GUIDs, ${[...fcSeen.keys()].filter(g => /^1404/.test(g)).length} of them ours)`);
for (const [g, l] of fcBad) out.push(`   ${g}: ${l.slice(0, 3).join(' | ')}${l.length > 3 ? ` (+${l.length - 3})` : ''}`);
fs.writeFileSync(path.join(SCR, 'guidextra.txt'), out.join('\n'));
console.log(out.join('\n'));
