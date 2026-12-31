#!/usr/bin/env python3
"""Embassy tower textures: turns the layers of paint.py into the shipped DDS files and paves the plot.

Usage: python3 build_textures.py <layer dir> <texconv> <extracted> [mod root] [--best] [--ground]        (layer dir = output of paint.py; needs Pillow and numpy)
<extracted> = folder with the unpacked game data; the paving comes from the investor residence. --ground writes only the ground.
Encodes BC7 with mode 6 only: half a minute, mean error of the colours 1.5 of 255. --best tries every mode, about ten minutes on the processor.
norm: R = 128 - k dh/dx, G = 128 + k dh/dy (OpenGL, y down in the picture), B = 0 (blue would glow by day), A = gloss
metal: R = metallic, A = ambient occlusion from the hollows of the height layer
mask: each instance picks one channel at random. R = every window, G = the small windows stay dark, B = they light up late
"""
import os
import random
import struct
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

sys.dont_write_bytecode = True
import model  # noqa: E402
from regions import REGION, N  # noqa: E402

QUICK = () if "--best" in sys.argv else ("-bc", "q")
ONLY_GROUND = "--ground" in sys.argv
sys.argv = [a for a in sys.argv if not a.startswith("--")]
SRC, TEXCONV, GAME = sys.argv[1:4]
HERE = os.path.dirname(os.path.abspath(__file__))
MOD = sys.argv[4] if len(sys.argv) > 4 else os.path.join(HERE, "../../../..")
OUT = os.path.join(MOD, "data/graphics/buildings/orient/oriental_embassy/maps")
TMP = tempfile.mkdtemp()
ALPHA_REF = .4  # cAlphaRef in the cfg
# relief per region: strength of the sharp edges, strength of a wide bevel (survives the smaller mips), roughness of the surface.
# Aim: a spread (standard deviation) of R and G near 25 to 35 on masonry, as measured on vanilla brick walls
RELIEF = {"brick": (1.7, 5.0, 9), "ashlar": (2.0, 6.5, 9), "slate": (1.7, 5.0, 6), "ablaq": (1.6, 2.5, 6), "moulding": (1.1, .8, 4), "frieze": (1.8, 2.2, 0),
          "muqarnas": (1.3, 1.6, 0), "cobaltband": (1.6, 1.5, 0), "arabesque": (1.8, 2.2, 0), "gore": (1.4, 1.8, 0), "door": (1.5, 1.6, 3),
          "mashrabiya": (1.3, .8, 0), "qamariya": (1.3, .8, 0), "terracotta": (1.5, 0, 9), "marble": (1.5, 0, 4), "hedge": (1.8, 1.5, 0)}


def halve(im):
    """box filter, every channel on its own: Pillow would weight the colours by alpha"""
    return Image.merge(im.mode, [c.resize((max(1, im.width // 2), max(1, im.height // 2)), Image.BOX) for c in im.split()])


def keep_coverage(im, share):
    """scale the alpha so that the same share of the picture passes the alpha test as at full size"""
    hist, want, seen = im.split()[3].histogram(), share * im.width * im.height, 0
    for cut in range(255, 0, -1):
        seen += hist[cut]
        if seen >= want:
            break
    k = ALPHA_REF * 255 / max(1, cut)
    r, g, b, al = im.split()
    return Image.merge("RGBA", (r, g, b, al.point(lambda v: min(255, round(v * k))))) if k > 1 else im


def ship(im, name, fmt="BC7_UNORM", levels=3, coverage=False):
    """The encoder gets uncompressed DDS files with a finished mip chain. The Linux texconv turns PNG input into linear
    colour and multiplies it by alpha, which ruins normal maps and darkens everything."""
    im = im.convert("RGBA")
    al = im.split()[3].histogram()
    share = sum(al[round(ALPHA_REF * 255):]) / (im.width * im.height)
    chain = [im]
    while max(im.size) > 1:
        im = halve(im)
        chain.append(keep_coverage(im, share) if coverage else im)
    files = []
    for k in range(levels):
        w, h = chain[k].size
        head = struct.pack("<4s7I44x", b"DDS ", 124, 0x2100F, h, w, w * 4, 1, len(chain) - k)
        head += struct.pack("<2I4s5I", 32, 4, b"DX10", 0, 0, 0, 0, 0) + struct.pack("<5I", 0x401008, 0, 0, 0, 0) + struct.pack("<5I", 28, 3, 0, 1, 0)
        files.append(os.path.join(TMP, f"{name}_{k}.dds"))
        with open(files[-1], "wb") as f:
            f.write(head + b"".join(c.tobytes() for c in chain[k:]))
    subprocess.run([TEXCONV, "-nologo", "-sepalpha", "-f", fmt, "-y", *QUICK, "-o", OUT, "--", *files], check=True, stdout=subprocess.DEVNULL)
    print(name, levels, "levels")


def slopes(h, k):
    """red and green of the normal map; offset() wraps, which is right for the tiling strips"""
    off = lambda dx, dy: ImageChops.offset(h, dx, dy)
    return ImageChops.subtract(off(1, 0), off(-1, 0), 1 / k, 128), ImageChops.subtract(off(0, -1), off(0, 1), 1 / k, 128)


def grain(size, amp, rnd):
    """rough stone: noise at three sizes around 128"""
    out = Image.new("L", size, 128)
    for cell, share in ((2, .45), (5, .8), (14, 1.3)):
        s = (size[0] // cell, size[1] // cell)
        n = Image.frombytes("L", s, rnd.randbytes(s[0] * s[1])).resize(size, Image.BICUBIC)
        out = ImageChops.add(out, n.point(lambda v: round(128 + (v - 128) / 128 * amp * share)), 1, -128)
    return out


def relief(height):
    rnd = random.Random(1404)
    red, green = slopes(height.filter(ImageFilter.GaussianBlur(.6)), 1.1)
    for name, (sharp, wide, rough) in RELIEF.items():
        h = height.crop(REGION[name])
        if rough:
            h = ImageChops.add(h, grain(h.size, rough, rnd), 1, -128)
        fine = slopes(h.filter(ImageFilter.GaussianBlur(.6)), sharp)
        if wide:
            bevel = slopes(h.filter(ImageFilter.GaussianBlur(2.2)), wide)
            fine = [ImageChops.add(a, b, 1, -128) for a, b in zip(fine, bevel)]
        for whole, part in zip((red, green), fine):
            whole.paste(part.point(lambda v: max(14, min(242, v))), REGION[name][:2])
    return red, green


def model_maps():
    lay = {k: Image.open(os.path.join(SRC, f"embassy_tower_{k}.png")) for k in ("diff", "height", "metal", "gloss", "glow")}
    lay = {k: v if k == "diff" else v.convert("L") for k, v in lay.items()}
    box = REGION["paving"]  # 7 x 7 slabs for the terrace
    floor = np.rint(slabs(7, 7, 7)[0].clip(0, 255))
    pic = [Image.fromarray(floor[..., k].astype(np.uint8)) for k in range(12)]
    lay["diff"] = lay["diff"].convert("RGBA")  # the model's cDiffuseColor is 0.75, the decal's 1
    lay["diff"].paste(Image.merge("RGBA", (*(c.point(lambda v: min(255, round(v * .75 ** (-1 / 2.2)))) for c in pic[:3]), Image.new("L", pic[0].size, 255))), box)
    lay["gloss"].paste(pic[7], box)
    for k, v in (("metal", 0), ("glow", 0), ("height", 128)):
        lay[k].paste(v, box)
    zero = Image.new("L", (N, N), 0)
    ship(lay["diff"].convert("RGBA"), "oriental_embassy_tower_diff", coverage=True)
    h = lay["height"].filter(ImageFilter.GaussianBlur(.6))
    r, g = relief(lay["height"])
    r.paste(pic[4], box)
    g.paste(pic[5].point(lambda v: min(255, 256 - v)), box)  # green of a model runs the other way than on a decal
    ship(Image.merge("RGBA", (r, g, zero, lay["gloss"])), "oriental_embassy_tower_norm")
    ao = ImageChops.subtract(h, h.filter(ImageFilter.GaussianBlur(7)), 1 / 1.6, 235).point(lambda v: max(110, min(255, v)))
    ship(halve(Image.merge("RGBA", (lay["metal"], zero, zero, ao))), "oriental_embassy_tower_metal")
    # windows: pure white panes like vanilla, one pixel smaller so the bars stay dark. Clock and lamps have a bright
    # diffuse, so their mask is low: the shader shows min(1, 4 v) of it, with v = (mask / .35) ** 2 * .35 below .35
    glow = lay["glow"].point(lambda v: 255 if v > 110 else 0).filter(ImageFilter.MinFilter(3))
    for name, level in (("clock", 34), ("lamp", 52)):
        glow.paste(lay["glow"].crop(REGION[name]).point(lambda v: min(level, v * level // 150)), REGION[name])
    dark, late = glow.copy(), glow.copy()
    box = REGION["mashrabiya"]
    dark.paste(0, box)
    late.paste(glow.crop(box).point(lambda v: v * .55), box)
    ship(halve(Image.merge("RGB", (glow, dark, late))), "oriental_embassy_tower_mask", "BC1_UNORM")


def slabs(nx, ny, seed):
    """nx x ny investor slabs from residence_tier05_04 (28 slabs on 3 units): blocks out of its two lit strips, laid out anew.
    Channels: diff rgba, norm rgba, height rgba. Returns the slabs and the whole source."""
    src = os.path.join(GAME, "data/graphics/buildings/residence/residence_tier05_04/maps/residence_tier05_04_ground_%s_0.dds")
    maps = np.concatenate([np.asarray(Image.open(src % k).convert("RGBA")) for k in ("diff", "norm", "height")], 2).astype(np.float32)
    out = np.zeros((at(ny) + 1, at(nx) + 1, 12), np.float32)
    # clean slabs (row, column): without litter, the drain, the broken corner and the residence's shadow
    good = {(r, c) for r in (1, 24, 25, 26) for c in range(1, 27)}
    good -= {(r, c) for r in (24, 25, 26) for c in range(13, 21)} | {(26, 25), (26, 26), (1, 2)} | {(1, c) for c in range(20, 27)}
    rnd, free = random.Random(seed), {(j, i) for j in range(ny) for i in range(nx)}
    level = np.mean([maps[at(r):at(r + 1), at(c):at(c + 1), :3].mean() for r, c in good])
    for j in range(ny):
        for i in range(nx):
            if (j, i) not in free:
                continue
            h, w = rnd.choice((1, 2, 2, 3)), rnd.randint(2, 6)
            while any((j + b, i + a) not in free for b in range(h) for a in range(w)):
                h, w = (h - 1, w) if h > 1 else (h, w - 1)
            r, c = rnd.choice([(r, c) for r, c in sorted(good) if all((r + b, c + a) in good for b in range(h) for a in range(w))])
            s = maps[at(r):at(r) + at(h) + 1, at(c):at(c) + at(w) + 1].copy()
            for b in range(h):  # every slab close to the average brightness, or the blocks show as patches
                for a in range(w):
                    q = s[at(b):at(b + 1) + (b == h - 1), at(a):at(a + 1) + (a == w - 1), :3]
                    q *= (level / q.mean()) ** .7
            y, x = at(j), at(i)
            s = s[:out.shape[0] - y, :out.shape[1] - x]
            out[y:y + s.shape[0], x:x + s.shape[1]] = s
            free -= {(j + b, i + a) for b in range(h) for a in range(w)}
    return out[:at(ny), :at(nx)], maps


def at(i):
    """first pixel of slab i in the source"""
    return round(1024 / 28 * i)


def ground():
    """The 6 x 4 plot: slabs, the source's kerb on all four sides, then the shadow of the podium. Both normal channels fall with the
    height's slope (R with u, G with v, picture y down), so turning a piece swaps them and mirroring turns one round.
    Picture row 0 is the +z edge."""
    K, NX, NY = 18, 56, 37  # kerb in pixels (the source has 10: next to the podium that is too thin to see), slabs across and down
    floor, maps = slabs(NX, NY, 1800)
    out = np.pad(floor, ((K, K), (K, K), (0, 0)))
    # kerb: the lower edge of the source, 16 slabs without the drain, turned for the other sides
    run = maps[-10:, at(1):at(17)]
    big = [np.asarray(Image.fromarray(run[..., k]).resize((round(run.shape[1] * 1.6), K), Image.BICUBIC)) for k in range(12)]
    low = np.concatenate([np.stack(big, 2)] * 3, 1)
    low[..., :3] *= 1.3  # lighter than the slabs, as it looks on the residence in the sun
    low[:2, :, :3] *= .45  # joint towards the slabs
    top = low[::-1].copy()
    top[..., 5] = 256 - top[..., 5]
    right = low.transpose(1, 0, 2).copy()
    right[..., [4, 5]] = right[..., [5, 4]]
    left = right[:, ::-1].copy()
    left[..., 4] = 256 - left[..., 4]
    H, W = out.shape[:2]
    out[:, :K], out[:, -K:] = left[:H], right[:H]
    for side, rows in ((top, slice(0, K)), (low, slice(H - K, H))):
        for q in range(K):  # mitred corners
            d = K - q if rows.start == 0 else q + 1
            d = K - d  # columns that belong to the kerbs left and right
            out[rows][q, d:W - d] = side[q, d:W - d]
    out = out.clip(0, 255)
    size = (2048, 1344)
    pic = [Image.fromarray(np.rint(out[..., k]).astype(np.uint8)).resize(size, Image.LANCZOS) for k in range(12)]
    foot = Image.new("L", size, 0)
    d = ImageDraw.Draw(foot)
    for x0, x1, y0, y1 in ((-2.87, 2.87, -1.18, 1.92), (-2.87, -1.20, -1.77, -1.18), (1.20, 2.87, -1.77, -1.18)):  # podium. Not the stairs: uphill the ground covers the lower ones
        d.rectangle(((x0 + 3) / 6 * size[0], (2 - y1) / 4 * size[1], (x1 + 3) / 6 * size[0], (2 - y0) / 4 * size[1]), fill=255)
    a, b = foot.filter(ImageFilter.GaussianBlur(8)), foot.filter(ImageFilter.GaussianBlur(30))
    shade = ImageChops.multiply(a.point(lambda v: 255 - v * .55), b.point(lambda v: 255 - v * .30))
    kerb = Image.new("L", size, 90)  # the shadow is weaker on the kerb, so the edge stays visible all around
    ImageDraw.Draw(kerb).rectangle((K, K, size[0] - K - 1, size[1] - K - 1), fill=255)
    shade = Image.composite(shade, Image.new("L", size, 255), kerb)
    full = Image.new("L", size, 255)
    ship(Image.merge("RGBA", (*(ImageChops.multiply(c, shade) for c in pic[:3]), full)), "oriental_embassy_tower_ground_diff")
    ship(Image.merge("RGBA", (*pic[4:6], Image.new("L", size, 0), pic[7])), "oriental_embassy_tower_ground_norm")
    ship(Image.merge("RGBA", (pic[8], pic[8], pic[8], full)), "oriental_embassy_tower_ground_height")


if not ONLY_GROUND:
    model_maps()
ground()
