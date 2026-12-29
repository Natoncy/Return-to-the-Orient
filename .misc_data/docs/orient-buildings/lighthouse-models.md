# Oriental Lighthouse: models

Meshes, cfgs, scaffolds, rotating beacon, construction workers and the fixes behind them. Assets and unlocks are in [lighthouse.md](lighthouse.md).
Prefix: `L/` = `data/graphics/buildings/orient/lighthouse/iaam/orient/005kustengebaude/leuchtturm/`. The models come from IAAM.
Coordinates are metres in stage space, +y up. All mesh edits here are untested in game unless stated.

A plan to shorten this folder chain (path length) is not in the current tree: `L/` still has the long form, and two tools hard-code it
(`.misc_data/tools/lighthouse_feedback/gen.js` and `.misc_data/tools/monument_blueprint/make.js`).

## Parts

| Part | File |
|---|---|
| stages | `L/stufe01/leuchtturm01.cfg` to `L/stufe04/leuchtturm04.cfg`, dark variant `leuchtturm04_off.cfg` |
| tower | `lighthouse_lod1.rdm` (stages 2-4, each its own atlas) |
| platform and arcade | `lighthouse_lod1_walk.rdm`, arcade legs `lighthouse_prop_walk_lod0.rdm` (identical in all 4 stage folders) |
| rock base | `fundament_s900`, 7 times; reaches down to y -2 |
| arched "meerkai" walls | support under the stair runs |
| stairs | `data/graphics/buildings/orient/lighthouse/iaam/stairs_bridges/occident/` |
| shared clutter | `L/prop01.cfg` -> `L/rdm/bob_lod0.rdm` |

- The wooden pier `4x1_pier_e` and landing `holztreppe01` were removed from all stages, and every top-level transform was lowered by 0.5 (ifo bounding box and dummies
  too). The lowest 3 steps of `stairs_2` and `stairs_2_side` were cut at mesh z -0.2435 and capped with the front-face texture.
- In-game screenshots are x-mirrored compared with the preview renderer (`.misc_data/tools/ornament_icons`).
- That renderer has no backface culling, so it hides missing faces. Render with culling to see gaps.

## Traps

- **`ADJUST_TO_TERRAIN_HEIGHT` 1 hides geometry on a building placed on water.** The construction ladders were never visible in game because the
  shared `1404_import` cfgs `ladder01`, `ladder02` and `n_goods_large03` have it. The lighthouse uses own copies with 0 (`L/ladder01.cfg`, `L/ladder02.cfg`, `L/n_goods_large03.cfg`),
  same meshes and textures. (The `1404_import` ladder cfgs are now unreferenced; `n_goods_large03` is still used elsewhere.) Every cfg reachable from a stage must have 0.
- **Blender re-exports can bake transforms.** `bob_lod0.rdm` came back with the stage's y -0.5 and the MODEL's z -0.4 in its vertices, so the boxes sank 0.5. Fix: the MODEL
  Position in `prop01.cfg` is (0, 0.5, 0) instead of (0, 0, -0.4). Check this after any re-export of a lighthouse sub-mesh.
- **Collapsed or alpha-hidden triangles show up as specks on hover and selection.** 26 stage meshes held about 9,000 collapsed triangles; all were rebuilt with
  `.misc_data/tools/rdm_compact`. Fully hidden MODELs were dropped (stage 1 `lighthouse_lod1` and `lighthouse_prop_lod0`, stage 2 `bag_storehouse_town(_not_animation)_lod0`).
  Nine stray, alpha-hidden but not degenerate triangles in `stufe02` `lighthouse_lod1.rdm` (ring of 8 at y 10.93, one at 13.6) survived that and were removed by hand (507 -> 498).
- The unused wooden pier meshes still hold degenerate triangles. Compact them before any reuse.
- These 1404 meshes keep the 4th byte of N/G/B at 0 even when z < 128.
- **Edited stage 4 cfgs need the dark copy regenerated:** `node .misc_data/tools/lighthouse_beacon/gen_off.js <stufe04 folder>` after changing
  `leuchtturm04.cfg` or `beacon.cfg`.

## Top of the finished tower (stage 4)

- **Crescent finial:** the gold statue (5 components above y 12.1 in `stufe04/rdm/lighthouse_lod1.rdm`, stage 4 only) became a 3D gold crescent on a bulb stem, written into the
  same mesh and material by `.misc_data/tools/lighthouse_crescent/crescent.js` (input: the statue mesh of commit 81e876e8). UVs are a matcap lookup
  into one fold of the old robe (diffuse x 434-449). The crescent's plane faces +-z, the stair side.
- **Open lantern:** the 8 glass panes (y 9.68-10.93) are gone. The pillars got inner faces on the pane plane, plus a tiled floor at sill height, a plaster ceiling at the arch
  apex and a brass pedestal (`.misc_data/tools/lighthouse_beacon/lantern.js`).
- **Rotating beacon:** own sub-cfg `L/stufe04/beacon.cfg` with mesh `rdm/beacon_lod0.rdm` and `maps/beacon_*` (the lens glows through the normal map's blue channel), two opposite spot
  lights and a small point light, all night only. Included in `leuchtturm04.cfg` as a FILE at (-0.0203, 9.87, -0.2067), scale 1.3, turned by `ANIMATION_TRANSFORM`
  Rotation.y 2.617994 x RotationSpeed 0.1 (the vanilla lighthouse speed). Sources: `beacon.js`, `encode.sh` in the same tool folder.
- **Dark variant:** `beacon_off.cfg` = no Lights, `GLOW_ENABLED` 0, emissive 0, and no ANIMATION_TRANSFORM.

## Scaffolding of stages 1 to 3

- Stage 2 (`leuchtturm02.cfg`): 8 `ladder01` lean in from the gallery (y 5.9; the 4 side ones moved in to x +-1.32/1.30). The 8 tall `ladder02` were replaced by a 3-deck
  scaffold tower, `stufe02/rdm/lighthouse_top_scaffold_lod0.rdm`: cut from stage 1's `n_storehouse_town_unfinished01` (mesh box x +-0.9, z -2.75..-0.7), placed at
  (0, 5.65, 1.48) on the gallery floor (y 5.63). All 8 ladder tops (y 9.1) touch it.
- Stage 3 (`leuchtturm03.cfg`):
  - The brown spikes at the lantern were 75 single-triangle water plants of a 1404 pool (`n_small_pool_lod0.rdm`), mapped onto an opaque soil part of its texture. They were
    removed (163 -> 88 triangles); later the whole basin went, because it showed as a dark pit in the open octagon (rim y 8.98).
  - It is capped by `stufe03/rdm/lighthouse_top_floor_lod0.rdm`, an 8-triangle octagon at y 8.96 in stage coordinates with identity transform. Its material points at **stage 2's**
    `lighthouse_diff_512`, because the stage 3 atlas has dark tiles at that spot.
  - Scaffold: the stage 2 mesh at scale 0.7, position (-0.025, 8.974, 0.9975). The 8 `ladder02` stand on the floor (y 8.96, scale 0.8, side ones 0.09 further in).
- Floating posts: 6 posts of the top scaffold (mesh y about 1.22) and 6 posts of the stage 1 centre frame (y 1.22-1.25; corners at z -1.37/-0.83 and two back middle ones) now reach the floor
  (y -0.02) by moving their bottom vertices, which stretches the UVs. The top scaffold also got two front middle posts at z -0.83.
- Flat quads vanish edge-on, in the elevation drawings above all. All flat scaffold parts were therefore boxed 0.05 thick: single-sided parts get a flipped back
  face, two-sided ones are pushed +-half the thickness, every boundary edge gets a side quad with UVs smeared from that edge. Triangle counts: top scaffold 197 -> 836, stage 1
  `n_storehouse_town_unfinished01` 3480, stage 2 `n_storehouse_town_unfinished00` 737.

## Foundation gaps

`.misc_data/tools/lighthouse_foundation/` (see its README) closed four gaps:

- Back corners: sea wall and corner pillar moved out to the terrace corner (+-3.84, -0.40), plus two closing quads.
- Stair sides: the two end stair pieces use `okzident_stairs_1_var2_px.cfg` / `_nx.cfg` with widened meshes. Their outer sides now sit on the deck-opening and landing edges
  (they were 0.1 m and 0.4 m inside).

## Construction workers

`L/stufe01..03/leuchtturm0N.fc`, written by `.misc_data/tools/lighthouse_feedback/gen.js` (README there). Actor block copied byte for byte from the Grand Mosque, 30-32 own dummies per stage on the deck
(y 0.83), side terraces (0.34), gallery (5.63), stage 3 top floor (8.96) and scaffold tops. All dummies use `HeightAdaptationMode` 0; mode 1 would drop workers to
the sea floor. Run `node gen.js --fresh --write` after any stage model change. The creative copy's stage variations show the workers too, as the mosque's do.
