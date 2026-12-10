// node stalls.js <S3.xml> : Mall-template service buildings (market stalls, coffee house) with inputs, cycle, upkeep, radius
const L = require('./lib')(process.argv[2]);
for (const [g, b] of L.A) {
  const t = L.tpl(g) || '';
  if (!/^Mall$|RecipeBuilding|BuffFactory/.test(t)) continue;
  const reg = L.val(g, 'AssociatedRegions', '');
  if (!/Mod3/.test(reg) && !/Department|Furniture|Pharmacy|Drug|mall|Mall|Cafe|Restaurant|Bar/i.test(L.name(g))) continue;
  const f = L.factory(g) || { ins: [], outs: [], cyc: 0 };
  const ps = [...(L.block(g, 'PublicServices') || '').matchAll(/<PublicService>(\d+)/g)].map(x => L.name(x[1]));
  console.log(g, L.name(g).slice(0, 44).padEnd(44), ('[' + t + ' ' + reg + ']').padEnd(22), 'cyc', String(f.cyc).padStart(3), 'in', f.ins.map(i => L.name(i.p) + ' x' + i.a).join(', ').padEnd(34),
    '| upkeep', L.maint(g).map(m => L.name(m.k).replace(/ ?[Ww]orkforce ?/, '') + ' ' + m.a).join(' / ').padEnd(26), '| cost', L.costs(g).map(m => L.name(m.k) + ' ' + m.a).join(' / ').padEnd(40),
    '| radius', L.val(g, 'FullSatisfactionDistance', '-') + '/' + L.val(g, 'NoSatisfactionDistance', '-'), 'buffdist', L.val(g, 'ProductionBuffDistance', '-'), '| svc', ps.join(','));
}
