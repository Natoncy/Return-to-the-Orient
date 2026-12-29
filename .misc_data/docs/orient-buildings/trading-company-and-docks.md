# Orient trading company and docks (1404003200-215)

Foreign trading company with import and export docks, the Docklands traders, and the compatibility docks for old saves.
Prefixes: `A/` = `data/config/export/main/asset/assets_includes/`, `G/` = `data/graphics/buildings/orient/`, `C/` = `.misc_data/[Misc] Return to the Orient - Beta Compatibility/`.

The system is built on Taludas' shared trading company mod (`shared_misc/Taludas_shared_tradingcompany`). Untested in game unless stated.

## Assets

File `A/buildings/harbor/assets_harbor_orient_06_trading_company.xml`.

| GUID | What | Base |
|---|---|---|
| 1404003200 | main building, 15,000 coins / 40 palm planks / 60 rammed earth / 30 mosaic | 1999005385 |
| 1404003201 | trade license warehouse, 2 models | 1999005384 |
| 1404003202 / 203 | ebony / honey import dock | 1999005406 / 1404000382 |
| 1404003204 | build-menu folder (`ConstructionCategory`) | - |
| 1404003205 | storage list, trade licenses 1999005351 only | - |
| 1404003206-211 | export docks: mosaic, rose water, ceremonial sabers, flotation concentrate, pearl necklaces, chandeliers | 1999005376 |
| 1404003215 | New World export dock for mouldy bread (New Horizon only) | 1999005376 |

- Import docks cost 5,000 coins / 12 palm planks / 8 rammed earth / 6 mosaic, upkeep 500 coins and 100 Nomads. Export docks: the same, 1 license per 120 s from 10/4/2/6/2/2 goods in the order above.
- All use the "full corners" quay decals 132528/132529. The first choice 102460/102459 has cut-off corners.
- The docks set `Selection/ParticipantMessageArcheType` Mod8 (Nomads); the Taludas bases use Old World workers. Main and warehouse have none.
- Names of the first four come from `TextOverride` on the Taludas originals.
- **Order trap:** Taludas defines the export docks after the warehouses (last trading company asset 1500040209, last export dock 1999005382). The Orient import part is anchored after 1500040209, the export docks after 1999005382. Anchoring all in
  one place put clones before their base, which gives empty, name-only assets.
- **A dock is only buildable when it is in the `BuildingList` of 1404003204.** `ModuleOwner/ConstructionOptions` alone shows nothing, because this Hacienda-type owner has no module button. A dock can look unlocked in the save and still be missing.
  New dock: ConstructionOptions of 1404003200, BuildingList of 1404003204, effect pool 368 (import docks also 193897 and 193480), an unlock pool.
- Open risk: flotation concentrate has `StorageLevel` Building, like oil, so it may never reach a dock without a rail connector.

## Unlocks, menus, chains

- Folder 1404003204 is in the Envoys tier menu 1404000015 after Harbour 2 (1404000615) and in the harbour tab 1404000618 after the shipyard.
- Ceremonial sabers pool 1404000765 (stage 2.1, 300 Envoys, and creative) unlocks main, warehouse, folder and the ebony, mosaic, sabers, flotation concentrate and pearl necklace docks. Honey dock: marzipan pool 1404000781. Rose water dock: pool 1404000786.
  Chandeliers dock: pool 1404000766.
- The sabers and marzipan chains show the Orient dock and warehouse instead of the Old World ones. Export docks are in no chain, like the Old World ones.
- The Old World company's pool 1999005649 and its ebony dock also stay in the sabers pool. White and Cold unlocks 1999005649 at 500/750 Technicians.
- Ebony and honey are in the Nomad workforce goods list, trade licenses in the Envoy unlock goods list.

### Taludas' own menus are never placed by the shared mod

The shared mod defines Old World menu 1999005648 and New World menu 1500040202 but leaves placing them to the using mod. In v0.5.0 players without another Taludas mod could therefore never build a trading company: the pool unlocked, but no menu listed the main
building, only chains listed its modules. `Natoncy_orient_after_other_mods` now places both, with `!~` conditions so nothing appears twice next to White and Cold (which places 1999005648 itself in the same two spots):

- 1999005648: after 500954 in Engineers 25000192, after 7291 in the Old World harbour tab 500111.
- 1500040202 (inside a New Horizon group): after 501008 in Obreros 25000194, end of the New World harbour tab 500149. If New Horizon replaces the vanilla menus it may still be missing.

### Mouldy bread dock 1404003215

Everything has `Condition="#new_horizons_session"`. The mold pool also unlocks the New World company's pool 1500040203. 10 bread 1404005095 -> 1 license per 120 s, 5,000 coins, timber/bricks/steel beams 12/8/6, 100 Obreros 1010367, Taludas' `trading_company_nw` models. Added to the New World main building 1500040200, menu 1500040202 and pool 368;
unlocked with New Horizon's mold pool 1404005098.

## Graphics `G/trading_company_orient/`

Copies of the Africa variant's cfg/ifo/fc (main, warehouse, contracts office, `import_pier_orient`, `trading_company_packaging_straight`, `trading_company_foreign_chamber_tcross`). Meshes stay in the Taludas mod.

- Local reskinned diffuses: `harbor_main_01`, `harbor_module_01..04`, `monument_02`, `service_07`.
- **Most walls use the vanilla World's Fair atlas `monument_02_diff` (3840 px, red brick), which the Africa variant never recoloured.** The local copy is about 26 MB as DDS; its normal and metal maps stay vanilla. `service_07` is the red brick of the `tcross` clock tower; only that cfg uses the local
  copy, the main building keeps vanilla `service_07`.
- Look: cream plaster or sandstone masonry (brick contrast 0.3), sandstone plinths, teal glazed domes (made before the no-teal convention), dark nomad plank roofs, kilim bands turned into star friezes, the monument's white block courses turned into frieze insets.
- Method: first map which atlas texels every cfg really uses (UV footprint, face direction, px per unit), then recolour by class with rectangles per atlas. When you add cfgs later, recolour only newly covered texels and keep the installed pixels.
- Pitfall: an "upward-facing" class is not the same as "roof". Forcing those areas to roof turned the stairs into planks.
- Icons in `data/graphics/icons/trading_company/`: product icon plus the orange arrow badge from Taludas' icons. The bread icon's badge is the median of the six existing icons for x >= 60, y >= 55.

## Orient goods in the Docklands import traders

- 21 Orient goods are added to asset 131764 (`TradeContractFeature/Traders`) in `Natoncy_orient_after_other_mods/data/config/export/main/asset/assets.xml`. That submod loads last, so shared products and New Horizon's own entries already exist. The pattern follows New Horizon's Docklands component.
- Each ModOp has a condition that skips a good which another mod already lists.
- **Paths must use `Item[Unlock='X'][1]`.** New Horizon's update adds own levels and sets their `Unlock` from 0 to a vanilla value (131852, 131836, 131840), so without `[1]` the goods showed twice in game.
- To reproduce the game's state with xmltest, replay every "Load ... from <path>" line of `mod-loader.log` in order.
- Traders: 131819 farm goods, 131809 food, 131767 tea and tobacco, 131765 clothing, 131815 mining, 131811 crafts, 131817 chemicals, 131813 high tech.
- **A good needs a producer with `IsMainFactory` 1 or it has no price** (shared products bring an `IsMainfactory_Fake` building). Left out for that reason when written: arak, roasted coffee, astrolabes, alembics, sulfuric acid, Elmore mixture, oud perfume. All of these except
  sulfuric acid have such a fake building in the current shared products, so they could be reconsidered.

## Compatibility docks for old saves

Standalone mod `C/` (ModID `natoncy_return_to_the_orient_beta_compatibility`), to be copied into the game's mods folder by hand. It is not a dependency of the main mod. For saves from before silver ore slots (v0.5.0) and agate river slots (v0.7.0).

| GUID | What |
|---|---|
| 1404003212 | silver ore dock: 1 license -> 4 silver ore 1957006101 per 90 s (other docks give 8, but one silver mine makes 1 per 90 s) |
| 1404003213 / 214 | its triggers: 300 Envoys / creative |
| 1404003909 | agates dock: 1 license -> 8 agates 1404003900 per 90 s; no mosaic in the cost, because without agates a save may have no mosaic |
| 1404003910 / 911 | its triggers |

- Files `importdock-silver-ore.include.xml` and `importdock-agates.include.xml` in `C/data/config/export/main/asset/`.
- **Base is the shared honey dock 1404000382, not the Orient one 1404003203:** the Orient one carries a `TextOverride`, and a child cannot drop an inherited one.
- **Own triggers are needed.** If the mod is switched on in the middle of a playthrough, 2.1, creative and the trigger reset have already fired, so the pool alone would not unlock anything. A trigger that is new to a save registers on load.
- Both docks were once missing from the 1404003204 list ("docks do not appear" although unlocked); fixed on 2026-12-05, not confirmed in game.
- Open point: both unlock at 300 Envoys with the company, but agates are needed for mosaic from the first Envoy, and the company's main building costs 30 mosaic.
- They are in no production chain. The silver dock is in buff pools 368, 193897 and 193480 and in the sabers pool.
