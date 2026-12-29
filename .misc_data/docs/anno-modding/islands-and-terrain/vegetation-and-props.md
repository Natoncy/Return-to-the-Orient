# Vegetation and props on islands

Ground cover that regrows, which shaders can do it, and which asset properties hide or delete props. The Orient's own attempts and setup are in [orient-sand-dust.md](https://github.com/Natoncy/Return-to-the-Orient/blob/develop/.misc_data/docs/islands-and-maps/orient-sand-dust.md).

`<extracted>` = your extracted vanilla game data.

## Regrowing vegetation

The grass that disappears under buildings and grows back is a **vegetation prop set**, generated on the GPU at runtime. It is not stored in the island. (From shader sources and exe strings.)

- **Config:** `data/config/engine/prop_sets/prop_sets.xml` (short XML with `</>`). Each `PropSet` has the layers Large, Medium and Small, each with:
  - `Radius`: hex-grid spacing
  - `ThresholdMin/Max`: density near static props; open ground falls into Small
  - `Prop` entries keyed by `GroundType` (`Probability`, scale range, `AdaptTerrainHeight`); `Vegetate` entries apply on irrigated land instead

  The valid ground-type names are listed at the top of the file; `Sand` exists.
- **Overriding it in a mod:** the mod loader treats every `.xml` as a patch, so a plain replacement file is rejected and the game shows nothing. Use one ModOp that replaces the root with your full copy (xmltest accepted this); patching single entries was found not to work. A log search for `prop_sets` and `Failed` shows a rejection.
- **Ground type** comes from the island's material set (`MaterialSetFileName` in `rd3d.xml`). A one-line link file (`<name>.xml.lnk`) can redirect a material set to a mod's own `.materialset`.
- Sets in that file include Default, Moderate, Colony, Arctic, Colony02, DLC10_Scenario02 and None. Clearing a material's `GroundType` stops grass on that material.
- Which prop set an island uses is its `VegetationPropSetName` in `gamedata.xml`. Decoration islands may have none.
- **Hiding under buildings** is a per-tile visibility map that `TestPropVisibility` clips against. Only `prop_grass.fx` and `prop_pebble.fx` (through `prop_terrain_object.fxh`) and `prop_plant.fx` call it. `prop_simple_pbr.fx` does **not**.
  So regrowing vegetation must be of Type **Grass, Plant or Pebble**.
- **Animation:**
  - No prop shader scrolls textures; SimplePBR even defines `DISABLE_TEXTURE_SCROLL_SPEED`.
  - SimplePBR has `WIND_RIPPLES_ENABLED` (a world-space ripple texture that moves with the wind and disturbs normals and vertices), but no clip under buildings.
  - Grass and Plant have `FARM_FIELD_WIND` (`ComputeFieldWind`): gust bands along the fixed world diagonal (1,1) at 4 units/s, one every 16 units. They displace vertices by (y/3.5)^1.5 and multiply the albedo by `1 + disp * cWindColorBoost`.
- **Grass shader:**
  - never casts shadows
  - transparency is an alpha test with `cAlphaRef`, with software alpha-to-coverage under MSAA
  - the vertex shader reads only P/N/G/B/T, so a `P4h_N4b_G4b_B4b_T2h` rdm from rdm4 works although vanilla grass uses `_C4b_C4b`
  - `PlaceOnTerrain` keeps each vertex's mesh height above the terrain
- Not regrowing: the grass baked into the `.tmc` meshes (`GroundObjects`) and the material set's Type 1 entries, see [ground-materials-and-reskinning.md](ground-materials-and-reskinning.md).
- The particle shader never reads the visibility map, and shaders ship precompiled (about 57,000 files), so a mod cannot change any of this.

## What hides, deletes or restores props

From the descriptions in `<extracted>/data/config/export/main/asset/properties-toolone.xml` (it also holds DataSet enums, for example `VegetationType` = None/Tree only):

| Property | Default | Effect |
|---|---|---|
| `HidePropsRadius` | 1 | hides props in this radius **in build mode only** (the placement preview) |
| `DeletePropsRadius` | 1 | on construction, removes props in this radius in addition to the blocking rectangle. **Permanent.** Props under the blocking rectangle always go |
| `RemovePropsRadius` | | for quest objects: props come back when the object is removed. The only restore path for objects (templates `QuestObjectWithPropRemoval`, `Collectable*WithPropRemoval`) |
| `RemoveGrass` | 1 | hides the GPU vegetation, which regrows |
| street `HidePropsAfterBuilding` / `HidePropsWhileBuilding` | 0-10 | streets *hide* props instead of deleting them |

- `RegrowManager` (island `TreeMap` bits, `CRegrowManager::CutTree/PlantTree`) is lumberjack cutting and replanting, not regrowth after demolition.
- In a save, `WorldManager/RemovedProps` records removed props per tile; see [savegame-scans.md](../tools/savegame-scans.md).
- A `Prop`-template object whose variation is a particle `.cfg` rendered **nothing** in game. Prop objects appear to render only `.prp`.
- Particle effects on vanilla islands are game objects (VisualObject: waterfall 100961, `heat_effect` 1000238). Nothing removes those under buildings.
