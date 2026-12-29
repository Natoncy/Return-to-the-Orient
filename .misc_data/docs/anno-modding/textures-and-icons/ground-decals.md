# Ground decals: layout, reach, grass, replacing paving

The painted ground a building brings along (`<Decals>`, Type Terrain) in any mod: orientation, how far it reaches beyond the plot, edges, gates, and techniques for removing grass or swapping the surface. Worked examples with their values: [orient-ground-decals.md](https://github.com/Natoncy/Return-to-the-Orient/blob/develop/.misc_data/docs/textures-and-icons/orient-ground-decals.md).

## Layout and conventions

- The cfg points at `maps/<name>_ground_diff.psd`; the files are `_0/_1/_2.dds` at full, 1/2 and 1/4 size (some have `_3/_4`). BC7_UNORM with a full mip chain.
- Diffuse alpha is the decal blend mask. Normal: XY in R/G, B 0, gloss in A (exceptions in [material-maps-and-night-lights.md](material-maps-and-night-lights.md)).
- UV orientation (no transformer): u runs along +x, **v along -z**, so image row 0 (the top) is the +z edge. Previews need a decal V flip.
  - Checked on vanilla: factory_04's ground fits its footprint only this way (overlap 0.62 against 0.06 to 0.27 for the other orientations); the pub's decal has a 180 degree transformer and fits with it.
  - If you build the picture with z running down, write it upside down and invert the normal map's green.
  - Symptom of a mistake: the ground lies front-to-back in game. Symmetric yards hide the error.
- `TexCoords` is `0 0 1 1` in almost every vanilla decal (one scan: all 3573 vanilla and 3137 mod decals; another found 3406 of 3482 building decals with it and Type `Terrain`, 67 are `Terrain-Baked`). Whether other values mean min/max or offset/scale is unknown, so do not rely on them for sub-rectangles or mirroring; write a separate texture instead. That costs disk space.
- **Type and shader are a pair: `Terrain` with ShaderID 1, `Terrain-Baked` with ShaderID 2.** Every vanilla decal checked follows this. A copy of a baked decal with only the type changed to `Terrain` (still ShaderID 2) was not drawn at all in game. To switch, start from a decal cfg of the other type, such as `gras_decal_green_3rdparty_02.cfg` (loose, 8 x 8, `Terrain`), and change the maps and the size.
- **`Terrain-Baked` can be cut off.** One loose decal of 16 x 18 units with this type was drawn only up to z = 112, a border of the 16-unit ground pages (also half way from its centre to its edge, so the cause is not certain). `Terrain` is worth a try for anything large; vanilla goes up to half extents 5.2 x 7.7 on buildings and 8 x 8 loose.
- There is no tiling. Bake paving per rectangle size, for example 2 tiles per repeat, opaque to the edge.
- One `DECAL` per build blocker rectangle, placed by its Transformer, `Extents` = half the rectangle. The vanilla palace gate uses two.
- Mirroring a building in x ([mirroring.md](../models/mirroring.md)) = flipping the ground image horizontally, with `R' = 254 - R` in the normal map. Mirror every `_k` level from its own source; do not rebuild the mips.
- Before repainting, rasterise the building's meshes over the decal from above to see which part is visible. A pond or floor mesh can hide the whole centre.
- Converted 1404 grounds are single PNGs named `*_ground_diff_0_0_W_H.png`.

## How far the ground reaches beyond the plot

A building's earth reaches **beyond** its BuildBlocker so that it overlaps neighbours and covers street edges. Measured on vanilla (decal Extents against the `.ifo` BuildBlocker, alpha of the `*_ground_diff`), in tiles:

| Building | Beyond the plot |
|---|---|
| Farmer residence (3 x 3) | 0.10; 99 % opaque inside the plot, about half at the line |
| Worker residence | 0.20 |
| Factories (Timber Factory, Grain Farm 0.30) | 0.2 to 0.3 |
| Marketplace, workshops | 0.05 |
| Pub | 0 |
| Arctic residences | 0.20; Pemmican Cookhouse 0.30, Small Warehouse 0.18, Canteen and Sleeping Bags 0 |
| Ornaments | at most 0.1; 162 of 213 end at the plot line |

All have `OnStreets 1`: **the decal is drawn on streets too.**

- Recipe that follows vanilla: extents = plot + 0.25; the earth is whole up to the plot line, half gone at about +0.12, gone at +0.22, ragged edge, rounded corners.
- Placed ornaments: reach 0.15 with the same shape. Dragged wall and fence pieces and gates: 0.05.
- A decal that thins out **inside** the plot leaves strips of untouched island ground between neighbouring buildings.
- A residence's ground on a 3x3 plot has half extents of 1.6 to 1.7.
- Palace-style paving that meets other modules is opaque to the edge instead.

### Edges: no painted grass rim

- Do not paint a green rim. The `DetailColorKey` green (89/131/45) looks far too bright next to real terrain. End the decal in a ragged **transparent** edge, as vanilla does; the island's own ground then shows and it fits any terrain.
- If you do want tufts inside a decal, vanilla's are olive (Enbesa market key 0.467 / 0.557 / 0.137, tolerance 0.1 / 0.3 / 0.4).
- For a sandy or grassy yard mix vanilla terrain textures in patches, for example `data/graphics/landscape/terrain/texture_pool/s_beach_10_diff` (sand) and `d_grass_04_diff` (olive grass).

### Tiles that must stay free (gates)

A passage under a gate must have **no decal**, or it covers the player's road. Vanilla's Old Town gate uses two decals, at x -1 and +1 with half extents 0.55, and none between. Give each outer part its own texture cut from the painted ground and fade it out towards the free tile. The gate itself: [blockers-and-gates.md](../models/blockers-and-gates.md).

### Non-square plots

When you reuse a vanilla ground's alpha for another shape, tile the inside and repeat the top band along the sides **without its two ends**: they are torn corners and leave notches.

### Harbour buildings

They stand on the game's paved quay and bring no decal at all. See [coast-buildings-and-quay.md](../models/coast-buildings-and-quay.md).

## Grass has two sources

1. **Painted** in the diffuse, with matching bumps and gloss in the normal map.
2. **3D blades**: `<HasDetails>1</HasDetails>` spawns `DetailTemplateFileName` (`decal_grass_single_01.prp`) wherever the diffuse matches `DetailColorKey` within `Tolerance`.

**Repainting alone does not stop the blades.** On the Enbesa fuel station decal the key (0.467, 0.557, 0.137) with tolerance (0.1, 0.3, 0.4) matches about 1M of 1.6M ground
pixels, most of them plain brown dirt, if it is read as a per-channel RGB window (the engine's exact test is unknown). To remove grass, also set `HasDetails 0` and `DetailMeshEmpty 1`,
as vanilla Enbesa decals (dlc06 colony02) do. Without texels that match the key no blades spawn; `HasDetails 1` is then probably harmless.

### Removing painted grass by PatchMatch (done on the Enbesa fuel station)

- Mask green/olive pixels, pad big clumps by 4 px and specks by 2 px. Fill with multi-scale PatchMatch.
- Push the same source map through diffuse RGB, normal RGBA (renormalise xyz), metal and height, so the maps stay consistent.
- **Allow only dirt as a source.** Exclude grey paving, kerbs, anything raised in the height map, metal and the transparent border.
  Otherwise kerbs next to the fill get a soft light-grey halo, because paving patches match the kerb context best.
- Result: 97k green pixels down to 680.

### Removing painted grass by per-tuft transplant (done on the Hacienda fertilizer module ground)

- Grass = hue 46-160°, S > 0.28; components of at least 12 px, padded 4 px (big) or 2 px (small).
- For each tuft search offsets for a same-shaped donor whose 10 px ring matches best (RGB + 0.5 x height). Copy every map with that offset and feather over 6 px.
- Donors may exclude only real tufts, not every yellowish speck; otherwise no large donor exists. Widen the search to +-480 for tufts boxed in by the edge, the compost box or a puddle.
- Keep the ground-mesh footprint out of both hole and donor: the mound's golden specks look like grass.
- Result: 22k down to 384 speck pixels, no seams.

## Replacing one surface with another (image quilting)

- 64 px blocks, 16 px overlap, min-cut seams, **one coordinate map applied to every channel** (diffuse, normal, metal, height). Alpha comes from the old ground.
- Quilting runs away onto low-variance areas (rail ballast) and tiles them, so restrict the source to clean zones. The alpha fade zone is fine as a colour source.
- Pick at random among the 12 best candidates and add a reuse penalty.
- Take only the high-pass of the source's height and gloss, rescaled for the target's `cParallaxScale`. The source's slope and blotches then do not carry over, and block seams do not show in gloss.
- Protect puddles and the UV footprint of any ground mesh that shares the texture.
- Bricks under thin dirt need their own dirt-coverage rule, or a brick grid shows through.
- Match texel density first (px per world unit of source and target).
- Blender-exported decal materials can list `METALLIC_TEX_ENABLED` and `HEIGHT_MAP_ENABLED` **twice**: set both.
- Clean paving source in vanilla: `factory_06_ground`, 1536 px over decal extents 3.05 (252 px/unit); clean rectangles (620,400)-(1240,1200) and (240,660)-(1240,1200).

## Ghosts do not draw quay decals

The settle-island Kontor ghost (Region `DistributionCenterGhost`) draws only the cfg's models and props. The street quay that fills the `.ifo` `QuayArea` (a GroundDecalAsset) does not appear. Vanilla Kontor meshes include a deck over the whole footprint, so their ghosts look complete.
A Kontor without a full deck needs a separate ghost cfg that adds one.

## Baked shadows

A shadow baked from the model into the decal (plot + 0.05) grounds the building. Keep it when you extend the earth and pad it outwards.

Vanilla ground planes can have the original building's shadow baked in (the wood deck `kontor_03_ground_plane_diff` has a near-black blob). Under another building this shows as a dark patch.

## Brightness does not transfer between materials

Equal texel values render differently on different materials. Calibrate from in-game screenshots, not from texel values.
