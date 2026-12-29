# Production chains, construction costs and power

Rules for `ProductionChain` assets, for converting and setting costs, for what Orient buildings may cost, the Orient's no-electricity rule, and the silk balance against New Horizons.
Files: `production_chains/` and `buildings/` below `data/config/export/main/asset/assets_includes/`.

## Production chain rules

Chains are the build-menu entries ([build-menus.md](https://github.com/Natoncy/Return-to-the-Orient/blob/develop/.misc_data/docs/unlocks-needs-and-quests/build-menus.md)), so a wrong tree misleads players. Project conventions:

1. **A chain matches the real FactoryInputs** of its buildings.
2. **Only producing buildings, no modules.** Not allowed: optional booster inputs, such as the Elmore mixer under the vanilla brass, gold or iron buildings, or the Silver Smelter's elmore module 1404000878.
3. **At most 4 levels:** root + Tier1 to Tier3, which is also vanilla's maximum.
4. **Sub-trees copy vanilla's layout** for vanilla goods.
5. **The chain decides the order.** If the chain's children and a mod building's FactoryInputs disagree, reorder the FactoryInputs, not the chain. For a Multifactory apply the same permutation to the
   recipe's `RecipeIngredientUIData` (the label pointers on the recipe picture, listed in input order).
   Buildings from vanilla or from shared submods cannot be reordered, so there the sub-tree follows the building's own order (Tools Workshop: Lumberjack, then Furnace with Iron Mine, Coal Mine. Spice Mill: Spice Farm, Aniseed, Salt).
6. **Pools follow the chains:** a building shown in several chains is in the pool of every product or chain that uses it.

Allowed, because vanilla does the same: infrastructure suppliers.
- Oil Harbour, then Rails, then Oil Heavy Industry, plus Oil Storage, for oil.
- Canal, then Noria, for canal water.
- An electrifiable farm with its power plant: Nandu Farm 5457 with ForceIcon 5401 stands for feathers, as in vanilla's Costume Maker chain.

### Accepted exceptions (do not "fix" these)

- **Import docks:** ebony is shown as Ebony Import Dock 1404003202 with the trading company Warehouse 1404003201 below it, in the sabers chain. The honey dock 1404003203 is in no chain.
- **Honey** in marzipan and candied dates is shown as the Bee Garden 1404005012 with the Date Plantation 1404000159 below it.
  - The Bee Garden is a `BuffFactoryModule` that makes Date Plantations within radius 12 also produce honey (1440218). It is in no menu category; it is reached through those two chains, and unlocks only with their pools
    (marzipan 1404000781, candied dates 1404005036), not with the date plantation. An older version, attached to the farm as a second `ConstructionOptions` entry, is gone.
  - The vanilla Candle Maker needs Enbesa honey 114370, a different product, so it keeps the vanilla Beekeeper 114453.
- **Flotation Plant 1404000886** under the Copper Smelter, the Goldsmiths and the Silver Smelter.
- **Palm Leaf Pickers module 1404005045** (with the Palm Lumberjack below it) in the incense chain.
- **Marzipan's Chocolate Factory** lists cocoa first, like the vanilla chocolate maker.

Other facts:
- Bath House chain 1404003500 (Bath House, Canal, Noria; TextOverride 1404000149) stands for the building in the menus. The Bath House pool unlocks it.
- Hookahs and chandeliers use Silver Bars 1957006151 (Silver Smelter 1404001302, Silver Ore Mine 1404001300) instead of brass and gold. Silver unlocks with the sabers pool, before hookahs.
- The mod no longer injects the Elmore mixer into vanilla Old World chains.

Audit method: index the vanilla and mod assets, resolve each chain building's FactoryInputs to their producers, compare producers and order with the tree, check depth and modules, and check that every chain building is in the
chain's pool. Run it over all submods. If you write such a script inside a shell heredoc, use `String.raw`: `\\s` can turn into `\s`.

## Costs in general

- Convention: never change a cost, price or maintenance of a **vanilla** asset, not even to make a vanilla good fit the new region. Change only the mod's own copies.
- When converting the costs of a copied building, treat a cost Item without `Ingredient` as money: that is the template's default slot (example: commuter pier 101642). Convert `Upgradable/UpgradeCost` as well.

## Construction costs in Return to the Orient

Rule: Orient buildings cost only these materials, and each material unlocks **before or with** the building. For an upgrade cost, compare with the stage of the `NextGUID`.

| Material | GUID | Unlocks |
|---|---|---|
| Money | 1010017 | always |
| Palm planks | 1400201040 | 1.0 |
| Rammed earth | 1404009000 | 1.3 (pool 1404001299) |
| Mosaics | 1404000256 | 2.0 (pool 1404000782) |

Accepted exceptions:
- creative-mode buildings
- the Scholar residence's sultan's seals 1404000207
- Kontor I and Imperial Kontor I: timber x10, because no Orient material exists before the first kontor
- weapons 1010221 and advanced weapons 1010223 on gun buildings
- steam motors 1010224 on the tractor module 1404005010
- steel beams on the rails 119035

Other foreign materials are off-rule: beams on other buildings, windows, concrete. Weapons, tractor motors and rail beams were replaced once and reverted on purpose.

Values set under this rule:
- Trade Union 1404000203: palm planks 35 only, because it unlocks at 1.1, before rammed earth.
- Beams became mosaics: Armor Pierce tower 15, flotation plant (elmore mixer) 25, acid plant 5, fuel station 60, tractor 20.
- Monster Gun ("Big Betty") 1404004115: palm 40, mosaics 170, advanced weapons kept.
- Windows became mosaics: Kontor II to III upgrade 32, Kontor III 40.

**Streets** cost exactly the Old World amounts, with palm planks for timber and rammed earth for bricks:

| Street | Cost |
|---|---|
| Desert road 1404000845 | 10 coins |
| Its bridge 1404000846 | 1000 coins + 20 palm planks |
| Fast street 1404005165 | 50 coins + 1 rammed earth |
| Its bridge 1404005166 | 2000 coins + 20 rammed earth, no palm planks |

The Enbesa street costs (119029, 122988) do not matter: the Orient uses its own copies.

Monument stages consume goods as FactoryInputs, not as Cost, so the audit ignores them.

**Tool** (Return to the Orient repo): `node .misc_data/tools/mod_audit/costaudit.js <S3.xml> <mod root> [guids]`. It is step 6 of `.misc_data/tools/mod_audit/run.sh`, which writes `out/costs.txt`. S3.xml is the merged asset file that run makes.
- It resolves Cost, UpgradeCost and AddFloorCost through BaseAssetGUID and InheritedIndex. Clones silently inherit costs, so a look at the source file is not enough.
- It reads unlock stages from the `assets_intermediate_orient_X_Y.xml` files and expands pools.
- The exceptions above are coded in `EXCEPT`. Each remaining issue is printed with `!!`.

## No electricity in the Orient

Rule: no building in the Orient needs or uses electricity. Every Orient building carries vanilla's no-power pattern (as on the New World fish building 101262) inline:

```xml
<Industrializable>
  <BoostedByIndustrialization>0</BoostedByIndustrialization>
</Industrializable>
<Electrifiable>
  <ElectricityBoost>0</ElectricityBoost>
  <ElectrifiedEffect>0</ElectrifiedEffect>
  <ShowPowerInObjectMenu>0</ShowPowerInObjectMenu>
</Electrifiable>
```

- Write each block only where the template or base asset has that property. FarmBuilding has no Electrifiable. Mall and MonumentColony already default to BoostedByIndustrialization 0.
- `MandatoryIndustrialization 1` is the only "must have power" flag. The boost flags only add the power display and the bonus.
- A building copied from an existing Orient building keeps the blocks. A building written from scratch or cloned from vanilla with BaseAssetGUID needs them added by hand.
- Bug that led to the rule: the acid plant 1404000883 had neither block, kept the FactoryBuilding7 defaults (both on) and showed electricity in game. The other factories had only BoostedByIndustrialization 0, which is all that vanilla Enbesa sets.
- To check: resolve asset, BaseAssetGUID chain, template and `properties.xml` defaults for every Orient building in the merged assets.
- The change to about 59 assets is untested in game.

## Silk fabric against New Horizons

Silk fabric 1440209 is shared with New Horizons (NH). NH is treated as fixed: only the Orient side is balanced, without adding buildings.

| | New Horizons | Orient |
|---|---|---|
| Chain | 3 Silk Farms 1441218 (90 s, raw silk 1440207, 116 field tiles, 50 gold + 20 Asia tier 1 each) per Silk Fabric Factory 1441223 (30 s, 300 gold + 80 Asia tier 2) | one-step Silk Plantation 1404000169 (120 s, 128 tiles, 110 gold, 55 inactive, 40 Nomad workforce) |
| Output | 2 fabric/min per factory | 0.5 fabric/min per plantation |
| Per 1 fabric/min | 225 gold, 174 tiles, 30 tier 1 + 40 tier 2 | 220 gold, 256 tiles (+47 %), 80 Nomads |
| Build cost | - | 6000 gold + 12 palm planks |

- NH seasons: Dry 60 min at +50 %, Monsoon 30 min at -10000 % on pool 14443016 "All Asian Crop Farms" (farms only, the weaver keeps running). The average is exactly 100 %, so the only extra cost is buffering about 60 raw silk per weaver.
- So land is the Orient's extra cost and seasons are NH's.
- The plantation stays on Nomad workforce because rugs, a Nomad luxury, need silk. Irrigation is no option in Mod3 for balancing it.
- Use the same per-output comparison for other goods shared with other mods.
