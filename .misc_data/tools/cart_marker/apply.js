// Writes the suggested markers from out/report.json into the .ifo files.
// usage: node apply.js [--write] [--only a,b]     (without --write it only lists what it would change)
// Skipped: third-party shared submods and the trading company pieces (reskins of another mod's buildings; user, 2026-12-19).
// A moved marker keeps its y. The rotation is set so the dummy's +x points out of the building, as vanilla does.
const fs = require('fs'), path = require('path');
const MOD = path.resolve(__dirname, '../../..');
const write = process.argv.includes('--write'), oi = process.argv.indexOf('--only'), only = oi > 0 ? process.argv[oi + 1].split(',') : null;
const SKIP = /trading_company|import_pier|importdock/i;
const rows = JSON.parse(fs.readFileSync(path.join(__dirname, 'out/report.json'), 'utf8'));
let n = 0;
for (const r of rows) {
  if (!r.sug || !/^(move|none)$/.test(r.status) || r.thirdParty || SKIP.test(r.cfg)) continue;
  if (only && !only.some(o => r.id.includes(o))) continue;
  const file = path.join(MOD, r.cfg.replace(/\.cfg$/, '.ifo'));
  let s = fs.readFileSync(file, 'latin1');
  const eol = s.includes('\r\n') ? '\r\n' : '\n';
  const an = Math.atan2(-r.sug.heading[1], r.sug.heading[0]);
  const q = [0, Math.sin(an / 2), 0, Math.cos(an / 2)].map(v => Math.abs(v) < 1e-9 ? 0 : +v.toFixed(6));
  const m = s.match(/<Dummy>\s*<Name>transporter_spawn<\/Name>[\s\S]*?<\/Dummy>/);
  if (m) {
    const six = /<xf>-?\d+\.\d{6}<\/xf>/.test(m[0]), f = v => six ? v.toFixed(6) : String(v);
    const set = (blk, tag, vals) => blk.replace(new RegExp(`(<${tag}>[\\s\\S]*?</${tag}>)`), t => { for (const [k, v] of Object.entries(vals)) t = t.replace(new RegExp(`<${k}>[^<]*</${k}>`), `<${k}>${f(v)}</${k}>`); return t; });
    let blk = set(m[0], 'Position', { xf: r.sug.p[0], zf: r.sug.p[1] });
    blk = set(blk, 'Rotation', { xf: q[0], yf: q[1], zf: q[2], wf: q[3] });
    s = s.replace(m[0], blk);
  } else {
    const i = s.lastIndexOf('</Dummy>');
    if (i < 0) { console.log('SKIP (no Dummy to copy the layout from)', r.id); continue; }
    const L = (t, x) => '\t'.repeat(t) + x;
    const blk = [L(1, '<Dummy>'), L(2, '<Name>transporter_spawn</Name>'), L(2, '<Position>'), L(3, `<xf>${r.sug.p[0]}</xf>`), L(3, '<yf>0</yf>'), L(3, `<zf>${r.sug.p[1]}</zf>`), L(2, '</Position>'),
      L(2, '<Rotation>'), L(3, `<xf>${q[0]}</xf>`), L(3, `<yf>${q[1]}</yf>`), L(3, `<zf>${q[2]}</zf>`), L(3, `<wf>${q[3]}</wf>`), L(2, '</Rotation>'),
      L(2, '<Extents>'), L(3, '<xf>0.1</xf>'), L(3, '<yf>0.1</yf>'), L(3, '<zf>0.1</zf>'), L(2, '</Extents>'), L(1, '</Dummy>')].join(eol);
    s = s.slice(0, i + 8) + eol + blk + s.slice(i + 8);
  }
  console.log((m ? 'move' : 'add ').padEnd(5), r.id.padEnd(36), r.cur ? `(${r.cur.p})`.padEnd(18) : '-'.padEnd(18), '->', `(${r.sug.p})`.padEnd(14), 'rot', q.join(','));
  if (write) fs.writeFileSync(file, s, 'latin1');
  n++;
}
console.log(n, write ? 'files written' : 'files would change (add --write)');
