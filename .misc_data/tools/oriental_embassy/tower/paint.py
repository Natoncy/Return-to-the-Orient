#!/usr/bin/env python3
"""Embassy tower atlas (2048): diffuse+alpha, height, metal, gloss, night glow. Needs Pillow.

Usage: python3 paint.py <out dir>
Layout is REGION in regions.py. Colours: cream, cobalt, gold, terracotta, warm green. No teal, no script.
"""
import math
import os
import random
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from regions import REGION, N

OUT = sys.argv[1]
S = 2
random.seed(1404)
DEPTH = random.Random(1800)  # how far single stones stand out; own generator, so the colours stay as they are
COBALT, COBALT2, DEEP = (30, 48, 104), (62, 88, 148), (18, 28, 62)
GOLD, GOLD2 = (198, 150, 66), (226, 190, 112)
TERRA, CREAM, WHITE = (140, 66, 48), (196, 187, 166), (222, 216, 200)
GREEN, WOOD, DARK = (52, 98, 42), (92, 56, 32), (34, 24, 18)
AMBER = (232, 168, 84)
GLASS = .69  # brings lit panes to a linear luminance of about 0.06, the median of the vanilla skyscrapers


def jit(c, k):
    f = random.uniform(1 - k, 1 + k)
    return tuple(max(0, min(255, round(v * f))) for v in c)


class Cell:
    """one region, drawn at double size into five layers"""

    def __init__(self, name, base, h=128, metal=0, gloss=40, glow=0):
        self.box = REGION[name]
        self.w, self.h = self.box[2] - self.box[0], self.box[3] - self.box[1]
        size = (self.w * S, self.h * S)
        self.im = {"diff": Image.new("RGB", size, base), "height": Image.new("L", size, h), "metal": Image.new("L", size, metal),
                   "gloss": Image.new("L", size, gloss), "glow": Image.new("L", size, glow), "alpha": Image.new("L", size, 255)}
        self.d = {k: ImageDraw.Draw(v) for k, v in self.im.items()}

    def poly(self, pts, col, h=None, metal=None, gloss=None, glow=None):
        p = [(x * S, y * S) for x, y in pts]
        for k, v in (("diff", col), ("height", h), ("metal", metal), ("gloss", gloss), ("glow", glow)):
            if v is not None:
                self.d[k].polygon(p, fill=v)

    def rect(self, x0, y0, x1, y1, col, **k):
        self.poly([(x0, y0), (x1 - .5, y0), (x1 - .5, y1 - .5), (x0, y1 - .5)], col, **k)

    def line(self, pts, w, col, h=None, metal=None, gloss=None, glow=None):
        p = [(x * S, y * S) for x, y in pts]
        for k, v in (("diff", col), ("height", h), ("metal", metal), ("gloss", gloss), ("glow", glow)):
            if v is not None:
                self.d[k].line(p, fill=v, width=max(1, round(w * S)), joint="curve")

    def gold(self, pts, h=190):
        self.poly(pts, GOLD, h=h, metal=235, gloss=170, glow=0)


def star(cx, cy, r, n=8, inner=.7654, rot=0.0):
    return [(cx + (r if k % 2 == 0 else r * inner) * math.cos(rot + k * math.pi / n),
             cy + (r if k % 2 == 0 else r * inner) * math.sin(rot + k * math.pi / n)) for k in range(2 * n)]


def lozenge(cx, cy, a, b):
    return [(cx - a, cy), (cx, cy - b), (cx + a, cy), (cx, cy + b)]


def arch(cx, a, bottom, spring, top, n=10):
    """pointed arch, y down"""
    rise = spring - top
    r = (a * a + rise * rise) / (2 * a)
    end = math.asin(min(1, rise / r))
    right = [(cx - (r - a) + r * math.cos(end * k / n), spring - r * math.sin(end * k / n)) for k in range(n + 1)]
    left = [(2 * cx - x, y) for x, y in reversed(right)]
    return [(cx + a, bottom)] + right + left[1:] + [(cx - a, bottom)]


def drop(cx, y0, y1, a, n=14):
    """tear drop with the tip at y0"""
    pts = [(cx + a * math.sin(math.pi * (k / n) ** 1.5), y0 + (y1 - y0) * k / n) for k in range(n + 1)]
    return pts + [(2 * cx - x, y) for x, y in reversed(pts)]


def ashlar():
    c = Cell("ashlar", (142, 134, 116), h=96, gloss=36)
    course = 32
    for j in range(c.h // course):
        x = -random.uniform(0, 50)
        first = x
        while x < c.w:
            w = random.choice((56, 68, 80, 96))
            if x + w > c.w - 34:
                w = c.w + first - x if c.w + first - x > 30 else c.w - x
                w = c.w - x + 2
            col = jit(CREAM, .045)
            c.rect(x + .8, j * course + .8, x + w - .8, (j + 1) * course - .8, col, h=random.randint(130, 142) + DEPTH.randint(-14, 14))
            x += w
    return c


def frieze():
    c = Cell("frieze", WHITE, h=140, gloss=150)
    H, B, cell = c.h, 14, 128
    for k in range(c.w // cell + 1):
        for y in (H / 2,):
            x = k * cell
            c.poly(lozenge(x, y, 32, 50), TERRA, h=150)
            c.poly(lozenge(x, y, 20, 32), WHITE, h=140)
            c.gold(lozenge(x, y, 13, 21))
    for k in range(c.w // cell):
        x, y = (k + .5) * cell, H / 2
        for r, col in ((55, DEEP), (50, COBALT), (37, WHITE), (32, COBALT2), (21, WHITE)):
            c.poly(star(x, y, r), col, h=150)
        c.gold(star(x, y, 15))
    for y0, y1 in ((0, B), (H - B, H)):
        c.rect(0, y0, c.w, y1, COBALT, h=165)
        c.rect(0, y0 + 4, c.w, y1 - 4, GOLD, h=185, metal=235, gloss=170)
    return c


def muqarnas():
    c = Cell("muqarnas", CREAM, h=150, gloss=50)
    c.rect(0, 0, c.w, 10, GOLD, h=230, metal=235, gloss=170)
    rows, top, cell = 3, 10, 32
    rh = (c.h - top) / rows
    for j in range(rows):
        y0, y1 = top + j * rh, top + (j + 1) * rh
        lvl = 210 - j * 45
        c.rect(0, y0, c.w, y1, tuple(round(v * (1 - .07 * j)) for v in CREAM), h=lvl)
        for k in range(-1, c.w // cell + 1):
            x = (k + .5 + (j % 2) * .5) * cell
            c.poly(arch(x, cell * .47, y1, y0 + rh * .50, y0 + 2), WHITE if j != 1 else GOLD2, h=lvl + 14, metal=0 if j != 1 else 200)
            c.poly(arch(x, cell * .36, y1, y0 + rh * .54, y0 + 8), (COBALT, (184, 172, 146), COBALT2)[j], h=lvl - 45, gloss=120, metal=0)
            c.poly(arch(x, cell * .17, y1, y0 + rh * .66, y0 + 17), (GOLD, (128, 112, 88), WHITE)[j], h=lvl - 70)
    return c


def ablaq():
    c = Cell("ablaq", (112, 100, 84), h=90, gloss=60)
    n = 64
    w = c.w / n
    for k in range(n):
        c.rect(k * w + .8, 1.5, (k + 1) * w - .8, c.h - 1.5, jit(TERRA if k % 2 else WHITE, .05), h=150)
    return c


def moulding():
    c = Cell("moulding", CREAM, h=140, gloss=45)
    for y0, y1, h, f in ((0, 10, 210, 1.08), (10, 16, 90, .72), (16, 40, 170, 1.0), (40, 46, 90, .72), (46, 64, 190, 1.04)):
        c.rect(0, y0, c.w, y1, tuple(min(255, round(v * f)) for v in CREAM), h=h)
    for k in range(128):
        x = (k + .5) * 16
        c.poly(lozenge(x, 28, 6, 9), tuple(round(v * .82) for v in CREAM), h=120)
    return c


def goldband():
    c = Cell("goldband", GOLD, h=150, metal=235, gloss=170)
    for k in range(128):
        x = (k + .5) * 16
        c.poly(lozenge(x, 16, 7, 10), GOLD2, h=215)
        c.poly(lozenge(x, 16, 3, 5), (150, 100, 36), h=150)
    c.rect(0, 0, c.w, 3, GOLD2, h=220)
    c.rect(0, 29, c.w, 32, GOLD2, h=220)
    return c


def cobaltband():
    c = Cell("cobaltband", COBALT, h=150, gloss=160)
    for k in range(64):
        x = (k + .5) * 32
        c.poly(star(x, 16, 11), WHITE, h=160)
        c.gold(star(x, 16, 6))
    return c


def jali():
    c = Cell("jali", CREAM, h=170, gloss=45)
    n = 64
    for k in range(n):
        x = (k + .5) * 32
        c.poly(star(x, 32, 14, rot=math.pi / 8), (74, 58, 40), h=40)
        c.poly(star(x, 32, 5, rot=0), WHITE, h=170)
        for y in (13, 51):
            c.poly(lozenge(x + 16, y, 6, 7), (74, 58, 40), h=40)
    c.rect(0, 0, c.w, 5, WHITE, h=220)
    c.rect(0, 59, c.w, 64, WHITE, h=220)
    return c


def lattice(c, x0, y0, x1, y1, step, hole, r=.40):
    """turned-wood screen with lit gaps"""
    c.rect(x0, y0, x1, y1, WOOD, h=165, gloss=60)
    nx, ny = round((x1 - x0) / step), round((y1 - y0) / step)
    sx, sy = (x1 - x0) / nx, (y1 - y0) / ny
    for j in range(ny):
        for k in range(nx):
            cx, cy = x0 + (k + .5) * sx, y0 + (j + .5) * sy
            c.poly(star(cx, cy, sx * (r + .08)), jit(hole, .14), h=70, glow=230, gloss=120)
            if (j + k) % 2 == 0:
                c.poly(star(cx, cy, sx * .17), WOOD, h=165, glow=0)


PANE, PANE2 = (70, 86, 100), (104, 122, 134)


def panes(c, x0, y0, x1, y1, nx, ny, bar=5, frame=(214, 208, 192)):
    """glazing bars with cool glass, lit at night"""
    c.rect(x0, y0, x1, y1, frame, h=185, metal=0, gloss=70, glow=0)
    sx, sy = (x1 - x0 - bar) / nx, (y1 - y0 - bar) / ny
    for j in range(ny):
        for k in range(nx):
            a, b = x0 + bar + k * sx, y0 + bar + j * sy
            f = 1 - .35 * j / max(1, ny - 1)
            col = tuple(round(p * (1 - f) + q * f) for p, q in zip(PANE, PANE2))
            c.rect(a, b, a + sx - bar, b + sy - bar, jit(col, .10), h=90, gloss=225, glow=190)


def mashrabiya():
    """narrow sash window, star tracery at the top"""
    c = Cell("mashrabiya", (58, 40, 30), h=150, gloss=60)
    panes(c, 16, 150, 240, 496, 4, 5, 9)
    c.rect(16, 312, 240, 328, (214, 208, 192), h=215, glow=0)
    c.rect(16, 8, 240, 138, (58, 40, 30), h=150)
    for x, y in ((128, 78), (60, 112), (196, 112)):
        c.poly(star(x, y, 46 if x == 128 else 24), WHITE, h=190, gloss=70)
        c.poly(star(x, y, 38 if x == 128 else 18), COBALT2, h=90, gloss=225, glow=170)
        c.poly(star(x, y, 18 if x == 128 else 8), (208, 164, 84), h=90, gloss=225, glow=230)
    return c


def qamariya():
    """French window with a restrained stained-glass rose in the arch"""
    c = Cell("qamariya", (58, 40, 30), h=150, gloss=60)
    glass = ((64, 86, 128), (176, 146, 86), (98, 112, 120), (132, 66, 52))
    cx, cy = 128, 134
    c.poly(star(cx, cy, 118, 32, .99), WHITE, h=190)
    for ring, (r0, r, n) in enumerate(((78, 112, 16), (44, 72, 8))):
        for k in range(n):
            a0, a1 = 2 * math.pi * (k + .07) / n, 2 * math.pi * (k + .93) / n
            am = (a0 + a1) / 2
            c.poly([(cx + q * math.cos(a), cy + q * math.sin(a)) for q, a in ((r0, a0), (r * .93, a0), (r, am), (r * .93, a1), (r0, a1))],
                   jit(glass[k % 2 + ring * 2 * (k % 2)], .08), h=100, glow=200, gloss=210)
    c.poly(star(cx, cy, 38), WHITE, h=190)
    c.poly(star(cx, cy, 30), (208, 164, 84), h=100, glow=235, gloss=210)
    c.rect(0, 222, 256, 240, GOLD, h=215, metal=235, gloss=170, glow=0)
    for k in range(2):
        x0 = 14 + k * 116
        panes(c, x0, 244, x0 + 112, 430, 2, 4, 8)
        c.rect(x0, 430, x0 + 112, 504, (74, 50, 36), h=160, glow=0)
        c.rect(x0 + 12, 442, x0 + 100, 494, (92, 62, 44), h=185)
    return c


def brick():
    c = Cell("brick", (158, 146, 128), h=90, gloss=30)
    for j in range(16):
        for k in range(-1, 65):
            x = (k + .5 * (j % 2)) * 32
            col = jit((136, 70, 52), .10) if random.random() > .10 else jit((104, 56, 46), .08)
            c.rect(x + .8, j * 16 + .8, x + 31.2, j * 16 + 15.2, col, h=140 + DEPTH.randint(-20, 20))
    return c


def slate():
    c = Cell("slate", (44, 48, 56), h=80, gloss=80)
    for j in range(15, -1, -1):
        for k in range(-1, 86):
            w = 2048 / 85
            x = (k + .5 * (j % 2)) * w
            y = j * 16
            c.poly([(x + .6, y - 4), (x + w - .6, y - 4), (x + w - .6, y + 11), (x + w / 2, y + 17), (x + .6, y + 11)], jit((82, 90, 104), .13), h=150 + DEPTH.randint(-22, 22))
    return c


def clock():
    c = Cell("clock", COBALT, h=130, gloss=150)
    C = 128
    disc = lambda r: star(C, C, r, 32, 1)
    c.gold(disc(126), h=220)
    c.poly(disc(112), COBALT, h=150, metal=0, gloss=150)
    c.poly(disc(88), (232, 226, 206), h=140, metal=0, gloss=150, glow=170)
    for k in range(12):  # marks, no numerals
        a = math.pi * k / 6
        x, y = C + 100 * math.cos(a), C + 100 * math.sin(a)
        c.gold(star(x, y, 11 if k % 3 == 0 else 7), h=190)
    c.poly(star(C, C, 58), (196, 184, 152), h=140, metal=0, glow=140)
    c.poly(star(C, C, 48), (232, 226, 206), h=140, metal=0, glow=170)
    for a, L, w in ((-2.55, 52, 6), (-.72, 80, 4)):
        d, n = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        c.poly([(C - 14 * d[0] + w * n[0], C - 14 * d[1] + w * n[1]), (C + L * d[0], C + L * d[1]), (C - 14 * d[0] - w * n[0], C - 14 * d[1] - w * n[1])], DARK, h=200, glow=0)
    c.gold(disc(9), h=230)
    return c


def door():
    c = Cell("door", (74, 42, 24), h=130, gloss=70)
    for k in range(2):
        x0 = 6 + k * 124
        c.rect(x0, 8, x0 + 120, 506, (104, 60, 32), h=160)
        for j in range(4):
            y = 74 + j * 122
            cx = x0 + 60
            c.gold(star(cx, y, 54), h=205)
            c.poly(star(cx, y, 48), (84, 46, 24), h=150, metal=0, gloss=70)
            c.poly(star(cx, y, 34), COBALT, h=170, metal=0, gloss=160)
            c.gold(star(cx, y, 20), h=220)
            for dx in (-52, 52):
                c.gold(star(cx + dx, y + 61, 7, 6), h=230)
    c.rect(122, 0, 134, 512, GOLD, h=220, metal=235, gloss=170)
    return c


def banner():
    """drawn 256 x 461, the shape of the cloth (0.50 x 0.90, BANNER in model.py), and stretched over the cell"""
    c = Cell("banner", GOLD, h=128, gloss=24)
    H, V = 461, 44  # V: depth of the swallow tail
    poly = lambda pts, col: c.poly([(x, y * 512 / H) for x, y in pts], col)
    for m, col in ((9, GREEN), (17, GOLD), (21, GREEN)):  # the border follows the tail
        k = m * math.hypot(V, 128) / 128
        side = H - V * m / 128 - k
        poly([(m, m), (256 - m, m), (256 - m, side), (128, H - V - k), (m, side)], col)
    cx, cy = 128, 172
    pts = [(cx + 68 * math.cos(a), cy + 68 * math.sin(a)) for a in [2 * math.pi * k / 48 for k in range(48)]]
    poly(pts, GOLD2)
    poly([(cx + 23 + (x - cx) * .82, cy + (y - cy) * .82) for x, y in pts], GREEN)
    poly(star(cx + 36, cy, 25), GOLD2)
    for y, k in [(y, k) for y in (66, 278) for k in range(5)]:
        poly(lozenge(48 + k * 40, y, 11, 15), GOLD if k % 2 else WHITE)
    for k in range(3):
        x, low = 128 + (k - 1) * 58, 384 if k == 1 else 402
        poly(drop(x, 310, low, 17), GOLD)
        poly(drop(x, 330, low - 12, 9), GREEN)
    ImageDraw.Draw(c.im["alpha"]).polygon([(0, 1024), (256, 1024 * (H - V) / H), (512, 1024)], fill=0)
    for x in range(0, 512):  # hanging folds
        f = .86 + .14 * math.cos(x / 512 * 6 * math.pi)
        col = c.im["diff"].crop((x, 0, x + 1, 1024)).point(lambda v: round(v * f))
        c.im["diff"].paste(col, (x, 0))
        c.im["height"].paste(round(90 + 70 * f), (x, 0, x + 1, 1024))
    return c


def gore():
    """one dome segment: gilded scales, cobalt ribs with a gold edge, one cobalt tear drop"""
    c = Cell("gore", GOLD, h=140, metal=215, gloss=165)
    sc = 32
    for j in range(17, -1, -1):
        y = j * sc
        for k in range(-1, 9):
            x = (k + (j % 2) * .5) * sc
            c.poly(arch(x + 16, 15.8, y - 18, y + 8, y + sc, 6), (150, 104, 38), h=120)
            c.poly(arch(x + 16, 14.2, y - 18, y + 7, y + sc - 3, 6), jit((222, 170, 72) if (j + k) % 3 else (238, 192, 98), .05), h=155)
    c.poly(drop(128, 150, 440, 62), GOLD2, h=215)
    c.poly(drop(128, 180, 428, 48), COBALT, h=165, metal=0)
    c.poly(drop(128, 222, 416, 33), GOLD2, h=205, metal=225)
    c.poly(drop(128, 252, 408, 23), COBALT, h=165, metal=0)
    c.gold(star(128, 366, 14), h=215)
    c.rect(0, 462, 256, 512, WHITE, h=170, metal=0)
    for k in range(4):
        c.poly(star(32 + 64 * k, 487, 24), COBALT, h=180)
        c.gold(star(32 + 64 * k, 487, 11), h=200)
    c.rect(0, 452, 256, 462, GOLD2, h=215, metal=235)
    for x0, x1, a, b in ((0, 15, 0, 7), (241, 256, 249, 256)):
        c.rect(x0, 0, x1, 512, GOLD2, h=225, metal=225)
        c.rect(a, 0, b, 512, COBALT, h=235, metal=0)
    return c


def arabesque():
    c = Cell("arabesque", COBALT, h=140, gloss=165)

    def scroll(x, y, r, a0, turn, col, w):
        pts = []
        for k in range(46):
            t = k / 45
            a = a0 + turn * t * 3.4 * math.pi
            q = r * (1 - .86 * t)
            pts.append((x + q * math.cos(a), y + q * math.sin(a)))
        metal = 235 if col is GOLD else 0
        c.line(pts, w, col, h=180, metal=metal)
        for k in range(5, 40, 7):
            px, py = pts[k]
            a = math.atan2(py - y, px - x)
            L = r * .24 * (1 - k / 60)
            c.poly([(px, py), (px + L * .5 * math.cos(a + .7), py + L * .5 * math.sin(a + .7)), (px + L * math.cos(a), py + L * math.sin(a)),
                    (px + L * .5 * math.cos(a - .7), py + L * .5 * math.sin(a - .7))], COBALT2 if k % 2 else TERRA, h=170, metal=0)
        c.poly(star(x, y, r * .26, 6), WHITE, h=185, metal=0)
        c.gold(star(x, y, r * .12, 6), h=200)

    for j in range(4):
        for k in range(4):
            x, y = 64 + k * 128, 64 + j * 128
            scroll(x, y, 60, (0 if (j + k) % 2 else math.pi), 1 if k < 2 else -1, GOLD, 5)
    for j in range(5):
        for k in range(5):
            c.poly(star(k * 128, j * 128, 17, 8), WHITE, h=180, metal=0)
            c.poly(star(k * 128, j * 128, 11, 8), TERRA, h=180, metal=0)
    return c


def marble():
    c = Cell("marble", (214, 210, 200), h=140, gloss=110)
    for k in range(26):
        x, y = random.uniform(-40, 256), random.uniform(0, 256)
        pts = [(x, y)]
        for _ in range(7):
            x, y = x + random.uniform(4, 34), y + random.uniform(-26, 26)
            pts.append((x, y))
        c.line(pts, random.uniform(.6, 2), jit((178, 174, 164), .06))
    c.im["diff"] = c.im["diff"].filter(ImageFilter.GaussianBlur(1.5))
    return c


def simple(name, col, **k):
    return Cell(name, col, **k)


def hedge():
    c = Cell("hedge", (30, 50, 28), h=100, gloss=30)
    for _ in range(2600):
        x, y, r = random.uniform(0, 256), random.uniform(0, 256), random.uniform(2, 6)
        c.poly(star(x, y, r, 4), jit((44, 70, 36), .3), h=random.randint(100, 180))
    return c


def noise(size, cell, amp):
    s = (max(2, size[0] // cell), max(2, size[1] // cell))
    im = Image.frombytes("L", s, bytes(random.getrandbits(8) for _ in range(s[0] * s[1]))).resize(size, Image.BICUBIC)
    return im.point(lambda v: round(128 + (v - 128) / 128 * amp))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    layers = {"diff": Image.new("RGB", (N, N), CREAM), **{k: Image.new("L", (N, N), v) for k, v in
              (("height", 128), ("metal", 0), ("gloss", 40), ("glow", 0), ("alpha", 255))}}
    cells = [("ashlar", ashlar(), 1), ("frieze", frieze(), .3), ("muqarnas", muqarnas(), .6), ("ablaq", ablaq(), .7), ("moulding", moulding(), 1),
             ("goldband", goldband(), .3), ("cobaltband", cobaltband(), .3), ("jali", jali(), .8), ("mashrabiya", mashrabiya(), .4),
             ("qamariya", qamariya(), .3), ("door", door(), .4), ("banner", banner(), .3), ("gore", gore(), .3), ("arabesque", arabesque(), .3),
             ("slate", slate(), .8), ("brick", brick(), .8), ("clock", clock(), .2), ("gold", simple("gold", GOLD, h=128, metal=235, gloss=175), .3), ("marble", marble(), .3), ("iron", simple("iron", (44, 46, 48), metal=120, gloss=110), .4),
             ("hedge", hedge(), .5), ("terracotta", simple("terracotta", (150, 82, 58)), 1), ("paving", simple("paving", (38, 66, 92), gloss=250), .2),
             ("lamp", simple("lamp", (250, 206, 128), glow=255, gloss=120), 0), ("dark", simple("dark", DARK), .3)]
    for name, c, wear in cells:
        for k, im in c.im.items():
            im = im.resize((c.w, c.h), Image.LANCZOS)
            if k == "diff" and wear:
                for cell, amp in ((90, 9), (17, 8), (2, 9)):
                    n = noise((c.w, c.h), cell, amp * wear)
                    im = Image.merge("RGB", [ImageChops.add(ch, n, 1, -128) for ch in im.split()])
            layers[k].paste(im, REGION[name][:2])
    # crevices a little darker, like the baked dirt of the vanilla textures
    h = layers["height"]
    cav = ImageChops.subtract(h, h.filter(ImageFilter.GaussianBlur(5)), 1, 128).point(lambda v: min(255, round(255 * (1 - max(0, 128 - v) / 128 * .75))))
    layers["diff"] = Image.merge("RGB", [ImageChops.multiply(ch, cav) for ch in layers["diff"].split()])
    # glass as dark as vanilla's: the night glow shows the brightness of the diffuse, nothing else tones a window down
    for name in ("mashrabiya", "qamariya"):
        box = REGION[name]
        pane, glass = layers["diff"].crop(box), layers["glow"].crop(box).point(lambda v: min(255, v * 2))
        layers["diff"].paste(pane.point(lambda v: round(v * GLASS)), box, glass)
    d = layers["diff"].convert("RGBA")
    d.putalpha(layers.pop("alpha"))
    layers["diff"] = d
    for k, im in layers.items():
        im.save(os.path.join(OUT, f"embassy_tower_{k}.png"), compress_level=2)
    print("atlas written")
