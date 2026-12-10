// River Noria model files: the Orient Noria (data/graphics/buildings/orient/noria2/s_noria.cfg) on a river slot, built
// on Enbesa's Water Pump (riverslot_waterpump_main_01), for the irrigation source 1404004103.
//
//   node make.js            -> writes data/graphics/buildings/orient/noria_river/
//                                s_noria_river.cfg + .ifo
//                                rdm/s_noria_river_foundation_lod0.rdm   (ashlar foundation under the Noria)
//
// The far-bank station and the channel bridge across the river are the pump's work area 120271 (Slot/WorkArea,
// inherited), not part of these files. Tried and taken back on 2026-11-29: a work area with an empty AreaPathConfig
// (no bridge), with and without a bare-bank pebbles station.
//
// Local frame of a river slot building: the river is at -z (the slot's slot_main dummy sits at z -3.04, the pump's
// water level at z -3.58), the land at +z; the pump's footprint is x -2.5..2.5, z -3.5..0.5 with its
// irrigation_connector at (0/1), where the canal starts.
//
// FOOTPRINT AND CONNECTOR STAY THE PUMP'S (5x4, connector 0/0/1). The AI's canal goal is a fixed point of the river
// slot (~2.5 tiles from the slot centre = the pump's connector), not the building's connector: a Noria moved 2 tiles
// inland (footprint 5x6, connector z 3) left Beryl's canal unconnected, and the AIs' farm search over non-irrigated land
// froze the game (2026-11-29, sampled: 0x1bb4af0 / 0x1a4c950). A wider footprint is out too: the tiles beside a slot
// are river bed (RiverGrid) on almost every Orient slot.
//
// cfg: the Noria's cfg with every top-level Transformer (models, decal, particles, prop container; all sit directly
//      under the root lists) and the header bounds turned by ROT_DEG about +Y (the Noria's 6-tile length along x, its
//      water outlet to the front, +z), scaled by SCALE (6 tiles -> 5, so it fits the footprint) about the footprint's
//      front edge (z FRONT) and placed with the front at that edge, as far from the river as it goes.
//      The two pipe models are then moved so the outer pipe ends on the connector again (x 0, z PIPE_END_Z).
//      Every MODEL material gets ADJUST_TO_TERRAIN_HEIGHT 0 (user: no terrain adaption; vanilla river-slot buildings
//      are rigid too), and an ashlar FOUNDATION (own rdm, the Noria's material) fills the space under it down to
//      FOUND_DEPTH, so the river side doesn't hover over the river bed (the vanilla pump's mesh reaches 4 m down too);
//      its walls are covered by island rocks (ROCKS, a second PROPCONTAINER).
// ifo: the vanilla pump's ifo (BuildBlocker, connector, Sequences etc.); BoundingBox (incl. the foundation, like the
//      pump's), MeshBoundingBox, IntersectBoxes, FeedbackBlockers and the infolayer dummy are the Noria's, transformed
//      the same way (a 90 deg turn of an axis-aligned box = swapped x/z extents, so box rotations stay identity).
//      The pump's MeshHeightmap (its deck) is dropped; the Noria has none.
// Quaternions are standard q*v*q^-1 ([[cfg-quaternion-convention]]); new rotation = qR * q.
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '../../..');
const SRC_CFG = path.join(ROOT, 'data/graphics/buildings/orient/noria2/s_noria.cfg');
const SRC_IFO = path.join(ROOT, 'data/graphics/buildings/orient/noria2/s_noria.ifo');
const SRC_RDM = path.join(ROOT, 'data/graphics/buildings/orient/noria2/rdm/s_noria_lod0.rdm');
const PUMP_IFO = 'D:/anno_data/1800/data/dlc06/graphics/buildings/special/river_mine_colony_02/riverslot_waterpump_main_01.ifo';
const OUT_DIR = path.join(ROOT, 'data/graphics/buildings/orient/noria_river');
const FOUND_REL = 'data/graphics/buildings/orient/noria_river/rdm/s_noria_river_foundation_lod0.rdm';
const RDM = require(path.join(ROOT, '.misc_data/tools/lighthouse_foundation/rdmedit.js'));

const ROT_DEG = 90;
const SCALE = 5 / 6;               // the Noria's 6-tile length -> the pump's 5-tile footprint
const FRONT = 0.5;                 // footprint front edge (land side); the scaled Noria keeps its front there
const Z0 = -1.5;                   // unscaled placement: Noria turned, spanning z -3.5..0.5
const OFFSET = { x: 0, y: 0, z: FRONT + SCALE * (Z0 - FRONT) };
// pipes (2 MODELs of basin_building/pipe_lod0): measured in the unscaled placement the outer pipe spans x -0.59..-0.41
// (centre PIPE_X) and ends at z PIPE_END_Z, i.e. on the connector; after scaling move both pipes so it ends there again,
// centred on the connector's x 0
const PIPE_X = -0.5, PIPE_END_Z = 0.99, CONNECTOR_X = 0;
const PIPE_SHIFT = { x: CONNECTOR_X - SCALE * PIPE_X, z: (PIPE_END_Z - FRONT) * (1 - SCALE) };
// work area bridge: the channel (pump work area 120271's AreaPathConfig) follows a path baked into the island files:
// each Orient slot's work area object (1404003913) holds a 2-point BezierPath from the far-bank station's slot_station
// straight across to the river slot's slot_main (slot-local 0.86/0.48/-3.04, mining_blocker_orient_main_*.ifo). A
// slot_main dummy on the building is ignored (tried 2026-11-29, no change in game). So the bridge is continued by a
// static piece (user): the vanilla channel segment without its trestle legs (trough floor = path line, rim +0.13,
// 20 cm wide), from that end point straight in (+z) to the domed building's wall at CHANNEL_WALL_Z, CHANNEL_EMBED deep,
// through the free corridor between the big wheel (x <= 0.55) and a corner (x >= 1.1), measured by rays.
const CHANNEL_SRC = 'D:/anno_data/1800/data/dlc06/graphics/buildings/special/river_mine_colony_02/rdm/riverslot_waterpump_channel_01_lod0.rdm';
const CHANNEL_CFG = 'D:/anno_data/1800/data/dlc06/graphics/buildings/special/river_mine_colony_02/riverslot_waterpump_channel_01.cfg';
const CHANNEL_REL = 'data/graphics/buildings/orient/noria_river/rdm/s_noria_river_channel_lod0.rdm';
const SLOT_IFO = path.join(ROOT, 'data/graphics/landscape/terrain/mining_blockers/mining_blocker_orient/mining_blocker_orient_main_left.ifo');
// it leaves the wall high up, just under the cream band of the brick wall (user's red box; wall face flat from 0.4 to
// ~1.5 m) and slopes down to the bridge end: floor at CHANNEL_WALL_Y in the wall
const CHANNEL_WALL_Z = -1.09, CHANNEL_WALL_Y = 1.15, CHANNEL_EMBED = 0.08;
// foundation: the cream ashlar patch of the Noria atlas (2048x1024, px; its floor tiles, ~15 px per block), tiled
// mirror-wise so a block is ~0.15 m (user: less zoomed in than the first ~0.3 m at 50 texels/m; the Noria's own walls
// run at ~172 texels/m after scaling, whose 9 cm tiles would read as tiling, not as a foundation). The dark brick patch
// (1275..1450 x 110..250) came out almost black.
const ATLAS = [2048, 1024], BRICK = { u0: 1086, u1: 1194, v0: 734, v1: 812 };
const TEXELS_PER_M = 100;
const FOUND_DEPTH = 4.5, FOUND_INSET = 0.01; // at least FOUND_DEPTH below 0, in whole tile rows
// ground = foundation top: the Noria's 1404 ground texture (its never-loaded decal png) on a model quad
const GROUND_SRC = path.join(ROOT, 'data/graphics/buildings/orient/noria2/maps/s_noria_ground_diff_0_0_512_1024.png');
const GROUND_TEX_REL = 'data/graphics/buildings/orient/noria_river/maps/s_noria_river_ground_diff.png'; // _0.._2.dds on disk
const GROUND_RDM_REL = 'data/graphics/buildings/orient/noria_river/rdm/s_noria_river_ground_lod0.rdm';
const GROUND_Y = 0.03, GROUND_RIM = 12; // just above the terrain at the slot; px of faded rim left out
const TEXCONV = 'C:/tools/texconv.exe';
// rocks over the foundation walls (user: like the island's river beds and hills): the Enbesa hill rocks the Orient
// islands use (rock_colony02_*, cliff texture rock_colony02_01), fixed props (Flags 0, no terrain adaption) half sunk
// into the walls. Tops at most ROCK_TOP: up to 8 cm over the ground edge (user: rocks up, no bare wall strip under the
// ground edge), so along the side walls' land end their tips show a little on flat land too. Rows per wall: river side
// 3, ends 2; none on the land side with the irrigation connector. Deterministic (seeded), so a re-run gives the same rocks.
const ROCK_DIR = 'data/dlc06/graphics/props/terrain_props/rocks/rocks_colony02/';
const ROCKS = ['rock_colony02_02', 'rock_colony02_03', 'rock_colony02_05', 'rock_colony02_06', 'rock_colony02_03', 'rock_colony02_02'];
const ROCK_TOP = 0.08, ROCK_ROW = 1.15, ROCK_STEP = 1.45, ROCK_SEED = 1404004103;
// slope (user: flare the bottom rocks out like a natural rock wall): a rock centred FLARE_FROM m or more below 0 moves
// FLARE_SLOPE m outward per m of depth (user: 80 deg -> 1/tan 80 = 0.176; before 0.7 = 55 deg, then 0.35 = 71 deg),
// and each row down is ROCK_GROW bigger
const FLARE_SLOPE = 1 / Math.tan(80 * Math.PI / 180), FLARE_FROM = 0.4, ROCK_GROW = 0.25;
const flare = y => FLARE_SLOPE * Math.max(0, -y - FLARE_FROM);
// gap fill (user: more rocks in the gaps): smaller rocks where rays straight at a wall still hit the wall
const FILLERS = ['rock_colony02_05', 'rock_colony02_03', 'rock_colony02_02', 'rock_colony02_05'];
const FILL_STEP = 0.2, FILL_COVER = 0.97, FILL_MAX = 40, FILL_SCALE = [0.35, 0.75];
// view rays for the gap check come from RAY_ELEV above the horizon (game camera), RAY_LEN m out
const RAY_ELEV = 40 * Math.PI / 180, RAY_C = Math.cos(RAY_ELEV), RAY_S = Math.sin(RAY_ELEV), RAY_LEN = 6;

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
// a point of the Noria's own frame -> river-slot frame
const xp = (x, y, z) => { const [rx, rz] = rot(x, z); return [SCALE * rx + OFFSET.x, SCALE * y + OFFSET.y, SCALE * rz + OFFSET.z]; };
const xe = (ex, ey, ez) => { if (swapXZ) [ex, ez] = [ez, ex]; return [SCALE * ex, SCALE * ey, SCALE * ez]; }; // box extents

// ---- the Noria's ground rectangle: its cfg DECAL (own frame, Extents hx/hz) in the river-slot frame. The decal never
// showed in game (a 1404-converter png ground without _0.dds); the ground model below takes its place.
const SRC_TEXT = fs.readFileSync(SRC_CFG, 'latin1');
const DECAL = (() => { const d = /<ConfigType>DECAL<\/ConfigType>[\s\S]*?<Extents\.x>([^<]*)<\/Extents\.x>[\s\S]*?<Extents\.z>([^<]*)<\/Extents\.z>/.exec(SRC_TEXT); return { hx: +d[1], hz: +d[2] }; })();
const GR = (() => { const a = xp(-DECAL.hx, 0, -DECAL.hz), b = xp(DECAL.hx, 0, DECAL.hz); return { x0: Math.min(a[0], b[0]), x1: Math.max(a[0], b[0]), z0: Math.min(a[2], b[2]), z1: Math.max(a[2], b[2]) }; })();

// mesh builder on an rdm template (stride 24, P4h_N4b_G4b_B4b_T2h); uvs in texture px
function meshBuilder(tmpl, tex) {
  const nb = n => { const x = n.map(q => Math.max(0, Math.min(255, Math.round((q + 1) / 2 * 255)))); return [x[0], x[1], x[2], x[2] < 128 ? 1 : 0]; };
  const norm = v => { const l = Math.hypot(...v) || 1; return v.map(q => q / l); };
  const verts = [], idx = [];
  const vert = (p, n, t, bt, uv) => {
    const v = Buffer.from(tmpl); RDM.setP(v, p);
    [nb(n), nb(t), nb(bt)].forEach((bytes, k) => bytes.forEach((q, j) => v.writeUInt8(q, 8 + k * 4 + j)));
    RDM.setUV(v, [uv[0] / tex[0], uv[1] / tex[1]]);
    verts.push(v); return verts.length - 1;
  };
  // quad TL, TR, BR, BL (counter-clockwise seen from the outside) with uvs; T = -dP/du, B = -dP/dv (vanilla)
  const quad = (P, UV, n) => { // dP/du, dP/dv from the two edges at P[0] (any uv orientation)
    const E1 = [0, 1, 2].map(k => P[1][k] - P[0][k]), E2 = [0, 1, 2].map(k => P[3][k] - P[0][k]);
    const u1 = UV[1][0] - UV[0][0], v1 = UV[1][1] - UV[0][1], u2 = UV[3][0] - UV[0][0], v2 = UV[3][1] - UV[0][1], r = 1 / (u1 * v2 - u2 * v1);
    const t = norm([0, 1, 2].map(k => -(E1[k] * v2 - E2[k] * v1) * r)), bt = norm([0, 1, 2].map(k => -(E2[k] * u1 - E1[k] * u2) * r));
    const i = P.map((p, k) => vert(p, n, t, bt, UV[k]));
    idx.push(i[0], i[3], i[2], i[0], i[2], i[1]); // e1 x e2 along n
  };
  return { verts, idx, quad };
}
// write only when the content changed: the running game keeps the mod's files open, and rewriting an unchanged file
// then fails with a lock error (2026-11-29)
function writeIfChanged(file, data) {
  const buf = Buffer.isBuffer(data) ? data : Buffer.from(data, 'latin1');
  if (fs.existsSync(file) && fs.readFileSync(file).equals(buf)) return false;
  fs.mkdirSync(path.dirname(file), { recursive: true });
  fs.writeFileSync(file, buf);
  return true;
}
function saveMesh(M, mb, rel, min, max) {
  M.verts = mb.verts; M.idx = mb.idx;
  const tmp = path.join(require('os').tmpdir(), 'noria_river_' + path.basename(rel));
  RDM.save(M, tmp);
  const f = fs.readFileSync(tmp);
  fs.rmSync(tmp, { force: true });
  [...min, ...max].forEach((v, k) => f.writeFloatLE(v, M.m.entry + 28 + k * 4)); // Meta bbox
  writeIfChanged(path.join(ROOT, rel), f);
}

// ---- foundation mesh: open box (4 ashlar sides) under the ground rectangle, from the ground's height down
function makeFoundation() {
  const M = RDM.load(SRC_RDM), mb = meshBuilder(M.verts[0], ATLAS);
  const x0 = GR.x0 + FOUND_INSET, x1 = GR.x1 - FOUND_INSET, z0 = GR.z0 + FOUND_INSET, z1 = GR.z1 - FOUND_INSET;
  const TW = (BRICK.u1 - BRICK.u0) / TEXELS_PER_M, TH = (BRICK.v1 - BRICK.v0) / TEXELS_PER_M;
  const FOUND_ROWS = Math.ceil((FOUND_DEPTH + GROUND_Y) / TH), bottom = GROUND_Y - FOUND_ROWS * TH;
  const sides = [ // A -> B with the outward normal = (B - A) x up
    [[x0, z1], [x1, z1], [0, 0, 1]], [[x1, z1], [x1, z0], [1, 0, 0]], [[x1, z0], [x0, z0], [0, 0, -1]], [[x0, z0], [x0, z1], [-1, 0, 0]]];
  for (const [A, B, n] of sides) {
    const L = Math.hypot(B[0] - A[0], B[1] - A[1]), cols = Math.max(1, Math.round(L / TW));
    for (let j = 0; j < cols; j++) for (let i = 0; i < FOUND_ROWS; i++) {
      const f0 = j / cols, f1 = (j + 1) / cols, yt = GROUND_Y - i * TH, yb = GROUND_Y - (i + 1) * TH;
      const at = f => [A[0] + (B[0] - A[0]) * f, A[1] + (B[1] - A[1]) * f];
      const [pa, pb] = [at(f0), at(f1)];
      const uL = j % 2 ? BRICK.u1 : BRICK.u0, uR = j % 2 ? BRICK.u0 : BRICK.u1, vT = i % 2 ? BRICK.v1 : BRICK.v0, vB = i % 2 ? BRICK.v0 : BRICK.v1;
      mb.quad([[pa[0], yt, pa[1]], [pb[0], yt, pb[1]], [pb[0], yb, pb[1]], [pa[0], yb, pa[1]]], [[uL, vT], [uR, vT], [uR, vB], [uL, vB]], n);
    }
  }
  saveMesh(M, mb, FOUND_REL, [x0, bottom, z0], [x1, GROUND_Y, z1]);
  return { min: [x0, bottom, z0], max: [x1, GROUND_Y, z1], verts: mb.verts.length, tris: mb.idx.length / 3 };
}
const found = makeFoundation();

// ---- ground: the Noria's own ground texture (its decal) on a quad at GROUND_Y over the whole ground rectangle = the
// foundation's top. Decal mapping u along +x, v along -z of the Noria's own frame; the texture's faded rim (alpha 0,
// GROUND_RIM px) is left out and its alpha forced to 255, so the model shader's alpha test can't cut holes.
function makeGround() {
  const PNG = require(path.join(ROOT, '.misc_data/tools/ornament_icons/png.js'));
  const g = PNG.decode(GROUND_SRC), W = g.w, H = g.h;
  // texture: opaque copy -> BC7 _0 (full size), _1, _2 (halved), each with mips, like the Noria's own maps
  const px = Buffer.alloc(W * H * 4);
  for (let i = 0; i < W * H; i++) { for (let k = 0; k < 3; k++) px[i * 4 + k] = g.px[i * g.ch + Math.min(k, g.ch - 1)]; px[i * 4 + 3] = 255; }
  const tmp = fs.mkdtempSync(path.join(require('os').tmpdir(), 'noria_ground_')), png = path.join(tmp, 'g.png');
  PNG.encode(png, W, H, 4, px);
  const maps = path.join(ROOT, path.dirname(GROUND_TEX_REL));
  fs.mkdirSync(maps, { recursive: true });
  [0, 1, 2].forEach(l => {
    require('child_process').execFileSync(TEXCONV, ['-nologo', '-y', '-f', 'BC7_UNORM', '-m', '0', '-w', String(W >> l), '-h', String(H >> l), '-o', tmp, png], { stdio: 'pipe' });
    writeIfChanged(path.join(maps, path.basename(GROUND_TEX_REL, '.png') + '_' + l + '.dds'), fs.readFileSync(path.join(tmp, 'g.dds')));
  });
  fs.rmSync(tmp, { recursive: true, force: true });
  // mesh
  const M = RDM.load(SRC_RDM), mb = meshBuilder(M.verts[0], [W, H]);
  const uv = (X, Z) => { // river frame -> Noria frame -> decal uv -> px inside the rim
    const zo = (X - OFFSET.x) / SCALE, xo = -(Z - OFFSET.z) / SCALE; // inverse of xp() for the 90 deg turn
    const u = (xo + DECAL.hx) / (2 * DECAL.hx), v = (DECAL.hz - zo) / (2 * DECAL.hz);
    return [GROUND_RIM + u * (W - 2 * GROUND_RIM), GROUND_RIM + v * (H - 2 * GROUND_RIM)];
  };
  if (Math.round(Math.abs(s)) !== 1 || s < 0) throw new Error('ground uv inverse assumes ROT_DEG 90');
  const P = [[GR.x0, GROUND_Y, GR.z0], [GR.x1, GROUND_Y, GR.z0], [GR.x1, GROUND_Y, GR.z1], [GR.x0, GROUND_Y, GR.z1]];
  mb.quad(P, P.map(p => uv(p[0], p[2])), [0, 1, 0]);
  saveMesh(M, mb, GROUND_RDM_REL, [GR.x0, GROUND_Y, GR.z0], [GR.x1, GROUND_Y, GR.z1]);
}
makeGround();

// ---- rocks against the foundation walls (PROPs, river-slot frame)
function placeRocks(F) {
  const { readStruct } = require(path.join(ROOT, '.misc_data/tools/rdm_compact/rdmio.js'));
  const V = 'D:/anno_data/1800/', bounds = {};
  for (const r of new Set(ROCKS)) { // mesh bounds of each rock
    const mesh = /<MeshFileName>([^<]*)</.exec(fs.readFileSync(V + ROCK_DIR + r + '.prp', 'latin1'))[1];
    const st = readStruct(V + mesh), lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
    for (const m of st.metas) for (let i = 0; i < m.vcount; i++)
      for (let k = 0; k < 3; k++) { const v = RDM.half(st.b.readUInt16LE(m.vb + i * m.stride + k * 2)); lo[k] = Math.min(lo[k], v); hi[k] = Math.max(hi[k], v); }
    bounds[r] = { lo, hi };
  }
  let seed = ROCK_SEED; // mulberry32
  const rnd = () => { seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  const [x0, , z0] = F.min, [x1, , z1] = F.max;
  // no rocks on the land side (+z) with the irrigation connector (user)
  const walls = [ // A -> B, outward normal, rows
    { A: [x0, z0], B: [x1, z0], n: [0, -1], rows: 3 },             // river side
    { A: [x1, z0], B: [x1, z1], n: [1, 0], rows: 2 },
    { A: [x0, z1], B: [x0, z0], n: [-1, 0], rows: 2 }];
  const props = [], lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
  // a rock with its bbox centre C (xz) at height yc, rotated yaw, scaled sc
  const add = (rock, C, top, sc, yaw) => {
    const b = bounds[rock], rH = Math.max(b.hi[0] - b.lo[0], b.hi[2] - b.lo[2]) / 2 * sc, py = Math.min(top, ROCK_TOP) - b.hi[1] * sc;
    const cx = (b.lo[0] + b.hi[0]) / 2 * sc, cz = (b.lo[2] + b.hi[2]) / 2 * sc, cy = Math.cos(yaw), sy = Math.sin(yaw);
    const pos = [C[0] - (cx * cy + cz * sy), py, C[1] - (-cx * sy + cz * cy)];
    props.push({ rock, file: ROCK_DIR + rock + '.prp', pos, q: [0, Math.sin(yaw / 2), 0, Math.cos(yaw / 2)], sc, yaw });
    [[C[0] - rH, py + b.lo[1] * sc, C[1] - rH], [C[0] + rH, py + b.hi[1] * sc, C[1] + rH]].forEach(p => p.forEach((v, k) => { lo[k] = Math.min(lo[k], v); hi[k] = Math.max(hi[k], v); }));
  };
  // vertical centre of a rock whose top is at `top`
  const yc = (rock, top, sc) => { const b = bounds[rock]; return Math.min(top, ROCK_TOP) - b.hi[1] * sc + (b.lo[1] + b.hi[1]) / 2 * sc; };
  for (const w of walls) {
    const L = Math.hypot(w.B[0] - w.A[0], w.B[1] - w.A[1]), cnt = Math.max(1, Math.round(L / ROCK_STEP));
    for (let r = 0; r < w.rows; r++) for (let k = 0; k < cnt; k++) {
      const t = (k + (r % 2 ? 0.5 : 0) + (rnd() - 0.5) * 0.3) / cnt;
      const rock = ROCKS[Math.floor(rnd() * ROCKS.length)], sc = (0.75 + rnd() * 0.3) * (1 + ROCK_GROW * r), yaw = rnd() * 2 * Math.PI;
      const P = [w.A[0] + (w.B[0] - w.A[0]) * t, w.A[1] + (w.B[1] - w.A[1]) * t];
      const top = ROCK_TOP - r * ROCK_ROW - rnd() * 0.15, f = flare(yc(rock, top, sc));
      add(rock, [P[0] + w.n[0] * f, P[1] + w.n[1] * f], top, sc, yaw);
    }
  }
  // the two river corners: rocks pushed out diagonally, so the slope runs round the corner
  {
    let cseed = ROCK_SEED + 2;
    const crnd = () => { cseed = cseed + 0x6D2B79F5 | 0; let t = Math.imul(cseed ^ cseed >>> 15, 1 | cseed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
    for (const [cx, cz, nx] of [[x0, z0, -1], [x1, z0, 1]]) for (let r = 0; r < 2; r++) {
      const rock = ROCKS[Math.floor(crnd() * ROCKS.length)], sc = (0.75 + crnd() * 0.3) * (1 + ROCK_GROW * r), yaw = crnd() * 2 * Math.PI;
      const top = ROCK_TOP - r * ROCK_ROW - crnd() * 0.15, f = flare(yc(rock, top, sc)) * Math.SQRT1_2;
      add(rock, [cx + nx * f, cz - f], top, sc, yaw);
    }
  }
  const main = props.length;
  // ---- gap fill: view rays at each wall (every FILL_STEP m, from just under the ground edge down to the wall's last
  // row); where the wall still shows, add a small rock at the biggest uncovered cluster, until FILL_COVER or FILL_MAX
  const tris = {}; // rock -> Float32Array of triangle vertices (mesh space)
  const meshTris = r => {
    if (tris[r]) return tris[r];
    const st = readStruct(V + /<MeshFileName>([^<]*)</.exec(fs.readFileSync(V + ROCK_DIR + r + '.prp', 'latin1'))[1]), out = [];
    for (const m of st.metas) for (let i = 0; i < m.icount; i++) {
      const vi = m.isize === 4 ? st.b.readUInt32LE(m.ib + i * 4) : st.b.readUInt16LE(m.ib + i * 2);
      for (let k = 0; k < 3; k++) out.push(RDM.half(st.b.readUInt16LE(m.vb + vi * m.stride + k * 2)));
    }
    return (tris[r] = Float32Array.from(out));
  };
  const world = p => { // prop -> world triangles + bounding sphere
    const t = meshTris(p.rock), w = new Float32Array(t.length), cy = Math.cos(p.yaw), sy = Math.sin(p.yaw);
    let c = [0, 0, 0];
    for (let i = 0; i < t.length; i += 3) {
      const x = t[i] * p.sc, y = t[i + 1] * p.sc, z = t[i + 2] * p.sc;
      w[i] = x * cy + z * sy + p.pos[0]; w[i + 1] = y + p.pos[1]; w[i + 2] = -x * sy + z * cy + p.pos[2];
    }
    for (let i = 0; i < w.length; i += 3) for (let k = 0; k < 3; k++) c[k] += w[i + k] / (w.length / 3);
    let r = 0; for (let i = 0; i < w.length; i += 3) r = Math.max(r, Math.hypot(w[i] - c[0], w[i + 1] - c[1], w[i + 2] - c[2]));
    return { w, c, r };
  };
  const hit = (W, o, d, tmax) => { // Moller-Trumbore, any hit with 0 < t < tmax
    const ocx = o[0] - W.c[0], ocy = o[1] - W.c[1], ocz = o[2] - W.c[2], b = ocx * d[0] + ocy * d[1] + ocz * d[2];
    if (b * b - (ocx * ocx + ocy * ocy + ocz * ocz - W.r * W.r) < 0) return false;
    const w = W.w;
    for (let i = 0; i < w.length; i += 9) {
      const e1x = w[i + 3] - w[i], e1y = w[i + 4] - w[i + 1], e1z = w[i + 5] - w[i + 2], e2x = w[i + 6] - w[i], e2y = w[i + 7] - w[i + 1], e2z = w[i + 8] - w[i + 2];
      const px = d[1] * e2z - d[2] * e2y, py = d[2] * e2x - d[0] * e2z, pz = d[0] * e2y - d[1] * e2x, det = e1x * px + e1y * py + e1z * pz;
      if (Math.abs(det) < 1e-9) continue;
      const inv = 1 / det, tx = o[0] - w[i], ty = o[1] - w[i + 1], tz = o[2] - w[i + 2], u = (tx * px + ty * py + tz * pz) * inv;
      if (u < 0 || u > 1) continue;
      const qx = ty * e1z - tz * e1y, qy = tz * e1x - tx * e1z, qz = tx * e1y - ty * e1x, v = (d[0] * qx + d[1] * qy + d[2] * qz) * inv;
      if (v < 0 || u + v > 1) continue;
      const tt = (e2x * qx + e2y * qy + e2z * qz) * inv;
      if (tt > 0 && tt < tmax) return true;
    }
    return false;
  };
  const W = props.map(world), samples = [];
  walls.forEach((w, wi) => {
    const L = Math.hypot(w.B[0] - w.A[0], w.B[1] - w.A[1]), depth = w.rows * ROCK_ROW;
    for (let a = FILL_STEP / 2; a < L; a += FILL_STEP) for (let y = -0.05; y > -depth; y -= FILL_STEP) {
      const P = [w.A[0] + (w.B[0] - w.A[0]) * a / L, y, w.A[1] + (w.B[1] - w.A[1]) * a / L];
      const v = [w.n[0] * RAY_C, RAY_S, w.n[1] * RAY_C]; // from the wall point out and up towards the camera
      samples.push({ wi, a, y, P, o: [P[0] + v[0] * RAY_LEN, y + v[1] * RAY_LEN, P[2] + v[2] * RAY_LEN], d: v.map(q => -q), covered: false });
    }
  });
  const test = (S, list) => { for (const X of list) if (hit(X, S.o, S.d, RAY_LEN)) return true; return false; };
  for (const S of samples) S.covered = test(S, W);
  const cover0 = samples.filter(S => S.covered).length / samples.length;
  let fseed = ROCK_SEED + 1;
  const frnd = () => { fseed = fseed + 0x6D2B79F5 | 0; let t = Math.imul(fseed ^ fseed >>> 15, 1 | fseed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  while (props.length - main < FILL_MAX) {
    const open = samples.filter(S => !S.covered);
    if (open.length / samples.length <= 1 - FILL_COVER) break;
    let best = null, bestN = -1; // the open sample with the most open neighbours (same wall, within 0.6 m)
    for (const S of open) { let n = 0; for (const T of open) if (T.wi === S.wi && Math.hypot(T.a - S.a, T.y - S.y) < 0.6) n++; if (n > bestN) { bestN = n; best = S; } }
    const w = walls[best.wi], rock = FILLERS[Math.floor(frnd() * FILLERS.length)], b = bounds[rock] || (bounds[rock] = (() => {
      const st = readStruct(V + /<MeshFileName>([^<]*)</.exec(fs.readFileSync(V + ROCK_DIR + rock + '.prp', 'latin1'))[1]), l = [1e9, 1e9, 1e9], h = [-1e9, -1e9, -1e9];
      for (const m of st.metas) for (let i = 0; i < m.vcount; i++) for (let k = 0; k < 3; k++) { const v = RDM.half(st.b.readUInt16LE(m.vb + i * m.stride + k * 2)); l[k] = Math.min(l[k], v); h[k] = Math.max(h[k], v); }
      return { lo: l, hi: h };
    })());
    // cluster centre and size
    const near = open.filter(T => T.wi === best.wi && Math.hypot(T.a - best.a, T.y - best.y) < 0.6);
    const ca = near.reduce((s, T) => s + T.a, 0) / near.length, cyy = near.reduce((s, T) => s + T.y, 0) / near.length;
    const size = Math.max(b.hi[0] - b.lo[0], b.hi[1] - b.lo[1], b.hi[2] - b.lo[2]);
    const sc = Math.min(FILL_SCALE[1], Math.max(FILL_SCALE[0], (0.5 + 0.12 * near.length) / size)), yaw = frnd() * 2 * Math.PI;
    const L = Math.hypot(w.B[0] - w.A[0], w.B[1] - w.A[1]), P = [w.A[0] + (w.B[0] - w.A[0]) * ca / L, w.A[1] + (w.B[1] - w.A[1]) * ca / L];
    const cx = (b.lo[0] + b.hi[0]) / 2 * sc, cz = (b.lo[2] + b.hi[2]) / 2 * sc, co = Math.cos(yaw), si = Math.sin(yaw);
    // where the view ray from the gap crosses the slope (offset flare(y) at height y): s along the ray
    const sr = FLARE_SLOPE * Math.max(0, -cyy - FLARE_FROM) / (RAY_C + FLARE_SLOPE * RAY_S), h = sr * RAY_C + 0.05, yq = cyy + sr * RAY_S;
    const py = Math.min(yq - (b.lo[1] + b.hi[1]) / 2 * sc, ROCK_TOP - b.hi[1] * sc);
    const C = [P[0] + w.n[0] * h, P[1] + w.n[1] * h];
    const p = { rock, file: ROCK_DIR + rock + '.prp', pos: [C[0] - (cx * co + cz * si), py, C[1] - (-cx * si + cz * co)], q: [0, Math.sin(yaw / 2), 0, Math.cos(yaw / 2)], sc, yaw };
    const X = world(p);
    let gained = 0;
    for (const S of open) if (hit(X, S.o, S.d, RAY_LEN)) { S.covered = true; gained++; }
    best.covered = best.covered || gained === 0; // never pick the same unreachable spot twice
    if (!gained) continue;
    props.push(p); W.push(X);
    for (let i = 0; i < X.w.length; i += 3) for (let k = 0; k < 3; k++) { lo[k] = Math.min(lo[k], X.w[i + k]); hi[k] = Math.max(hi[k], X.w[i + k]); }
  }
  const cover1 = samples.filter(S => S.covered).length / samples.length;
  return { props, min: lo, max: hi, main, cover0, cover1, samples: samples.length };
}
const rocks = placeRocks(found);

// ---- bridge end piece: the vanilla channel segment minus its legs, from the baked path's end into the Noria's wall
function makeChannel() {
  const t = fs.readFileSync(SLOT_IFO, 'latin1').replace(/\s+/g, ' ');
  const m = /<Name>slot_main<\/Name> <Position> <xf>([^<]*)<\/xf> <yf>([^<]*)<\/yf> <zf>([^<]*)<\/zf>/.exec(t);
  if (!m) throw new Error('no slot_main in ' + SLOT_IFO);
  const E = [+m[1], +m[2], +m[3]];
  const M = RDM.load(CHANNEL_SRC), verts = [], idx = [], remap = new Map();
  for (let i = 0; i < M.idx.length; i += 3) { // keep the trough and its keel beam, drop the trestle legs (all below -0.2)
    const tri = [M.idx[i], M.idx[i + 1], M.idx[i + 2]];
    if (tri.some(v => RDM.P(M.verts[v])[1] < -0.2)) continue;
    for (const v of tri) { if (!remap.has(v)) { remap.set(v, verts.length); verts.push(M.verts[v]); } idx.push(remap.get(v)); }
  }
  const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
  for (const v of verts) RDM.P(v).forEach((q, k) => { lo[k] = Math.min(lo[k], q); hi[k] = Math.max(hi[k], q); });
  saveMesh(M, { verts, idx }, CHANNEL_REL, lo, hi);
  // mesh x (the trough's length) -> slot +z: yaw -90 deg (x' = -z, z' = x), then pitched up by a about the slot x axis
  // (R_x(-a) takes +z to (0, sin a, cos a)); uniform scale to reach CHANNEL_EMBED into the wall
  const dy = CHANNEL_WALL_Y - E[1], dz = CHANNEL_WALL_Z - E[2], a = Math.atan2(dy, dz), dir = [0, Math.sin(a), Math.cos(a)];
  const len = Math.hypot(dy, dz) + CHANNEL_EMBED, sc = len / (hi[0] - lo[0]);
  const q = qmul([Math.sin(-a / 2), 0, 0, Math.cos(-a / 2)], [0, -Math.SQRT1_2, 0, Math.SQRT1_2]);
  const cx = (lo[0] + hi[0]) / 2, cz = (lo[2] + hi[2]) / 2;
  const pos = [E[0] + cz * sc, E[1] + dir[1] * (len / 2 - cx * sc), E[2] + dir[2] * (len / 2 - cx * sc)];
  return { pos, q, sc, deg: a * 180 / Math.PI, verts: verts.length, tris: idx.length / 3,
    min: [pos[0] - hi[2] * sc, E[1] - 0.25, E[2]], max: [pos[0] - lo[2] * sc, E[1] + dy + 0.25, E[2] + dz + CHANNEL_EMBED] };
}
const channel = makeChannel();
const under = { min: found.min.map((v, k) => Math.min(v, rocks.min[k], channel.min[k])), max: found.max.map((v, k) => Math.max(v, rocks.max[k], channel.max[k])) };

// ---- cfg
// The Noria's own water outlet (stone basin on the house wall, wooden spout and canal trough: ../noria_basin) hangs
// on its connector in front of the house. The River Noria's connector is a fixed point of the slot (0/1), in front of
// the pool, where there is no wall for it: it keeps the two DLC10 basin pipes the Noria had until 2026-12-10
// (dlc10_pipes.cfgpart = those two MODEL blocks in the Noria's frame), which the pipe step below moves onto the connector.
const src = (() => {
  const { relist, OUTLET } = require('../noria_basin/cfglist.js');
  const pipes = fs.readFileSync(path.join(__dirname, 'dlc10_pipes.cfgpart'), 'latin1').replace(/\r?\n/g, '\r\n');
  let t = fs.readFileSync(SRC_CFG, 'latin1');
  t = relist(t, 'Models', b => OUTLET.test(b), [pipes], '\r\n\r\n\t\t').text;
  return relist(t, 'Particles', b => OUTLET.test(b), [], '').text;
})();
// the building MODEL block, cloned before the transform pass for the foundation
const modelBlock = (() => {
  const at = src.indexOf('<FileName>data/graphics/buildings/orient/noria2/rdm/s_noria_lod0.rdm</FileName>');
  const start = src.lastIndexOf('<Config>', src.lastIndexOf('<ConfigType>MODEL</ConfigType>', at));
  let depth = 0; const re = /<(\/?)Config>/g; re.lastIndex = start; let m;
  while ((m = re.exec(src))) { depth += m[1] ? -1 : 1; if (!depth) return src.slice(start, m.index + 9); }
  throw new Error('building MODEL block not closed');
})();
let cfg = src, n = 0;
cfg = cfg.replace(/<Transformer>([\s\S]*?)<\/Transformer>/g, (whole, body) => {
  const get = k => { const m = new RegExp('<' + esc(k) + '>([^<]*)<').exec(body); return m ? +m[1] : (k === 'Rotation.w' || k === 'Scale' ? 1 : 0); };
  const set = (b, k, v) => b.replace(new RegExp('(<' + esc(k) + '>)[^<]*(<)'), '$1' + fmt(v) + '$2');
  const p = xp(get('Position.x'), get('Position.y'), get('Position.z'));
  const q = qmul(qR, [get('Rotation.x'), get('Rotation.y'), get('Rotation.z'), get('Rotation.w')]);
  let b = body;
  b = set(b, 'Position.x', p[0]); b = set(b, 'Position.y', p[1]); b = set(b, 'Position.z', p[2]);
  b = set(b, 'Rotation.x', q[0]); b = set(b, 'Rotation.y', q[1]); b = set(b, 'Rotation.z', q[2]); b = set(b, 'Rotation.w', q[3]);
  if (!/<Scale>/.test(b)) throw new Error('Transformer without <Scale>');
  b = set(b, 'Scale', get('Scale') * SCALE);
  n++;
  return '<Transformer>' + b + '</Transformer>';
});
if (n !== 15) console.warn('note: transformed', n, 'Transformers (15 expected for s_noria.cfg)');
// pipes onto the connector
let pipes = 0;
cfg = cfg.replace(/(<FileName>[^<]*pipe_lod0\.rdm<\/FileName>[\s\S]*?<Transformer>)([\s\S]*?)(<\/Transformer>)/g, (w, a, body, z) => {
  for (const [k, d] of [['Position.x', PIPE_SHIFT.x], ['Position.z', PIPE_SHIFT.z]])
    body = body.replace(new RegExp('(<' + esc(k) + '>)([^<]*)(<)'), (m, o, v, cl) => o + fmt(+v + d) + cl);
  pipes++;
  return a + body + z;
});
if (pipes !== 2) throw new Error('pipes moved: ' + pipes + ' (2 expected)');
// no terrain adaption on any MODEL material
const adj = (cfg.match(/<ADJUST_TO_TERRAIN_HEIGHT>1</g) || []).length;
cfg = cfg.replace(/<ADJUST_TO_TERRAIN_HEIGHT>1</g, '<ADJUST_TO_TERRAIN_HEIGHT>0<');
// foundation and ground MODELs: the building's block (material, LOD infos) with their own mesh and no transform;
// the ground gets its own diffuse and no atlas-bound maps (normal, metal/parallax, glow, night glow)
{
  const block = (rel, mat) => {
    let fb = modelBlock.replace(/<FileName>[^<]*<\/FileName>/, '<FileName>' + rel + '</FileName>')
      .replace(/<ADJUST_TO_TERRAIN_HEIGHT>1</g, '<ADJUST_TO_TERRAIN_HEIGHT>0<');
    fb = once(fb, /<Transformer>[\s\S]*?<\/Transformer>/, () => '<Transformer>\n\t\t\t\t<Config>\n\t\t\t\t\t<ConfigType>ORIENTATION_TRANSFORM</ConfigType>\n' +
      ['Position.x', 'Position.y', 'Position.z', 'Rotation.x', 'Rotation.y', 'Rotation.z'].map(k => `\t\t\t\t\t<${k}>0</${k}>\n`).join('') +
      '\t\t\t\t\t<Rotation.w>1</Rotation.w>\n\t\t\t\t\t<Scale>1</Scale>\n\t\t\t\t</Config>\n\t\t\t</Transformer>', rel + ' Transformer');
    for (const [k, v] of Object.entries(mat)) fb = once(fb, new RegExp('(<' + k + '>)[^<]*(<)'), (w, a, b) => a + v + b, rel + ' ' + k);
    return '\t' + fb + '\n\n';
  };
  const ground = block(GROUND_RDM_REL, { cModelDiffTex: GROUND_TEX_REL, NORMAL_ENABLED: 0, METALLIC_TEX_ENABLED: 0, PARALLAX_MAPPING_ENABLED: 0, GLOW_ENABLED: 0, NIGHT_GLOW_ENABLED: 0 });
  // bridge end piece with the vanilla channel's own material (no terrain adaption, like vanilla)
  const mats = /<Materials>[\s\S]*?<\/Materials>/.exec(fs.readFileSync(CHANNEL_CFG, 'latin1'))[0];
  if (/ADJUST_TO_TERRAIN_HEIGHT>1/.test(mats)) throw new Error('channel material adapts to terrain');
  const tr = [['Position.x', channel.pos[0]], ['Position.y', channel.pos[1]], ['Position.z', channel.pos[2]], ['Rotation.x', channel.q[0]],
    ['Rotation.y', channel.q[1]], ['Rotation.z', channel.q[2]], ['Rotation.w', channel.q[3]], ['Scale', channel.sc]];
  const channelBlock = '\t\t<Config>\n\t\t\t<ConfigType>MODEL</ConfigType>\n\t\t\t<IgnoreRuinState>0</IgnoreRuinState>\n' +
    '\t\t\t<FileName>' + CHANNEL_REL + '</FileName>\n\t\t\t<Name></Name>\n\t\t\t<Transformer>\n\t\t\t\t<Config>\n' +
    '\t\t\t\t\t<ConfigType>ORIENTATION_TRANSFORM</ConfigType>\n' + tr.map(([k, v]) => `\t\t\t\t\t<${k}>${fmt(v)}</${k}>\n`).join('') +
    '\t\t\t\t</Config>\n\t\t\t</Transformer>\n' + mats.replace(/\r?\n/g, '\n') + '\n\t\t</Config>\n\n';
  cfg = once(cfg, /<\/Models>/, () => block(FOUND_REL, {}) + ground + channelBlock + '\t</Models>', '</Models>');
}
// rocks: a second PROPCONTAINER (identity transform, no terrain adaption) with fixed PROPs
{
  const prop = p => '\t\t\t\t<Config>\n\t\t\t\t\t<ConfigType>PROP</ConfigType>\n\t\t\t\t\t<FileName>' + p.file + '</FileName>\n' +
    [['Position.x', p.pos[0]], ['Position.y', p.pos[1]], ['Position.z', p.pos[2]], ['Rotation.x', p.q[0]], ['Rotation.y', p.q[1]], ['Rotation.z', p.q[2]],
      ['Rotation.w', p.q[3]], ['Scale.x', p.sc], ['Scale.y', p.sc], ['Scale.z', p.sc]].map(([k, v]) => `\t\t\t\t\t<${k}>${fmt(v)}</${k}>\n`).join('') +
    '\t\t\t\t\t<Flags>0</Flags>\n\t\t\t\t</Config>\n';
  const box = '\t\t<Config>\n\t\t\t<ConfigType>PROPCONTAINER</ConfigType>\n\t\t\t<VariationEnabled>0</VariationEnabled>\n' +
    '\t\t\t<VariationProbability>100</VariationProbability>\n\t\t\t<AllowYScale>0</AllowYScale>\n\t\t\t<AdaptTerrainHeight>0</AdaptTerrainHeight>\n' +
    '\t\t\t<Transformer>\n\t\t\t\t<Config>\n\t\t\t\t\t<ConfigType>ORIENTATION_TRANSFORM</ConfigType>\n\t\t\t\t\t<Conditions>0</Conditions>\n' +
    ['Position.x', 'Position.y', 'Position.z', 'Rotation.x', 'Rotation.y', 'Rotation.z'].map(k => `\t\t\t\t\t<${k}>0</${k}>\n`).join('') +
    '\t\t\t\t\t<Rotation.w>1</Rotation.w>\n\t\t\t\t\t<Scale>1</Scale>\n\t\t\t\t</Config>\n\t\t\t</Transformer>\n\t\t\t<Name />\n' +
    '\t\t\t<Props>\n' + rocks.props.map(prop).join('') + '\t\t\t</Props>\n\t\t</Config>\n';
  cfg = once(cfg, /<\/PropContainers>/, () => box + '\t</PropContainers>', '</PropContainers>');
}
// header bounds: the scaled Noria; Center/Extent (= ifo BoundingBox) also take in the foundation, like the vanilla pump
let bbox; // [center, extent] of the scaled Noria incl. foundation
{
  const cut = cfg.search(/<(Sequences|Models|Lights|Particles|PropContainers|Decals|Files|Dummies)>/);
  let head = cfg.slice(0, cut);
  for (const p of ['', 'Mesh']) {
    const g = k => { const m = new RegExp('<' + esc(k) + '>([^<]*)<').exec(head); if (!m) throw new Error('no ' + k + ' in the cfg header'); return +m[1]; };
    const set = (k, v) => { head = once(head, new RegExp('(<' + esc(k) + '>)[^<]*(<)'), (w, a, b) => a + fmt(v) + b, k); };
    let C = xp(g(p + 'Center.x'), g(p + 'Center.y'), g(p + 'Center.z')), E = xe(g(p + 'Extent.x'), g(p + 'Extent.y'), g(p + 'Extent.z'));
    if (!p) { // union with the foundation and its rocks
      const lo = C.map((v, k) => Math.min(v - E[k], under.min[k])), hi = C.map((v, k) => Math.max(v + E[k], under.max[k]));
      C = lo.map((v, k) => (v + hi[k]) / 2); E = lo.map((v, k) => (hi[k] - v) / 2); bbox = [C, E];
    }
    ['x', 'y', 'z'].forEach((a, k) => { set(p + 'Center.' + a, C[k]); set(p + 'Extent.' + a, E[k]); });
  }
  head = head.replace(/(<Radius>)[^<]*(<)/, (w, a, b) => a + fmt(Math.hypot(...bbox[1])) + b).replace(/(<MeshRadius>)([^<]*)(<)/, (w, a, v, b) => a + fmt(+v * SCALE) + b);
  cfg = head + cfg.slice(cut);
}

// ---- ifo helpers (output in the vanilla ifos' 2-space style)
const blocks = (text, tag) => [...text.matchAll(new RegExp('<' + tag + '>([\\s\\S]*?)</' + tag + '>', 'g'))].map(m => m[1]);
const num = (b, sec, k) => +(new RegExp('<' + sec + '>[\\s\\S]*?<' + k + '>([^<]*)<').exec(b) || [0, 0])[1];
const boxXml = (tag, name, p, e) =>
  `  <${tag}>\n    <Name>${name}</Name>\n    <Position>\n      <xf>${fmt(p[0])}</xf>\n      <yf>${fmt(p[1])}</yf>\n      <zf>${fmt(p[2])}</zf>\n    </Position>\n` +
  `    <Rotation>\n      <xf>0</xf>\n      <yf>0</yf>\n      <zf>0</zf>\n      <wf>1</wf>\n    </Rotation>\n    <Extents>\n      <xf>${fmt(e[0])}</xf>\n      <yf>${fmt(e[1])}</yf>\n      <zf>${fmt(e[2])}</zf>\n    </Extents>\n  </${tag}>\n`;
const noriaBox = (tag, b) => { // a Noria box, transformed
  const name = (/<Name>([^<]*)</.exec(b) || [])[1] || tag;
  return boxXml(tag, name, xp(num(b, 'Position', 'xf'), num(b, 'Position', 'yf'), num(b, 'Position', 'zf')),
    xe(num(b, 'Extents', 'xf'), num(b, 'Extents', 'yf'), num(b, 'Extents', 'zf')));
};
const polyXml = (tag, pts) => `  <${tag}>\n` + pts.map(([x, z]) =>
  `    <Position>\n      <xf>${fmt(x)}</xf>\n      <zf>${fmt(z)}</zf>\n    </Position>\n`).join('') + `  </${tag}>\n`;
const blockRe = tag => new RegExp('[ \\t]*<' + tag + '>[\\s\\S]*?</' + tag + '>[ \\t]*\\r?\\n', 'g');
const dummyRe = name => new RegExp('[ \\t]*<Dummy>\\s*<Name>' + name + '</Name>[\\s\\S]*?</Dummy>[ \\t]*\\r?\\n');
const lastClose = (text, add) => text.replace(/<\/Info>\s*$/, add + '</Info>\n');

// ---- main ifo
const noria = fs.readFileSync(SRC_IFO, 'latin1');
let ifo = fs.readFileSync(PUMP_IFO, 'latin1');
ifo = once(ifo, new RegExp(blockRe('BoundingBox').source), () => boxXml('BoundingBox', 'BoundingBox', bbox[0], bbox[1]), 'BoundingBox');
{
  const b = blocks(noria, 'MeshBoundingBox')[0];
  if (!b) throw new Error('no MeshBoundingBox in the Noria ifo');
  ifo = once(ifo, new RegExp(blockRe('MeshBoundingBox').source), () => noriaBox('MeshBoundingBox', b), 'MeshBoundingBox');
}
// BuildBlocker and irrigation_connector stay the pump's: check
{
  const bb = /<BuildBlocker>([\s\S]*?)<\/BuildBlocker>/.exec(ifo)[1];
  const pts = [...bb.matchAll(/<xf>([^<]*)<\/xf>\s*<zf>([^<]*)<\/zf>/g)].map(m => m[1] + '/' + m[2]).sort().join(' ');
  if (pts !== '-2.5/-3.5 -2.5/0.5 2.5/-3.5 2.5/0.5') throw new Error('unexpected pump BuildBlocker ' + pts);
  if (!/<Name>irrigation_connector<\/Name>\s*<Position>\s*<xf>0<\/xf>\s*<yf>0<\/yf>\s*<zf>1<\/zf>/.test(ifo)) throw new Error('unexpected pump irrigation_connector');
}
// infolayer: the Noria's, transformed
{
  const d = blocks(noria, 'Dummy').find(b => /<Name>infolayer</.test(b));
  if (!d) throw new Error('no infolayer dummy in the Noria ifo');
  ifo = once(ifo, dummyRe('infolayer'), () => boxXml('Dummy', 'infolayer', xp(num(d, 'Position', 'xf'), num(d, 'Position', 'yf'), num(d, 'Position', 'zf')), [0.1, 0.1, 0.1]), 'infolayer');
}
// pump deck parts out, the Noria's clickable boxes and walker blockers in
ifo = ifo.replace(blockRe('MeshHeightmap'), '').replace(blockRe('IntersectBox'), '').replace(blockRe('FeedbackBlocker'), '');
const hits = blocks(noria, 'IntersectBox');
const feeds = blocks(noria, 'FeedbackBlocker');
if (!hits.length || !feeds.length) throw new Error('no IntersectBox/FeedbackBlocker in the Noria ifo');
ifo = lastClose(ifo,
  feeds.map(f => polyXml('FeedbackBlocker', [...f.matchAll(/<xf>([^<]*)<\/xf>\s*<zf>([^<]*)<\/zf>/g)].map(m => { const p = xp(+m[1], 0, +m[2]); return [p[0], p[2]]; }))).join('') +
  hits.map(h => noriaBox('IntersectBox', h)).join(''));

fs.mkdirSync(OUT_DIR, { recursive: true });
writeIfChanged(path.join(OUT_DIR, 's_noria_river.cfg'), cfg);
writeIfChanged(path.join(OUT_DIR, 's_noria_river.ifo'), crlf(ifo));
console.log(`wrote ${OUT_DIR}: cfg (${n} transforms x${SCALE.toFixed(4)}, pipes moved ${fmt(PIPE_SHIFT.x)}/${fmt(PIPE_SHIFT.z)}, ` +
  `${adj} materials off terrain adaption, foundation ${found.verts} verts ${found.tris} tris, x ${fmt(found.min[0])}..${fmt(found.max[0])} ` +
  `z ${fmt(found.min[2])}..${fmt(found.max[2])} y ${fmt(found.min[1])}..${fmt(found.max[1])}, ground quad at ${GROUND_Y}, ${rocks.main} rocks + ${rocks.props.length - rocks.main} gap fillers, wall coverage ${(rocks.cover0 * 100).toFixed(1)}% -> ${(rocks.cover1 * 100).toFixed(1)}% of ${rocks.samples} rays), ifo (${hits.length} IntersectBoxes, ${feeds.length} FeedbackBlockers)`);
