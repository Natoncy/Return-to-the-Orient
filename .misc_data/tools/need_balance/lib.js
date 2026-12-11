// Shared helpers: asset index over a merged assets.xml + list/economy resolution.
// usage: const L = require('./lib')(pathToMergedAssetsXml[, pathToVanillaTemplatesXml])
const fs = require('fs');
const DEF_COST = ['1010017', '1010196', '1010205', '1010218', '1010207', '1010202']; // money, timber, bricks, steel beams, windows, concrete
module.exports = function (file, templatesFile = 'D:/anno_data/1800/data/config/export/main/asset/templates.xml') {
  const S = fs.readFileSync(file, 'utf8');
  const T = fs.readFileSync(templatesFile, 'utf8');
  // ---- index top-level assets (balanced <Asset> tags; <Asset>123</Asset> references are skipped)
  const A = new Map();
  {
    const re = /<Asset>|<\/Asset>/g; let m; const stack = [];
    while ((m = re.exec(S))) {
      if (m[0] === '<Asset>') stack.push(/^\s*</.test(S.slice(re.lastIndex, re.lastIndex + 40)) ? m.index : -1);
      else {
        const st = stack.pop();
        if (st >= 0 && stack.every(x => x < 0)) {
          const blk = S.slice(st, re.lastIndex);
          const g = (blk.match(/<Standard>\s*<GUID>(\d+)<\/GUID>/) || [])[1];
          if (g) A.set(g, blk);
        }
      }
    }
  }
  const blk = g => A.get(g) || '';
  const name = g => (blk(g).match(/<Standard>\s*<GUID>\d+<\/GUID>\s*<Name>([^<]*)/) || [])[1] || '';
  const tplOwn = g => (blk(g).match(/^<Asset>\s*(?:<BaseAssetGUID>\d+<\/BaseAssetGUID>\s*)?<Template>([^<]*)/) || [])[1];
  const base = g => (blk(g).match(/^<Asset>\s*(?:<Template>[^<]*<\/Template>\s*)?<BaseAssetGUID>(\d+)/) || [])[1];
  const chain = g => { const out = []; for (let d = 0; g && d < 12; d++, g = base(g)) out.push(g); return out; };
  const tpl = g => { for (const x of chain(g)) { const t = tplOwn(x); if (t) return t; } };
  const get = (g, rx) => { for (const x of chain(g)) { const r = blk(x).match(rx); if (r) return r; } return null; };
  const val = (g, tag, def) => { const r = get(g, new RegExp('<' + tag + '>([^<]*)</' + tag + '>')); return r ? r[1] : def; };
  const block = (g, tag) => { const r = get(g, new RegExp('<' + tag + '>([\\s\\S]*?)</' + tag + '>')); return r ? r[1] : null; };
  // ---- depth-aware <Item> split and own-level tag read
  function topItems(s) {
    const out = []; if (!s) return out;
    const re = /<Item>|<\/Item>|<Item\s*\/>/g; let m, d = 0, st = -1;
    while ((m = re.exec(s))) {
      if (m[0] === '<Item>') { if (d === 0) st = re.lastIndex; d++; }
      else if (m[0] === '</Item>') { d--; if (d === 0) out.push(s.slice(st, m.index)); }
      else if (d === 0) out.push('');
    }
    return out;
  }
  const own = (s, t) => (s.replace(/<Item>[\s\S]*<\/Item>/g, '').match(new RegExp('<' + t + '>([^<]*)</' + t + '>')) || [])[1];
  // ---- template default lists
  const tcache = {};
  const tplBlock = n => { if (!(n in tcache)) { const i = T.search(new RegExp('<Template>\\s*<Name>' + n.replace(/[-/\\^$*+?.()|[\]{}]/g, '\\$&') + '</Name>')); tcache[n] = i < 0 ? '' : T.slice(i, T.indexOf('</Template>', i)); } return tcache[n]; };
  // list with InheritedIndex resolution through BaseAssetGUID chain, then template defaults
  function resolveList(g, wrap, keyTag, amtTag = 'Amount', depth = 0) {
    const b = A.get(g); if (!b || depth > 12) return [];
    const rx = new RegExp('<' + wrap + '>([\\s\\S]*?)</' + wrap + '>');
    const m = b.match(rx); const bs = base(g);
    let parent;
    if (bs) parent = resolveList(bs, wrap, keyTag, amtTag, depth + 1);
    else { const tm = tplBlock(tpl(g) || '').match(rx); parent = tm ? topItems(tm[1]).map(it => ({ k: own(it, keyTag), a: +(own(it, amtTag) || 0) })) : []; }
    if (!m) return parent;
    return topItems(m[1]).map((it, i) => {
      const ii = (it.match(/<InheritedIndex>(\d+)/) || [])[1];
      const f = ii != null ? parent[+ii] || {} : {};
      const k = own(it, keyTag), a = own(it, amtTag);
      const o = { k: k ?? f.k ?? (wrap === 'Costs' ? DEF_COST[ii != null ? +ii : i] : undefined), a: a != null ? +a : (f.a ?? 0) };
      const ia = own(it, 'InactiveAmount'); if (ia != null) o.inactive = +ia;
      return o;
    });
  }
  const costs = g => resolveList(g, 'Costs', 'Ingredient').filter(x => x.k && x.a);
  const maint = g => resolveList(g, 'Maintenances', 'Product').filter(x => x.k && x.a);
  const listIn = (g, outer, keyTag) => { // e.g. UpgradeCost / AddFloorCost: <outer><Item>..</Item></outer>, no InheritedIndex handling needed beyond DEF
    const s = block(g, outer); if (s == null) return null;
    return topItems(s).map((it, i) => { const ii = (it.match(/<InheritedIndex>(\d+)/) || [])[1]; return { k: own(it, keyTag) ?? DEF_COST[ii != null ? +ii : i], a: +(own(it, 'Amount') || 0) }; }).filter(x => x.k && x.a);
  };
  function factory(g) {
    const getF = tag => { for (const x of chain(g)) { const r = blk(x).match(new RegExp('<FactoryBase>[\\s\\S]*?<' + tag + '>([\\s\\S]*?)</' + tag + '>[\\s\\S]*?</FactoryBase>')); if (r) return r[1]; } return null; };
    if (!chain(g).some(x => /<FactoryBase>/.test(blk(x)))) return null;
    const io = s => topItems(s).map(it => ({ p: own(it, 'Product'), a: +(own(it, 'Amount') || 1), store: +(own(it, 'StorageAmount') || 0) })).filter(x => x.p);
    return { ins: io(getF('FactoryInputs')), outs: io(getF('FactoryOutputs')), cyc: +(getF('CycleTime') || 30) };
  }
  return { S, A, blk, name, tpl, tplOwn, base, chain, get, val, block, topItems, own, resolveList, costs, maint, listIn, factory, DEF_COST };
};
