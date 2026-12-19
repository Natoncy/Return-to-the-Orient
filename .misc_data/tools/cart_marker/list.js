// Lists every building that handles goods and ships its model with this repo -> buildings.json
// usage: node list.js <patched assets.xml>   (mod_audit/out/xt/S3.xml)
// Goods building = FactoryBase with inputs or outputs (BaseAssetGUID chain resolved), plus warehouses and Kontors,
// whose carts start at the same marker. Deduplicated by cfg.
const fs = require('fs'), path = require('path'), readline = require('readline');
const MOD = path.resolve(__dirname, '../../..');
const SRC = process.argv[2];
const roots = require('./lib.js').dataRoots().map(r => path.relative(MOD, r).split(path.sep).join('/'));
const findLocal = rel => { for (const r of roots) { const p = path.join(MOD, r, rel); if (fs.existsSync(p)) return (r ? r + '/' : '') + rel; } return null; };
const LOGISTIC = /^(Warehouse|HarborWarehouse7)$/;
(async () => {
  const rl = readline.createInterface({ input: fs.createReadStream(SRC, 'utf8'), crlfDelay: Infinity });
  const A = {}; let cur = null, depth = 0;
  for await (const line of rl) {
    const t = line.trim();
    if (t === '<Asset>') { depth++; if (depth === 1) cur = []; else if (cur) cur.push(t); continue; }
    if (t === '</Asset>') {
      depth--;
      if (depth === 0 && cur) { const b = cur.join('\n'); const g = (b.match(/<Standard>[\s\S]*?<GUID>(\d+)<\/GUID>/) || [])[1]; if (g && /FactoryBase|BaseAssetGUID|<Filename>/.test(b)) A[g] = b; cur = null; }
      else if (cur) cur.push(t);
      continue;
    }
    if (cur) cur.push(t);
  }
  const sect = (b, tag) => { const m = b.match(new RegExp(`<${tag}>([\\s\\S]*?)</${tag}>`)); return m ? m[1] : new RegExp(`<${tag}\\s*/>`).test(b) ? '' : null; };
  const get = (g, fn, d = 0) => { const b = A[g]; if (!b || d > 8) return null; const v = fn(b); if (v !== null && v !== undefined) return v; const base = (b.match(/<BaseAssetGUID>(\d+)<\/BaseAssetGUID>/) || [])[1]; return base ? get(base, fn, d + 1) : null; };
  const en = {};
  for (const m of fs.readFileSync(path.join(MOD, 'data/config/gui/texts_english.xml'), 'utf8').matchAll(/<GUID>(\d+)<\/GUID>\s*(?:<!--[\s\S]*?-->\s*)?<Text>([^<]*)<\/Text>/g)) en[m[1]] = m[2];
  const byCfg = {};
  for (const g of Object.keys(A)) {
    const b = A[g];
    const template = get(g, x => (x.match(/<Template>([^<]*)<\/Template>/) || [])[1] || null) || '';
    const fb = get(g, x => sect(x, 'FactoryBase'));
    const prod = t => fb ? [...(sect(fb, t) || '').matchAll(/<Product>(\d+)<\/Product>/g)].map(m => m[1]) : [];
    const ins = prod('FactoryInputs'), outs = prod('FactoryOutputs');
    if (!(ins.length || outs.length || LOGISTIC.test(template))) continue;
    const cfgs = get(g, x => { const o = sect(x, 'Object'); if (o === null) return null; const f = [...o.matchAll(/<Filename>([^<]*\.cfg)<\/Filename>/gi)].map(m => m[1].replace(/\\/g, '/').toLowerCase()); return f.length ? f : null; }) || [];
    const terrain = get(g, x => (x.match(/<TerrainType>([^<]*)<\/TerrainType>/) || [])[1] || null) || '';
    const name = (b.match(/<Name>([^<]*)<\/Name>/) || [])[1] || '';
    if (/^Third_party/i.test(name)) continue; // NPC harbours send no carts
    for (const c of new Set(cfgs)) {
      const local = findLocal(c);
      if (!local || !fs.existsSync(path.join(MOD, local.replace(/\.cfg$/, '.ifo')))) continue;
      const e = byCfg[local] || (byCfg[local] = { cfg: local, root: local.slice(0, local.indexOf('data/')).replace(/\/$/, ''), template, terrain, assets: [] });
      e.assets.push({ guid: g, name, text: en[g] || '', ins: ins.length, outs: outs.length });
    }
  }
  const out = Object.values(byCfg).sort((a, b) => a.template.localeCompare(b.template) || a.cfg.localeCompare(b.cfg));
  fs.writeFileSync(path.join(__dirname, 'buildings.json'), JSON.stringify(out, null, 1));
  const tc = {}; for (const o of out) tc[o.template] = (tc[o.template] || 0) + 1;
  console.log(out.length, 'cfgs', tc);
})();
