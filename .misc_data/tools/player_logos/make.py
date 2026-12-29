"""Draw the crescent-and-star and balance-scale player logos and Karim's minimap icon.

python make.py "<mod root>"          writes .png + _0.._3.dds (BC7), see README.md
"""
import math, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageChops, ImageFilter
MOD = sys.argv[1]
UI = os.path.join(MOD, 'data/ui/2kimages/main')
SS = 8                                    # supersampling; all coordinates below are in 512 px units
N = 512

class Pen:
    def __init__(s, n=N):
        s.n = n; s.im = Image.new('L', (n * SS, n * SS), 0); s.d = ImageDraw.Draw(s.im)
    def poly(s, pts, v=255): s.d.polygon([(x * SS, y * SS) for x, y in pts], fill=v)
    def disc(s, x, y, r, v=255, ry=None):
        ry = ry or r; s.d.ellipse([(x - r) * SS, (y - ry) * SS, (x + r) * SS, (y + ry) * SS], fill=v)
    def line(s, a, b, w, v=255):
        dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy); nx, ny = -dy / l * w / 2, dx / l * w / 2
        s.poly([(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny)], v)
        s.disc(*a, w / 2, v); s.disc(*b, w / 2, v)
    def path(s, pts, w, close=False, v=255):
        for a, b in zip(pts, pts[1:] + ([pts[0]] if close else [])): s.line(a, b, w, v)
    def cut(s, other): s.im = ImageChops.subtract(s.im, other.im); s.d = ImageDraw.Draw(s.im)
    def add(s, other): s.im = ImageChops.lighter(s.im, other.im); s.d = ImageDraw.Draw(s.im)

def star(cx, cy, R, r, n=5, rot=-90):
    return [(cx + (R if i % 2 == 0 else r) * math.cos(math.radians(rot + i * 180 / n)),
             cy + (R if i % 2 == 0 else r) * math.sin(math.radians(rot + i * 180 / n))) for i in range(2 * n)]

def crescent(p, cx, cy, R):
    """proportions of icons/icon_session_orient.png: opening to the upper right, star in it"""
    c = Pen(p.n); c.disc(cx, cy, R)
    h = Pen(p.n); h.disc(cx + 0.33 * R, cy - 0.13 * R, 0.79 * R); c.cut(h); p.add(c)
    p.poly(star(cx + 0.34 * R, cy - 0.09 * R, 0.58 * R, 0.235 * R, rot=-85))

def logo_crescent():
    p = Pen(); c = 256
    oct8 = lambda R: star(c, c, R, R * math.cos(math.pi / 4) / math.cos(math.pi / 8), 8)      # khatam: two squares
    p.path(oct8(238), 7, True)
    p.path(oct8(204), 4, True)
    for i in range(8):
        a = math.radians(-90 + 45 * i)
        x, y = c + 205 * math.cos(a), c + 205 * math.sin(a)
        # small diamond between the frames, on each point
        x, y = c + 219.5 * math.cos(a), c + 219.5 * math.sin(a)
        p.disc(x, y, 5)
        b = a + math.pi / 8
        x, y = c + 171 * math.cos(b), c + 171 * math.sin(b)
        ux, uy = math.cos(b), math.sin(b)
        p.disc(c + 141 * ux, c + 141 * uy, 4.5)
    crescent(p, 246, 262, 116)
    return p

def logo_scale():
    p = Pen(); cx = 256
    tilt = math.radians(9)
    piv = (cx, 128)
    # column: slim shaft, two rings, flared foot on three steps with a horseshoe-arch opening
    p.poly([(cx - 9, 140), (cx + 9, 140), (cx + 13, 345), (cx - 13, 345)])
    p.disc(cx, 196, 17, ry=8); p.disc(cx, 330, 24, ry=11)
    foot = [(cx - 15, 340)] + [(cx - 15 - 52 * (i / 20) ** 2.2, 340 + 72 * i / 20) for i in range(21)]
    p.poly(foot + [(2 * cx - x, y) for x, y in reversed(foot)])
    for w, y0, y1 in ((78, 418, 434), (104, 440, 457), (132, 463, 484)):
        p.poly([(cx - w, y1), (cx - w + 7, y0), (cx + w - 7, y0), (cx + w, y1)])
    a = Pen(); a.disc(cx, 388, 15); a.poly([(cx - 11, 390), (cx + 11, 390), (cx + 12, 413), (cx - 12, 413)]); p.cut(a)
    for i in range(-5, 6):                       # studs in the lowest step
        h = Pen(); x = cx + i * 21; h.poly([(x, 467), (x + 6, 473.5), (x, 480), (x - 6, 473.5)]); p.cut(h)
    # beam: two curved arms with scroll ends
    def beam(t, off):                            # t -1..1 along the beam, off = across it
        x, y = t * 178, 16 * (abs(t) ** 1.6) + off
        return piv[0] + x * math.cos(tilt) + y * math.sin(tilt), piv[1] - x * math.sin(tilt) + y * math.cos(tilt)
    half = lambda t: 13 * (1 - abs(t)) ** 0.8 + 5.5
    ts = [i / 40 - 1 for i in range(81)]
    p.poly([beam(t, -half(t)) for t in ts] + [beam(t, half(t)) for t in reversed(ts)])
    g = Pen()                                    # engraved line in each arm
    for s in (-1, 1): g.path([beam(s * (0.17 + 0.6 * i / 12), 0) for i in range(13)], 4)
    p.cut(g)
    ends = [beam(-1, 0), beam(1, 0)]
    for e in ends: p.disc(*e, 13); h = Pen(); h.disc(*e, 5); p.cut(h)
    # hub and crescent finial
    h = Pen(); h.disc(*piv, 31); p.cut(h); p.disc(*piv, 26); h = Pen(); h.disc(*piv, 15); p.cut(h); p.poly(star(*piv, 13, 5.5, 8))
    p.poly([(cx - 5, 104), (cx + 5, 104), (cx + 3, 76), (cx - 3, 76)]); p.disc(cx, 82, 8)
    m = Pen(); m.disc(cx, 52, 24); h = Pen(); h.disc(cx, 43, 20); m.cut(h); p.add(m)
    # pans on three chains: coins in the lower one, a cone of spice in the other
    for k, (ex, ey) in enumerate(ends):
        y = ey + 164; w = 72
        for dx in (-w + 4, 0, w - 4): p.path([(ex, ey + 12), (ex + dx, y)], 4.5)
        bowl = [(ex - w + 2 * w * i / 40, y + 7 + 44 * math.sqrt(max(0, 1 - (2 * i / 40 - 1) ** 2))) for i in range(41)]
        load = Pen()
        if k == 0:
            for lx, ny in ((-37, 2), (-1, 4), (35, 3)):
                for j in range(ny): load.poly([(ex + lx - 15, y - 3 - 9 * j), (ex + lx + 15, y - 3 - 9 * j), (ex + lx + 15, y - 9 - 9 * j), (ex + lx - 15, y - 9 - 9 * j)])
        else:
            load.poly([(ex - 50, y - 3)] + [(ex - 50 + 100 * i / 30, y - 3 - 46 * math.exp(-((i - 15) / 6.5) ** 2)) for i in range(31)] + [(ex + 50, y - 3)])
        gap = load.im.filter(ImageFilter.MaxFilter(3)).resize((N, N)).filter(ImageFilter.MaxFilter(9)).resize((N * SS, N * SS))
        q = Pen(); q.im = gap; p.cut(q); p.add(load)
        p.line((ex - w, y + 1), (ex + w, y + 1), 7)
        p.poly(bowl)
        g = Pen(); g.path([(ex - w * .74 + 2 * w * .74 * i / 20, y + 18 + 20 * math.sqrt(max(0, 1 - (2 * i / 20 - 1) ** 2))) for i in range(21)], 3.5); p.cut(g)
        p.disc(ex, y + 56, 6)
    return p

def texconv(png, out):
    subprocess.run(['C:/tools/texconv.exe', '-nologo', '-y', '-sepalpha', '-f', 'BC7_UNORM', '-m', '1', '-o', out, png], check=True, stdout=subprocess.DEVNULL)

def save(im, folder, name):
    os.makedirs(folder, exist_ok=True)
    im.save(os.path.join(folder, name + '.png'))
    tmp = tempfile.mkdtemp()
    for k in range(4):
        p = os.path.join(tmp, '%s_%d.png' % (name, k))
        im.resize((max(1, im.width >> k), max(1, im.height >> k)), Image.BOX if k else Image.NEAREST).save(p)
        texconv(p, folder)

def white(mask): return Image.merge('RGBA', [Image.new('L', mask.size, 255)] * 3 + [mask])

for name, fn in (('player_logo_orient_crescent', logo_crescent), ('player_logo_orient_scale', logo_scale)):
    m = fn().im
    for sub, size in (('large', 512), ('small', 128)):
        save(white(m.resize((size, size), Image.LANCZOS)), os.path.join(UI, 'profiles/playerlogos', sub), name)

# minimap icon: white with a dark rim, 20 px like the vanilla trader icons; heavier shapes than the session icon
p = Pen(160); c = Pen(160); c.disc(76, 82, 66); h = Pen(160); h.disc(103, 72, 53); c.cut(h); p.add(c); p.poly(star(106, 73, 41, 18, rot=-88))
shape = p.im.resize((160, 160), Image.LANCZOS)
rim = shape.filter(ImageFilter.MaxFilter(17)).filter(ImageFilter.GaussianBlur(2))
big = Image.merge('RGBA', [shape.point(lambda v: 26 + v * 229 // 255)] * 3 + [ImageChops.lighter(rim, shape)])
save(big.resize((20, 20), Image.BOX), os.path.join(UI, 'assets'), 'icon_minimap_trader_orient')
