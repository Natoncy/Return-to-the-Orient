# Ground materials and reskinning islands

How a terrain material set reaches the game from a mod, how the ground shader uses it, which vanilla IDs are what, and how to give a copied island the look of another region.

## Costliest traps

- A new set shipped by a mod as plain `.xml` is never loaded. The ground becomes one flat colour (seen in game).
- The cliff **colour** texture of a set is never drawn on normal terrain.
- `GritEnabled` 1 on materials that did not have it causes dark speckles on rock.
- `UsedMaterialBits` must list every painted material on every node, or the texture disappears when zooming in.

## Shipping a new set in a mod

- The mod loader treats a mod's `.xml` as a patch of the game file of that name. A new file has nothing to patch.
- Ship the set as `<name>.materialset` with full close tags, plus `<name>.xml.lnk`. The `.lnk` is a text file with the real path and no newline at the end. The island's rd3d names the `.xml` path (`MaterialSetFileName`).
- Material descriptions work the same: `<name>.material` plus `<name>.xml.lnk`.
- Islands store only the path of the set. Changing the set needs no island rebuild. Only the minimap colours are baked.
- Vanilla engine files use the short close tag `</>`. A normal XML parser fails on them.
- **Keep the IDs of the vanilla set in the same order** and only change the textures of the IDs you replace. Then everything not replaced matches neighbouring islands that use the vanilla set.
- One material set cannot serve Old and New World islands: islands store raw IDs 0 to 31, and `terra_01` and `south_america_01` give the same IDs different textures. Make one set per source region: the source's IDs and settings (repetition, sharpness, ground type, grit) with new textures.
- Type 1 entries (ID 32 and up) are grass and flower objects scattered on the ground.

## How the ground is composed

- `MaterialIDs2`: int32 per tile (= block of 2 x 2 texels, x-fastest, 320x320 on a 320 island), six 5-bit material IDs. `MaterialAlphas2`: int32 per texel (two texels per tile side), six 5-bit alphas (0-31).
- Coverage = bilinear sum of `alpha / 31` of the slots that hold the material. `alpha = saturate(sharp * (diffuse.a - 1) + (sharp + 1) * coverage)`. UV = world / `Repetition`, V flipped. Materials are drawn in the order of the set.
- ID 0 can be a padding slot when the set does not declare it. Padding slots may carry alpha 31, and the game draws undeclared IDs last. Set their alpha to 0.
- **`UsedMaterialBits`** of the mesh nodes (one bit per ID) must list every painted material on EVERY node, also on mesh levels 0 and 1 that have no vertices. The game bakes the ground from these bits. Vanilla gives nodes smaller than 8 tiles (levels 0 to 2) the bits of their whole 8 x 8 block.
- Blend layers with soft edges. Shares that jump between neighbouring samples of the material map show as blocks; blur them.
- Terrain diffuse textures are BC7, `<name>_diff_<mip>.dds`.

### Cliffs

- Each set has `CliffDiffuseTexture` and `CliffNormalTexture`, but the main terrain shader calls `BlendTerrainGrit` with cliff sampling switched off (`false/*true*/` in `shaders/include/terrain.fxh`). Only a dual-planar cliff **normal** is drawn where grit channel y is set.
- To get real cliff colours, append an overlay material as the last one of the set, paint it into the six slots where cliffs belong, and set grit y to 0 there. If your tools classify materials by name, keep "cliff" out of the overlay's name.
- `CliffNormalTexture` must be a normal map. A diffuse texture in that field gave streaks.

### Grit and snow

- `GritEnabled` is per material. `psBakeGritSplat` in `terrain_baking.fx` draws such a material a second time, depending on the terrain normal. On rock it shows as dark speckles.
- In `terra_01.xml` only IDs 3, 4, 12 and 14 have it on. Keep the vanilla flags; use 0 for own materials.
- `GritMap2` in the Arctic is a layer of snow. On steep rock it lies on every half-tile ledge and is stretched to white blocks: leave it out on steep slopes and put snow in the gullies instead.
- Arctic shader: in the gloss map red = ice and green = snow. Textures of other regions need a black gloss map in an Arctic set (used: `data/graphics/landscape/terrain/moderate/m_default_spec.psd`), not their own.

### Tint pages

- DDS DXT1, 512 x 512, texel centred, no border. The same data also sits in rd3d `TintsMap` / `TintMapLevels/BaseTextureData`.
- YCC with the luma in **green** and squared chroma, multiplied onto the ground as about `(2 * luma)^2.2` (`functions_terrain.fxh`).
- Neutral is grey 128, which DXT1 stores as (132, 130, 132). In the Old World and Enbesa the pages are neutral in colour and at most change brightness; Arctic islands use a flat neutral tint.
- To darken ground, scale the green of the DXT1 endpoints in all tint page levels and in both rd3d copies.
- The grey steps are 6 % apart, so small variations show as grain. When reskinning a jungle island pull the tint's green towards neutral, or the new ground is shaded like jungle floor.

### Ground vegetation

Runtime grass is keyed by each material's `GroundType`. Clearing `GroundType` stops grass on that material. The prop sets are in [vegetation-and-props.md](vegetation-and-props.md).

## Old World set `terra_01.xml`

Old World islands may have no `MaterialSetFileName`; the engine default is evidently this set. Never write an empty name.

| ID | Material | Use |
|---|---|---|
| 1, 23 | `m_beach_01`, `m_beach_02` | grey shingle. The most common "beach" IDs and the wrong pick for sand |
| 20 | `s_beach_02` | bright sand |
| 7, 13 | `m_mud_01`, `m_mud_01b` | mud, on as much flat land as grass |
| 10, 11, 16 | `m_gras_02`, `d_grass_04`, `d_grass_03` | grass; ground types Bushes, Grass, Bigbushes |
| 19 | `m_gras_05` | dry grass |
| 30, 17 | `m_mountain_01`, `m_mountain_05` | rock |
| 9, 18 | `c_gravle_01` | mossy gravel; looks wrong on rock walls |
| 0 | `a_hill_12` | stony ground |

Vanilla river beds: sand 20, shingle 23 and rock 30 in about equal parts, with grass from the water's edge.

## Enbesa set and the Seasons of Silver set

- Seasons of Silver islands are repainted Enbesa islands: `scenario02_d_01` to `_d_10` have the terrain of the same `colony02_d_xx`, `_d_11` is about `colony02_d_04`, and `_l_01`, `_s_01`, `_s_02` are slightly edited copies of the Enbesa ones.
- `colony_02_dlc10_scenario02.xml` is `colony02_01.xml` with IDs 0, 8, 12 and 15 pointing to `dlc10` textures, plus 19 `beach_06_reddish` and 21 `grass_01_dirty`. It lacks ID 26.
- The developers repainted: sand 0 / 2 / 4 / 14 -> 19; grass 9 / 10 / 11 and mud 8 -> beach_12 (3), beach_05 or mud_05_grayish; mud 26 -> 12.
- So Enbesa islands can be given that look by changing only rd3d: the material set name plus `PropGrid/FileNames` swaps. Islands built this way (mirrored as well) loaded in game. For decoration islands use the Seasons of Silver rd3d and `_gamedata` with the Enbesa `gamedata.data`.
- New Horizon's Asia islands are New World islands with the `south_ameraca_01` set and an extra standalone slot 1447850.

## Reskin a copied island for another region

Three edits, the same way New World Expanded (Taludas) and Return to the Orient do it:

1. rd3d `MaterialSetFileName` -> your material set. Vanilla Old World islands may lack the node; insert it before `MaterialIDs2`.
2. rd3d `PropGrid/FileNames` -> props of the new region, swapped in place (instances keep their index).
3. gamedata `GlobalAmbientName` (for example `south_america_caribic_01`) and `VegetationPropSetName` (for example `Colony`).

Also needed:

- **Count the painted IDs per island before you reuse a set.** An ID that is a rare accent on most islands can be the base layer of another one (ID 0 on Kidusi Anitoni). If the set declares it late, it covers the sand. Fix: a copy of the set with that ID first.
- Props of type `Terrain` (dirt planes, rocks) name their own ground textures (`cPropTerrainDiffuseTex`). A dirt plane needs a copy with the new sand. Their shader does not cut by the alpha of the diffuse texture.
- A reskin can map the material IDs of one region to another and keep the alphas: the painted layout stays.
- The ground cover baked into the `.tmc` meshes (`GroundObjects`: jungle flowers, water plants) carries prop names too. Give it the new names or remove it.
- Remove herds, corals, quest markers and region-specific slots that do not fit, and swap mine slots to those of the target region (Old World 1000029 -> Arctic 116037, see [mine-slot-geometry.md](mine-slot-geometry.md)). Placed animals: [wild-animals.md](wild-animals.md).
- Recolour the minimap images as well.

### Swapping props

- Swap props by path pattern to twins with the same mesh numbering, keeping place, turn and size.
- If the twin has another size, use `scale x old height / new height`. Jungle trees are 2 to 4 times as big as Old World ones.
- Keep lying dead wood lying. `tree_dead_ground_01` swapped for a standing tree produced more than 1000 bare trunks 5.7 high.
- Man-made props (crates, tables, carts) and underwater plants are the same in Old and New World and can stay.
- For snow-free ground: `tree_fir_snow_*` -> `tree_fir_0N_varM` (`_04` is tinted yellow), `tree_dead_snow_*` -> dead trees of the base game,
  `rock_snow_NN` -> `rock_colony02_moderate_NN` (gray-brown) or `rock_moderate_NN` (gray), arctic bushes -> dry bushes.
- `tree_moderate_04` has birch bark; `bush_moderate_*` can stand in for juniper and rhododendron.

### Ambient

- The session's ambient (set in the map frame, and kept when the frame is copied) and the islands' `GlobalAmbientName` must match. Vanilla never mixes them. An Old World map frame brings an Old World ambient (`Moderate_01_day_night`).
- The New World ambient also changes the water colour.

## Restyling placed scenery

- An island places VisualObjects by GUID, shared with other sessions. To change the look in one session only, make new assets and re-point the island's `<guid>`s.
- **Copies of multi-variation assets must keep the vanilla variation order**, because the island stores `<Variation>` indices. Examples: house 100857 is placed only as v6 (a pergola), harbor_shed v2 is a wooden deck.
- **Set terrain adaption off** when you reuse a buildable model as scenery. With `ADJUST_TO_TERRAIN_HEIGHT` 1 it follows the slope or sea floor under a terrace or pier and looks melted. Make a rigid cfg copy with `ADJUST_TO_TERRAIN_HEIGHT` and `AdaptTerrainHeight` 0,
  nested cfgs included.
- **Compare model footprints before swapping a GUID.** Islands contain miniature models: the Enbesa huts on Angereb are 0.7-1.7 wide, tier-2 houses 1.4-2.9, tents 0.6-0.9 at scale about 2, while a buildable house is about 3 wide. Swapped at the old scale, houses were about twice too big, hung over edges and cut into each other.
  Fix: per object choose the model and a 0/90 degree turn, scale uniformly to fit the old footprint box (cap 1.25), align the box centres.
- **Quest islands hide terrain under scenery.** On Kidusi Anitoni the dig pit is closed by a dirt plane (`VisualQuestSessionObject` 128878) that the quest removes. To keep it closed, place a plain VisualObject copy instead.
- Some placed lights (114222) are pure light sources without a mesh. Do not swap them for lamp models.
- Cloth colours of the Kahina tents are `cDiffuseColor` dyes in the cfg, not textures.
- Whole-island preview: load every placed VisualObject cfg at its Position/Orientation (xyzw) with its variation into a renderer (the Orient used `.misc_data/tools/ornament_icons/render.js`, in the Return to the Orient repo). Pass a `view` by hand there, since `Math.max(...array)` overflows with about 1 million triangles.
