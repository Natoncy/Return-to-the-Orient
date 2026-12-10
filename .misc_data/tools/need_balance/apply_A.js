// Applies package A of 2026-12-10 (54 values) to the mod's source files.
//   node apply_A.js <mod root>            dry run: lists every edit with its line number
//   node apply_A.js <mod root> --write    writes the files
// Every edit checks the current value first. Line endings and all other bytes stay as they are.
// A value that already has its new value is reported as "already applied" and skipped.
const fs = require('fs'), path = require('path');
const ROOT = process.argv[2];
const WRITE = process.argv[3] === '--write';
if (!ROOT) { console.error('usage: node apply_A.js <mod root> [--write]'); process.exit(2); }
const INC = 'data/config/export/main/asset/assets_includes/';
const PROD = INC + 'buildings/production/';

// [file, guid that must be in the file, [[tag, from, to], ...]] : the tag must occur exactly once with that value
const BUILDINGS = [
  [PROD + 'manufacturer/assets_smith_orient_00_base.xml', '1404008000', [['CycleTime', '120', '60']]],
  [PROD + 'manufacturer/assets_manufacturer_orient_01_ceremonial_sabers.xml', '1404000312', [['CycleTime', '120', '60']]],
  [PROD + 'manufacturer/assets_manufacturer_orient_00_base.xml', '1404000321', [['CycleTime', '120', '60']]],
  [PROD + 'manufacturer/assets_manufacturer_orient_02_chandeliers.xml', '1404000315', [['CycleTime', '120', '60']]],
  [PROD + 'manufacturer/assets_manufacturer_orient_03_hookahs.xml', '1404000316', [['CycleTime', '120', '60']]],
  [PROD + 'manufacturer/assets_manufacturer_orient_04_pearl_necklaces.xml', '1404000161', [['CycleTime', '120', '60']]],
  [PROD + 'final/assets_final_orient_03_confectioners_workshop.xml', '1404000162', [['CycleTime', '120', '60'], ['Amount', '120000', '12000']]],
  [PROD + 'final/assets_final_orient_06_perfumery.xml', '1404000294', [['CycleTime', '120', '60']]],
  [PROD + 'final/assets_final_orient_07_kaftan_tailor.xml', '1404000308', [['CycleTime', '90', '60']]],
  [PROD + 'final/assets_final_orient_05_carpet_workshop.xml', '1404000171', [['CycleTime', '90', '30']]],
  [PROD + 'assets_mining_orient_01_silver_ore_mine.xml', '1404001300', [['CycleTime', '90', '60']]],
];
const M = 'MoneyValue', H = 'HappinessValue', AM = 'Amount';
// [file, [[product, label, [[tag, from, to], ...]], ...]] : edits inside the <Item> of that <Product>
const NEEDS = [
  [INC + 'population_levels/assets_nomads.xml', [
    ['114404', 'rugs (house)', [[M, '12', '25'], [H, '8', '12']]],
    ['1400201065', 'roasted chickpeas (tent)', [[H, '16', '12']]],
    ['1404005087', 'hummus (tent)', [[M, '12', '25'], [AM, '0.0003125', '0.00015625']]],
    ['1400201044', 'spiced tea (tent)', [[M, '12', '25'], [AM, '0.00048', '0.00024']]],
  ]],
  [INC + 'population_levels/assets_envoys.xml', [
    ['1888999749', 'dates', [[AM, '0.0009375', '0.000625']]],
    ['1404000235', 'camels', [[H, '8', '4'], [AM, '0.00075', '0.0006']]],
    ['114404', 'rugs', [[M, '12', '25'], [H, '8', '6'], [AM, '0.0009', '0.0004']]],
    ['1404000206', 'consulate', [[M, '3', '10']]],
    ['1404000238', 'ceremonial sabers', [[M, '12', '45']]],
    ['1440306', 'incense (palace)', [[M, '12', '45']]],
    ['1404000253', 'kaftans', [[M, '12', '35']]],
    ['1404000283', 'turbans (palace)', [[M, '12', '35']]],
    ['1999005057', 'marzipan', [[M, '12', '30']]],
    ['1900100125', 'rose water (floor 1)', [[M, '12', '35']]],
    ['1400201056', 'candied dates (floor 1)', [[M, '12', '25']]],
    ['1404000241', 'chandeliers (floor 2)', [[M, '12', '50']]],
    ['1400201053', 'lokum (floor 2)', [[M, '12', '100']]],
    ['1404000262', 'pearl necklaces', [[M, '12', '30'], [H, '8', '2']]],
    ['1500301148', 'spice powder', [[H, '8', '2']]],
    ['1404000250', 'hookahs', [[M, '12', '40'], [H, '8', '2']]],
    ['1404000151', 'bath house', [[M, '3', '10'], [H, '8', '2']]],
    ['1404000288', 'coffee house (palace)', [[M, '3', '10'], [H, '8', '2']]],
    ['1404005059', 'oudh perfume (New Horizons ModOp)', [[M, '12', '40'], [H, '8', '2']]],
    ['1404000361', 'stall: pocket watches', [[H, '8', '1']]],
    ['1404000357', 'stall: biscuits', [[H, '8', '1']]],
    ['1404000360', 'stall: ice cream', [[H, '8', '1']]],
    ['1404000359', 'stall: gramophones', [[H, '8', '1']]],
    ['1404000364', 'stall: typewriters', [[H, '8', '1']]],
    ['1404000358', 'stall: fans', [[H, '8', '1']]],
    ['1404000363', 'stall: steam carriages', [[H, '8', '1']]],
    ['1404000362', 'stall: scooter', [[H, '8', '1']]],
  ]],
];

const count = (s, sub) => s.split(sub).length - 1;
const lineOf = (s, i) => count(s.slice(0, i), '\n') + 1;
let done = 0, skipped = 0;
const problems = [];
function replaceTag(text, tag, from, to, where, scopeStart, scopeEnd) {
  // exactly one <tag> inside [scopeStart, scopeEnd) and it must hold `from` (or already `to`)
  const scope = text.slice(scopeStart, scopeEnd);
  const open = '<' + tag + '>', close = '</' + tag + '>';
  const hits = [];
  for (let i = scope.indexOf(open); i >= 0; i = scope.indexOf(open, i + 1)) hits.push(i);
  const withFrom = hits.filter(i => scope.startsWith(open + from + close, i));
  const withTo = hits.filter(i => scope.startsWith(open + to + close, i));
  // building files hold many <Amount> tags: there the value itself must be unique; need items hold one tag each
  const pool = tag === 'Amount' && scopeStart === 0 ? withFrom.concat(withTo) : hits;
  if (pool.length !== 1) { problems.push(where + ': expected one <' + tag + '>, found ' + pool.length); return text; }
  const at = scopeStart + pool[0];
  if (withTo.includes(pool[0]) && from !== to) { console.log('  already applied  ' + where + ' ' + tag + ' = ' + to); skipped++; return text; }
  if (!withFrom.includes(pool[0])) { problems.push(where + ': <' + tag + '> is not ' + from + ' (line ' + lineOf(text, at) + ')'); return text; }
  console.log('  line ' + String(lineOf(text, at)).padStart(3) + '  ' + where.padEnd(44) + tag.padEnd(15) + from.padStart(10) + '  ->  ' + to);
  done++;
  return text.slice(0, at) + open + to + close + text.slice(at + (open + from + close).length);
}
function itemBounds(text, product, where) {
  const tag = '<Product>' + product + '</Product>';
  if (count(text, tag) !== 1) { problems.push(where + ': expected one ' + tag + ', found ' + count(text, tag)); return null; }
  const p = text.indexOf(tag), start = text.lastIndexOf('<Item>', p);
  if (start < 0 || text.slice(start + 6, p).trim() !== '') { problems.push(where + ': <Product> is not the first child of its <Item>'); return null; }
  const re = /<Item>|<\/Item>/g; re.lastIndex = start; let m, depth = 0;
  while ((m = re.exec(text))) { depth += m[0] === '<Item>' ? 1 : -1; if (depth === 0) return [start, m.index]; }
  problems.push(where + ': unbalanced <Item>'); return null;
}
const outputs = [];
for (const [rel, guid, edits] of BUILDINGS) {
  const file = path.join(ROOT, rel); let text = fs.readFileSync(file, 'utf8'); const before = text;
  console.log(rel.replace(INC, ''));
  if (!text.includes('<GUID>' + guid + '</GUID>')) { problems.push(rel + ': GUID ' + guid + ' not found'); continue; }
  for (const [tag, from, to] of edits) text = replaceTag(text, tag, from, to, guid, 0, text.length);
  outputs.push([file, before, text]);
}
for (const [rel, needs] of NEEDS) {
  const file = path.join(ROOT, rel); let text = fs.readFileSync(file, 'utf8'); const before = text;
  console.log(rel.replace(INC, ''));
  for (const [product, label, edits] of needs) for (const [tag, from, to] of edits) {
    const b = itemBounds(text, product, label); if (!b) break;
    text = replaceTag(text, tag, from, to, product + ' ' + label, b[0], b[1]);
  }
  outputs.push([file, before, text]);
}
if (problems.length) { console.error('\nNOT WRITTEN, problems:\n  ' + problems.join('\n  ')); process.exit(1); }
for (const [file, before, text] of outputs) {
  if (count(before, '\r\n') !== count(text, '\r\n') || count(before, '\n') !== count(text, '\n')) { console.error('line endings would change in ' + file); process.exit(1); }
  if (WRITE && before !== text) fs.writeFileSync(file, text);
}
console.log('\n' + (WRITE ? 'written: ' : 'dry run: ') + done + ' values in ' + outputs.filter(o => o[1] !== o[2]).length + ' files' + (skipped ? ', ' + skipped + ' already applied' : ''));
