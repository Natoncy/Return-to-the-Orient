// node totals.js <data.json> [overrides.json] : per-tier totals per 1000 residents (regular needs only, no lifestyle needs)
const M = require('./model')(process.argv[2], process.argv[3]);
const R = M.rows.filter(r => r.kind !== 'B');
const has = (r, g) => r.req.includes(g);
const variants = [
  ['Farmers', 'Farmers', r => true],
  ['Workers', 'Workers', r => true],
  ['Artisans', 'Artisans', r => !/hummus/.test(r.need)],
  ['Engineers', 'Engineers', r => !r.floor && !/astrolabes/.test(r.need)],
  ['Investors', 'Investors', r => !r.floor && !/lokum|Monument/.test(r.need)],
  ['Jornaleros', 'Jornaleros', r => !has(r, '24792')],
  ['Obreros', 'Obreros', r => !has(r, '24793') && !/candied/.test(r.need)],
  ['Artistas', 'Artistas', r => !has(r, '6086') && !/Incense/.test(r.need)],
  ['Explorers', 'Explorers', r => true],
  ['Technicians', 'Technicians', r => !/arak/.test(r.need)],
  ['Shepherds', 'Shepherds', r => !/chickpeas/.test(r.need)],
  ['Elders', 'Elders', r => !/spiced/.test(r.need)],
  ['Scholars (vanilla house)', 'Scholars', r => !has(r, '1404001113')],
  ['Scholars (Orient house)', 'Scholars', r => !has(r, '114445')],
  ['Nomads (house)', 'Nomads', r => !has(r, '1404008101')],
  ['Nomads (Bedouin tent)', 'Nomads', r => !has(r, '1404000016')],
  ['Envoys (house, no floors)', 'Envoys', r => !has(r, '1404004212') && !r.floor && !/^Marketstall/.test(r.need)],
  ['Envoys (house + 4 floor goods)', 'Envoys', r => !has(r, '1404004212') && !/^Marketstall/.test(r.need)],
  ['Envoys (palace quarters)', 'Envoys', r => !has(r, '1404000017') && !r.floor && !/^Marketstall/.test(r.need)],
];
const f = x => x >= 100 ? x.toFixed(0) : x.toFixed(1);
const out = [];
console.log('tier'.padEnd(31) + 'goods  income  upkeep  ratio  workforce  own%  happy  supply  build$');
for (const [label, pop, flt] of variants) {
  const rows = R.filter(r => r.pop === pop && flt(r));
  let inc = 0, up = 0, wf = 0, own = 0, hap = 0, sup = 0, goods = 0, cost = 0; const wfBy = {};
  for (const r of rows) {
    inc += r.money * 10; hap += r.happy; sup += r.supply;
    if (r.chain) { goods++; up += r.chain.money; cost += r.chain.cost.money || 0; for (const [k, x] of Object.entries(r.chain.wf)) { wf += x; wfBy[k] = (wfBy[k] || 0) + x; if (k === pop) own += x; } }
  }
  out.push({ label, goods, inc, up, wf, own, hap, sup, wfBy, cost });
  console.log(label.padEnd(31) + String(goods).padStart(5) + f(inc).padStart(8) + f(up).padStart(8) + (inc / up).toFixed(2).padStart(7) + f(wf).padStart(11) + ((100 * own / wf).toFixed(0) + '%').padStart(6) + String(hap).padStart(7) + String(sup).padStart(8) + f(cost).padStart(8));
}
console.log('\nworkforce by tier (per 1000 residents):');
for (const o of out.filter(o => /Nomads|Envoys|Scholars \(Orient|Elders|Obreros|Technicians|Workers/.test(o.label))) console.log('  ' + o.label.padEnd(31) + Object.entries(o.wfBy).sort((a, b) => b[1] - a[1]).map(([k, v]) => k + ' ' + f(v)).join(', '));
