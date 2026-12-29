# Rammed earth and the Rammed Earth Works

Rammed Earth replaced Enbesa mud bricks in the Orient: product, producer, sand pits, model, what failed, what to check after merges.
Prefixes: `A/` = `data/config/export/main/asset/assets_includes/`, `G/` = `data/graphics/buildings/orient/`, `T/` = `.misc_data/tools/rammed_earth_farm/`.

## GUIDs

| GUID | What | File |
|---|---|---|
| 1404009000 / 9001 | Rammed Earth, fluff text | `shared_products/Natoncy_sharedproduct_rammed_earth/data/config/export/main/asset/assets.xml` |
| 1404009002 | Rammed Earth Works (hub) | `A/buildings/production/agriculture/assets_agriculture_orient_12_rammed_earth_farm.xml` |
| 1404009003 | Sand Pit module, the real producer (called oxidation pool in older texts) | `A/farmfields/assets_oxidation_pool_field.xml` |
| 1404009005 | fake rammed earth, the hub's output | `A/products/goods/assets_rammed_earth.xml` |
| 1404001299 | unlock pool (the former mud bricks pool, GUID kept because triggers name it) | `A/asset_pools/assets_asset_pool_orient_rammed_earth.xml` |

1404009004 (production chain) and the mud brick chain 1404001298 are deleted. In the works' block 1404009006-099 were free when last checked.

## Mud bricks 114402 must not come back

- Rammed Earth replaced mud bricks in every Orient cost, the region's `ConstructionMaterialList` (`A/assets_region.xml`), the AI rules and the Kahina profile.
- **Merges bring 114402 back silently**, because new costs from another branch merge without conflict. After a merge run `git grep -c 114402 -- '*.xml'` and `T/costcheck.js` on the patched assets.
- Allowed leftovers: `shared_products/shared_sulfur_production_lion053` (third party), the anchor in the rammed earth product file, comments. Vanilla Enbesa's own fast street 119029 and bridge 122988 cost mud bricks too; changing them would change Enbesa. The Orient street assets in
  `A/buildings/assets_streets.xml` override that cost.
- **Swapping a cost product: also check `BaseAssetGUID` clones**, which inherit the old ingredient without naming it. `costcheck.js` resolves that. Example: tower 1404004113 inherited mud bricks from 4799 and overrides cost index 2.
- Teff left the Nomad unlock list with the mud bricks.

## How the producer works now (Cyanide Leacher pattern)

Modelled on vanilla 24844/24845 and White and Cold 1957006132/134.

- **Hub 1404009002**: `FarmBuilding` without `FarmType`. Outputs only the fake product 1404009005 (abstract, `DeltaOnly`, `TextOverride` 1404009000), so its window shows rammed earth. `CycleTime` 180, module `Limit` 6 = `ModulesRequiredForFullProductivity` 6,
  `ModuleBuildRadius` 12. Cost 2,000 coins and 10 palm planks. Upkeep 30 coins, 10 Nomads.
- **Sand Pit 1404009003**: `BuffFactoryModule` with own `FactoryBase`: 1 clay 1010201 -> 1 rammed earth per 180 s. Six pits make 1 per 30 s. Cost 100 coins and 4 palm planks. Upkeep 15 coins, 5 Nomads. Three model variants.
- **Both** hub and pit must be in effect pools 6000018, 193856 and 368. The pit is the real producer, so items would otherwise never reach the output.
- Unlock pool shown at 1.2 (100 Nomads), unlocked at 1.3 (200 Nomads). It holds 9000/9002/9003/9005, the clay pit and its specialists. Menus: Nomads tier 1404000014 and materials tab 1404000619.
- If the building is missing in a game, suspect an old save whose 1.2/1.3 triggers already ran, not the menu.
- Untested in game when written. Open questions: do pits need their own road, does clay reach them?

### Tried and dropped

| Version | Result |
|---|---|
| `FarmBuilding` with clay input and `Farmfield` pools | unbuildable even in new games: empty chain node, blank build warning. Without `FarmType` the game counts tiles like a plant farm, and limit 6 is less than one 12-tile pool. "Limit = number of modules" only works for `BuffFactoryModule` pools |
| the same as `FarmType` AnimalFarm (limit 3-5, radius 7-12 in vanilla) | reported as not working at all |
| plain `FactoryBuilding7`, clay -> rammed earth, 30 s | worked as a simple fallback, replaced by the hub |
| input-less animal farm with field pools; silo-style Clay Tank | rejected |

There is no precedent, in vanilla or New Horizon, for a farm that consumes a real good. New Horizon farms with `FactoryInputs` (Ume 1441207, Soy, Honey Farm 1441232) only list product 1591 `FakeInputMineralResource`, a dummy without `Amount`.

## Model `G/rammed_earth_farm/`

`T/README.md` has the full build log. Current state:

- Works: 3x3, `rammed_earth_farm.cfg`. The 1404 silk plantation mesh mirrored x -> -x, dome recoloured to clay browns with dark trim (`T/dome.js`), silk to browns (`T/silk.js`, **run after dome.js**, which rewrites the whole texture).
- Pits (vanilla counterpart: DLC10 oxidation pool 24845): 4x3, `rammed_earth_pool_field_01..03.cfg`. x-mirrored copies of the eoy21 aqua farm meshes `field_01..03` with sand instead of water; 03 has the round tank. `T/pool_variants_cfg.js` writes 01/02 from 03.
- **These aqua-farm meshes have several submeshes. Copy every material slot, or parts of the pool vanish** (the first version had only slot 0).
- `T/mirror_rdm.js` mirrors a static rdm byte-level: x sign, x byte of N/G/B as 255 - b, winding reversed, Meta bounding box. Twice gives the original. Normal maps of mirrored decals need R inverted (`T/flip.js`).
- +90 degrees about y (cfg Rotation.y 0.707107, w 0.707107) is clockwise seen from above.
- Older layouts with one pool joined to the dome (3x7, then 6x4) are only history; the README describes them.
- Icon: `T/icon2/recolor.py`. Comparison of pool variants: `T/pool_variants.png`.
