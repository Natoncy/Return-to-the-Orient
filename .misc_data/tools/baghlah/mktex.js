// 1404 warship textures (PNG, from texconv) -> Anno 1800 style PNGs in new/ (cwd = work/tex).
//   diffuse: slightly desaturated and darkened (1404 textures are brighter than vanilla), alpha 255 (hull) or 0/255 (rig)
//   normal:  R,G kept, B = 0 (B is the daytime glow in Anno 1800), alpha = 114 (flat gloss, the Dhow's value)
const fs = require('fs'), zlib = require('zlib'), path = require('path');
const { decode } = require(path.resolve(__dirname, '../ornament_icons/png.js'));
function writePNG(f, w, h, px) {
  const raw = Buffer.alloc((w * 4 + 1) * h);
  for (let y = 0; y < h; y++) { raw[y * (w * 4 + 1)] = 0; px.copy(raw, y * (w * 4 + 1) + 1, y * w * 4, (y + 1) * w * 4); }
  const TB = []; for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; TB[n] = c >>> 0; }
  const crc = b => { let c = 0xffffffff; for (const x of b) c = TB[(c ^ x) & 255] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; };
  const chunk = (t, d) => { const l = Buffer.alloc(4); l.writeUInt32BE(d.length); const td = Buffer.concat([Buffer.from(t), d]); const c = Buffer.alloc(4); c.writeUInt32BE(crc(td)); return Buffer.concat([l, td, c]); };
  const ih = Buffer.alloc(13); ih.writeUInt32BE(w, 0); ih.writeUInt32BE(h, 4); ih[8] = 8; ih[9] = 6;
  fs.writeFileSync(f, Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', ih), chunk('IDAT', zlib.deflateSync(raw)), chunk('IEND', Buffer.alloc(0))]));
}
const rgba = p => { const n = p.w * p.h, ch = p.px.length / n; if (ch === 4) return p.px; const o = Buffer.alloc(n * 4); for (let i = 0; i < n; i++) { o[i * 4] = p.px[i * ch]; o[i * 4 + 1] = p.px[i * ch + 1]; o[i * 4 + 2] = p.px[i * ch + 2]; o[i * 4 + 3] = 255; } return o; };
const SAT = 0.88, GAIN = 0.82, LIFT = 12;
const diff = (p, keepAlpha) => {
  const P = rgba(p), o = Buffer.alloc(P.length);
  for (let i = 0; i < p.w * p.h; i++) {
    const c = [P[i * 4], P[i * 4 + 1], P[i * 4 + 2]], y = 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2];
    for (let k = 0; k < 3; k++) o[i * 4 + k] = Math.max(0, Math.min(255, Math.round((y + (c[k] - y) * SAT) * GAIN + LIFT)));
    o[i * 4 + 3] = keepAlpha ? (P[i * 4 + 3] >= 128 ? 255 : 0) : 255;
  }
  return o;
};
const norm = p => { const P = rgba(p), o = Buffer.alloc(P.length); for (let i = 0; i < p.w * p.h; i++) { o[i * 4] = P[i * 4]; o[i * 4 + 1] = P[i * 4 + 1]; o[i * 4 + 2] = 0; o[i * 4 + 3] = 114; } return o; };
fs.mkdirSync('new', { recursive: true });
for (const [src, dst, fn] of [['diff', 'baghlah_diff', p => diff(p, false)], ['norm', 'baghlah_norm', norm], ['sails_diff', 'baghlah_rig_diff', p => diff(p, true)], ['sails_norm', 'baghlah_rig_norm', norm]]) {
  const p = decode('s_cannon_warship_' + src + '_0.png'); writePNG('new/' + dst + '.png', p.w, p.h, fn(p));
}
