// Checks the transporter_spawn marker of every building in buildings.json and renders a top-down view:
// left = the cart at the current marker, right = at the suggested one (only when a move is suggested).
// usage: node run.js [--only a,b] [--k 56]      -> out/<id>.png, out/report.json
const fs = require('fs'), path = require('path');
const L = require('./lib.js');
const { MOD, S } = L;
const arg = n => { const i = process.argv.indexOf('--' + n); return i > 0 ? process.argv[i + 1] : null; };
const only = arg('only') ? arg('only').split(',') : null, KMAX = +(arg('k') || 56), SS = 2;
const OUT = path.join(__dirname, 'out'); fs.mkdirSync(OUT, { recursive: true });
const list = JSON.parse(fs.readFileSync(path.join(__dirname, 'buildings.json'), 'utf8'));
const OVERRIDE = fs.existsSync(path.join(__dirname, 'overrides.json')) ? JSON.parse(fs.readFileSync(path.join(__dirname, 'overrides.json'), 'utf8')) : {};
const cart = L.loadCart(), ROOTS = L.dataRoots();
const BAND = [0.2, 1e9];
const RED = [235, 40, 40], GREEN = [40, 215, 70], WHITE = [255, 255, 255], DARK = [20, 20, 20];
const log = console.log;
const quiet = fn => { const l = console.log; console.log = () => {}; try { return fn(); } finally { console.log = l; } };
// models behind a VISIBILITY_TRANSFORM condition (burnt ruin ground and the like) are not there in normal play
const stateOnly = (name, fn, m) => { const tr = S.kid(m, 'Transformer'); return !!tr && S.kids(tr, 'Config').some(c => S.val(c, 'ConfigType') === 'VISIBILITY_TRANSFORM' && +S.val(c, 'Conditions', 0) !== 0); };
const isCoast = b => /Coast|Water/.test(b.terrain) || /Harbor|TradeCompany|ItemSocket/.test(b.template);
const isSlot = b => /^SlotFactory/.test(b.template);

// a marker deep inside: the way out to the footprint edge counts too
const ext = edgeDist => edgeDist + 0.3 > cart.box.front ? edgeDist + 0.3 : 0;

const thirdParty = b => !!b.root && !/(^|\/)(Natoncy|Intetsch)_/.test(b.root) && /^shared_(misc|products|importdock)\//.test(b.root);

function prepare(b) {
  const root = path.join(MOD, b.root || ''), rel = b.cfg.slice(b.cfg.indexOf('data/'));
  const ifo = L.readIfo(path.join(MOD, b.cfg.replace(/\.cfg$/, '.ifo')));
  const scene = quiet(() => S.loadScene(root, rel, S.IDENT, { skipModel: stateOnly, extraRoots: ROOTS }));
  let poly = ifo.poly;
  if (poly.length < 3) {
    let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9;
    for (const t of scene.tris) for (const v of t.v) { x0 = Math.min(x0, v[0]); x1 = Math.max(x1, v[0]); z0 = Math.min(z0, v[2]); z1 = Math.max(z1, v[2]); }
    poly = [[x0, z0], [x0, z1], [x1, z1], [x1, z0]];
  }
  const all = (ifo.polys.length ? ifo.polys : [poly]).flat(), xs = all.map(p => p[0]), zs = all.map(p => p[1]), M = 1.9;
  const bounds = [Math.min(...xs) - M, Math.max(...xs) + M, Math.min(...zs) - M, Math.max(...zs) + M];
  const G = L.buildGrid(scene.tris, bounds, 0.05, BAND);
  const E = L.edges(poly);
  const score = (p, e, d) => ({ ...L.cartScore(G, cart, p, e.n, ext(Math.max(0, d))), p, h: e.n, d });

  // ---- current marker ----
  let cur = null;
  const sp = ifo.spawn[0];
  if (sp && sp.p) {
    const p = [sp.p[0], sp.p[2]], ne = L.nearestEdge(poly, p[0], p[1]);
    const dIn = ne.inside ? ne.d : -ne.d;
    let near = E.map(e => { const u = Math.max(0, Math.min(e.len, (p[0] - e.a[0]) * e.t[0] + (p[1] - e.a[1]) * e.t[1])); return { e, d: Math.hypot(p[0] - e.a[0] - u * e.t[0], p[1] - e.a[1] - u * e.t[1]) }; });
    // a turned dummy points its +x out of the building (vanilla habit): take the edge it faces, if that one is close too.
    // Otherwise the nearest edge; at a corner two are equally near, then the kinder one.
    const q = sp.q || [0, 0, 0, 1], f = [1 - 2 * (q[1] * q[1] + q[2] * q[2]), 2 * (q[0] * q[2] - q[1] * q[3])];
    const faced = Math.abs(q[3]) < 0.9999 ? near.filter(x => x.d < ne.d + 0.6).sort((a, c) => (c.e.n[0] * f[0] + c.e.n[1] * f[1]) - (a.e.n[0] * f[0] + a.e.n[1] * f[1]))[0] : null;
    near = faced && faced.e.n[0] * f[0] + faced.e.n[1] * f[1] > 0.5 ? [faced] : near.filter(x => x.d < ne.d + 0.15);
    cur = near.map(x => score(p, x.e, dIn)).sort((a, c) => a.clip - c.clip || a.cover - c.cover)[0];
    cur.y = sp.p[1]; cur.q = sp.q; cur.edgeDist = dIn;
  }

  // ---- candidates along the footprint edge (same order for every member of a group) ----
  const coast = isCoast(b), slot = isSlot(b);
  const curEdge = cur ? E.find(e => e.n[0] === cur.h[0] && e.n[1] === cur.h[1]) : null;
  const cands = [];
  for (const e of E) {
    if (coast && e.n[0] > -0.9) continue;          // sea is +x: only the land side
    if (slot && curEdge && e !== curEdge) continue; // mines and river slots keep their side
    const us = []; if (e.len < 1) us.push(e.len / 2); else for (let u = 0.5; u <= e.len - 0.5 + 1e-6; u += 0.25) us.push(u);
    for (const u of us) for (const d of [0.25, 0, 0.5]) {
      const p = [e.a[0] + e.t[0] * u - e.n[0] * d, e.a[1] + e.t[1] * u - e.n[1] * d];
      const s = score(p, e, d);
      const centre = Math.abs((u - 0.5) % 1) < 1e-6;
      s.cost = s.clip * 100 + s.cover * 30 + s.low * 20 + Math.abs(d - 0.25) * 6 + (cur ? Math.hypot(p[0] - cur.p[0], p[1] - cur.p[1]) * 0.4 : 0) + (centre ? 0 : 0.5);
      cands.push(s);
    }
  }
  const ov = OVERRIDE[b.id];
  let manual = null;
  if (ov && ov.p) { const e = E.find(e => Math.abs(e.n[0] - ov.h[0]) < 0.01 && Math.abs(e.n[1] - ov.h[1]) < 0.01) || E[0]; manual = score(ov.p, e, L.nearestEdge(poly, ov.p[0], ov.p[1]).d); manual.manual = true; }
  const bad = [];
  if (cur) {
    if (cur.clip > 0.04) bad.push(`clips ${(cur.clip * 100).toFixed(0)}%`);
    if (cur.cover > 0.35) bad.push(`under roof ${(cur.cover * 100).toFixed(0)}%`);
    if (cur.edgeDist < -0.3) bad.push(`outside footprint ${(-cur.edgeDist).toFixed(2)}`);
  }
  return { id: b.id, b, ifo, scene, poly, bounds, G, cur, cands, manual, bad, keep: ov && ov.keep, needs: !cur || (bad.length > 0 && !(ov && ov.keep)) };
}

// variations and monument stages (same folder, footprint and marker) get one common spot: the candidate that is
// cheapest summed over the members that need a move
function decide(group) {
  const need = group.filter(a => a.needs);
  let idx = -1;
  if (need.length) { let bc = Infinity; for (let i = 0; i < need[0].cands.length; i++) { const c = need.reduce((s, a) => s + a.cands[i].cost, 0); if (c < bc) { bc = c; idx = i; } } }
  for (const a of group) {
    const cur = a.cur; let best = a.manual || (idx >= 0 && a.needs ? a.cands[idx] : null);
    if (!cur) { a.status = best ? 'none' : 'stuck'; a.why = 'no transporter_spawn in the .ifo'; }
    else if (a.keep) { a.status = 'ok'; a.why = a.keep; best = null; }
    else if (!a.bad.length) { a.status = 'ok'; a.why = ''; best = null; }
    else {
      const isBetter = c => c && (c.manual || (c.clip <= cur.clip - 0.02 && c.clip <= cur.clip * 0.6) || (cur.clip <= 0.04 && c.clip <= 0.04 && c.cover < cur.cover - 0.15) || (cur.edgeDist < -0.3 && c.clip <= cur.clip));
      let better = isBetter(best);
      // the common spot does not help this member: fall back to its own best one
      if (!better && group.length > 1) { const own = [...a.cands].sort((x, y) => x.cost - y.cost)[0]; if (isBetter(own)) { best = own; better = true; } }
      if (better) { a.status = 'move'; a.why = a.bad.join(', '); }
      else { a.status = cur.clip > 0.1 ? 'stuck' : 'minor'; a.why = a.bad.join(', ') + '; no clearly better spot on the edge'; best = null; }
    }
    a.best = best;
  }
}

function render(a) {
  const [x0, x1, z0, z1] = a.bounds;
  const k = Math.min(KMAX, 760 / Math.max(x1 - x0, z1 - z0)) * SS;
  const V = L.makeView(a.bounds, k), { W, H } = V;
  const X = x => (x - V.x0) * k, Y = z => (V.z1 - z) * k;
  const base = new Float32Array(W * H * 3);
  for (let i = 0; i < W * H; i++) { base[i * 3] = 206; base[i * 3 + 1] = 183; base[i * 3 + 2] = 142; }
  L.drawDecals(a.scene.decals, V, base);
  const bl = L.rasterTop(a.scene.tris, V), lit = L.shadow(bl.hgt, V, 0);
  for (let i = 0; i < W * H; i++) {
    const s = 0.6 + 0.4 * lit[i];
    if (bl.hgt[i] > -1e8) for (let q = 0; q < 3; q++) base[i * 3 + q] = bl.col[i * 3 + q] * s; else for (let q = 0; q < 3; q++) base[i * 3 + q] *= 0.72 + 0.28 * lit[i];
  }
  // tile grid + footprint
  const xs = a.poly.map(p => p[0]), zs = a.poly.map(p => p[1]), gx0 = Math.min(...xs), gz0 = Math.min(...zs);
  for (let x = gx0 - Math.ceil(gx0 - x0); x <= x1; x += 1) L.line(base, W, H, X(x), 0, X(x), H, WHITE, 1, 0.13);
  for (let z = gz0 - Math.ceil(gz0 - z0); z <= z1; z += 1) L.line(base, W, H, 0, Y(z), W, Y(z), WHITE, 1, 0.13);
  for (const pl of [...a.ifo.polys.filter(p => p !== a.poly), a.poly]) for (let i = 0; i < pl.length; i++) { const p = pl[i], q = pl[(i + 1) % pl.length], main = pl === a.poly; L.line(base, W, H, X(p[0]), Y(p[1]), X(q[0]), Y(q[1]), DARK, main ? 5 : 3, 0.5); L.line(base, W, H, X(p[0]), Y(p[1]), X(q[0]), Y(q[1]), WHITE, main ? 3 : 1, 0.95, 14); }

  const panel = (m, colr, ghost) => {
    const img = new Float32Array(base);
    if (m) {
      const cl = L.rasterTop(L.placeCart(cart, m.p, m.h), V);
      const ex = ext(Math.max(0, m.d)), box = { ...cart.box, front: Math.max(cart.box.front, ex) };
      for (let i = 0; i < W * H; i++) {
        // blocked cells inside the cart's box
        const wx = V.x0 + ((i % W) + 0.5) / k - m.p[0], wz = V.z1 - (Math.floor(i / W) + 0.5) / k - m.p[1];
        const u = wx * m.h[0] + wz * m.h[1], w = -wx * m.h[1] + wz * m.h[0];
        const inBox = u >= box.rear && u <= box.front && Math.abs(w) <= box.half;
        if (cl.hgt[i] > -1e8) {
          const hidden = bl.hgt[i] > cl.hgt[i] + 0.03, al = hidden ? 0.4 : 1;
          for (let q = 0; q < 3; q++) img[i * 3 + q] = img[i * 3 + q] * (1 - al) + cl.col[i * 3 + q] * 1.05 * al;
        }
        if (inBox && L.blockedAt(a.G, cart, m.p, m.h, u, w, ex) === 1) { img[i * 3] = img[i * 3] * 0.4 + 255 * 0.6; img[i * 3 + 1] *= 0.4; img[i * 3 + 2] *= 0.4; }
      }
      const c = (u, w) => [X(m.p[0] + u * m.h[0] - w * m.h[1]), Y(m.p[1] + u * m.h[1] + w * m.h[0])];
      const r = [c(box.rear, -box.half), c(box.front, -box.half), c(box.front, box.half), c(box.rear, box.half)];
      for (let i = 0; i < 4; i++) { const p = r[i], q = r[(i + 1) % 4]; L.line(img, W, H, p[0], p[1], q[0], q[1], DARK, 5, 0.55); L.line(img, W, H, p[0], p[1], q[0], q[1], colr, 3, 1); }
      if (ghost) { L.line(img, W, H, X(ghost.p[0]), Y(ghost.p[1]), X(m.p[0]), Y(m.p[1]), RED, 2, 0.9, 8); L.disc(img, W, H, X(ghost.p[0]), Y(ghost.p[1]), 9, DARK, 0.6, 5); L.disc(img, W, H, X(ghost.p[0]), Y(ghost.p[1]), 8, RED, 1, 3); }
      L.disc(img, W, H, X(m.p[0]), Y(m.p[1]), 9, DARK, 0.9); L.disc(img, W, H, X(m.p[0]), Y(m.p[1]), 7, WHITE, 1); L.disc(img, W, H, X(m.p[0]), Y(m.p[1]), 4.5, colr, 1);
    }
    return img;
  };
  const panels = [panel(a.cur, a.status === 'ok' ? GREEN : RED)];
  if (a.best) panels.push(panel(a.best, GREEN, a.cur));
  const gap = 8 * SS, TW = panels.length * W + (panels.length - 1) * gap, all = new Float32Array(TW * H * 3).fill(255);
  panels.forEach((p, n) => { for (let y = 0; y < H; y++) all.set(p.subarray(y * W * 3, (y + 1) * W * 3), (y * TW + n * (W + gap)) * 3); });
  return L.savePng(path.join(OUT, a.id + '.png'), all, TW, H, SS);
}

const f2 = v => +v.toFixed(3);
// unique ids (two cfgs can share a file name)
const seen = {};
for (const b of list) { let id = path.basename(b.cfg, '.cfg'); if (seen[id]) id = path.basename(path.dirname(b.cfg)) + '_' + id; if (seen[id]) id += '_' + Object.keys(seen).length; seen[id] = 1; b.id = id; }
const groups = {};
for (const b of list) {
  if (only && !only.some(o => b.id.includes(o))) continue;
  let key = b.id;
  try { const i = L.readIfo(path.join(MOD, b.cfg.replace(/\.cfg$/, '.ifo'))); key = [path.dirname(b.cfg), JSON.stringify(i.poly), JSON.stringify(i.spawn[0] && i.spawn[0].p)].join('|'); } catch { /* reported below */ }
  (groups[key] = groups[key] || []).push(b);
}
const report = [];
for (const members of Object.values(groups)) {
  const group = [];
  for (const b of members) { try { group.push(prepare(b)); } catch (e) { log('ERR', b.id, e.message); report.push({ id: b.id, cfg: b.cfg, status: 'error', why: e.message }); } }
  decide(group);
  for (const a of group) {
    const b = a.b, size = render(a);
    const m = x => x && { p: [f2(x.p[0]), f2(x.p[1])], heading: x.h.map(f2), clip: f2(x.clip), cover: f2(x.cover), low: f2(x.low), edge: f2(x.d) };
    const row = { id: a.id, cfg: b.cfg, template: b.template, thirdParty: thirdParty(b), group: group.length > 1 ? group[0].id : '', names: [...new Set(b.assets.map(x => x.text || x.name))], guids: b.assets.map(x => x.guid), status: a.status, why: a.why,
      footprint: [Math.min(...a.poly.map(p => p[0])), Math.max(...a.poly.map(p => p[0])), Math.min(...a.poly.map(p => p[1])), Math.max(...a.poly.map(p => p[1]))].map(f2),
      spawns: a.ifo.spawn.length, cur: m(a.cur), sug: m(a.best), png: a.id + '.png', ...size };
    if (a.cur) { row.cur.y = a.cur.y; row.cur.q = a.cur.q; }
    if (a.best) { const an = Math.atan2(-a.best.h[1], a.best.h[0]); row.sug.q = [0, f2(Math.sin(an / 2)), 0, f2(Math.cos(an / 2))]; }
    report.push(row);
    log(a.status.padEnd(6), a.id.padEnd(40), a.cur ? `cur ${row.cur.p} clip ${(a.cur.clip * 100).toFixed(0)}% roof ${(a.cur.cover * 100).toFixed(0)}% low ${(a.cur.low * 100).toFixed(0)}% edge ${a.cur.edgeDist.toFixed(2)}` : 'no marker', a.best ? `-> ${row.sug.p} clip ${(a.best.clip * 100).toFixed(0)}% roof ${(a.best.cover * 100).toFixed(0)}% low ${(a.best.low * 100).toFixed(0)}%` : '');
  }
}
// a partial run (--only) updates its rows in the existing report
const file = path.join(OUT, 'report.json');
let all = report;
if (only && fs.existsSync(file)) { all = JSON.parse(fs.readFileSync(file, 'utf8')); for (const r of report) { const i = all.findIndex(x => x.id === r.id); if (i >= 0) all[i] = r; else all.push(r); } }
fs.writeFileSync(file, JSON.stringify(all, null, 1));
