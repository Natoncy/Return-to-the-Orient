# Envoy residence: tall houses and levels 2 and 3

GUIDs, files and per-house numbers of the raised Envoy houses in this mod. Method and pitfalls: [storey-insertion.md](../anno-modding/models/storey-insertion.md). Level mechanics: [floor-stack-levels.md](../anno-modding/models/floor-stack-levels.md).

Files: `data/graphics/1404_import/buildings/residence/south/ambassador/`

- Models: `s_ambassador_house_0N_tall.{cfg,ifo,fc}` (one new storey level) and `s_ambassador_house_0N_tall2.{cfg,ifo,fc}` (two), N = 1 to 4.
- Meshes: `rdm/s_ambassador_house0N_tall[2]_lod0.rdm`. Textures: `maps/s_ambassador_house0N_tall[2]_diff_*`, one diffuse per variant.
- PNG sources: `.misc_data/data/graphics/1404_import/buildings/residence/south/ambassador/maps/`, including `s_ambassador_house01_tall_base_diff.png` (house 01 with a baked shadow removed).

## Levels

File: `data/config/export/main/asset/assets_includes/buildings/assets_residence_orient_tier02.xml`

| Level | GUID | Models | ResidentMax | Upgrade to next |
|---|---|---|---|---|
| 1 | 1404000017 | `s_ambassador_house_01..04.cfg` | 20 | 1000 coins + 6 rammed earth (1404009000) |
| 2 | 1404004300 | `..._tall.cfg` | 30 | 2000 coins + 10 rammed earth |
| 3 | 1404004301 | `..._tall2.cfg` | 40 | - |

(The costs started as mud bricks 114402.) Unlocks: `triggers/assets_intermediate_orient_2_8.xml` (level 2) and `assets_intermediate_orient_skyscrapers.xml` (level 3 and the needs of both).

- Base and floor dummy cfg: `s_ambassador_floor_dummy.cfg`; roofs `s_ambassador_house_0N_tall[2]_roof.cfg`.
- `data/config/export/main/asset/templates.xml` adds `FloorStackOwner` to `ResidenceBuilding7_Colony`.
- `shared_misc/jakob-skyscraper-button` is bundled (1.1.3, unchanged from White and Cold; on equal versions that mod's copy wins). `assets_intermediate_orient_1_4.xml` and `assets_creative_mode.xml` unlock 30728 here.
- Values used here: base and floor dummy `nextFloor` 0; roof `nextFloor` = the wanted icon height - 0.3 (for example 3.679951 for house 01 level 2, where the infolayer dummy is 3.979951).

### Where the GUIDs of a new level must appear

Everywhere the base house is a target: item effects, effect target pools (e.g. `item_effect_target_pools/assets_all_residences_orient.xml`), unlock and unhide triggers including creative mode, feedback groups (AllResidences 142785), 190762, the speech buff 1404001667, the search config, and the texts in all 13 languages.

Deliberately not added: the Envoy matcher for quests (its conditions are combined with AND) and the picture-puzzle counter.

## Colour coding

Every variant has its own diffuse with one recoloured feature: green on `_tall`, golden yellow on `_tall2` (green hue 112, saturation 0.30, gain 0.82; gold hue 44, saturation 0.58, gain 1.08. The first version was too bright, green especially).

| House | Recoloured part |
|---|---|
| 01 | the dome |
| 02 | the roof mosaic circle |
| 03 | the vault and the canopy |
| 04 | the petals of both domes and the NE terrace spots |

Method: the marked zone, limited to the UV mask of the marked geometry, grown by 4 px into texels no other geometry uses. Only cool pixels change (house 04's petals are olive, hue 70 to 160, so the cut is at 60). Brightness is kept.

## Per house

Units are model units; `u` and rows are atlas pixels. NM/HM = number/height of new storeys.

### House 01

| | `_tall` | `_tall2` |
|---|---|---|
| Main block (x > 0.3) | band 0.64-1.42, +1 (+0.78), top 3.26 | +2, top 4.04 |
| Annex (every vertex x < -0.17) | - | band 0.45-0.97, +1 |

- Stay on the old storey: pieces outside the walls (z < -0.75, z > 1.21, x > 1.45). Terrace, tower and dome go up with the roof.
- Main walls: rows 330-488 = y 0-1.48, about 107 px per unit. Banners are painted into the wall texture. Plain west-wall plaster: x 368-398, used in pieces of at most 30 px.
- Never paint: lattice x 783-823, awning stripes x 935-983. Alpha 0: x 976-988.
- Baked bridge shadow divided out of the west wall (x 434-508). Awning soot above the front door (x 604-672, rows 450-481) divided out; the arch now has a light rim.
- The tall west keel-arch window and the front door end at y 0.90 on the new storey.
- Annex walls: rows 38-124, 87.8 rows per unit. Not copied: the wooden shed (x < -1.2) and the striped awning on poles (z > 1.0). Its geometry banner moves up and the passage jambs are forced to repeat.
- New annex storey uses plain striped wall at x 890-910 for the rusty panel behind the shed, the doors and floor-length window below 0.62, and the whole east wall (rows 195-281, so it needs a row shift too). x 845-865 looks plain but is dark in its upper rows. The awning shadow was divided out of the annex back wall.

### House 02

| | `_tall` | `_tall2` |
|---|---|---|
| Main block | band 0.97-1.425, +1 | +2 (0.455 each) |
| Green-striped block (front left) | band 0.99-1.44, +1 | +2 |
| North awning block | - | +1 |
| Curved right annex | - | +1, raised 0.654: band 0.20-0.854, door wall 0.45-1.104 |

- The main block is turned by about 3 degrees. Its region must reach the diamond-frieze overhang (x -0.41..0.80, z -1.30..1.29). The annex region needs y < 1.5.
- The gallery wall above the annex starts at y 1.109; its copy is pulled down to the storey line with the atlas rows of its hidden part. Its door is a window on the new storey.
- `_tall2`: the first plan raised the side blocks by one main storey (0.455) so their terraces meet the doors of the first new storey. The annex was then changed to 0.654 so its terrace meets the gallery door sill (1.564). The red door under the canopy and the gallery door stay doors on the first new storey; the gallery door is a window on the second.
- The north block's big arched door strip is plain wall on the new storey.
- Annex door wall: plain plaster over the whole wall section (u 274.5-323.3, because the crown frame is wider than the door), taken from u 496-520 (plain over rows 58-141). An earlier source, u 405-424, was far too light (about 190 against 154). Gallery window patch: planks u 272-294. Gallery vertices: u 186-352.
- The painted orange carpet behind the south wooden box shows on the top storey only. On the storey below, u 668-768 (with its shadow and gold hook) is covered by u 558-583, matched to brightness 110-136.

### House 03

| | `_tall` | `_tall2` |
|---|---|---|
| Main block + vaulted tower (x <= 0.19) | band 0.92-1.40, +1 | +2 |
| Rotated right block | - | band 0.24-0.80, +1 |

- The tower cap ledge reaches x 0.18. The main region excludes the right block and the front-left porch.
- Filled or re-pointed: the tower north wall's cut-out behind the wooden box, the return wall and recess east wall that start above the old roof, and shadows from the right block's parapet.
- The whole north face of the new tower storey uses the tower top storey's rows (row shift +66: plain wall with one arched window). Narrow plaster strips beside the cut-out carried a baked shadow (59-78 against about 140) and looked wrong.
- The band top cut through the frieze's dark lower edge (row 172): the sliver 1.390-1.40 on the old storey is shifted 3 rows down.
- Right block: walls are 3 quads (S/E/N) on rows 407-510, 115.7 per unit. Region = the rotated quad plus a margin, tested by edge distance. Its east porch stays: low wall, steps, teal canopy and poles (anything below 0.9 reaching more than 0.08 beyond the east wall). Both doors become windows above a 0.50 sill, plain wall from u 95-131.
- **Ladder** from the right block: taken out before the insertion (source triangles 118-127, 2 rails and 3 rungs, axis (0.207, 1.033) to (0.063, 1.429)) and rebuilt as 2 stacked copies along a steeper axis from the terrace to the raised roof opening (in `_tall2` the base rises with the right block, the top with the main block), with an extra rung where they meet. The plank bits at its top ride up with the right block.

### House 04

| | `_tall` | `_tall2` |
|---|---|---|
| Centre (dome block) | band 0.90-1.42, +1 (0.52) | +2 |
| West block | band 0.455-0.975, +1 | +2 |
| Pyramid tower | moves with the centre | same |
| NE laundry block | - | band 0.15-0.70, +1 (rows 39-156) |
| Small-dome block | - | band 0.12-0.62, +1 |

- The tower stands on both the centre and the west block, so both must grow by the same height. The west region must reach y < 1.40, because the parapet rim is at 1.26 to 1.37.
- The centre's west wall above the west terrace (x -0.71, z >= -0.85) goes with the west pass. The centre region also takes everything above 1.43 that touches it (palm leaves, parapet caps).
- Overhangs once missed: roof parapet outer faces (x -0.74, z -1.21), tower merlons, cap ledge and red sign (x -1.34..-0.40), the yellow ornament on the west box (to y 1.68).
- The west block's south wall (source triangles 344-346) was cut diagonally behind the low block; it is now a full rectangle showing the west wall's two arched windows (u shift -118).
- The centre's east wall above the NE parapet (z >= 0) uses u 411-542 (two small windows) instead of a doorway top.
- NE block: its wooden shed stays (test: all y < 0.80 and **some** vertex more than 0.03 beyond the wall plane; testing "every" vertex copied the shed's side walls). Door below the 0.30 sill: plain wall from u 483. Hidden wall u 617-661: plain from u 609-619 (u 605 caught a window frame and repeated as light lines).
- The ladder from the NE roof to the centre roof (2 textured quads, rungs in the texture) was rebuilt; its base rises by 0.55 in `_tall2`.
- Unchanged in both: the north balcony box. In `_tall` also the NE block, the small-dome block and the low front-left block.

## Known leftovers

- Plaster strips show faint vertical joins and have no window sill.
- The new storeys had not been fully tested in game when written.
