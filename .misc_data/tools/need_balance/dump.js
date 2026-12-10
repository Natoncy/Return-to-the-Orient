// node dump.js <merged assets.xml> <out data.json>
// One pass over the merged assets: population levels + needs, residences, producers, public services.
const fs = require('fs');
const L = require('./lib')(process.argv[2]);
const { A } = L;
const names = {};
const nm = g => { if (g && !(g in names)) names[g] = L.name(g); return g; };
const cl = list => list.map(x => ({ k: nm(x.k), a: x.a, ...(x.inactive != null ? { inactive: x.inactive } : {}) }));

// ---- population levels
const pops = [];
for (const [g] of A) {
  if (L.tpl(g) !== 'PopulationLevel7') continue;
  const inputs = L.topItems(L.block(g, 'PopulationInputs')).map(it => {
    const o = t => L.own(it, t);
    return { product: nm(o('Product') || ''), amount: +(o('Amount') || 0), supply: +(o('SupplyWeight') || 0), money: +(o('MoneyValue') || 0),
      happy: +(o('HappinessValue') || 0), full: +(o('FullWeightPopulationCount') || 0), none: +(o('NoWeightPopulationCount') || 0),
      bonus: /<IsBonusNeed>1/.test(it), excl: /<ExcludePopulationFromMoneyAndConsumptionCalculation>1/.test(it), floor: +(o('RequiredFloorLevel') || 0),
      research: +(o('ResearchValue') || 0),
      req: [...it.matchAll(/<RequiredBuilding>(\d+)/g)].map(x => nm(x[1])),
      agu: [...it.matchAll(/<Population>(\d+)<\/Population>\s*<MinPopulationAmount>(\d+)/g)].map(x => nm(x[1]) + ':' + x[2]) };
  }).filter(i => i.product);
  const res = L.val(g, 'DefaultResidence');
  pops.push({ g: nm(g), res: nm(res), resMax: +L.val(res, 'ResidentMax', 0), inputs,
    outputs: L.topItems(L.block(g, 'PopulationOutputs')).map(it => ({ p: nm(L.own(it, 'Product')), a: +(L.own(it, 'Amount') || 0) })) });
}
// ---- residences
const residences = [];
for (const [g, b] of A) {
  const t = L.tpl(g) || ''; if (!/^Residence/.test(t) || !/<Residence7>/.test(L.chain(g).map(L.blk).join(''))) continue;
  residences.push({ g: nm(g), tpl: t, region: L.val(g, 'AssociatedRegions', ''), pop: nm(L.val(g, 'PopulationLevel7', '')), resMax: +L.val(g, 'ResidentMax', 0),
    reqUpgrade: +L.val(g, 'ResidentsRequiredForUpgrade', 0), cost: cl(L.costs(g)), maint: cl(L.maint(g)), upgrade: cl(L.listIn(g, 'UpgradeCost', 'Ingredient') || []),
    next: nm((b.match(/<UpgradeList>[\s\S]*?<NextGUID>(\d+)/) || [])[1] || ''), floorCost: cl(L.listIn(g, 'AddFloorCost', 'Ingredient') || []),
    floorCount: +L.val(g, 'FloorCount', 0), hp: +L.val(g, 'MaximumHitPoints', 0) });
}
// ---- producers and services
const B = {}, P = {};
for (const [g, b] of A) {
  if (!/<FactoryOutputs>|<PublicServiceOutputs>|<BaseAssetGUID>/.test(b)) continue;
  const t = L.tpl(g); if (!t) continue;
  if (/Module$|Field|^Residence|^Item|Ship|Unit|Quest|Trigger|Pool|Product$|^Text|Reward/.test(t)) continue;
  const f = L.factory(g);
  const outs = f ? f.outs : [];
  const ps = L.block(g, 'PublicServiceOutputs');
  const psOut = ps ? L.topItems(ps).map(it => L.own(it, 'Product')).filter(Boolean) : [];
  if (!outs.length && !psOut.length) continue;
  const pub = L.block(g, 'PublicService') || '';
  B[g] = { g: nm(g), tpl: t, region: L.val(g, 'AssociatedRegions', ''), cyc: f ? f.cyc : 0,
    ins: f ? f.ins.map(i => ({ p: nm(i.p), a: i.a, store: i.store })) : [], outs: outs.map(o => ({ p: nm(o.p), a: o.a })), ps: psOut.map(nm),
    cost: cl(L.costs(g)), maint: cl(L.maint(g)),
    radius: +((pub.match(/<FullSatisfactionDistance>([^<]*)/) || [])[1] || 0), radius0: +((pub.match(/<NoSatisfactionDistance>([^<]*)/) || [])[1] || 0),
    locked: /<DefaultLockedState>1/.test(b), needsElectricity: /<Electrifiable>\s*<BoostedByElectricity>|<ElectricityNeeded>1|<MandatoryElectricity>1/.test(b) };
  for (const o of outs) (P[o.p] = P[o.p] || []).push(g);
  for (const o of psOut) (P[o] = P[o] || []).push(g);
}
fs.writeFileSync(process.argv[3], JSON.stringify({ built: new Date().toISOString(), pops, residences, B, P, names }));
console.log('pops', pops.length, 'residences', residences.length, 'buildings', Object.keys(B).length, 'products with producer', Object.keys(P).length);
