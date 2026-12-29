# Model status of this mod's buildings and ships

What was changed on the models of Return to the Orient, which spots were picked by hand, project rules, and what is still untested or open. The general rules are in the other files of this folder.

## Cloned buildings

- The clay pit 1404001285 was missing `<Mesh/>` and was completely broken. It has it now, like the oil plant, silver ore mine, silver smelter, pearl diver and silver ore slot.
- Orient tier 1 cost is money plus palm wood 1400201040, never timber 1010196, which is not a product of the Orient (Mod3).
- `.misc_data/_original_assets.xml` is the vanilla asset dump. Search it for the real definition of a base asset.

## Other fixes

- Fire Department: the cistern (`n_fire_station_cistern_lod0.rdm` in `s_emergency_station.cfg`) did not appear in game while an XML comment stood before its MODEL. The comment is gone. That the cistern now shows was not confirmed.
- Palm leaf picker: a rotated child decal stuck out of the BuildBlocker. Check decals of new buildings with the footprint rule in [cfg-files.md](../anno-modding/models/cfg-files.md).

## Terrain height

**Project rule:** every model material of a land building uses `ADJUST_TO_TERRAIN_HEIGHT` 1, with Y offsets baked into the mesh and duplicate meshes where the offsets differ. **Exception: tall buildings** such as the embassy tower use 0 and a foundation below the ground, see [terrain-adaption.md](../anno-modding/models/terrain-adaption.md). Mixed values had split the embassy on slopes.

- First run of `.misc_data/tools/terrain_bake` on 2026-11-10: 44 cfgs and 117 rdm files (76 in place, 41 `_bN` copies), max error 2 mm. After it, all 320 top-level land cfgs had every MODEL material at 1. Not tested in game.
- `heavy_orient_07` was skipped because its vehicle is skinned.
- `.misc_data/tools/oriental_embassy/promote.js` writes the embassy roofs with Y offsets. Run `bake.js` after it.
- Stay at 0 (water's edge): harbour, kontor, `coastal_orient_01`, trading company docks, lighthouse, `005kustengebaude` in `sbm`, Kahina's kontor, quay, crane, platform and wheel, the 1404 `orient_harbour`, the river slot and canals.
- `*_workarea.cfg` is excluded in `common.js` since 2026-11-22, because the silver mine's scaffold and fences floated.
- The scholar residences are sub-cfgs placed at y 0, so they are at 1.
- The bake skips the `noria2` folder. The Noria's outlet pieces are baked by their own generator, because its materials use 1.
- Airport ornaments are lowered by writing the offset into the cfg and running `bake.js --only <path> --apply`.

## LOD lists

- The IAAM (`sbm`) cfgs were reduced to one level (615 blocks), and the 1404 converter's template now declares one level.
- The 1404-import models use `[0]` five times with only `_lod0` on disk. That works because of the `_lod0` name.
- **Open:** about two dozen cfgs still declare five levels on a mesh without `_lod0` in its name, mostly water and pole meshes (for example `s_noria_waterpool_water.rdm`, `s_bath_house_water.rdm`, `s_tent01_poles.rdm`). Check these first if a part disappears at a distance.

## Texture links

**Project rule:** only IAAM/SBM models get `.dds.lnk` links. Plain `1404_import` buildings don't, unless that is decided separately.

- Applied to `oriental_embassy`, all of `sbm`, `lighthouse` and the shared props it uses (`1404_import/props/goods/north`, `props/ladder`), `citywall`, `sultanspalace`, `silo`, `tent04`, `tent05`, `fence01`, `obelisk`, `fountain02` and `palm_leaves_module_orient`. That removed about 72 MB. Confirmed in game on the embassy.
- All `_0` textures of `sbm` together are about 99 MB.
- Run `make_links.py` on every new IAAM model that gets its own folder, and again after a reskin, `night_glow` or `uv_repack/repack.py`.
- The failed attempts against the blur (baked Scale, 512 repack with `uv_repack`, corrected bounds) stayed on the embassy. They are harmless, and the repack saves data.

## Connectors

| Building | Footprint | Dummies |
|---|---|---|
| Oil plant `heavy_orient_01` | 5×5, x/z −2.5..2.5 | `railroad01` (0,0,−3), `railroad02` (0,0,3), `railroadbase01` (0,0,0) |
| Bath House | 4×5, x −2..2, z −2.5..2.5 | `watersupply_connector` (−0.5,0,3) |
| Fire Department `emergency_station` | 6×6, x/z −3..3 | `watersupply_connector` (−0.5,0,3.5) |
| Noria `noria2/s_noria` | 4×6, x −2..2, z −3..3 | `irrigation_connector` (−2.5,0,1.5) |
| Acid Plant `heavy_orient_04` | 4×3, x −2..2, z −1.5..1.5 | `watersupply_connector` (−0.5,0,2), a hand-picked spot |
| Elmore mixer `heavy_orient_05` | 5×5, rail along z | `watersupply_connector` (−3,0,0), the side without rail and away from `transporter_spawn` |

- `heavy_orient_04` on screen: the tanks (−x) are at the bottom right, and the +z face is at the bottom left.
- `Watered` is on 1404000376 (fire), 1404000149 (bath), 1404000883 (Acid Plant) and 1404000886 (Elmore mixer).
- `heavy_orient_01` deliberately has rail dummies with an empty `<LogisticNode/>`, so its goods don't travel by train.
- **The Elmore mixer needs its three rail dummies.** Don't remove them to cure rail left behind after moving. The mixer and the fuel station (`heavy_orient_07`) have `HasBuildingBaseTiles` = 1 for that.

## Click hitboxes

- `.misc_data/tools/hitbox_fit` fixed 136 `.ifo` files on 2026-11-03 (`list.txt`). Not tested in game. The mosque had a 2 m box on a 9 m building.
- **Run it on every newly converted 1404 building.**
- Left out on purpose: farm fields (flat in vanilla), Kahina's island objects and vehicles (no boxes in vanilla), and the lighthouse (fitted by hand).

**Lighthouse** (not tested in game): all four stages and `leuchtturm04_off.ifo` had one box ending at y 1.79 and a BoundingBox ending at 2.4.

- Now Hitbox_0 is the stone platform, Hitbox_1 the old ground slab, and Hitbox_2 onwards are tower sections fitted per stage.
- Stage 4: y 1.6–6.5 ±1.81, 6.5–9 ±1.18, lantern 9–11.3 ±0.82, dome and crescent up to 13.8 ±0.51, centre x −0.02 and z −0.21. The BoundingBox is the union with the measured model bounds.
- `.misc_data/tools/lighthouse_beacon/gen_off.js` copies `leuchtturm04.ifo` over the `_off` one, which is fine.
- Stage 2 had 9 stray floating triangles at y about 10.4 and 12.6. The boxes don't cover them.
- The finished lighthouse 1404007002 has a lit and a dark variation (`leuchtturm04.cfg`, `leuchtturm04_off.cfg`). The player switches between them through `AllowChangeVariation`.

## Goods cart markers

**Project rule:** change only models the player can place. Third-party shared mods and the trading company pieces (import and export docks, reskins of another mod's buildings) stay as they are. `apply.js` skips both.

- Applied on 2026-12-19 to 42 `.ifo` files: 38 moved, 4 added (Acid Plant, Rammed Earth Works, fertiliser silo and camel farm silo had no marker). Rotations point +x outward. Not tested in game.
- **Those 42 spots were chosen with a cart drawn twice as big.** The tool now uses the right size (`WORLD` = 0.5 in `lib.js`).
- **Open:** a new check with the right size flags 18 more buildings that are not changed yet: spice mill, tea brewery, lokum baker, cold press, lumberjack, warehouses I–III, date, olive and aniseed farms, coffee house, roasteries, incense workshop and 2 market stalls.
- Hand-picked spots, kept through `overrides.json`: Pearl Diver `coastal_orient_01` (−2.45, −0.3), Kaftan Tailor `final_orient_07` (0.2, −1.125), Turban Weaver `final_orient_08` as its mirror (−0.2, −1.125).
- Pearl Diver in game: the stone quay platform covers x −3..1, z −2..4. In a screenshot with the pier pointing up, +x is up and −z is right.
- Left alone in the first run: the 2×2 market stalls, whose footprint is smaller than the 2.7 cart used then. The Incense Workshop still clipped by about 11 %.
- For this tool, `ornament_icons/scene.js` got `opts.extraRoots` (nested shared submods) and a third `skipModel` argument (the node).

## Research Outpost

1404001115, `data/graphics/1404_import/buildings/native/south/orient_harbour/s_orient_harbour.cfg/.ifo`, TerrainType Coast, quay 102460, no QuayArea.

- Its BuildBlocker was x −5..4. In game the grey quay covered exactly x 0..4, so that part was already over water but looked like land.
- It was shifted by +2 to x −3..6. A shift of +4 was tried and was too far. `transporter_spawn` stayed at x −0.75 on the land strip. Not tested in game.

## Oil harbour and tanks

- `data/graphics/buildings/orient/harbor_orient_04` (tiers 01–04) has its own copies of the vanilla files in `rdm/`, `maps/` and `anims/`. The Old World mask is named `harbor_14_oldworld_mask`, because Enbesa has a different file with the same name.
- The lod1–3 copies were still vanilla after localizing, so an edited lod0 only shows up close.
- The oil tanks in `heavy_orient_03/rdm/` are single-block meshes: `tank1.rdm`, `tank2.rdm` and `tank3.rdm`. Earlier versions were split out of `harbor_14_04`.

## Oriental Trading Ship 1404005167

`data/graphics/vehicle/orient/orient_cargo_ship`

- **Hull:** `orient_lod0.rdm` is split like vanilla: 209 triangles with the water cutout (material `01.002`) and 222 on the water side (`01.002_water`). Not tested in game.
- **Logo:** the middle sail `orient_sail_middle.rdm` (cloth #2) carries it, readable from the bow. The front and back sails have `LOGO_ATLAS_ENABLED 0`.
  - Placement: centre (0.29, 0.848), size 1.166, in metres right and down from the middle of the yard. The top left corner is 8 cm below the yard.
  - The first try, centre (0.15, 0.72) and size 1.3, stuck out over the yard at the top left.
  - `sail_logo.js` rebuilt this sail from the original single-UV mesh (commit `2b62cde1`). It moved the same 8 pointers and left all other bytes identical. UV2 was within 1.7 mm, because the tool uses the mesh's real plane normal.
- The old `.glb` sources are no longer in the repo. They have neither the hull split nor the logo UV.

## Fountain spray

`water_fountain01.rdp` is used in `s_fountain_01.cfg` (scale 0.314) and in the Grand Mosque's basin (scale 0.075). Both heights were set by eye, so keep them.
