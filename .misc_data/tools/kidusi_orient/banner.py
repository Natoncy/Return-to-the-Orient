"""Picture behind the trader's name in the island bar (Profile/MoodImage).

python banner.py "<mod root>" [preview.png]     from banner_source.webp to bg_islandbar_karim_orient.png and _0.._3.dds
The game draws the picture MIRRORED at the right end of the bar and cuts off about 29 of the 232 columns at the outer edge
(measured on a screenshot). Below, x counts as seen in game; only the finished picture is flipped. The fade is the alpha of a vanilla one."""
import os, subprocess, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = 'data/ui/2kimages/main/assets/thirdparty_islandbar'
NAME = 'bg_islandbar_karim_orient'
VANILLA = 'D:/anno_data/1800/data/ui/2kimages/main/assets/thirdparty_islandbar/bg_islandbar_esskoping_%d.dds'
SIZES = [(232, 80), (116, 40), (60, 20), (28, 12)]
RIGHT = 212         # right border of the picture; behind it the picture is mirrored on
VISIBLE = 203
TEXCONV = 'C:/tools/texconv.exe'


def seen(size=(232, 80)):
    """RGB as seen in game"""
    src = Image.open(os.path.join(HERE, 'banner_source.webp')).convert('RGB')
    f = src.height / 80
    a = np.asarray(src)
    first = round(src.width - RIGHT * f)                        # source column at x 0, may be negative
    c = np.arange(round(232 * f)) + first
    c = np.where(c < 0, -c, c); c = np.where(c >= src.width, 2 * src.width - 2 - c, c)
    return Image.fromarray(a[:, c]).resize(size, Image.LANCZOS)


def main(mod, preview=None):
    out = os.path.join(mod, OUT); os.makedirs(out, exist_ok=True)
    for k, size in enumerate(SIZES):
        v = os.path.join(out, 'bg_islandbar_esskoping_%d.png' % k)
        subprocess.run([TEXCONV, '-nologo', '-y', '-ft', 'PNG', '-f', 'R8G8B8A8_UNORM', '-o', out, VANILLA % k], check=True, stdout=subprocess.DEVNULL)
        alpha = Image.open(v).convert('RGBA').getchannel('A').copy(); os.remove(v)
        assert alpha.size == size
        im = Image.merge('RGBA', (*seen(size).transpose(Image.FLIP_LEFT_RIGHT).split(), alpha))
        png = os.path.join(out, '%s_%d.png' % (NAME, k)); im.save(png)
        subprocess.run([TEXCONV, '-nologo', '-y', '-f', 'BC7_UNORM', '-sepalpha', '-m', str(7 - k), '-o', out, png], check=True, stdout=subprocess.DEVNULL)
        os.remove(png)
        if k == 0:
            im.save(os.path.join(out, NAME + '.png'))
    if preview:
        p = os.path.join(out, NAME + '_0.dds')
        subprocess.run([TEXCONV, '-nologo', '-y', '-ft', 'PNG', '-f', 'R8G8B8A8_UNORM', '-o', os.path.dirname(preview), p], check=True, stdout=subprocess.DEVNULL)
        im = Image.open(os.path.join(os.path.dirname(preview), NAME + '_0.png')).transpose(Image.FLIP_LEFT_RIGHT)
        bg = Image.new('RGBA', im.size, (24, 24, 28, 255)); bg.alpha_composite(im)
        bg.crop((0, 0, VISIBLE, 80)).resize((VISIBLE * 5, 400), Image.LANCZOS).convert('RGB').save(preview)


if __name__ == '__main__':
    main(*sys.argv[1:])
