// Chain model over data.json. const M = require('./model')(dataPath[, overridesPath])
// consumption per resident*minute = Amount * 60 / ResidentMax(default residence)
//   (checked against the Anno wiki: 1 fishery = 800 farmers = 800 workers; 1 coffee roaster = 1700 engineers = 1062.5 investors)
// income per resident*minute      = MoneyValue / 100 (low income setting; x1.125 medium, x1.25 high)
const fs = require('fs');
module.exports = function (dataPath, overridesPath) {
  const D = JSON.parse(fs.readFileSync(dataPath, 'utf8'));
  const { B, P, names } = D;
  const n = g => names[g] || g;
  const POP = { '15000000': ['Farmers', 'Moderate'], '15000001': ['Workers', 'Moderate'], '15000002': ['Artisans', 'Moderate'], '15000003': ['Engineers', 'Moderate'], '15000004': ['Investors', 'Moderate'], '118745': ['Scholars', 'Moderate'],
    '15000005': ['Jornaleros', 'Colony01'], '15000006': ['Obreros', 'Colony01'], '5403': ['Artistas', 'Colony01'], '112642': ['Explorers', 'Arctic'], '112643': ['Technicians', 'Arctic'], '114329': ['Shepherds', 'Africa'], '114330': ['Elders', 'Africa'],
    '1404000010': ['Nomads', 'Mod3'], '1404000011': ['Envoys', 'Mod3'], '601379': ['Tourists', 'Moderate'] };
  const WF = { '1010052': 'Farmers', '1010115': 'Workers', '1010116': 'Artisans', '1010117': 'Engineers', '1010128': 'Investors', '1010366': 'Jornaleros', '1010367': 'Obreros', '5406': 'Artistas',
    '112653': 'Explorers', '112654': 'Technicians', '114340': 'Shepherds', '114341': 'Elders', '124478': 'Scholars', '1404000012': 'Nomads', '1404000013': 'Envoys', '132723': 'Tourists' };
  const MONEY = '1010017';
  // ---- overrides (what-if file):
  // { buildings: {guid: {cyc, money, wf:[product, amount], costMoney, cost:{ingredient: amount}}},
  //   needs: {popGuid: {product | "*stalls": {money, amount, happy, supply}}} }
  if (overridesPath) {
    const O = JSON.parse(fs.readFileSync(overridesPath, 'utf8'));
    for (const [g, o] of Object.entries(O.buildings || {})) {
      const b = B[g]; if (!b) throw new Error('override: no building ' + g);
      if (o.cyc != null) b.cyc = o.cyc;
      if (o.money != null) { const m = b.maint.find(x => x.k === MONEY); if (m) m.a = o.money; else b.maint.push({ k: MONEY, a: o.money }); }
      if (o.wf) { b.maint = b.maint.filter(x => x.k === MONEY); if (o.wf[1] > 0) b.maint.push({ k: o.wf[0], a: o.wf[1] }); }
      if (o.costMoney != null) { const c = b.cost.find(x => x.k === MONEY); if (c) c.a = o.costMoney; else b.cost.push({ k: MONEY, a: o.costMoney }); }
      for (const [k, a] of Object.entries(o.cost || {})) { const c = b.cost.find(x => x.k === k); if (c) c.a = a; else b.cost.push({ k, a }); }
    }
    for (const [pg, needs] of Object.entries(O.needs || {})) {
      const p = D.pops.find(x => x.g === pg); if (!p) throw new Error('override: no pop ' + pg);
      for (const [key, o] of Object.entries(needs)) {
        const hits = p.inputs.filter(i => key === '*stalls' ? /^Marketstall/.test(n(i.product)) : i.product === key && !i.bonus);
        if (!hits.length) throw new Error('override: no need ' + key + ' in ' + pg);
        for (const i of hits) for (const f of ['money', 'amount', 'happy', 'supply']) if (o[f] != null) i[f] = o[f];
      }
    }
  }
  // ---- producer choice: same region first, no test/AI/fake/scenario/hacienda variants, lowest GUID
  const BAD = /creative|_AI_|AI only|\bAI\b|pirate|test|deprecated|unused|dummy|fake|infotip|scenario|alternative|eden|tourist info|hacienda|industrialized_pasture|GGJ|CQO_/i;
  const usable = b => !BAD.test(n(b.g)) && !/BuildPermit/.test(b.tpl);
  const FORCE = {};
  function pick(prod, region) {
    const forced = FORCE[prod + '@' + region] || FORCE[prod];
    if (forced) return B[forced];
    const c = (P[prod] || []).map(g => B[g]).filter(b => b && b.outs.some(o => o.p === prod) && usable(b));
    if (!c.length) return null;
    const score = b => (b.region.split(';').includes(region) ? 0 : 10) + (b.tpl === 'Multifactory' ? 1 : 0);
    return c.slice().sort((a, b) => score(a) - score(b) || +a.g - +b.g)[0];
  }
  function supply(prod, rate, region, acc, depth = 0) {
    const b = pick(prod, region);
    if (!b || depth > 8) { acc.missing[n(prod)] = (acc.missing[n(prod)] || 0) + rate; return acc; }
    const per = b.outs.find(o => o.p === prod).a * 60 / b.cyc; // t/min per building
    const cnt = rate / per;
    acc.bld.push({ g: b.g, n: cnt, depth, region: b.region, prod });
    for (const m of b.maint) {
      if (m.k === MONEY) acc.money += cnt * m.a;
      else if (WF[m.k]) acc.wf[WF[m.k]] = (acc.wf[WF[m.k]] || 0) + cnt * m.a;
      else acc.other[n(m.k)] = (acc.other[n(m.k)] || 0) + cnt * m.a;
    }
    for (const c of b.cost) { const k = c.k === MONEY ? 'money' : n(c.k); acc.cost[k] = (acc.cost[k] || 0) + cnt * c.a; }
    // inputs are looked for where the consuming factory stands (cigars: the whole chain is in the New World)
    const here = b.region.split(';').includes(region) || !b.region ? region : b.region.split(';')[0];
    for (const i of b.ins) supply(i.p, cnt * i.a * 60 / b.cyc, here, acc, depth + 1);
    return acc;
  }
  const newAcc = () => ({ bld: [], money: 0, wf: {}, other: {}, cost: {}, missing: {} });
  // ---- rows: one per (population, need)
  const rows = [];
  for (const p of D.pops) {
    const info = POP[p.g]; if (!info) continue;
    for (const i of p.inputs) {
      const region = i.req.includes('1404001113') ? 'Mod3' : info[1]; // the Orient Scholar residence is supplied in the Orient
      const perRes = i.amount * 60 / p.resMax;                       // t/min per resident
      const flat = i.bonus || i.excl;                                // lifestyle needs: flat per house
      const r = { pop: info[0], pg: p.g, resMax: p.resMax, region, prod: i.product, need: n(i.product), kind: i.bonus ? 'B' : i.happy ? 'L' : 'N',
        amount: i.amount, t1k: perRes * 1000, tHouse: i.amount * 60, supply: i.supply, money: i.money, happy: i.happy, full: i.full, none: i.none,
        floor: i.floor, req: i.req, agu: i.agu, excl: i.excl, research: i.research };
      if (i.amount > 0) r.chain = supply(i.product, flat ? i.amount * 60 * 100 : perRes * 1000, region, newAcc()); // flat needs: per 100 houses
      else {
        const b = pick(i.product, region) || (P[i.product] || []).map(g => B[g]).filter(usable).sort((a, c) => (a.region.includes(region) ? 0 : 1) - (c.region.includes(region) ? 0 : 1))[0];
        r.service = b ? b.g : null;
      }
      rows.push(r);
    }
  }
  return { D, B, P, n, POP, WF, MONEY, FORCE, pick, supply, newAcc, rows, usable };
};
