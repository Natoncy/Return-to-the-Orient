# Orient ground decals: acid plant, oil tanks, Kontor deck and ghost

What was done on the restyled grounds of this mod, with values and file names. General rules: [ground-decals.md](../anno-modding/textures-and-icons/ground-decals.md).

Grass was removed on the fuel station `heavy_orient_07` (97k green pixels down to 680) and on `heavy_orient_04` (22k down to 384). On the Ore Drum Module (`heavy_orient_03`) the pond mesh hides the whole centre.

## Replacing paving with sand (`heavy_orient_04`, acid plant)

The brick and cobble ground of the vanilla Hacienda module became `heavy_orient_04_ground_*`, with sand quilted from the fuel station ground.

- **Tile mask:** joint density in the metal map's alpha (here a cavity map, < 225; exclude wet pixels where metal R > 50) plus the brick colour. Hue alone also flags the brown dirt.
  Bricks under thin dirt need a dirt-coverage rule within about 40 px of the tiles: dirt has R-G <= 16, dirty bricks 25-45; blur the dirt indicator (sigma about 6) and keep only
  solid dirt. Otherwise a brick grid shows through.
- **Image quilting:** 64 px blocks, 16 px overlap, min-cut seams, one coordinate map for every channel. It runs away onto low-variance areas (rail ballast) and tiles them, so
  restrict the source to clean zones. The alpha fade zone is fine as a colour source. Pick at random among the 12 best candidates and add a reuse penalty.
- Take only the high-pass of height (x0.74 for parallax 1.333 -> 1.8) and gloss (x0.4 around 58) from the source. Its border slope and gloss blotches then do not carry over, and block seams do not show in gloss.
- Hacienda ground layout: metal R = wetness (puddles), metal A = cavity. Protect the puddles and the UV footprint of any ground mesh that shares the texture.

## Industrial cobblestone (`heavy_orient_06`)

- Style reference: the grey herringbone paving of Old World factories. Cleanest source: vanilla `factory_06_ground`, 1536 px over decal extents 3.05 (252 px/unit).
- It was resampled to the target density (768x1024 over 1.7x2.2 extents = 226x233 px/unit), then quilted only from between the kerbs. Clean rectangles on the 1536 px original:
  (620,400)-(1240,1200) and (240,660)-(1240,1200). Diffuse, normal, metal and height share the coordinates; alpha comes from the old ground.
- The decal gets METALLIC and HEIGHT_MAP enabled and `cParallaxScale` 0.917 (factory_06's value). Blender-exported decal materials can list `METALLIC_TEX_ENABLED`/`HEIGHT_MAP_ENABLED` **twice**: set both.
- Dirt patches (cover 0.3): the shape is fBm noise with a weak pull toward the edge. A strong pull makes a ring that shrinks the paving. Dirt fills the joints first through the height map, and the core covers the
  stones. Colour (92,82,70), core (70,62,53), plus grain and 30 % of the cobble high-pass. Underneath: normal XY flattened, gloss matte, height levelled, wetness cleared.
  The dirt's luminance spread should be about 5, against 13 on bare cobble.
- **Vanilla factory cobble is too bright for this mod's look.** The cobble diffuse was multiplied per channel by (0.605, 0.596, 0.57), mean 119,114,107 -> 72,67,60, and the dirt lowered to (78,70,60) with a (60,53,46) core.
  Only the diffuse changed. Start darker next time. Not checked in game.

## Orient Kontor ground

- All three tiers (`data/graphics/buildings/orient/kontor/kontor_01/02/03.cfg`) lay the vanilla `kontor_03_groundplane.rdm` wood deck (x 2.635, y 0.037, scale 1.3; u = +x, v = -z) and use the same warehouse mesh
  (only its texture differs), so one deck texture serves all.
- **Why it was rebuilt:** the vanilla diffuse has a near-black blob baked under the Old World kontor_03 body, which showed as dark patches around the 1404 warehouse. The normal map has no blob.
- **Shipped state:** `maps/kontor_01_ground_plane_diff_0.._4.dds` and `_norm_*` (BC7, 2304x1792 down to 144). There is **no building shadow at all** (a deliberate choice), the planks are even, and grass and mud around the deck are sand.
  Untested in game after the last change.
- Tool: `.misc_data/tools/kontor_ground_ao` (README has the full command order). Preview source: `.misc_data/data/graphics/buildings/orient/kontor/maps`.
  - Interior planks were unrecoverable (values 0-10 of about 48), so whole planks are copied from the clean edge strips (seams every ~21.3 px).
    An optional shadow is `(1 - blur(footprint, 0.4 m))^3.2`; the shipped deck uses K = 0.
  - Sand covers everything outside the plank rectangle (x 646..1678, y 257..1534): Enbesa `colony02_beach_05`, first recoloured to 173,144,102 (in-game terrain sand / 1.3, the deck's screen/texel ratio), then lightened to
    192,163,120 and narrowed so the noisy drift is gone by 190 px (first 260). Corner grass on the planks became sand too.
  - A vanilla alpha hole at about (1521,1035) was closed.
  - The floor planks were scaled per channel by 2.40/2.38/2.0 to match the warehouse's side-wing roof deck as seen in game (floor ~82,61,46, roof deck ~197,145,91), then each plank's brightness was evened halfway.
  - The 4 potted bushes became `tree_jungle_palm_05_02.prp` at scale 0.5.
- **Lesson:** texel brightness does not transfer between materials (roof texels of luminance ~65 render far brighter than the floor's). Calibrate from in-game screenshots.
- If the building or its transform changes, edit `fp.js` in the tool and rerun.

## The Kontor ghost does not draw quay decals

- The settle-island ghost (Region `DistributionCenterGhost`, Orient asset 1404000219) draws only the cfg's models and props. The street quay that fills the `.ifo` `QuayArea` (GroundDecalAsset 102460) does not appear.
  Vanilla New World and Enbesa kontor meshes include a deck over the whole footprint, so their ghosts look complete.
- The Orient platform mesh covers only the sea side (x 2.85..7.84), so its ghost showed props floating on sand.
- Fix (untested in game): the ghost uses `kontor_01_ghost.cfg`, a wrapper that nests `kontor_01.cfg` through FILE and adds `rdm/kontor_01_ghost_deck_lod0.rdm` with the platform material.
  `kontor_01_ghost.ifo` is a copy of `kontor_01.ifo`. The built Kontor is unchanged.
- The deck covers x -2..2.85, z +-3.1 at y 0.02: 2x4 mirrored tiles of the plain cobble patch of `kontor_03_platform_diff` (u 0.30-0.785, v 0.085-0.395, 0.20 uv/unit; the platform uses 0.212).
  It was built as glTF, converted with rdm4-bin, and its tangents rewritten per triangle to the vanilla convention T = -dP/du, B = -dP/dv.
- If the deck is buried on a raised coast, or z-fights with the ground plane (shader 6, y 0.037), adjust Y in the deck mesh.
