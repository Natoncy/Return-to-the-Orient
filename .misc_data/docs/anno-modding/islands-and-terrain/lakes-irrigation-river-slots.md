# Lakes, irrigation and river slots

How water works in island files, where the irrigation overlay comes from, and how river-slot panels pick their buildings. The Orient's own water and river slots are in [orient-water-and-river-slots.md](https://github.com/Natoncy/Return-to-the-Orient/blob/develop/.misc_data/docs/islands-and-maps/orient-water-and-river-slots.md).

## Lakes

Tested on Enbesa islands whose water objects had been deleted while the terrain and the `Water`, `RiverGrid`, `WaterInfos` and `WaterFlow` grids were still there. In that case a lake comes back with three things:

1. A **River object 1001608** with a 3-point bezier and `RenderOrder 1`, in area 8193 / `EditorObject`. (Rivers are the long ones, in area 1.)
2. A **FishFlock Small_Lake 80108** (`BirdFlock` block), in area 1 / `EditorObject`.
3. The lake's tiles in **`IrrigationManager/m_StaticTileGrid`**: a sparse grid of 32x32 blocks, `x`/`y` = block origin, row-major hex `values`. Each value is an IrrigationTileDefinitions index: 3 Lake_Small, 4 Lake_Medium, 6 LevelArt (hand-painted patches).
   Vanilla grids use 3/4/5 for lakes and rivers and 6 for patches on every island.

The green ring in game is wider than the stored tiles, because each lake spreads irrigation 5-9 tiles.

To copy vanilla objects, decode the vanilla `.a7m` (recipe in [island-files.md](island-files.md)). The Colony02 interpreter turns the static tile grid into floats.

## Water look (`WaterInfos`, rd3d)

- n/2 cells, 4 bytes. Channel 0 is the water **opacity**: a depth ramp in the sea; on river islands 255 on the river and up to 3 tiles beyond the banks, falling to 0 at about 6.5 tiles.
- Without it the River object's water is invisible and the river bed looks dry.
- A vanilla `_river_01` island variant differs from its base island in `WaterInfos`, `StreetMap`, herd areas and props, plus the River object. Nothing else is river-specific.
- The river is one River object 1001608 (an `EditorObject` in area 1) with per-point `w` and `u0`. Bezier format: [paths-and-terrain-cutouts.md](paths-and-terrain-cutouts.md). Vanilla also has a Lake object 1001607.

## The green irrigation overlay

- The green tiles around Enbesa canals are **build-mode grid colours**, not terrain: global `ColorConfig` -> `BuildColors/GridTileDescription/Irrigated_Land` (ARGB `0x9B85BA29`) and `Irrigated_Land_Prediction` (`0x5A85BA29`); canal tiles use `Irrigated_Pipe` (`0x6960B1D6`, blue).
  They are not keyed by region, so no ModOp can add a `Mod3` variant.
- The only irrigation hook of a region in the whole asset database is `Values/Region/IrrigationConfig`. Vanilla has it once (Africa 114327 -> IrrigationFeature 114759). The Orient sets it (Region 1404000006 -> 1404000383) and it loads without errors. A field-by-field comparison of Africa and the Orient region
  shows nothing else about irrigation. The material set `enbesa_orient.materialset` has `ShaderType 2` + `VegetateDiffuseTexture`, as only the colony02 sets do.
- The overlay is still missing in the Orient (`Mod3`). So it is most likely gated in the engine by the `RegionID` enum (datasets.xml DataSet "Region", id 279: Meta 0, Moderate 1, Colony01 2, Arctic 3, Africa 4, Mod1 9, Mod2 10, Mod3 11; the exe itself uses the slots 0-7, see [regions-and-enums.md](../sessions-and-world-map/regions-and-enums.md)). Inferred, not proven.
  Deciding test, not done: set the Orient region's `RegionID` to `Africa` in a throwaway save.
- Not related to the overlay but needed for AI settling: `GlobalConstructionAIBalancing` (141032) -> `RegionStreets` has an `<Africa>` entry with `IrrigationPipe`/`Crossing_Pipe_*`; vanilla has none for `Mod3`.


## River slot and work area are a rigid pair

- Vanilla 117741 (slot) and 117742 (work area on the far bank): the slot sits on a tile centre at quarter turns, 3 to 4.6 tiles from the river middle; the work area at slot-local (1, -7..-8). Local x = +1 in every vanilla case. Move and turn them together.
- Return to the Orient uses its own pair, 1404003905 / 1404003913. Its islands are Enbesa islands without a long River spline (only the 3-point mouth piece), although `RiverGrid` is kept.
- What the buildings draw there, ObjectGroup pairing and path: [river-slots.md](../assets-and-modops/river-slots.md).

## River slot panels

- The RiverSlot panel of the vanilla slot 117741 lists the whole global RiverslotFeature 131694 **with no region filter**. A building added there appears on every region's vanilla river slots.
- For a region-specific choice, clone 117741 with `GUIType Generic` and your region only. Its build button takes the region's `SlotBuildings/<River>` entry ([deposit-build-button.md](deposit-build-button.md)). Confirmed in game. The button label is hardcoded ("Build Mine").
- The panel title is the text with the slot's GUID, the icon is `IconFilename`, the line above the button is `InfoDescription`. The floating icon over unused slots comes from the info layer (`DefaultInfoLayer`, vanilla 117781).
- The islands must place the clone: swap the gamedata `<guid>` and the `.a7minfo` `ObjectGuid` of every slot. Its work area is 117742.
