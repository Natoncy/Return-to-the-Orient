"""python compose.py <work dir>: baked passes -> the shipped textures (dds, three sizes each) in the mosque's maps folder.
diff = colour x occlusion x softened hall light; norm = RG normal (green flipped to the game's direction), B always-on glow of
windows and lamps, A gloss; metal = no metal, flat parallax; mask = what the lamps light at night; height = constant, keeps
the sun off (see rdmio.py)."""
import sys, os, subprocess, numpy as np, rdmio
from PIL import ImageDraw, ImageFilter
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), *['..'] * 3, *'data/graphics/1404_import/buildings/public/south/sultan_mosque/maps'.split('/'))
NAME, TEXCONV = 's_sultan_mosque_hall_', 'C:/tools/texconv.exe'
half = lambda a: (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4
def spread(a, m):
    """fills everything outside the islands with the colour of the nearest ones, so that no mip level mixes in black"""
    A, M = [a * m[..., None]], [m.astype(np.float32)]
    while min(M[-1].shape) > 1: A.append(half(A[-1])); M.append(half(M[-1]))
    f = A[-1] / np.maximum(M[-1], 1e-6)[..., None]
    for x, w in zip(A[-2::-1], M[-2::-1]): f = f.repeat(2, 0).repeat(2, 1); g = w[..., None]; f = np.where(g > 0, x / np.maximum(g, 1e-6), f)
    return f
def qibla(W, shape):
    """texels of the qibla wall with its niche: they get no relief at all"""
    z = np.load(W + '/interior.npz'); T, N, A = z['P'][z['I']], z['N'][z['I']], z['A'][z['I']] * np.float32(shape[::-1]); x, d = np.abs(T[..., 0]).max(1), T[..., 2].min(1)
    k = (d > 5.995) & (N[..., 2].mean(1) < -.9) | (d > 5.74) & (x < .71) & (T[..., 1].max(1) < 1.75); im = Image.new('L', shape[::-1]); dr = ImageDraw.Draw(im)
    for t in A[k]: dr.polygon([tuple(p) for p in t], fill=255)
    return np.asarray(im.filter(ImageFilter.MaxFilter(9))) > 0
def compose(W):
    img = lambda n: np.asarray(Image.open(f'{W}/bake/{n}.png').convert('RGB')).astype(np.float32) / 255
    with ThreadPoolExecutor(4) as ex: col, nor, misc, ao = ex.map(img, ('color', 'normal', 'misc', 'ao'))
    L = np.load(f'{W}/bake/light.npy').astype(np.float32); m = nor[..., 2] > .02; m &= col.sum(2) > .02
    glow = misc[..., 1]; a = (.18 + .82 * ao[..., 0] ** .85).clip(.18, 1); occ = 1 - .62 + .62 * a
    lum = L @ np.float32([.3, .5, .2]); med = np.median(lum[m]); f = np.clip((np.maximum(lum, 1e-4) / med) ** .38, .62, 1.14); f = f * (1 - glow) + glow
    tint = np.float32([1.04, 1., .93]); diff = col * (occ * (1 - glow) + glow)[..., None] * f[..., None] * tint
    grey = diff.mean(2, keepdims=True); diff = (grey + (diff - grey) * .88) * .94
    lamp = np.clip((L[..., 0] - .85 * L[..., 2]) / (1 - .85 * .56), 0, None); lamp /= np.percentile(lamp[m], 90)       # warm light only: daylight has more blue than red
    mask = np.clip(np.clip(lamp, 0, 1.3) * .26 * (1 - glow) + glow * .85, 0, 1)
    nor = np.where(qibla(W, m.shape)[..., None], np.float32([.5, .5, 1]), nor)
    x, y = rdmio.lean(2 * nor[..., 0] - 1, 1 - 2 * nor[..., 1]); norm = np.dstack([x / 2 + .5, y / 2 + .5, glow * .5, misc[..., 0]])
    print(f'covered {m.mean():.2f}, light median {med:.3f}, diff mean {(diff[m].mean(0) * 255).round(0)}, night mask mean {mask[m].mean():.2f}')
    d = spread(diff.clip(0, 1), m); n = spread(norm, m); k = spread(mask[..., None], m)
    for _ in range(2): k = half(k)
    return dict(diff=d, norm=n, mask=np.repeat(k, 3, 2), metal=np.broadcast_to(np.float32([0, 0, 0, 1]), (64, 64, 4)))
def write(T, W):
    tmp = f'{W}/dds'; os.makedirs(tmp, exist_ok=True); [os.remove(f'{tmp}/{f}') for f in os.listdir(tmp)]
    jobs = {}
    for lod in range(3): n = 64 >> lod; p = f'{tmp}/{NAME}height_{lod}.hdr'; open(p, 'wb').write(b'#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n-Y %d +X %d\n' % (n, n) + bytes((128, 128, 128, 129 + round(np.log2(rdmio.HEIGHT)))) * (n * n)); jobs.setdefault('BC6H_SF16', []).append(p)
    for name, a in T.items():
        for lod in range(3): Image.fromarray((np.asarray(a).clip(0, 1) * 255 + .5).astype(np.uint8)).save(f'{tmp}/{NAME}{name}_{lod}.png', compress_level=1); jobs.setdefault('BC1_UNORM' if name == 'mask' else 'BC7_UNORM', []).append(f'{tmp}/{NAME}{name}_{lod}.png'); a = half(np.asarray(a))
    for fmt, files in jobs.items():
        r = subprocess.run([TEXCONV, '-nologo', '-y', '-sepalpha', '-f', fmt, '-m', '0', '-o', os.path.normpath(OUT), *map(os.path.normpath, files)], capture_output=True, text=True)
        if r.returncode: sys.exit(r.stdout[-800:] + r.stderr[-800:])
    for f in sorted(os.listdir(OUT)):
        if f.startswith(NAME): print(f, os.path.getsize(f'{OUT}/{f}'))
if __name__ == '__main__': write(compose(sys.argv[1]), sys.argv[1])
