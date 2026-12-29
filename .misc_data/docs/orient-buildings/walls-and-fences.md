# Walls and connecting fences

How Anno 1800's neighbour-driven walls work, and the Orient fence, city wall set, small and large stone walls and their junction.
Prefixes: `A/` = `data/config/export/main/asset/assets_includes/`, `G/` = `data/graphics/buildings/orient/`. Not yet seen in game unless stated.

| GUID | What | File |
|---|---|---|
| 1404004205 | Oriental Fence | `A/buildings/ornaments/assets_fence.xml`, `G/fence01/` |
| 1404004207 | Oriental City Wall | `A/buildings/ornaments/assets_citywall.xml`, `G/citywall/` |
| 1404004208 / 209 | City Gate / Wall Tower | same |
| 1404004210 | Watchtower (stands alone, not a wall neighbour) | same |
| 1404004850 / 851 / 852 | Small Wall / Large Wall / Wall Junction | `A/buildings/ornaments/assets_stonewall.xml`, `G/stonewall/`, `G/stonewall_large/`, `G/stonewall_junction/` |

All are in ornament group 1404004863 (Fences & Archways). Unlocks: small wall shown 1.3 / unlocked 1.4; large wall and junction 2.0; fence 2.1 / 2.2; watchtower 2.2 / 2.3; city wall, gate, tower 2.4 / 2.5; all in creative 1404000791.

## The neighbour system

Reference: vanilla Old World fence `park_1x1_fence` 102093, an ordinary `OrnamentalBuilding`. The logic is in `Building`:

- `InfluencedByNeighbors`: itself plus gates and towers it should connect to.
- `InfluencedVariationDirection`: 16 items, one per neighbour combination, each with `Type` and `Direction`.
- `BuildingBlockPool`: Type -> variation: Mid 0 (plus a second entry with `DirectionOffet` 2; the engine's spelling), End 1, Corner 2, Crossing 3, TCrossing 4.
- `VariationIcons`: one per variation. No `BuildModeRandomRotation`.
- Item 0 (no neighbours) is `<Item />` and the property default Type is **DontCare**, so a lone tile takes the DontCare pool. That pool may name any variation (vanilla residences do), which allows a freestanding piece.
- Gates and small towers are plain ornaments that the wall lists in `InfluencedByNeighbors`.

Copy the three `Building` blocks verbatim from 1404004205 for a new wall, and give the models these arms:

| Variation | Arms at rotation 0 |
|---|---|
| Mid | -x, +x |
| End | -x |
| Corner | +x, -z |
| T | -x, +x, -z |
| X | all four |

A cfg quaternion (0, sin(a/2), 0, cos(a/2)) with a = +90 degrees turns +x to -z.

### Walker blockers

Vanilla's park fence and the CDLC09 walls use the same `FeedbackBlocker` layout: block everything except a half-tile corridor (+-0.25) along the arms; free ends are closed.

- End: x 0.25..0.5. Corner: the L outside plus the inner square (0.25..0.5, -0.5..-0.25). T: the +z strip plus 2 squares. X: the 4 corner squares. Polygon winding does not matter.
- Fence and stone walls use it so walkers cannot cross (first version: a full-tile blocker). City wall, gate and tower keep the full tile on purpose.

### Traps

- **When you clone a flat place ornament for a 3D one, drop `<Mesh><ForbidCollapseEffect>1`.** The wall just vanished on demolish. The flag is right for flat places and the prayer ground; vanilla fences and walls do not set it.
- **Turn the ground decal, never the fence.** Mid has to run along x for the neighbour logic. A DECAL can carry its own `ORIENTATION_TRANSFORM` (vanilla does that on 58 ornament decals).
- **Close hollow wall pieces at the tile edges.** The game fits each tile to the terrain on its own, so neighbours sit at slightly different heights and open tubes show a hole at the joint. The preview renderer draws both sides of every face and hides this; use culling.
- Vanilla reference GUIDs: park fence gate 102098. Old Town DLC (CDLC09): walls 5211/5212 (8 variations: 3 straight, 2 corner kinds, ...), gates 6007/6009, towers 5187/5191/5194/5199; descriptions: wall 5223, gates 6011/6013, towers 5190/5193. Vanilla fence description 17728.

## Oriental Fence 1404004205

- Five cfgs `G/fence01/fence01_{mid,end,corner,x,t}.cfg`. The ground is the decal of the ornament orientPlace02, turned 90 degrees so the texture's centre line runs under the straight fence.
- Arms are IAAM's lattice pieces with arm centres at 0.25: the first arm `chinese_fence_01` (posts at both ends) brings the centre post; the others use `chinese_fence_tile1` turned 180 degrees, so its post sits at the tile edge. Edge posts double up with the neighbour's, as in IAAM's own fence.
- Thin IntersectBoxes per arm.

## City wall set

Built from IAAM's covered walls `007militar/mauer`, `mauertor`, `mauerturm`, now under `G/citywall/iaam/orient/007militar/`.

- The wall is a full tile thick, so mid and end are the straight wall along x, and corner, X and T are the cross piece.
- **Gate:** 5x1 along x, ladders removed. The BuildBlocker is split into the two towers (x -2.5..-0.5 and 0.5..2.5), and the asset has vanilla's gate `<Blocking>` flags (`HasBuildableTilesBelowArch`, `ArchHeight` 1, ...), so a road fits through. Its first blocker covered only one tower.
- **Wall tower:** 1x1. Ladders, bush, ground slabs and a broken soldier group (spiky garbage from a unit conversion) removed. Lowered 0.5, so the top is 4.1 like the gate towers. Body and top baked to 0.9 in x and z, so the base is +-0.53, just over a tile, for seamless joins. Description 5198.
- **Watchtower:** model `mauer/n_corsair_harbour_building_02.cfg`, 2x2, description 5190.
- Terrain adaption was switched on in the `wall_prob` materials.

### Wall mesh: how the seams were fixed

Convention from this work: keep the look and make small UV changes. A complete one-block rebuild with new textures looked worse and was reverted.

- Original `wall_prob` = 4 overlapping copies of one mesh: A (+0.12, scale 1.0144, wall_01), B (+0.12, 1.0, wall_02), C (-0.12, 1.0029, wall_01), D (-0.12, 1.0086, wall_02). `wall_01` and `wall_02` have the same colours; their alpha cuts at texture column >= 86 (centre of the 2nd arch) and < 23.
- Front copy per band: A/D on one long side and the roof, C/B on the other, D/B on the base chamfer and underside. Every visible seam was a hand-over between copies 0.24 m apart: the linear map put columns 86 and 40.8 side by side (cut arch crown, cut stain).
- Remap: long faces keep the linear map, but the shared stretch ends on the column that best continues 86 (arch band exactly 43 = one arch period). Lower plaster and base chamfer use a V-shaped mirror so both sides show 86, plus one jump 69 -> 31 near the tile end. Gable ends are mirrored
  about the centre inside the front copy's opaque columns (slit column 62.2 for plaster bands, 64.5 otherwise). Tangents flip on mirrored pieces (glTF w = -1; `rdm4-bin` keeps the bitangent).
- Gable ends used texture rows 0.139..1 for the wall height, the eave sides 0.269..1, so windows, frieze and base sat lower. Each gable vertex now has the eave-side v of the same (|x|, y); the gable triangle has the plank rows.
- Then the visible pieces of all copies were baked into one block (scale 1.0115, +-0.46 along the wall, tiles abut exactly): `rdm/wall_w01.rdm` and `rdm/wall_w02.rdm`, `wall_prob.cfg` with 2 MODELs. That removed height steps under 1 cm and z-fighting.
- **Crossings:** X, T and corner are two full blocks at 90 degrees with coplanar ridge caps, which flickers. `Position.y` cannot separate them, because terrain adaption drops it. The turned block uses `wall_s978_x.cfg` -> `wall_prob_x.cfg` -> `wall_w0*_x.rdm`, whose roof rises 3 mm in the middle, tapering to 0 at the ends.
- **Bounds must match the mesh.** The tile cfgs still had IAAM's MAIN box (2.6-6.7 m, above the 2.4 m wall). All cfg Center/Extent/Radius, Mesh* values and ifo boxes were recomputed from geometry (margins 0.05 m side, 0.1 m height). Redo this after any mesh change.

## Small, large wall and junction

Tool: `.misc_data/tools/stonewall/`, rebuild with `bash .misc_data/tools/stonewall/build.sh` (byte-identical). Its README has the full method. Key points:

- Source: the L-shaped ashlar wall in front of the Incense Workshop (1404005044) tower door, triangles 48-59 of `n_toolmakers_workshop_lod0.rdm`. Not the `fundament_s200` box, and not the curved almond grove walls.
- Own 128x64 atlas with a periodic face band and a cap band.
- Copy of the fence asset plus a 6th variation `single` for the DontCare pool.
- The large wall is 0.72 high, 3x the small one, otherwise the same. Its face texture is stacked from shifted copies of the band joined by minimum-error cuts, not stretched.
- The walls list each other in `InfluencedByNeighbors`, so a large run steps down to a small one without a gap. The large wall's end cap is the step face, so the end caps make mixed heights work.
- **The neighbour system cannot tell sizes apart.** For large/small crossings the player places the junction 1404004852, a plain ornament with 5 variations to pick (`VariationIcons`) and turn; each cfg has one large and one small MODEL: cross, t_large, t_small, corner_a, corner_b (a mirror pair). Both walls list it as neighbour.
- Icons: the straight piece for both walls, like the fence; the junction is rendered at 60 degrees, because at 38.5 the tall wall hid the low arms.
- Ground: copies of the Orient canal bank decals, one per shape (mid -> straight, end -> end turned 180 degrees, corner -> curve, t -> 3way, x -> cross, single -> single). **Grass is removed for the walls only; the canal keeps its grass.** The grass was filled by image quilting from sand; PatchMatch with voting gave a flat blob.
- `layout.js` previews any tile set; use `"cull":true` and `"step":0.05` to see holes at uneven joints.
- texconv error "user-mapped section open" means another program holds a fresh DDS mapped (not the game). `install.js` encodes into a temp folder and copies only changed files.
- To check in game: dragging, choice of pieces, brightness.
