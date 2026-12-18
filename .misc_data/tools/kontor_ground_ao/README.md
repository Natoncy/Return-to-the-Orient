# kontor_ground_ao

Rebakes the dark "under the building" patch of the Orient kontor deck
(`maps/kontor_01_ground_plane_diff_*.dds`, based on vanilla
`kontor_03_ground_plane_diff`) for the 1404 oriental warehouse that the three
kontor tiers place.

Vanilla baked a near-black blob where the Old World kontor_03 body stood. The
interior planks are unrecoverable (values 0-10 of ~48), so `build.js` rebuilds
them by copying whole planks from the clean edge strips (seam-aligned, random
vertical offset, mirrored inside y 430..1400), keeps the original near the
deck edges, and multiplies everything by `(1 - blur(footprint, 0.4 m))^3.2`.

Run in a folder holding (paths are relative):
- `kontor_03_ground_plane_diff_0.png` (texconv of the vanilla `_0.dds`)
- glTF exports (`rdm4-bin -e gltf`, one folder each, `out.gltf`) of
  `s_oriental_warehouse_lod0`, `s_oriental_warehouse_goods_lod0`,
  `box_orient_warehouse_no_anim_lod0`, `kontor_03_lod0`

```
node est.js                 # S.bin / deck.bin (local plank brightness)
K=3.2 node build.js         # new_diff_0.png (SIG=0.4 m blur)
node lods.js new_diff_0.png out/kontor_01_ground_plane_diff   # _0.._4 png
texconv -f BC7_UNORM -m 0 -y -o <maps> out/*.png
```

Transforms in `fp.js` mirror `kontor_0N.cfg` (ground plane at x 2.635, scale
1.3; building at (2.538, 0, -0.281), yaw -90 deg) and
`s_oriental_market_building_0N.cfg`. Change them there if the building moves.

## Sand instead of grass and mud (2026-12-18)

`sand.js` runs after `build.js`. It replaces everything outside the plank
rectangle (x 646..1678, y 257..1534 at 2304x1792) with Enbesa
`colony02_beach_05_diff_0.png` (in `sand/`), recoloured to mean 173,144,102
(the in-game Orient terrain sand / 1.3, the deck's screen/texel ratio). The new
alpha is a noisy drift: `1.35*exp(-d/75 px) + (fbm-0.5)*1.1`, gone by 260 px.
Grass tufts on the plank corners (greener or brighter than wood) become sand
too. The normal map gets flat normals plus a faint sand bump there, so the
kontor now ships its own `kontor_01_ground_plane_norm_*.dds`.

```
node sand.js                # sand_diff_0.png, sand_norm_0.png
node lods.js sand_diff_0.png out/kontor_01_ground_plane_diff
node lods.js sand_norm_0.png out/kontor_01_ground_plane_norm
```

## No shadow at all (2026-12-18, user request)

The user wanted the whole dark spot gone, so the shipped deck is built with
`K=0` (no building shadow), and the grass mask in `sand.js` reads the vanilla
texture within 170 px of the plank edge (it flagged light planks otherwise).
`holes.js` closes a vanilla alpha hole at about (1521, 1035).

```
K=0 OUT=flat_diff_0.png node build.js
SAND=192,163,120 AMP=1.15 FALL=50 CUT=190 DIFF=flat_diff_0.png node sand.js   # narrower, brighter sand (user)
node holes.js sand_diff_0.png
node lods.js sand_diff_0.png out/kontor_01_ground_plane_diff
node lods.js sand_norm_0.png out/kontor_01_ground_plane_norm
```

## Lighter roof deck on the warehouse wing (2026-12-18)

`lighten.js` brightens the plank deck with the trapdoor on the side wing of
`s_oriental_warehouse_lod0` (upward faces at y 1.08, local x < -0.5; UV about
689..797 x 798..1007 of 1024). It lifts the deck's low-frequency brightness to
the other wing's planks (uv .905-.995 x .09-.31) and adds 35 %
(`GAIN=0.35`), mean 66 -> 108. Applied to the kontor copies
`1404_import/props/.../s_oriental_warehouse_0{1,2,3}_diff_{0,1,2}.dds` only;
the logistic warehouses use their own copies under `1404_import/buildings/`.

**Revised:** the roof deck change was reverted (git). Instead the ground plank
floor was brightened to match the roof deck as seen in game (screen ~82,61,46
vs ~197,145,91):
```
node brighten.js flat_diff_0.png bright_diff_0.png      # G=2.40,2.38,2.0
node even.js bright_diff_0.png even_diff_0.png          # P=0.5 plank evening
SAND=192,163,120 AMP=1.15 FALL=50 CUT=190 DIFF=even_diff_0.png node sand.js
node holes.js sand_diff_0.png
```
