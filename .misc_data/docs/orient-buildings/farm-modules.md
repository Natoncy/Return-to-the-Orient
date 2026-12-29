# Farm modules: fertilizer, tractor, camel silo, honey

Orient copies of the farm add-on modules: which vanilla asset and model each comes from, how the desert versions were made, unlock and power notes.
Prefixes: `A/` = `data/config/export/main/asset/assets_includes/`, `G/` = `data/graphics/buildings/orient/`.

| GUID | Module | Base | Model folder | Built from vanilla |
|---|---|---|---|---|
| 1404005007 | fertilizer silo | 25242 | `G/silo_module_orient/` | `dlc10/.../agriculture_silo_02/agriculture_silo_colony_02_02.cfg` |
| 1404005010 | tractor | 119026 | `G/tractor_module_orient/` | `dlc06/.../agriculture_tractor_modules/tractor_module_colony02_2x3_01.cfg` |
| 1404003400 | camel farm silo | 119025 | `G/silo_regular_orient/` | `dlc06/.../agriculture_silo_colony02_01` |
| 1404005012 | honey module "Bee Garden" (`BuffFactoryModule`) | - | `G/honey_module_orient/` | `dlc10/.../agriculture_silo_colony_02_01` |

Files: `A/buildings/production/agriculture/assets_agriculture_orient_module_{fertilizer,tractor,silo,honey}.xml`.

## Which farm has which module (vanilla pattern)

- Enbesa crop farms: `AdditionalModule` tractor 119026 plus `FertilizerModuleData` 25242. Orient crop farms use 1404005010 and 1404005007 (date, almond, silk, rose, pomegranate, pistachio, olive, chickpea, aniseed).
- Enbesa animal farms: `AdditionalModule` silo 119025. The camel farm 1404000303 uses 1404003400.
- The palm lumberjack has no `ModuleOwner`.

## Camel silo 1404003400

- Feed: **chickpeas 1404005079**, 1 per cycle. It was dates at first (commit 8351542a changed it; the XML comment still says "dates"); vanilla uses teff 114367. Cost and upkeep match the fertilizer module.
- Unlock: shown at stage 2.0, unlocked at 2.1 with the hummus chain that brings chickpeas, and in creative. It must not unlock with the camels at 1.2, because the feed would be missing.
- Since then it moved from the hummus pool into its own sub-triggers that test for DLC asset 410070 ("Bright Harvest"): 1404001691 (show), 1404001682 (unlock), 1404001685 (creative).

## Recipe for the desert versions

The meshes stay vanilla; only ground and vegetation change.

1. Copy the cfg; it keeps pointing at vanilla meshes, textures and other props. Copy and rename `.ifo`, `.fc`, `.bfg`.
2. Do not copy `_decal_detail01.prp/.brp`: those are the baked `HasDetails` grass blades. Set `HasDetails` 0 and `DetailMeshEmpty` 1.
3. Remove bushes, grass, the dead ground log and the colony02 "missing water" bushes.
4. Replace trees by `tree_jungle_palm_05_02` at **scale 0.75**. Do not match the old trees' height: the mod uses 0.70-0.75 everywhere. Drop a palm within 0.3 of another.
5. Ground diffuse: find painted grass by Lab hue 92-175 degrees with chroma > 8 and density over 0.25, grow it 3 px, fill it by quilting dirt from the same map. Then shift the ground to the 1404 sand mean (Lab 58/5/24, a x 0.6, b x 0.8).
   Only the diffuse is local; norm, metal and height stay vanilla, so faint grass bumps may remain.
6. **In the asset add an empty `<Mesh/>` next to the `Object/Variations` override**, or the clone keeps its base's mesh. Remember that `BaseAssetGUID` clones inherit their model silently.

The fertilizer silo has one palm added by hand at (1.21, 0, 0.68), yaw 45 degrees; a scripted rebuild would drop it.

Preview note: SimplePBR props name their texture `cModelDiffTex`, not `cPropDiffuseTex`. `.misc_data/tools/ornament_icons/scene.js` falls back to it; before that, beehives and logs rendered invisible.

## Honey module 1404005012

- The silo MODEL and its terrain-cutout MODEL are removed. Three overlapping jungle palms became one standard palm. The fertilizer trailer FILE is removed too; barrels and palm-leaf sheets stay.
- Four beehive stands on the old silo footprint: the vanilla apiary group (`production_colony02_24/props/beehive_01.prp` on six `wood_log_01`; logs at y -0.23, half buried), scaled 1.4.
- Six flower patches along the edges (`flowers_moderate_01/02/05`, `flowers_jungle_02/03`, scale about 0.3).
- `.fc` (CRLF file): pigeons, walking worker, sheep and chickens removed by swapping in vanilla's empty form.
- `FireDummy_0/1` moved from y 1.2 (on the removed silo) to y 0.35. Do this whenever a model part under a dummy disappears.
- Ground: dry olive patches (Lab shift -6/-13/+6, 60 %, ragged noise) under the stands and flowers; softer decal alpha edge (double box blur r 10, ramp 0.15-0.95). Decal pixel = ((1.6 - x) x 240, (1.1 + z) x 240), because the decal is
  rotated 180 degrees.
- The honey module in the asset file gives date plantations honey as extra output and a bee buff in radius 12.

## No electricity in the Orient

- A building needs power when `Industrializable/MandatoryIndustrialization` 1 results from asset -> `BaseAssetGUID` -> template. A check over the patched assets found 0 of 256 Orient assets, and 26 vanilla Old World buildings as a control.
- That check missed the acid plant's default boost flags. All Orient power was removed on 2026-10-30 (project convention: no electricity in the Orient), so also set the `Electrifiable` boost fields to 0 on clones.
