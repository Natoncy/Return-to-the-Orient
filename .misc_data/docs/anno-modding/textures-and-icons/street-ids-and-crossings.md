# Street InternalIDs, adapt groups, bridges and crossings

Facts about Anno 1800 streets, bridges and canals that hold for any mod.

## InternalID rules

- `properties-toolone` gives 127 as the maximum. The value is **stored as one byte (ID mod 256)**: an ID of 400 shows up as 144, and 500/501 appear in saves as 244/245. IDs 300-302 wrap onto vanilla 44-46. Some mods use 205-208.
- Registry of claimed IDs (1-256): https://raw.githubusercontent.com/anno-mods/GuidRanges/refs/heads/main/1800/internalids.md . Return to the Orient holds 65, 66, 67, 69 and 102.
- Vanilla uses 1-83 except 15/16 (deprecated), 48-50, 64-67, 69 and 79. New Horizons uses 94-96, 115-122 and 230-234.
  A scan of about 900 mod archives found no other mod on 65/66/67/69/102.
- Give a new street its own free ID. Reusing a vanilla ID causes mix-ups in saves.

## Bridges

- **The bridge geometry is in the `.bfg`**, not the cfg (the cfg only holds the deck rdm). It is FileDB V2 with `LowPolyData`: 20-byte vertices, float3 position + uint16 uv, several segment variants on top of each other. It also
  holds UTF-16 texture paths and 32 px thumbnails (`DiffAlphaData` DXT5, `GlossMetalData` DXT1).
- Recompressing with FileDBReader renumbers tag ids and is not byte-identical. Patch the `.bfg` in place with a texture path of the **same length**.

## Neighbour adapt groups

`StreetNeighborAdaptGroup` (datasets.xml); `GroupBits` = 1 << id:

0 Street, 1 StreetLowQuality, 2 StreetHighQuality, 3 Crossing_Rail_Street, 4 the same LowQuality, 5 HighQuality, 6 Rail_And_RailUnderBuilding, 7 Quay_And_QuaySpecial, 8 Quay_And_QuayBase_And_HiddenFences,
9 FenceBasePlate_And_HiddenFences, 10 Bridge_StreetLowQuality, 11 Bridge_Rail, 12 Bridge_StreetHighQuality, 13 Canal, 18 QuayStreet, 20 DirtCanal, 21 Scrub.

## Canal crossings

- `RegionStreets` (GUID 141032, AI balancing) names the crossings per region: `Crossing_Pipe_StreetNormal` / `Crossing_Pipe_StreetFast`.
- **How the player's crossing is chosen (inferred, not confirmed):** by AssociatedRegions, one crossing per canal kind (IsCanal / IsIrrigationPipe / adapt group) and road quality. There is no asset link: vanilla crossings point
  PickingAsset at the road, CDLC05 ones at their canal, and the sewer canal uses its own adapt group `DirtCanal`. Support: in the Orient (Mod3) the Enbesa crossings had to get Mod3 before any crossing appeared, and New Horizons' Asia crossing
  (133700402, InternalID 119) carries the note "one per region possible" on its `IrrigationPipeStreetCrossing` rule. If the Orient crossings still look orange in game, this inference is wrong.
- Consequence for a new region: give each region its own crossings and do not leave vanilla ones valid there as well.
- Keep the old canal asset valid in the region if saves already contain it.
