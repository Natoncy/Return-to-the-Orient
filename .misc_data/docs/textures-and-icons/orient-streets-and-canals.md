# Orient streets, bridges and canals

Assets, InternalIDs, skins and tools for the Orient roads and the Orient-only canal, and the look decisions. General street facts: [street-ids-and-crossings.md](../anno-modding/textures-and-icons/street-ids-and-crossings.md).

All assets are in `data/config/export/main/asset/assets_includes/buildings/assets_streets.xml`. Mod3 is the Orient region.

## Assets

| Asset | GUID | InternalID | Based on |
|---|---|---|---|
| Desert road | 1404000845 | 69 | BaseAssetGUID 1000178 (Old World dirt street), inserted after the Enbesa dirt street 114523 (vanilla ID 52); UpgradeModeTarget 1404005165 |
| Desert road bridge (wood) | 1404000846 | - | costs only 20 palm planks + 1000 coins; vanilla textures |
| Fast Street Orient | 1404005165 | 102 | BaseAssetGUID 119029, Enbesa stone look; `StreetFast` of the region |
| Fast street bridge | 1404005166 | - | PickingAsset 1404005165 |
| Orient canal | 1404004229 | 65 | full `Street` copy of Enbesa 112842 |
| Canal crossing, desert road | 1404004230 | 66 | copy of 117786, PickingAsset 1404000845 |
| Canal crossing, fast street | 1404004231 | 67 | copy of 127913, PickingAsset 1404005165 |

- The tool README of `canal_orient` still names InternalIDs 64-66; the XML uses 65-67.
- Vanilla 119029 still downgrades to Enbesa's 114523. This only matters for old roads built before the Orient fast street.

- InternalIDs are registered. The desert road moved from the shared 58 to 69, and the canal does not reuse 51, to avoid mix-ups in saves.

## Street skins

- Both road cfgs are copies of vanilla `africa_street_01/02` with only the diffuse replaced: `data/graphics/buildings/orient/street/desert_road` and `stone_street`. Goal: less green, more desert. Lab recolour: olive hue -> sand, moss -> pale sand. Untested in game.
- Tool: `.misc_data/tools/orient_streets/build.js` (README). The colour moves live in `recolour.js`, which `canal_orient/build.js` reuses for the crossing decals `irrigation_crossing(_02)_orient_diff`.
- **Fast street bridge** (`street/stone_bridge/stone_bridge.cfg`, diffuse `orient_bridge_01_diff`, built by `orient_streets/bridge.js`): sandstone masonry, red/cream ablaq arch stones, cream spandrels with red
  8-point stars, an ochre/red star-and-cross lattice behind the arches, no teal. Untested in game; the look is not finally approved.

## Orient canal

- **Project rule:** the canal reskin is Orient-only. Enbesa keeps vanilla 112842, so vanilla assets and files are not patched.
- Crossings per region are named in `RegionStreets` (`assets_region.xml`); how the game picks the player's crossing is only inferred, see the general file.
- Unlocked through asset pool 1404000771. 112842 was replaced by 1404004229 in the irrigation, bath house and Elmore chains, both Mod3 pin-button lists and `RegionStreets` Mod3. The pomegranate juice chain uses it too.
- `assets_associated_regions.xml`: the Enbesa crossings 117786/127913 are not given Mod3 (two crossings would then be valid in the region). 112842 keeps Mod3 so canals already built in the Orient stay valid; they keep the old look.
- Graphics: `data/graphics/buildings/orient/canal`, built by `.misc_data/tools/canal_orient/build.js` (README).

### Look

- First version: cream plaster (L 70-74, the wall palette). In game it was far too bright.
- Current version: darker grey sandstone blocks like the edge of the noria pool. Rim coping 0.25 long, wall courses 0.1 staggered, rim L about 59, upper wall about 55, b about 16. Joints are carved into a local normal map. Not seen in game.
- Colour reference: the bottom-left strips of `s_noria_diff` (in `data/graphics/buildings/orient/noria2/maps`), block faces L 54-63, a 2-4, b 15-19.
- **Lesson: restyled surfaces at ground level read much lighter in game than building walls. Aim darker than the wall palette.**
- Icons `data/graphics/icons/irrigation/icon_canal_orient.png` (canal, noria quest tracker) and `icon_basin_orient.png` (noria 1404000212, irrigation chain 1404000214) come from `canal_orient/icons.js`.
  The texture's stone hue (a 3, b 15, about 79°) read khaki/green next to the blue water on flat icons. The icons use a about 5.5 (min 3), b about 14.5 (about 69°); the canal texture keeps 79°.

## Open report: Old World rail crossings show grass and a round dirt patch

Reported against Return to the Orient v0.7.0 ("this mod" below). Unsolved; a link to it is unproven.

- What it is: the crossing draws tile 0 of `earth_street_03`'s atlas, the *unconnected* crossing.
- In the reporter's save the only crossings that look like the screenshot are ID 4 tiles whose only street neighbour is ID 134, "Base Tile" 9898765 of Extra Streets (no cfg, `IsPlazza`, `GroupBits 512` = group 9, no street
  group). The crossing (`NeighborsThatMakeUsAdapt` StreetLowQuality) finds no road beside it. This mod does not touch IDs 3, 4 or 134.
- ID 134 tiles come from the ornaments Plaza (Street) 1440134606, Concrete Floor (Street) 1440134607 and Promenade (Street) 1440134608 (GroundDecalAsset 9898765) in `Spice_PlazaStreets` 1.3.3 or its older twin `ExtraStreets` 1.0.
  Crossing variation values in the save are all 0, so the visual is computed at runtime.
- The same layout with only Plaza Streets and this mod rendered normally, so another mod is needed. A later reproduction with only a small mod set showed the bug on plain Stone Street, so the neighbour-list fix (commit `6fb1bd1b`) was not the cause.
- Candidates: `Rails_Related_MU` (the only one that swaps the Old World rail/crossing cfg, with `StyleCols 1` and rail adapt rules; 274 GUIDs found only in it are in the save), Plaza Streets, New Horizons (Old World rail regions), and this mod
  (it adds Mod3 to the Enbesa rails and crossings). A tram mod with IDs 174/175 was also installed and not tested.
- Reproduction to try: Old World, double rail, dirt road across it, Plaza (Street) on the road tiles beside the crossing, then toggle this mod.
