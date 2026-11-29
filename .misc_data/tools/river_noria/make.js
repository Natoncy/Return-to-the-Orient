// River Noria model files: the Orient Noria (data/graphics/buildings/orient/noria2/s_noria.cfg) on a river slot, built
// on Enbesa's Water Pump (riverslot_waterpump_main_01), for the AI's irrigation source 1404004103.
//
//   node make.js            -> writes data/graphics/buildings/orient/noria_river/s_noria_river.cfg + .ifo
//
// The far-bank station and the channel bridge across the river are the pump's work area 120271 (Slot/WorkArea,
// inherited), not part of these files. Tried and taken back on 2026-11-29: a work area with an empty AreaPathConfig
// (no bridge), with and without a bare-bank pebbles station (mining_blocker_orient_station cfg + the vanilla station ifo
// without its IntersectBox).
//
// Local frame of a river slot building: the river is at -z (the slot's slot_main dummy sits at z -3.04, the pump's
// water level at z -3.58), the land at +z; the pump's footprint is x -2.5..2.5, z -3.5..0.5 with its
// irrigation_connector at (0/1), where the canal starts.
//
// cfg: the Noria's cfg with every top-level Transformer (models, decal, particles, prop container; all sit directly
//      under the root lists) and the header bounds rotated by ROT_DEG about +Y and shifted by OFFSET. 90 deg lays the
//      Noria's 6-tile length along x and its water outlet (local -x, connector -2.5/-0.5) to the front (+z).
//      INLAND tiles of shift towards +z would keep it off the river bank, but must stay 0 (see INLAND).
// ifo: the vanilla pump's ifo (Sequences etc.) with the BuildBlocker's land edge, the irrigation_connector and the
//      infolayer moved INLAND tiles inland with the model; BoundingBox, MeshBoundingBox, IntersectBoxes and
//      FeedbackBlockers are the Noria's, transformed the same way (a 90 deg turn of an axis-aligned box = swapped x/z
//      extents, so box rotations stay identity). The pump's MeshHeightmap (its deck) is dropped; the Noria has none.
// Quaternions are standard q*v*q^-1 ([[cfg-quaternion-convention]]); new rotation = qR * q.
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '../../..');
const SRC_CFG = path.join(ROOT, 'data/graphics/buildings/orient/noria2/s_noria.cfg');
const SRC_IFO = path.join(ROOT, 'data/graphics/buildings/orient/noria2/s_noria.ifo');
const PUMP_IFO = 'D:/anno_data/1800/data/dlc06/graphics/buildings/special/river_mine_colony_02/riverslot_waterpump_main_01.ifo';
const OUT_DIR = path.join(ROOT, 'data/graphics/buildings/orient/noria_river');
const ROT_DEG = 90;
// Tiles between the river edge of the slot (z -3.5) and the Noria. KEEP 0: the AI's canal goal is a fixed point of the
// river slot (~2.5 tiles from the slot centre = the pump's connector at z 1), not the building's connector. With 2 the
// footprint covered that point and the connector moved to z 3, Beryl's canal never connected, and the AIs' farm search
// over non-irrigated land froze the game (2026-11-29, sampled: 0x1bb4af0 / 0x1a4c950 again).
const INLAND = 0;
const OFFSET = { x: 0, y: 0, z: -1.5 + INLAND };
const PUMP_FRONT = 0.5, PUMP_CONNECTOR_Z = 1; // the pump ifo's land edge and connector

const th = ROT_DEG * Math.PI / 180, c = Math.cos(th), s = Math.sin(th);
const qR = [0, Math.sin(th / 2), 0, Math.cos(th / 2)]; // x y z w
const rot = (x, z) => [x * c + z * s, -x * s + z * c];
const qmul = (a, b) => [ // a*b, [x,y,z,w]
  a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1],
  a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0],
  a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3],
  a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2]];
const fmt = v => { const r = Math.round(v * 1e6) / 1e6; return String(Object.is(r, -0) || Math.abs(r) < 1e-9 ? 0 : r); };
const swapXZ = Math.round(Math.abs(s)) === 1; // 90/270 deg: x/z extents swap
const crlf = t => t.replace(/\r?\n/g, '\r\n');
const esc = k => k.replace(/\./g, '\\.');
const once = (text, re, fn, what) => { // replace exactly one match
  let n = 0;
  const out = text.replace(re, (...a) => { n++; return fn(...a); });
  if (n !== 1) throw new Error(what + ': ' + n + ' matches (1 expected)');
  return out;
};

// ---- cfg
let cfg = fs.readFileSync(SRC_CFG, 'latin1');
let n = 0;
cfg = cfg.replace(/<Transformer>([\s\S]*?)<\/Transformer>/g, (whole, body) => {
  const get = k => { const m = new RegExp('<' + esc(k) + '>([^<]*)<').exec(body); return m ? +m[1] : (k === 'Rotation.w' ? 1 : 0); };
  const set = (b, k, v) => b.replace(new RegExp('(<' + esc(k) + '>)[^<]*(<)'), '$1' + fmt(v) + '$2');
  const [px, pz] = rot(get('Position.x'), get('Position.z'));
  const q = qmul(qR, [get('Rotation.x'), get('Rotation.y'), get('Rotation.z'), get('Rotation.w')]);
  let b = body;
  b = set(b, 'Position.x', px + OFFSET.x); b = set(b, 'Position.y', get('Position.y') + OFFSET.y); b = set(b, 'Position.z', pz + OFFSET.z);
  b = set(b, 'Rotation.x', q[0]); b = set(b, 'Rotation.y', q[1]); b = set(b, 'Rotation.z', q[2]); b = set(b, 'Rotation.w', q[3]);
  n++;
  return '<Transformer>' + b + '</Transformer>';
});
if (n !== 15) console.warn('note: transformed', n, 'Transformers (15 expected for s_noria.cfg)');
// header bounds (Center/Extent and MeshCenter/MeshExtent of the root MAIN config, before the first child list)
{
  const cut = cfg.search(/<(Sequences|Models|Lights|Particles|PropContainers|Decals|Files|Dummies)>/);
  let head = cfg.slice(0, cut);
  for (const p of ['', 'Mesh']) {
    const g = k => { const m = new RegExp('<' + esc(k) + '>([^<]*)<').exec(head); if (!m) throw new Error('no ' + k + ' in the cfg header'); return +m[1]; };
    const set = (k, v) => { head = once(head, new RegExp('(<' + esc(k) + '>)[^<]*(<)'), (w, a, b) => a + fmt(v) + b, k); };
    const [cx, cz] = rot(g(p + 'Center.x'), g(p + 'Center.z'));
    const ex = g(p + 'Extent.x'), ez = g(p + 'Extent.z');
    set(p + 'Center.x', cx + OFFSET.x); set(p + 'Center.y', g(p + 'Center.y') + OFFSET.y); set(p + 'Center.z', cz + OFFSET.z);
    if (swapXZ) { set(p + 'Extent.x', ez); set(p + 'Extent.z', ex); }
  }
  cfg = head + cfg.slice(cut);
}

// ---- ifo helpers (output in the vanilla ifos' 2-space style)
const blocks = (text, tag) => [...text.matchAll(new RegExp('<' + tag + '>([\\s\\S]*?)</' + tag + '>', 'g'))].map(m => m[1]);
const num = (b, sec, k) => +(new RegExp('<' + sec + '>[\\s\\S]*?<' + k + '>([^<]*)<').exec(b) || [0, 0])[1];
const xform = (x, z) => { const [rx, rz] = rot(x, z); return [rx + OFFSET.x, rz + OFFSET.z]; };
const boxXml = (tag, name, p, e) =>
  `  <${tag}>\n    <Name>${name}</Name>\n    <Position>\n      <xf>${fmt(p[0])}</xf>\n      <yf>${fmt(p[1])}</yf>\n      <zf>${fmt(p[2])}</zf>\n    </Position>\n` +
  `    <Rotation>\n      <xf>0</xf>\n      <yf>0</yf>\n      <zf>0</zf>\n      <wf>1</wf>\n    </Rotation>\n    <Extents>\n      <xf>${fmt(e[0])}</xf>\n      <yf>${fmt(e[1])}</yf>\n      <zf>${fmt(e[2])}</zf>\n    </Extents>\n  </${tag}>\n`;
const noriaBox = (tag, b) => { // a Noria box, transformed
  const name = (/<Name>([^<]*)</.exec(b) || [])[1] || tag;
  const [x, z] = xform(num(b, 'Position', 'xf'), num(b, 'Position', 'zf'));
  let ex = num(b, 'Extents', 'xf'), ez = num(b, 'Extents', 'zf');
  if (swapXZ) [ex, ez] = [ez, ex];
  return boxXml(tag, name, [x, num(b, 'Position', 'yf') + OFFSET.y, z], [ex, num(b, 'Extents', 'yf'), ez]);
};
const polyXml = (tag, pts) => `  <${tag}>\n` + pts.map(([x, z]) =>
  `    <Position>\n      <xf>${fmt(x)}</xf>\n      <zf>${fmt(z)}</zf>\n    </Position>\n`).join('') + `  </${tag}>\n`;
const blockRe = tag => new RegExp('[ \\t]*<' + tag + '>[\\s\\S]*?</' + tag + '>[ \\t]*\\r?\\n', 'g');
const dummyRe = name => new RegExp('[ \\t]*<Dummy>\\s*<Name>' + name + '</Name>[\\s\\S]*?</Dummy>[ \\t]*\\r?\\n');
const lastClose = (text, add) => text.replace(/<\/Info>\s*$/, add + '</Info>\n');

// ---- main ifo
const noria = fs.readFileSync(SRC_IFO, 'latin1');
let ifo = fs.readFileSync(PUMP_IFO, 'latin1');
for (const tag of ['BoundingBox', 'MeshBoundingBox']) {
  const b = blocks(noria, tag)[0];
  if (!b) throw new Error('no ' + tag + ' in the Noria ifo');
  ifo = once(ifo, new RegExp(blockRe(tag).source), () => noriaBox(tag, b), tag);
}
// BuildBlocker: land edge INLAND tiles further out (pump: -2.5..2.5 x -3.5..0.5)
ifo = once(ifo, new RegExp(blockRe('BuildBlocker').source), blk => {
  const pts = [...blk.matchAll(/<xf>([^<]*)<\/xf>\s*<zf>([^<]*)<\/zf>/g)].map(m => [+m[1], +m[2]]);
  if (pts.length !== 4 || !pts.some(p => p[1] === PUMP_FRONT)) throw new Error('unexpected pump BuildBlocker');
  return polyXml('BuildBlocker', pts.map(([x, z]) => [x, z === PUMP_FRONT ? PUMP_FRONT + INLAND : z]));
}, 'BuildBlocker');
// irrigation_connector: in front of the moved Noria's outlet
ifo = once(ifo, dummyRe('irrigation_connector'), d => {
  if (!new RegExp('<zf>' + PUMP_CONNECTOR_Z + '</zf>').test(d)) throw new Error('unexpected pump irrigation_connector');
  return d.replace(new RegExp('<zf>' + PUMP_CONNECTOR_Z + '</zf>'), '<zf>' + fmt(PUMP_CONNECTOR_Z + INLAND) + '</zf>');
}, 'irrigation_connector');
// infolayer: the Noria's, transformed
{
  const d = blocks(noria, 'Dummy').find(b => /<Name>infolayer</.test(b));
  if (!d) throw new Error('no infolayer dummy in the Noria ifo');
  const [x, z] = xform(num(d, 'Position', 'xf'), num(d, 'Position', 'zf'));
  ifo = once(ifo, dummyRe('infolayer'), () => boxXml('Dummy', 'infolayer', [x, num(d, 'Position', 'yf') + OFFSET.y, z], [0.1, 0.1, 0.1]), 'infolayer');
}
// pump deck parts out, the Noria's clickable boxes and walker blockers in
ifo = ifo.replace(blockRe('MeshHeightmap'), '').replace(blockRe('IntersectBox'), '').replace(blockRe('FeedbackBlocker'), '');
const hits = blocks(noria, 'IntersectBox');
const feeds = blocks(noria, 'FeedbackBlocker');
if (!hits.length || !feeds.length) throw new Error('no IntersectBox/FeedbackBlocker in the Noria ifo');
ifo = lastClose(ifo,
  feeds.map(f => polyXml('FeedbackBlocker', [...f.matchAll(/<xf>([^<]*)<\/xf>\s*<zf>([^<]*)<\/zf>/g)].map(m => xform(+m[1], +m[2])))).join('') +
  hits.map(h => noriaBox('IntersectBox', h)).join(''));

fs.mkdirSync(OUT_DIR, { recursive: true });
fs.writeFileSync(path.join(OUT_DIR, 's_noria_river.cfg'), cfg, 'latin1');
fs.writeFileSync(path.join(OUT_DIR, 's_noria_river.ifo'), crlf(ifo), 'latin1');
console.log(`wrote ${OUT_DIR}: cfg (${n} transforms, ${INLAND} tiles inland), ifo (${hits.length} IntersectBoxes, ` +
  `${feeds.length} FeedbackBlockers from the Noria)`);
