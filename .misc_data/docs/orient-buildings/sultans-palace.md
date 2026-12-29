# Sultan's Palace (1404004211)

Hacienda-type palace for Envoys: main building, quarters that shape themselves by neighbours, gate and cross pieces, decrees, creative copies.
Prefixes: `A/` = `data/config/export/main/asset/assets_includes/`, `G/` = `data/graphics/buildings/orient/`.

Status: loader checks are clean; most behaviour is marked untested below.

## GUIDs

| GUID | What |
|---|---|
| 1404004211 | palace, template Hacienda |
| 1404004212 | Palace Envoy Quarters (`ResidenceBuilding7_Colony`), one residence with 4 models |
| 1404004214 | gate, plain `OrnamentalBuilding` with arch `Blocking` |
| 1404004215 | cross wing, plain `OrnamentalBuilding` (model `eckturm`, no arch) |
| 1404004216 / 1404004246 | build-menu folder / creative group |
| 1404004240-245 | creative copies (`OrnamentalBuildingRuin`): main, wing, bridge, gate, cross, corner |
| 1404004247 | Palace radius product |
| 1404004250-269 | decrees: decree N has container 1404004246+4N, then fluff +1, buff +2, info +3 |

Files: `A/buildings/ornaments/assets_sultanspalace.xml` (all buildings), `A/products/public_services/assets_orient_sultanspalace_product.xml`,
`A/construction_categories/subcategories/assets_orient_sultanspalace.xml`, `A/items/decrees/assets_orient_sultanspalace_decree1..5.xml`,
needs in `A/population_levels/assets_envoys.xml`. Models: `G/sultanspalace/` (flat since 2026-10-31; the old long folder chain
was removed for path length).

1404004213 and 1404004217 were separate wing pieces and are deleted (old saves lose those pieces). 1404004248 was the cross wing
for a short time and is now the Storage Tower ornament.

## Palace asset

- **Once per island**: `BuildingUnique` UniqueType `Mod16`, scope `Area`, shared on purpose with the Oriental Embassy
  1404009400 to save an enum value. The embassy is Old World only and the palace Orient only, so they never share an island.
  Do not use `Hacienda` (the Bedouin Camp's type, same island) or `Palace` (vanilla's, scope Game). Before 2026-12-21 the limit
  was open. Unknown: what happens in saves that already hold several palaces on one island. The creative copy stays unlimited.
- Cost 500,000 coins, 150 palm planks, 250 rammed earth, 150 mosaic; upkeep 500 coins. Yardsticks: vanilla Palace 1,000,000
  coins; Research Outpost 13,000/60/50/40; Grand Mosque foundations 4,000,000/200/250/100. Gate and cross wing: 2,500 coins, 5 palm
  planks, 10 rammed earth, 8 mosaic each.
- `PublicService` outputs the Palace radius 1404004247.
- Module limit: there is no "unlimited" value. No `Limit` means the template's 0 modules; vanilla's highest is 999. The palace
  has `Main/Limit` 9999 and `ShowRemainingModuleCount` 0 (hidden counter). Untested whether 9999 is accepted: fall back to
  999 if modules misbehave.
- Untested: whether the palace needs a street connection.

### Lessons on hacienda modules

- With the `AdditionalModule` template a module needs `<BuildingModule><ModuleType>Main</ModuleType>`. The template default
  type `AdditionalModule` has no entry in the owner's `ModuleLimits` (only `Main`), so the game allowed exactly 1 module and
  then said "limit reached". Vanilla hacienda modules 24770/25224 set `Main` too.
- `AdditionalModule` shows the category line 11082 "Cultivation Area" unless you set `BuildingCategoryName` 0 (vanilla uses
  0 for "none" in scenario ruins). `Ornament`/`Culture` properties are not part of that template.
- Residence modules have neither `BuildingModule` nor `ModuleParentType`, like vanilla 24792. The gate and cross wing are listed in
  `ConstructionOptions` as plain ornaments; whether the panel accepts an `OrnamentalBuilding` was untested when written.

## Quarters 1404004212

- Envoys 1404000011, `ResidentMax` 20, Envoy residence costs, named like vanilla 24792 in 13 languages, wing icon.
- Variations: 0 wing (`wohnflugel`), 1 bridge (`bogengang`), 2 corner tower (`eckturm`), 3 corner wing (`eckflugel`).
  Chosen by `Building/BuildingBlockPool` (DontCare/Single/End/Mid/Corner/TCrossing/Crossing, like Engineer residence
  1010346) plus `InfluencedByNeighbors` 4211/4212/4214/4215.
- **T-junctions need their own direction table.** The residence template's default `InfluencedVariationDirection` maps all T
  masks to Mid and the 4-way mask to DontCare, so the tower never appeared. The quarters have the 16-entry table of the Orient fence
  (see [walls-and-fences.md](walls-and-fences.md)).
- `DirectionOffet` values now in the file: End none, Mid 1/3, Corner 1, T and X 1. History: comparing tables suggested that the fence
  table is one quarter turn ahead, so every offset got +1 (Corner 2 -> 3). In game the corner was then wrong and was
  turned 180 degrees to 1, not re-checked since. So the "+1" reasoning does not hold for the corner, or the residence
  default's corner directions differ. Straight pieces run along x like the gate arch. Check in game after any change.
- **No `IsHaciendaDependent`**: the engine checks it against the island's UniqueType `Hacienda` building, which the palace is not.
  With the flag the quarters showed "outside area of influence" plus the hacienda icon, and the warning vanished once a Bedouin Camp
  stood on the island. The Palace radius need does the proximity job.
- `<Constructable/>` stays empty: `Constructable/ConstructionMenuIcon` 1404000011 overrode `IconFilename` and showed the Envoy
  portrait in the build menus.
- Listed in pools 1404000022/1404000852, 142785, 2001089, 190762, 26026 and Envoy items. The Consular Envoy item targets it; the Souks
  item, Consulate and Bath House items do not.

### Needs that replace regular Envoy needs

`RequiredBuildings` splits these pairs; the regular entry lists 1404000017, 1404004300 and 1404004301.

| Quarters get | instead of |
|---|---|
| Palace radius 1404004247 | Marketplace 120020 (the Consulate is shared) |
| Incense 1440306, same `Amount` as sabers (both cycle 120) | Ceremonial Sabers 1404000238 |
| Turbans 1404000283, `Amount` 0.000825 = kaftans x 90/60 | Kaftans 1404000253 |
| Coffee House 1404000288 | Bath House 1404000151 |

Unlocks of these goods: incense pool 1404005046 at 2.5 and again at 3.1, turbans at 3.1. The Coffee House is only shown at 3.4 and unlocks at 3.5, so its need cannot be met when the palace unlocks.

The comment in the product file still says the radius replaces the Consulate; the population file shows the Marketplace.

## Decrees

1 Royal Manufactories: incense workshop 1404005044 and turban weaver 1404000309 +25 %. 2 Sultan's Treasury: +10 % taxes for all
Envoy residences (017/4300/4301/4212). 3 Court Splendour: +10 happiness, quarters. 4 Palace Service: +15 % workforce, quarters.
5 Court Economy: -25 % incense and turbans, quarters. Texts in 13 languages. Untested.

## Unlocks and menus

- Trigger 3.1 (1404001157: 300 Scholars and 3,250 Envoys) unlocks palace, quarters, gate, cross, folder and radius product; creative trigger
  1404000791 unlocks everything. The palace comes at the top tier's entry, like vanilla's.
- **No preview at 3.0** (project convention): vanilla previews neither its Palace nor its Hacienda subfolder. A preview was
  added and removed again.
- Folder 1404004216 (palace, quarters, gate, cross in panel order, purple emblem) is the last entry of the Envoys tier menu
  1404000015 and of the Culture tab 1404000617. Tier menus follow unlock order.
- Creative group 1404004246 is in creative menu 1404000614 after 1404004501, modelled on vanilla's OrnamentalPalaceGroup 12707: category 15314,
  `Murmur` None, gate copy with arch blocking.
- **Never remove the cross palace wing, and reuse an already unlocked GUID when you re-add a piece.** A new GUID stays
  locked in a save whose 3.1/creative triggers have fired: the cross wing looked "missing" as 1404004248 and works as 1404004215.

## Icon

`data/graphics/icons/public_services/icon_orient_sultanspalace_emblem.png`: royal purple disc, gold palace with onion dome,
two domed wings, two minarets, made by `.misc_data/tools/monument_icon/palace.js`. The first finial looked like a Christian cross, so
it is now a ball and spike.
