// node changes.js <data.json> <overrides.json> : list every override as "current -> new", current values read from data.json
const fs = require('fs');
const D = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const O = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));
const n = g => D.names[g] || g;
const MONEY = '1010017';
let count = 0;
const row = (what, field, cur, nw) => { const same = String(cur) === String(nw); if (!same) count++; console.log((same ? '  = ' : '    ') + what.padEnd(52) + field.padEnd(16) + String(cur).padStart(14) + '  ->  ' + String(nw)); };
console.log('--- buildings');
for (const [g, o] of Object.entries(O.buildings || {})) {
  const b = D.B[g]; const what = g + ' ' + n(g).replace(/^[a-z_0-9]+ \((.*)\)$/, '$1');
  if (o.cyc != null) row(what, 'CycleTime', b.cyc, o.cyc);
  if (o.money != null) row(what, 'upkeep money', (b.maint.find(x => x.k === MONEY) || { a: 0 }).a, o.money);
  if (o.wf) row(what, 'workforce', b.maint.filter(x => x.k !== MONEY).map(x => n(x.k).replace(' Workforce', '') + ' ' + x.a).join('/') || 'none', o.wf[1] ? n(o.wf[0]).replace(' Workforce', '') + ' ' + o.wf[1] : 'none');
  if (o.costMoney != null) row(what, 'cost money', (b.cost.find(x => x.k === MONEY) || { a: 0 }).a, o.costMoney);
  for (const [k, a] of Object.entries(o.cost || {})) row(what, 'cost ' + n(k), (b.cost.find(x => x.k === k) || { a: 0 }).a, a);
}
console.log('--- needs');
for (const [pg, needs] of Object.entries(O.needs || {})) {
  const p = D.pops.find(x => x.g === pg);
  for (const [key, o] of Object.entries(needs)) {
    const hits = p.inputs.filter(i => key === '*stalls' ? /^Marketstall/.test(n(i.product)) : i.product === key && !i.bonus);
    const i = hits[0];
    const what = n(pg).replace(/_Mod\d/, '') + ': ' + (key === '*stalls' ? 'market stalls x' + hits.length : key + ' ' + n(key)) + (i.req.length ? ' [' + i.req.map(n).map(s => s.replace('residence_orient_', '')).join('+') + ']' : '') + (i.floor ? ' [floor ' + i.floor + ']' : '');
    const F = { money: 'MoneyValue', amount: 'Amount', happy: 'HappinessValue', supply: 'SupplyWeight' };
    for (const f of Object.keys(F)) if (o[f] != null) row(what, F[f], [...new Set(hits.map(h => h[f]))].join('/'), o[f]);
  }
}
console.log('changed values: ' + count);
