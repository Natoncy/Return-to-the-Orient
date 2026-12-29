#!/usr/bin/env python3
"""Embassy tower textures: turns the layers of paint.py into the shipped DDS files and puts the tower's shadow on the ground.

Usage: python3 build_textures.py <layer dir> <texconv> [mod root] [--best]        (layer dir = output of paint.py; needs Pillow)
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

from PIL import Image, ImageChops, ImageDraw, ImageFilter

sys.dont_write_bytecode = True
import model  # noqa: E402
from regions import REGION, N  # noqa: E402

QUICK = () if "--best" in sys.argv else ("-bc", "q")
sys.argv = [a for a in sys.argv if a != "--best"]
SRC, TEXCONV = sys.argv[1:3]
HERE = os.path.dirname(os.path.abspath(__file__))
MOD = sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, "../../../..")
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
    zero = Image.new("L", (N, N), 0)
    ship(lay["diff"].convert("RGBA"), "oriental_embassy_tower_diff", coverage=True)
    h = lay["height"].filter(ImageFilter.GaussianBlur(.6))
    r, g = relief(lay["height"])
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


def ground():
    """paving of the old embassy (its normal and metal maps stay in use) with the tower's shadow in place of the old one"""
    old = os.path.join(HERE, "source/oriental_embassy_ground_diff_0.dds")
    im = Image.open(old).convert("RGBA")
    W, H = im.size
    rgb, alpha = im.convert("RGB"), im.split()[3]
    low = rgb.convert("L").filter(ImageFilter.GaussianBlur(9))
    lit = sorted(low.crop((300, 40, W - 300, 100)).getdata())[1300]
    inner = Image.new("L", (W, H), 0)
    ImageDraw.Draw(inner).rounded_rectangle((40, 40, W - 40, H - 40), 40, fill=255)
    inner = inner.filter(ImageFilter.GaussianBlur(4))
    gain = [min(4.0, lit / max(1, v)) for v in range(256)]
    lowb, inb = low.tobytes(), inner.tobytes()
    chans = []
    for c in rgb.split():
        chans.append(Image.frombytes("L", (W, H), bytes(min(255, int(v * (1 + (gain[l] - 1) * i / 255) + .5)) for v, l, i in zip(c.tobytes(), lowb, inb))))
    K = W / 6.10
    foot = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(foot)
    for pts, _, _ in model.build(2).faces:
        if min(p[2] for p in pts) < .6:
            d.polygon([((x + 3.05) * K, (2.05 - y) * K) for x, y, _ in pts], fill=255, outline=255)
    a, b = foot.filter(ImageFilter.GaussianBlur(7)), foot.filter(ImageFilter.GaussianBlur(26))
    shade = Image.merge("L", (ImageChops.multiply(a.point(lambda v: 255 - v * .52), b.point(lambda v: 255 - v * .28)),))
    out = [ImageChops.multiply(c, shade) for c in chans]
    im = Image.merge("RGBA", (*out, alpha))
    ship(im, "oriental_embassy_tower_ground_diff")


model_maps()
ground()
