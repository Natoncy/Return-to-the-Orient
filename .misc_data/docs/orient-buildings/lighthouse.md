# Oriental Lighthouse monument (1404004800 to 1404007002)

Four-stage harbour monument with one item socket for fleet-wide beacon items: assets, unlocks, limits, UI traps, beacons. Meshes, scaffolds,
beacon light and textures are in [lighthouse-models.md](lighthouse-models.md).
Prefix: `A/` = `data/config/export/main/asset/assets_includes/`.

Status: beacons sold by Kahina were confirmed in game (2026-10-23). Most other points are untested unless stated.

## GUIDs

| GUID | What |
|---|---|
| 1404004800 | stage 1, Foundations (kept the GUID of an older ornament) |
| 1404007000 | stage 2, Tower |
| 1404007001 | stage 3, Lantern Room |
| 1404007002 | completed lighthouse with the socket |
| 1404007003 | creative "Ornamental Lighthouse" (`A/buildings/monument/assets_lighthouse_creative.xml`) |
| 1404007004 | item set marker |
| 1404007010-013, 1404004885 | texts |
| 1404007020-026 | unlock and cleanup triggers (`A/triggers/assets_lighthouse_unique.xml`) |
| 1404007040-046 | beacon reward pools, slot text, asset pool |
| 1404007100+i / 7200+i / 7300+i / 7500+i / 7700+i | beacon i (0-23): item set / item / fleet buff / on trigger / off trigger |
| 1404007230-253, 1404007260-283 | beacon fluff and tooltip texts |

Files: `A/buildings/monument/assets_lighthouse.xml`, `assets_lighthouse_beacons.xml` (**generated**, edit `.misc_data/tools/lighthouse_beacons/gen_beacons.js`).

## Template and stages

- All four use the mod template **`MonumentColony_ItemSocket`** (`data/config/export/main/asset/templates.xml`): a full `MonumentColony` copy plus
  `<ItemContainer/>`, 0 sockets on the stages. This follows vanilla's airship hangar (`Monument_with_Shipyard` on every stage), so each upgrade is a
  plain GUID change.
- Before 2026-10-31 the final was a `HarborOffice` (the only vanilla building template with `ItemContainer` + `Culture`), reached with
  `UseReplaceInsteadOfChangeGUID`. Upgrading a monument to another template is possible in vanilla (132766 -> 132770, 135709 -> residence 406). Problems
  here: the monument UI showed only 3 phases ("Phase 2/3" after the foundations, ending "4/3") and the finished building had no demolish popup.
- Saves with a completed lighthouse on the old template may break on load; test with a fresh one. Lost side effects of `HarborOffice`: depot
  warehouse, harbourmaster influence cost.
- **`ProgressbarHeight` on the final stage's Monument block.** A Monument block with icons only did not bring back phase 4, nor did one shared template.
  Every vanilla final sets the height (150 on hangar 636, Arctic, stadium, mosque; default 0). 1404007002 now has 636's block: icons 500417/500421, headline,
  height 150. This is the likely cause, inferred: the UI code sits in a protected part of the exe. Whether a `UseReplace...` target would count as a phase once it has a height is unknown.

### Costs (2/3 of the Grand Mosque)

Each stage has 20 microphases x `CycleTime` 60 = 20 minutes (mosque 30 x 60), 1 hour total. Same goods per phase as the matching mosque stage,
`StorageAmount` = `Amount` x 20.

| Stage | Goods per phase | Workforce |
|---|---|---|
| 1 | seals 1404000207 10, palm planks 1400201040 10, mosaic 1404000256 5, rammed earth 1404009000 5 | 500 Nomads |
| 2 | seals 15, palm planks 10, rammed earth 10, wood veneers 1010242 5, tapestries 114404 5 | 500 Nomads |
| 3 | seals 20, palm planks 5, rammed earth 5, mosaic 10, windows 1010207 5, hookahs 1404000250 5 | 1000 Envoys |

- Build cost of stage 1: 2,700,000 coins, 135 palm planks, 165 rammed earth, 65 mosaic (mosque 4M/200/250/100). Too little workforce slows the stages.
- The balance was not checked against which goods are available at the lighthouse unlocks. Stage 3 takes hookahs instead of chandeliers
  because chandeliers unlock later (skyscraper path 2.1 / 3.5).
- **Monument stages consume goods as `FactoryInputs`, which a cost check over `Cost` does not see.** Old World Bricks 1010205 sat unnoticed in
  the foundations of the lighthouse and of the Grand Mosque 1404000323; both now use rammed earth.
- Reference values: vanilla monuments 30 x 60; goods-free ruins use `ScenarioRuinEco`, 1 phase and no inputs; the lowest vanilla `CycleTime` is 5.

### Selection panel

- 1404007002 has `GUIType` **Guildhouse** with `AllowedDragType` ItemSocket;.... That panel shows the trade union header text 23229 and the slot on the left; neither can
  change per building. `Module` (the museum/zoo exhibit panel) was tried for a centred single slot and is not in the file now.
- Two variations: 0 lit with spinning beacon, 1 dark. `BuildModeStartVariation` 0 (not random) and `AllowChangeVariation` 1 (the residence switch).
  The last stage has one variation, so completion should land on 0; no vanilla monument completes into a multi-variation building.
- `Culture/CultureType` Culture carries the item sets.
- Socket: `SocketAllocation` Mod14, `SocketScope` Radius, `SocketScopeRadius` 4096 and `SocketScopeRadiusOverlapCategory` None. A radius of 1 drew a
  visible circle at the base, and the HarborOffice category would block harbourmasters on the island.

## Placement in the harbour

- All stages and the creative copy: `TerrainType` Water_Including_Coast, `BlockWater`, `HasBuildingBaseTiles`, quay `GroundDecalAsset` 102460/102459 (stages) or 132528/132529
  (creative). `QuayArea` in the stage `.ifo` files, terrain adaption 0 in every cfg involved (same recipe as the harbour tower 1404004801).
- Footprint 9x9. Whether that finds room on Orient coasts is untested. The quay area was cut to z -0.5..4.5, so the arcade side (-z, opposite the
  stairs) has no quay.

## One per island, and the trigger loop

- The only limit is `BuildingUnique` UniqueType `TourismMonument`, scope Area, on all four assets.
- **Do not use pairs of island-scoped `ConditionThreshold` triggers that register each other.** The first limit did that
  (1404007022/023, the Serpens pattern). Once a completed lighthouse existed, both conditions held at the same time and the pair looped forever: the
  foundation locked and unlocked rapidly.
- 1404007021-024 are retired: `ConditionAlwaysFalse`, no actions, but kept so saves that hold them end the loop at the next registration. 1404007025
  unregisters them once and re-registers 1404007020 after 5 s; 1404007026 does the same for creative saves by unlocking 1404004800 after 5 s.
- Build permits were tried and removed: one per 5000 Envoys, a permit site plus `ActionSetObjectGUID` swap (**crashed the game on
  placement**), and a flat 5 via an own template and `ActionAddResource`.

## Unlocks and menus

| Stage (Envoys) | Shown | Unlocked |
|---|---|---|
| 2.1 (300) | 4800 | - |
| 2.2 (600) | 7000 | 4800, by trigger 1404007020 (plain Envoys >= 600) |
| 2.3 (1000) | 7001 | 7000 |
| 2.4 (1500) | - | 7001, 7002, beacon pool 7046 |

- **Every later stage needs its own unlock.** 7000/7001 are `<Locked/>` by template and had none, so the monument would likely have stalled after stage 1.
- Creative trigger 1404000791 unlocks everything directly.
- Menus: Envoys tier tab 1404000015 after 1404001249, first in the Culture tab 1404000617. Creative copy in 1404000614 after the
  mosque 1404004400, before the Ornamental Bedouin Camp. It was hidden for v0.6.1 (commit 805ec41c) and re-added.
- The old Development folder 1404004865 that listed completed monuments for direct placement no longer exists. Placing 7002 directly was not limited per island.
- Creative copy: completed model plus the 3 stages as variations, made from the mosque's 1404004400 without the mosque ambience. It does not
  have the dark variation.
- Texts in 13 languages; Brazilian and Portuguese share one text.

## Beacons

A building socket reaches a radius at most, and the mod loader cannot make per-item assets for other mods' items. So the lighthouse takes only 24 own items.
(A mirror of 134 vanilla ship and airship items was the first version; it could not cover other mods' items.)

- 6 ship types (lens colour) x 4 rarities (housing metal), item = 1404007200 + type x 4 + rarity:
  all = clear, sail = blue, steam = orange-yellow, military = red, air = green, salvager = purple; uncommon pewter, rare copper, epic
  blackened iron, legendary brass.
- 1/2/2/3 upgrades, each combination distinct. A legendary beacon is about as strong as a vanilla uncommon-to-rare single-ship item, because it
  works on a whole fleet; lower rarities about 40/60/80 % of that.
- Allocation **Mod14**: allocation text and icon in ItemConfig 6000017 (text 1404007041), item filters 501516/502015. New Horizon uses Mod6 and Mod7.
- Mechanism per beacon: own ItemSet; when the counter `ItemSetsActive` is >= 1 the on trigger adds the global `VehicleBuff`, below 1 the off trigger removes it. Buff
  targets are the vanilla pools plus listed ships those pools miss.
- Only source: Madame Kahina's Orient assortment 1404000978. Pool 1404007040 (rarity pools 7042-045, weights 50/30/15/5) is linked by hand in
  `A/reward_pools/trade/assets_third_party_08_orient.xml` with weight 60. That file loads after the monument folder, so a ModOp from the beacon file found no node.
- **Traders skip locked items, and items are locked by default.** Kahina showed nothing until asset pool 1404007046 was unlocked by 2.4 (1404000821) and creative 791.
- Names follow "[Adjective] Beacon of the [Thing]", uncommon without adjective. All texts are in `.misc_data/tools/lighthouse_beacons/beacon_texts.js` (13 languages,
  can be re-run); `gen_beacons.js` reads the English names from it. Tooltip = fluff + `<br/>` + a socket hint.
- Icons: `beacon_sheet.png` (6x6) -> `cut_icons.js` (checkerboard flood fill plus hole bands) -> `data/graphics/icons/items/lighthouse_beacons/`, 128 px.

Still to verify in game: that `ItemSetsActive` counts a set socketed in a non-museum building, and that ordinary ship sockets do not complete the
1-item sets, which would turn one equipped ship item into a fleet-wide buff.

An experiment with 7 variations that lit the beacon by socketed item (`ConditionIsBuffed` -> `ActionSetObjectVariation`, GUIDs 1404007800 and up) was never committed.

GUIDs once used here and removed: 1404007005, 7014, 7030-034, 7047, 7050-054, 7060-065, 7901.

## Icons and drawings

- Menu icon: gold emblem `data/graphics/icons/public_services/icon_monument_lighthouse.png` (`.misc_data/tools/monument_icon/lighthouse.js`). It deliberately keeps the
  old statue on top. In the creative copy the completed variation uses the emblem too; its stage icons still show the removed pier.
- Construction drawings: `.misc_data/tools/monument_blueprint` (`node make.js lighthouse --install`), PNG only, in
  `data/ui/2kimages/main/assets16/monument_construction/orient_lighthouse/`. Images 01-03 show stages 2-4 of the model; stage 1 has no drawing. Re-render after model changes.
