"""python mesh.py <work dir>: builds the interior, packs its atlas -> interior.npz (used by bake.py in Blender and by install.py)"""
import sys, numpy as np, model
W, H = 4096, 2048
if __name__ == '__main__':
    m = model.build(*(np.load(sys.argv[1] + '/orig.npz')[k] for k in 'PI')); P, N, S, A, I, bake, q = m.pack(W, H); np.savez(sys.argv[1] + '/interior.npz', P=P, N=N, S=S, A=A, I=I, bake=bake, size=(W, H))
    print(f'{len(P)} vertices, {len(I)} triangles, {bake.sum()} baked, {len(m.islands)} islands, {q:.0f} texels per tile, bounds {P.min(0).round(2)} {P.max(0).round(2)}, atlas uv {A.min():.4f}..{A.max():.4f}')
