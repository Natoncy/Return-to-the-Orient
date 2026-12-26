"""Paints the source materials for the interior bake (bake.py): colour, OpenGL normals, glow and gloss, with the grain of
the mosque's own photo textures laid over the ornament. Purely ornamental: geometric stars and arabesques, no script."""
import sys, os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
SIZE, SS = 2048, 2
# name: x, y, w, h in atlas pixels
CELLS = dict(
    dome=(0, 0, 1024, 1024), dado=(1024, 0, 512, 512), wall=(1536, 0, 512, 512), star=(1024, 512, 512, 512),
    medallion=(1536, 512, 512, 512), carpet=(0, 1024, 256, 384), window=(256, 1024, 256, 512),
    tile=(512, 1024, 512, 512), wood=(1024, 1024, 256, 256), panel=(1280, 1024, 512, 256), marble=(1792, 1024, 256, 256),
    ablaq=(1024, 1280, 256, 256), books=(1280, 1280, 512, 256), roundel=(1792, 1280, 256, 256),
    gold=(0, 1408, 128, 128), glass=(128, 1408, 128, 128),
    band=(0, 1536, 1024, 96), trim=(0, 1632, 1024, 64), rug=(1024, 1536, 1024, 96),
    hide=(0, 1704, 128, 128), red=(136, 1704, 128, 128), tan=(272, 1704, 128, 128), dark=(408, 1704, 128, 128))      # shoe leather
NAVY, TEAL, BLUE = (24, 44, 84), (46, 112, 118), (52, 92, 148)
CREAM, SAND, WHITE = (226, 208, 170), (205, 172, 116), (238, 232, 216)
GOLD, DGOLD, RED, DRED = (214, 164, 62), (150, 104, 34), (150, 40, 34), (98, 22, 26)
rng = np.random.default_rng(1800)

def cv(w, h, c): return Image.new('RGB', (w * SS, h * SS), c)
def pt(cx, cy, r, a): return (cx + r * math.cos(a), cy + r * math.sin(a))
def star(d, cx, cy, R, r, n, a0=0, **k): d.polygon([pt(cx, cy, R if i % 2 == 0 else r, a0 + i * math.pi / n) for i in range(2 * n)], **k)
def ring(d, cx, cy, r, w, c): d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=c, width=max(1, int(w)))
def disc(d, cx, cy, r, c): d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c)
def petal(d, cx, cy, r0, r1, w, a, **k):
    p = [pt(cx, cy, r0, a)]
    for s in (1, -1):
        q = [pt(cx, cy, r0 + (r1 - r0) * t, a + s * w * math.sin(math.pi * t ** .8)) for t in np.linspace(.08, .92, 9)]
        p += q if s == 1 else [pt(cx, cy, r1, a)] + q[::-1]
    d.polygon(p, **k)
def noise(h, w, cell, amp):
    im = Image.fromarray(rng.normal(0, 1, (max(2, h // cell), max(2, w // cell))).astype(np.float32)).resize((w, h), Image.BICUBIC)
    return np.asarray(im) * amp
def ogee(cx, base, w, spring, apex, n=14):
    """pointed arch outline from bottom left over the apex to bottom right (y grows downwards)"""
    L = [(cx - w * math.cos(t * math.pi / 2) ** .8, spring - (spring - apex) * math.sin(t * math.pi / 2) ** 1.15) for t in np.linspace(0, 1, n)]
    return [(cx - w, base)] + L + [(2 * cx - x, y) for x, y in L[::-1]] + [(cx + w, base)]

def girih(w, h, n, bg, line, a, b, c):
    im = cv(w, h, bg); d = ImageDraw.Draw(im); s = w * SS / n; m = max(2, int(s * .035))
    for j in range(-1, int(h * SS / s) + 2):
        for i in range(-1, n + 1):
            x, y = (i + .5) * s, (j + .5) * s
            star(d, x + s / 2, y + s / 2, s * .30, s * .15, 4, math.pi / 4, fill=c, outline=line, width=m)
            star(d, x, y, s * .47, s * .335, 8, 0, fill=a, outline=line, width=m)
            star(d, x, y, s * .27, s * .15, 8, math.pi / 8, fill=b, outline=line, width=m)
            disc(d, x, y, s * .06, line)
    return im
def dome():
    W = 1024; im = cv(W, W, NAVY); d = ImageDraw.Draw(im); c = W * SS / 2; R = c
    disc(d, c, c, R * 1.5, CREAM)
    N = 24
    for i in range(N):
        a = 2 * math.pi * i / N
        petal(d, c, c, R * .36, R * .97, .115, a, fill=NAVY if i % 2 else TEAL, outline=GOLD, width=7)
        petal(d, c, c, R * .48, R * .86, .055, a, fill=GOLD if i % 2 else CREAM, outline=DGOLD, width=3)
        for r, q in ((.60, .016), (.69, .02), (.77, .015)): disc(d, *pt(c, c, R * r, a), R * q, RED if i % 2 else BLUE)
        b = a + math.pi / N
        petal(d, c, c, R * .70, R * .99, .035, b, fill=RED, outline=GOLD, width=4)
        petal(d, c, c, R * .40, R * .60, .03, b, fill=BLUE, outline=GOLD, width=3)
    for r, w, col in ((.985, 26, GOLD), (.955, 8, NAVY), (.37, 14, GOLD)): ring(d, c, c, R * r, w, col)
    disc(d, c, c, R * .355, NAVY)
    star(d, c, c, R * .345, R * .25, 16, 0, fill=TEAL, outline=GOLD, width=8)
    star(d, c, c, R * .25, R * .15, 12, 0, fill=CREAM, outline=GOLD, width=7)
    star(d, c, c, R * .15, R * .08, 8, 0, fill=NAVY, outline=GOLD, width=6); disc(d, c, c, R * .05, GOLD)
    return im
def dado():
    im = girih(512, 512, 4, WHITE, WHITE, BLUE, TEAL, NAVY); d = ImageDraw.Draw(im); W = 512 * SS
    for o, w, col in ((0, 40, NAVY), (40, 8, GOLD), (48, 6, WHITE)): d.rectangle([o, o, W - 1 - o, W - 1 - o], outline=col, width=w)
    for i in range(16):
        for x, y in ((i + .5, .31), (i + .5, 15.69), (.31, i + .5), (15.69, i + .5)):
            star(d, x * W / 16, y * W / 16, 15, 7, 4, 0, fill=GOLD if i % 2 else TEAL)
    return im
def wall():
    a = np.full((1024, 1024, 3), CREAM, np.float32); hgt = np.zeros((1024, 1024), np.float32)
    rows = 8; rh = 1024 // rows
    for j in range(rows):
        for i in range(-1, 5):
            x0 = int(i * 256 + (j % 2) * 128); t = rng.normal(0, 5)
            a[j * rh:(j + 1) * rh, max(0, x0):max(0, x0 + 256)] += (t, t, t * .8)
            for x in (x0,): 
                if 0 <= x < 1022: hgt[j * rh:(j + 1) * rh, x:x + 3] = -1
        hgt[j * rh:j * rh + 3] = -1
    a += (noise(1024, 1024, 64, 6) + noise(1024, 1024, 8, 3))[..., None]; a[hgt < 0] *= .80
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))
def medallion():
    W = 512; im = cv(W, W, DRED); d = ImageDraw.Draw(im); c = W * SS / 2; S = W * SS
    for o, w, col in ((0, 14, NAVY), (14, 8, GOLD), (22, 60, NAVY), (82, 8, GOLD)): d.rectangle([o, o, S - 1 - o, S - 1 - o], outline=col, width=w)
    for i in range(14):
        for x, y in ((i + .5, .72), (i + .5, 13.28), (.72, i + .5), (13.28, i + .5)): star(d, x * S / 14, y * S / 14, 24, 11, 8, 0, fill=GOLD if i % 2 else RED)
    for sx in (-1, 1):
        for sy in (-1, 1): star(d, c + sx * c * .8, c + sy * c * .8, c * .30, c * .22, 12, 0, fill=NAVY, outline=GOLD, width=6)
    star(d, c, c, c * .72, c * .60, 16, 0, fill=NAVY, outline=GOLD, width=8)
    for i in range(16): petal(d, c, c, c * .22, c * .60, .13, i * math.pi / 8, fill=RED if i % 2 else TEAL, outline=GOLD, width=4)
    star(d, c, c, c * .24, c * .15, 12, 0, fill=CREAM, outline=GOLD, width=6); star(d, c, c, c * .12, c * .06, 8, 0, fill=DRED)
    return im
def carpet():
    W, H = 256 * SS, 384 * SS; im = cv(256, 384, DRED); d = ImageDraw.Draw(im)      # image top = towards the mihrab
    d.rectangle([0, 0, W, H], outline=NAVY, width=30); d.rectangle([30, 30, W - 30, H - 30], outline=GOLD, width=6)
    for i in range(9):
        for x in (15, W - 15): star(d, x, (i + .5) * H / 9, 11, 5, 4, 0, fill=GOLD)
    p = ogee(W / 2, H - 44, W * .36, H * .36, H * .12)
    d.polygon(p, fill=RED); d.line(p + [p[0]], fill=GOLD, width=9)
    q = ogee(W / 2, H - 70, W * .28, H * .39, H * .19); d.line(q + [q[0]], fill=NAVY, width=6)
    star(d, W / 2, H * .43, 50, 32, 8, 0, fill=NAVY, outline=GOLD, width=5); star(d, W / 2, H * .43, 24, 12, 8, 0, fill=CREAM)
    for s in (-1, 1): star(d, W / 2 + s * W * .33, H * .14, 34, 19, 8, 0, fill=TEAL, outline=GOLD, width=4)
    petal(d, W / 2, H * .80, 0, H * .24, .35, -math.pi / 2, fill=TEAL, outline=GOLD, width=5)
    a = np.asarray(im).astype(np.float32); a += rng.normal(0, 9, a.shape[:2])[..., None]
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))
def window():
    """returns the picture and the glass mask"""
    W, H = 256 * SS, 512 * SS; im = cv(256, 512, WHITE); d = ImageDraw.Draw(im); m = Image.new('L', (W, H)); e = ImageDraw.Draw(m)
    d.rectangle([0, 0, W, H], fill=CREAM); d.rectangle([0, 0, W - 1, H - 1], outline=GOLD, width=12)
    out = ogee(W / 2, H - 30, W * .42, H * .34, H * .06); d.polygon(out, fill=TEAL); d.line(out + [out[0]], fill=GOLD, width=8)
    g = ogee(W / 2, H - 60, W * .335, H * .36, H * .11); L = Image.new('RGB', (W, H), (255, 214, 130)); l = ImageDraw.Draw(L)
    s = W / 4.2; cols = ((90, 170, 205), (236, 150, 60), (120, 185, 120), (205, 80, 60)); lead = (70, 50, 34); k = 0
    for j in range(12):
        for i in range(6):
            x, y = (i + (j % 2) * .5) * s, j * s * .87; star(l, x, y, s * .46, s * .30, 6, math.pi / 6, fill=cols[(i + 2 * j) % 4], outline=lead, width=7); disc(l, x, y, s * .14, (255, 236, 180)); k += 1
    e.polygon(g, fill=255); im.paste(L, (0, 0), m); d.line(g + [g[0]], fill=lead, width=10)
    return im, m
def wood(w, h, geo):
    W, H = w * SS, h * SS; y = np.arange(H)[:, None]; x = np.arange(W)[None]
    g = np.sin(y * .10 + noise(H, W, 90, 3)) * 7 + noise(H, W, 5, 4) + noise(H, W, 60, 7)
    im = Image.fromarray((np.array((112, 68, 36), np.float32) + g[..., None] * (1, .75, .5)).clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    if geo:
        s = H / geo
        for j in range(geo):
            for i in range(int(W / s)):
                X, Y = (i + .5) * s, (j + .5) * s; star(d, X, Y, s * .46, s * .33, 8, 0, outline=(196, 150, 88), width=5); star(d, X, Y, s * .22, s * .12, 8, 0, fill=(206, 178, 126)); disc(d, X, Y, s * .05, (70, 38, 20))
        d.rectangle([0, 0, W - 1, H - 1], outline=(74, 42, 22), width=14)
    return im
def marble():
    a = np.array((226, 220, 208), np.float32) + (noise(512, 512, 90, 9) + noise(512, 512, 16, 4))[..., None]
    v = np.abs(noise(512, 512, 70, 1) + noise(512, 512, 24, .35)); a -= (np.exp(-v * 22) * 34)[..., None]
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))
def ablaq():
    a = np.zeros((512, 512, 3), np.float32)
    for j in range(8): a[j * 64:(j + 1) * 64] = (222, 200, 158) if j % 2 else (66, 96, 108)
    a += (noise(512, 512, 40, 7) + noise(512, 512, 5, 4))[..., None]
    for j in range(8): a[j * 64:j * 64 + 3] *= .7
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))
def books():
    im = wood(512, 256, 0); d = ImageDraw.Draw(im); W, H = 1024, 512
    for j in range(3):
        y0, y1 = 22 + j * 163, 22 + j * 163 + 142; d.rectangle([20, y0, W - 20, y1], fill=(34, 20, 12)); x = 26
        while x < W - 44:
            w = int(rng.integers(14, 32)); h = int(rng.integers(82, 128)); col = [RED, DRED, TEAL, NAVY, (96, 62, 30), (52, 78, 48), DGOLD][rng.integers(7)]
            if rng.random() > .08:
                d.rectangle([x, y1 - h, x + w, y1], fill=col, outline=(24, 14, 8))
                for f in (.18, .24, .78): d.line([x + 3, y1 - h * f, x + w - 3, y1 - h * f], fill=GOLD, width=3)
            x += w + 1
    return im
def roundel():
    im = cv(256, 256, CREAM); d = ImageDraw.Draw(im); c = 256; disc(d, c, c, 250, GOLD); disc(d, c, c, 226, (22, 66, 52)); ring(d, c, c, 206, 6, GOLD)
    star(d, c, c, 190, 138, 12, 0, outline=GOLD, width=7); star(d, c, c, 128, 80, 8, 0, fill=GOLD); star(d, c, c, 74, 42, 8, math.pi / 8, fill=(22, 66, 52)); disc(d, c, c, 20, GOLD)
    return im
def band(w, h, bg, a, b, n):
    im = cv(w, h, bg); d = ImageDraw.Draw(im); W, H = w * SS, h * SS; s = W / n
    for i in range(n + 1):
        x = (i + .5) * s; star(d, x, H / 2, H * .34, H * .21, 8, 0, fill=a, outline=GOLD, width=5); star(d, x, H / 2, H * .15, H * .08, 8, 0, fill=b)
        for k in (-1, 1): petal(d, x + s / 2, H / 2, 0, s * .22, .5, math.pi / 2 * (1 - k) , fill=b, outline=GOLD, width=3)
    for y in (0, H - 14): d.rectangle([0, y, W, y + 14], fill=GOLD)
    return im
def flat(w, h, c, amp): return Image.fromarray((np.array(c, np.float32) + (noise(h * SS, w * SS, 12, amp))[..., None]).clip(0, 255).astype(np.uint8))

def photo(diff):
    """grain and stains from the plain plaster and marble of the 1404 atlas, as a factor round 1"""
    im = Image.open(diff).convert('RGB'); r = {}
    for k, b in dict(sand=(3250, 1440, 3500, 1620), white=(3530, 1440, 3740, 1600)).items():
        p = np.asarray(im.crop(b)).astype(np.float32); p = np.concatenate([p, p[:, ::-1]], 1); p = np.concatenate([p, p[::-1]], 0); h, w = p.shape[:2]
        p = np.tile(p, (SIZE // h + 1, SIZE // w + 1, 1))[:SIZE, :SIZE]; r[k] = p / p.mean((0, 1))
    return r
def paint(out, src):
    diff = np.zeros((SIZE, SIZE, 3), np.uint8); glow = np.zeros((SIZE, SIZE), np.uint8); gloss = np.full((SIZE, SIZE), 0, np.uint8)
    win, wm = window()
    art = dict(dome=dome(), dado=dado(), wall=wall(), star=girih(512, 512, 4, SAND, GOLD, NAVY, CREAM, TEAL), medallion=medallion(), carpet=carpet(),
               window=win, tile=girih(512, 512, 6, WHITE, GOLD, TEAL, WHITE, NAVY), wood=wood(256, 256, 0), panel=wood(512, 256, 3), marble=marble(), ablaq=ablaq(),
               books=books(), roundel=roundel(), gold=flat(128, 128, GOLD, 7), glass=flat(128, 128, (255, 214, 132), 4),
               band=band(1024, 96, NAVY, TEAL, CREAM, 12), trim=band(1024, 64, RED, GOLD, NAVY, 20), rug=band(1024, 96, NAVY, RED, CREAM, 14),
               hide=flat(128, 128, (104, 62, 36), 8), red=flat(128, 128, (142, 42, 34), 8), tan=flat(128, 128, (206, 162, 84), 8), dark=flat(128, 128, (44, 30, 24), 5))
    for k, (x, y, w, h) in CELLS.items():
        diff[y:y + h, x:x + w] = np.asarray(art[k].resize((w, h), Image.LANCZOS))
        if k in ('dado', 'tile', 'dome', 'gold', 'roundel', 'band', 'marble'): gloss[y:y + h, x:x + w] = 150 if k == 'gold' else 90
    x, y, w, h = CELLS['window']; glow[y:y + h, x:x + w] = np.asarray(wm.resize((w, h), Image.LANCZOS)); x, y, w, h = CELLS['glass']; glow[y:y + h, x:x + w] = 255
    g = photo(src); f = diff.astype(np.float32)
    for k, (x, y, w, h) in CELLS.items():
        q = g['white' if k == 'marble' else 'sand'][y:y + h, x:x + w]          # 'white' has inlaid curves and joints, which show through tiles like dents
        if k in ('dado', 'tile', 'window'): q = q.mean(2, keepdims=True)
        amt = dict(wall=.9, marble=.7, ablaq=.8, dome=.75, star=.8, dado=.45, tile=.45, band=.8, trim=.8, roundel=.6).get(k, .45)
        c = f[y:y + h, x:x + w]; l = c.mean(2, keepdims=True); c = l + (c - l) * (.72 if k not in ('glass', 'window') else .95); f[y:y + h, x:x + w] = c * (1 + (q - 1) * amt)
    diff = f.clip(0, 255).astype(np.uint8)
    # soft relief from luminance, only where the picture has carved or laid pieces
    L = np.asarray(Image.fromarray(diff).convert('L').filter(ImageFilter.GaussianBlur(1))).astype(np.float32) / 255; k = np.zeros_like(L)
    for c, s in dict(dado=.9, tile=.9, wall=1.6, star=1.2, panel=1.6, wood=.8, band=1.0, books=1.4, ablaq=1.0, dome=.4).items(): x, y, w, h = CELLS[c]; k[y:y + h, x:x + w] = s
    gx, gy = np.gradient(L, axis=1) * k * 3, np.gradient(L, axis=0) * k * 3; n = 1 / np.sqrt(gx * gx + gy * gy + 1)
    nm = np.dstack([(-gx * n * 127 + 127.5), (gy * n * 127 + 127.5), glow * .55, gloss]).clip(0, 255).astype(np.uint8)
    Image.fromarray(diff).save(out + '/src_color.png'); Image.fromarray(np.dstack([nm[..., 0], nm[..., 1], np.full((SIZE, SIZE), 255, np.uint8)])).save(out + '/src_normal.png')
    Image.fromarray(np.dstack([gloss, glow, np.zeros_like(glow)])).save(out + '/src_misc.png')          # R gloss, G glow
if __name__ == '__main__': os.makedirs(sys.argv[1], exist_ok=True); paint(sys.argv[1], sys.argv[2])
