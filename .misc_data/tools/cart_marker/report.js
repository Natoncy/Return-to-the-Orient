// out/report.json -> out/index.html (every building with its picture) and a plain table on stdout
const fs = require('fs'), path = require('path');
const OUT = path.join(__dirname, 'out');
const rows = JSON.parse(fs.readFileSync(path.join(OUT, 'report.json'), 'utf8'));
const ORDER = ['move', 'none', 'stuck', 'minor', 'ok', 'error'];
const TITLE = { move: 'Better spot found', none: 'No transporter_spawn in the .ifo', stuck: 'Clips, no better spot on the edge', minor: 'Clips a little, no better spot', ok: 'Fine as it is', error: 'Could not be checked' };
const esc = s => String(s).replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
const pos = m => m ? `(${m.p[0]}, ${m.p[1]})` : '–';
const pct = v => (v * 100).toFixed(0) + '%';
const m3 = m => m ? `clip ${pct(m.clip)} · kerb ${pct(m.low)} · roof ${pct(m.cover)}` : '';
let html = `<!doctype html><meta charset="utf-8"><title>Cart markers</title><style>
body{font:14px/1.45 Segoe UI,sans-serif;background:#202024;color:#ddd;margin:20px;max-width:1500px}
h2{margin-top:36px;border-bottom:1px solid #555;padding-bottom:4px}.b{margin:0 0 26px}.b img{max-width:100%;height:auto;display:block;margin-top:6px}
.n{font-weight:600;color:#fff}.m{font-family:Consolas,monospace;font-size:13px}.g{color:#7ddc8a}.r{color:#f08a7a}.d{color:#999}
</style><h1>Goods cart marker (transporter_spawn) check</h1>
<p>Left picture: the cart at the current marker (red box). Right picture: the suggested marker (green box). Red fill: the cart runs into the model or a prop.
Dashed line: footprint. Grid: tiles. +x points right, +z up. Positions are .ifo <code>xf</code>, <code>zf</code>.</p>`;
for (const party of [false, true]) for (const st of ORDER) {
  const sel = rows.filter(r => r.status === st && !!r.thirdParty === party);
  if (!sel.length) continue;
  html += `<h2>${party ? 'Third-party shared mods: ' : ''}${TITLE[st]} (${sel.length})</h2>`;
  for (const r of sel) {
    html += `<div class="b"><span class="n">${esc((r.names || []).join(' / '))}</span> <span class="d">${esc((r.guids || []).join(', '))}</span><br><span class="d">${esc(r.cfg.replace(/\.cfg$/, '.ifo'))}</span><br>`
      + `<span class="m ${st === 'ok' ? 'g' : 'r'}">now ${pos(r.cur)} ${m3(r.cur)}</span>${r.sug ? ` <span class="m g">→ suggested ${pos(r.sug)} ${m3(r.sug)}, rotation (${r.sug.q.join(', ')})</span>` : ''}${r.why ? ` <span class="d">${esc(r.why)}</span>` : ''}`
      + (r.png ? `<img src="${esc(r.png)}" loading="lazy">` : '') + '</div>';
  }
}
fs.writeFileSync(path.join(OUT, 'index.html'), html);
for (const st of ORDER) for (const r of rows.filter(r => r.status === st)) console.log([r.thirdParty ? '3rd' : 'own', st, r.id, (r.names || [])[0] || '', pos(r.cur), r.cur ? pct(r.cur.clip) : '', r.sug ? pos(r.sug) : '', r.sug ? pct(r.sug.clip) : ''].join('\t'));
