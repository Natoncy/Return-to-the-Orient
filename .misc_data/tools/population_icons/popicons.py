"""Population (resident head) icons of the Nomads and Envoys, cut from their player portrait tiles.

The method is Paradise in Chains' `_dev/popicons.py`: the 256 px picker tile (rendered from the real portrait model by
../portrait_body/icon.js) is cropped to the head, given a vanilla-like rounded bust bottom, a light grade and a dark
outline. So the icon, the picker tile and the talking portrait show the same person.

Writes to data/graphics/icons/residents/ (plain 128 px PNG, no .dds beside them):
    icon_resident_nomad.png, icon_resident_envoy.png    population level, product lists, profiles, keywords, quests
    icon_residence_envoy.png                            the Envoy head on the green residence frame (1404000017)

    python popicons.py              write the icons
    python popicons.py --out DIR    write them to DIR instead (to look at first)
"""
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
DST = os.path.join(MOD, "data", "graphics", "icons", "residents")
FRAME_SRC = "D:/anno_data/1800/data/ui/2kimages/main/3dicons/icon_resident_0.dds"     # vanilla house on a navy frame
N, SS = 128, 4
OUTLINE = (28, 24, 24)

# crop of the 256 px tile: centre x of the head, y of the icon's top edge, tile px across the icon; lift = gamma (< 1
# brightens); neck = half width of the bust mask at y 74, where it starts (32 = PiC; wider for the Nomad's headscarf)
TILES = dict(
    nomad=dict(mod="26_nomad", cx=129, top=2, size=216, lift=1.0, neck=44.0),
    envoy=dict(mod="27_envoy", cx=128, top=2, size=212, lift=1.0, neck=32.0),
)


def tile(who):
    root = os.path.join(MOD, "shared_portraits")
    # by suffix, so renumbering the portraits does not break it
    folder = next(d for d in sorted(os.listdir(root)) if d.endswith("_" + who))
    return Image.open(os.path.join(root, folder, "data/ui/2kimages/main/profiles", "orient_portrait_%s.png" % who)).convert("RGBA")


def down(mask):
    return np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).resize((N, N), Image.BOX), np.float32) / 255.0


def bust_mask(neck):
    """rounded bust bottom like the vanilla icons, 1 inside; above y 74 only the figure's own alpha counts"""
    n = N * SS
    y, x = (np.mgrid[0:n, 0:n] + 0.5) / SS
    cx, cy, rx, ry = 64.0, 92.0, 46.0, 34.0
    ell = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0
    t = np.clip((y - 74.0) / (cy - 74.0), 0, 1)
    half = neck + (rx - neck) * np.sqrt(t)
    cone = (y >= 74.0) & (y <= cy) & (np.abs(x - cx) <= half)
    return down((ell | cone | (y < 74.0)).astype(np.float32))


def grade(rgb):
    lum = rgb @ np.array([0.299, 0.587, 0.114], np.float32)
    rgb = lum[..., None] + (rgb - lum[..., None]) * 1.12
    return np.clip((rgb - 0.45) * 1.12 + 0.45, 0, 1)


def make(who):
    f = TILES[who]
    pad = 64
    t = tile(who)
    canvas = Image.new("RGBA", (t.width + 2 * pad, t.height + 2 * pad), (0, 0, 0, 0))
    canvas.paste(t, (pad, pad))
    pm = np.asarray(canvas, np.float32) / 255.0
    pm = np.dstack([pm[..., :3] * pm[..., 3:], pm[..., 3]])          # premultiplied for a halo-free downscale
    x0, y0 = f["cx"] - f["size"] / 2.0 + pad, f["top"] + pad
    box = (x0, y0, x0 + f["size"], y0 + f["size"])
    pm = np.stack([np.asarray(Image.fromarray(pm[..., i]).resize((N, N), Image.LANCZOS, box=box), np.float32)
                   for i in range(4)], -1)
    pm = np.clip(pm, 0, 1)
    alpha = pm[..., 3] * bust_mask(f["neck"])
    rgb = np.where(pm[..., 3:] > 1e-4, pm[..., :3] / np.maximum(pm[..., 3:], 1e-4), 0)
    rgb = grade(np.clip(rgb, 0, 1) ** f["lift"])
    rgb = np.asarray(Image.fromarray((rgb * 255).astype(np.uint8)).filter(
        ImageFilter.UnsharpMask(radius=1.0, percent=60, threshold=1)), np.float32) / 255.0
    grown = np.asarray(Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)).filter(
        ImageFilter.GaussianBlur(0.6)), np.float32) / 255.0
    grown = np.maximum(grown, alpha)
    out_a = alpha + grown * (1 - alpha)
    ol = np.array(OUTLINE, np.float32) / 255.0
    out = (rgb * alpha[..., None] + ol * (grown * (1 - alpha))[..., None]) / np.maximum(out_a[..., None], 1e-4)
    out = np.where(out_a[..., None] > 0.004, out, ol)                # colour bled into the border for clean mips
    return Image.fromarray((np.clip(np.dstack([out, out_a]), 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")


def green_frame():
    """vanilla residence frame, border greyed, navy and house replaced by a green radial fill"""
    im = Image.open(FRAME_SRC).convert("RGBA")
    a = np.asarray(im, np.float32) / 255.0
    a[:, 64:] = a[:, 63::-1]                                          # the chimney covers the border's upper right
    solid = (a[..., 3] > 0.5).astype(np.float32)
    inner = Image.fromarray((solid * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(15))
    inner = np.asarray(inner.filter(ImageFilter.GaussianBlur(0.7)), np.float32)[..., None] / 255.0
    lum = (a[..., :3] @ np.array([0.299, 0.587, 0.114], np.float32))[..., None]
    y, x = np.mgrid[0:N, 0:N]
    r = np.clip(np.hypot(x - 63.5, y - 63.5) / 62.0, 0, 1)[..., None]
    fill = np.array([74, 148, 58], np.float32) / 255 * (1 - r) + np.array([30, 82, 28], np.float32) / 255 * r
    rgb = lum * (1 - inner) + fill * inner
    return Image.fromarray((np.clip(np.dstack([rgb, a[..., 3]]), 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")


def residence(head):
    out = Image.new("RGBA", (N, N), OUTLINE + (0,))
    out.alpha_composite(green_frame().resize((104, 104), Image.LANCZOS), (12, 18))
    out.alpha_composite(head)
    return out


def main(argv):
    dst = argv[argv.index("--out") + 1] if "--out" in argv else DST
    os.makedirs(dst, exist_ok=True)
    heads = {who: make(who) for who in TILES}
    for who, im in heads.items():
        im.save(os.path.join(dst, "icon_resident_%s.png" % who))
    residence(heads["envoy"]).save(os.path.join(dst, "icon_residence_envoy.png"))
    print("wrote 3 icons to", dst)


if __name__ == "__main__":
    main(sys.argv[1:])
