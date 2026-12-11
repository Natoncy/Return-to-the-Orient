// node chains.js <data.json> [popNames comma] [overrides.json] : per-need table, goods per 1000 residents
const M = require('./model')(process.argv[2], process.argv[4]);
const want = (process.argv[3] || '').split(',').filter(Boolean);
const f = x => x >= 100 ? x.toFixed(0) : x >= 10 ? x.toFixed(1) : x.toFixed(2);
let last = '';
for (const r of M.rows) {
  if (want.length && !want.includes(r.pop)) continue;
  if (r.kind === 'B') continue;
  if (r.pop !== last) { console.log('\n#### ' + r.pop + ' (' + r.pg + ', ' + r.resMax + ' per house)'); last = r.pop; }
  const tag = r.kind + ' ' + r.need.slice(0, 22).padEnd(22);
  const meta = 'sup ' + String(r.supply).padStart(2) + ' $' + String(r.money).padStart(3) + ' hap ' + String(r.happy).padStart(2) + ' full ' + String(r.full).padStart(4) +
    (r.floor ? ' fl' + r.floor : '') + (r.req.length ? ' req ' + r.req.map(M.n).map(s => s.replace('residence_', '')).join('+') : '');
  if (r.chain) {
    const c = r.chain, wf = Object.values(c.wf).reduce((a, b) => a + b, 0), inc = r.money * 10;
    console.log(tag + ' ' + f(r.t1k).padStart(5) + ' t/min ' + meta + ' | bld ' + f(c.bld.reduce((a, b) => a + b.n, 0)).padStart(5) + ' upkeep ' + f(c.money).padStart(5) +
      ' income ' + String(inc).padStart(5) + ' ratio ' + (c.money ? f(inc / c.money).padStart(5) : '    -') + ' wf ' + f(wf).padStart(5) +
      ' [' + Object.entries(c.wf).map(([k, v]) => k + ' ' + f(v)).join(', ') + ']' + (Object.keys(c.missing).length ? ' MISSING ' + Object.keys(c.missing).join(',') : ''));
    console.log('       ' + c.bld.map(b => '>'.repeat(b.depth) + M.n(b.g).replace(/^[a-z_0-9]+ \((.*)\)$/, '$1').slice(0, 26) + ' x' + f(b.n) +
      (b.region.split(';').includes(r.region) ? '' : '[' + b.region + ']')).join(' | '));
  } else console.log(tag + ' service     ' + meta + ' | ' + (r.service ? M.n(r.service) : 'no building'));
}
