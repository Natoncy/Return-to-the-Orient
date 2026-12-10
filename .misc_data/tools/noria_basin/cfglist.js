// Text-level editing of the <Config> children of a cfg list node (<Models>, <Particles>, ...): everything that is not
// touched keeps its bytes, so a regenerated cfg diffs cleanly.
function blocksOf(cfg, tag) {
  const at = cfg.indexOf(`<${tag}>`), close = cfg.indexOf(`</${tag}>`, at);
  if (at < 0 || close < 0) throw new Error('no <' + tag + '> list');
  const open = at + tag.length + 2, blocks = [], re = /<Config>|<\/Config>/g;
  re.lastIndex = open;
  let depth = 0, start = 0, m;
  while ((m = re.exec(cfg)) && m.index < close) {
    if (m[0] === '<Config>') { if (depth++ === 0) start = m.index; }
    else if (--depth === 0) blocks.push({ start, end: m.index + 9, text: cfg.slice(start, m.index + 9) });
  }
  return { open, close, blocks };
}
// drop the blocks test() matches (with the whitespace before them), then append `add` after the last block left,
// each one preceded by `sep`
function relist(cfg, tag, test, add, sep) {
  const L = blocksOf(cfg, tag);
  let out = '', pos = 0, prevEnd = L.open, removed = 0;
  for (const b of L.blocks) {
    if (test(b.text)) { out += cfg.slice(pos, prevEnd); pos = b.end; removed++; }
    prevEnd = b.end;
  }
  out += cfg.slice(pos, prevEnd) + add.map(a => sep + a).join('') + cfg.slice(prevEnd);
  return { text: out, removed };
}
// the Noria's water outlet: what build.js adds, and the two DLC10 basin pipes it replaced
const OUTLET = /s_noria_(basin|basin_water|spout|canal_pipe|canal_pipe_water)_lod0\.rdm|<Name>(basin|canal)_(stream|foam)<\/Name>/;
const DLC10_PIPE = /basin_building[\\/]rdm[\\/]pipe_lod0\.rdm/;
module.exports = { blocksOf, relist, OUTLET, DLC10_PIPE };
