# State of the converted models in this mod

Which repairs from the general guides were already applied to `data/graphics`, and what is still open.

## Import folders

- `data/graphics/1404_import`: vanilla 1404 buildings and props.
- `data/graphics/buildings/orient/sbm` and other folders below `buildings/orient`: from the IAAM pack, see [iaam-assets.md](iaam-assets.md).

## Conventions applied

- Diffuse 0.75: all of `1404_import` (514 models and 176 decals when it was set) and the IAAM folders. `tent03` (from the 1404 quartz quarry) and `lumberjack` (sugar cane plantation) were at 1 for a while and are 0.75 now.
- Terrain adaption off: 211 offset models and 106 offset-placed children of the IAAM set. 29 such children in `1404_import` were left as they are (undecided).
- Bounds and metal paths were recomputed for the IAAM models. A dry run over `1404_import` would change 318 cfgs (63 bounds, 7 metal maps re-pointed, 64 switched off). That was **not** applied.
- The tiles of `orientPlace01` (`data/graphics/buildings/orient/place_01/maps/*_0.png`) have never had a dds. If PNG-only grounds do not load ([converter.md](../anno-modding/models/converter.md)), they render nothing. Not decided or proven.

## Meshes split per material

| Model | Split |
|---|---|
| Lighthouse, all 4 stages (`data/graphics/buildings/orient/lighthouse/iaam/orient/005kustengebaude/leuchtturm/stufe01..04/rdm`) | `lighthouse_lod1` + `lighthouse_lod1_walk`, `lighthouse_prop_lod0` + `lighthouse_prop_walk_lod0` |
| Lighthouse stairs (`lighthouse/iaam/stairs_bridges/occident/rdm`) | `stairs_2_lod0` + `stairs_2_side_lod0` |
| Market stalls (`data/graphics/buildings/orient/market_stalls/s_market_stand01` and `02`, used by the pocket-watch and typewriter stalls) | `s_market_stand_0N_lod0` keeps the bazaar triangles, `s_market_stand_0N_place_lod0` has the 8/16 back-panel triangles (now grey canvas) |

- The walkway texture `lighthouse_footbridge_512` became visible through the split and got the lighthouse recolour. Stage 1 now shows the finished platform under the scaffolding, as IAAM built it.
- In the stall GR2s the groups are named after the material: `bazaar` = `s_bazaar_diff`, `Standard_9` = `n_market_place01_diff`. The stalls have no lod1/2 files.

Source of the stalls: `<anno1404>/data/graphics/buildings/ornament/south/market_stand/gr`.

### Open

A scan of `1404_import` flagged 26 meshes. None of them is used by the mod:

- Real 2-group meshes: the `market_stand` ornament cfgs, north and south. The mod uses its own copies in `market_stalls`.
- Unchecked: rowing boats, `pier_crane01`, `n_small_pool`, `shipwreck_2`, the north/south/corsair footbridge set.

## Hidden geometry removed

- Compacted 2026-10-24: the lighthouse monument (all 4 stages, `ZERO=area`), and with `ZERO=point` sbm, sultanspalace, palm_leaves_module_orient, obelisk, citywall, silo, market_stalls, tent04 (72 meshes, about 27.7k triangles). One empty quay-wall MODEL was dropped. Untested in game when written.
- Left alone: a few degenerates in vanilla-derived meshes (airship_platform, harbor_orient_04, heavy_orient_07, kontor LODs, world map).
