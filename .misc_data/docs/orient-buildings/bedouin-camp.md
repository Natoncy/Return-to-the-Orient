# Bedouin Camp (1404008100)

Hacienda-type building for Nomads with a tent residence as its only module: assets, needs, decrees, models, unlocks.
Prefixes: `A/` = `data/config/export/main/asset/assets_includes/`, `G/` = `data/graphics/buildings/orient/`, `I/` = `data/graphics/1404_import/`.

Status: no in-game confirmation is recorded for the parts marked "untested".

## GUIDs

| GUID | What | File |
|---|---|---|
| 1404008100 | Bedouin Camp (template Hacienda) | `A/buildings/assets_orient_bedouin_camp.xml` |
| 1404008101 | Bedouin Nomad Quarters, the module (`ResidenceBuilding7_Colony`, asset name `residence_orient_bedouin_tent`) | same |
| 1404008102 | radius product (abstract, `TextOverride` 1404008100) | `A/products/public_services/assets_orient_bedouin_camp_product.xml` |
| 1404008103-106 | decree 5 (container, fluff, buff, info) | `A/items/decrees/assets_orient_bedouin_camp_decree5.xml` |
| 1404008107 | creative "Ornamental Bedouin Camp" (`OrnamentalBuildingRuin`) | with the camp |
| 1404008108 | build-menu folder: camp + quarters | `A/construction_categories/subcategories/assets_orient_haciendas.xml` |
| 1404008109 | the same kind of folder for the Research Outpost 1404001115 + 1404001113 | same |
| 1404008110-143 | decrees 1-4: 81N0 container, 81N1 fluff, 81N2 buff, 81N3 info text (N = decree number) | `A/items/decrees/assets_orient_bedouin_camp_decree1..4.xml` |

## Camp asset

- Cost 10,000 coins, 50 palm planks (1400201040), 40 rammed earth (1404009000); upkeep 100 coins.
- `BuildingUnique` = UniqueType `Hacienda`, scope `Area`, like vanilla and like the mod's Research Outpost. So **only one of
  camp and Research Outpost fits on an island**. Keeping this shared limit was a deliberate choice. Other UniqueType values
  may be looked up by the engine (visitor harbour, oil harbour, ...), so a change needs an in-game test.
- `Hacienda/AdditionalRadiusThresholds`: +10 radius at 200/400/600/800/1000/1200 residents. Module limit 999.
- Two model variations. Switching them needs `<Building><AllowChangeVariation>1`: the Hacienda template lacks it (vanilla
  sets it only on ornament, residence, dockland and palace-type templates).

## Quarters (module 8101)

- Named "Bedouin Nomad Quarters" after vanilla's "<building> <population> Quarters" pattern (Hacienda Jornalero Quarters,
  this mod's Palace Envoy Quarters), in all 13 text files, following each language's palace phrasing.
- 3x3, Nomads 1404000010, `ResidentMax` 30 (20 until 2026-12-29), five tent variations.
- **No `IsHaciendaDependent`.** Vanilla 24792 has it (the Research Outpost residence 1404001113 does not). It was removed
  because its "outside area of influence" warning shows the vanilla hacienda icon. The radius need 1404008102 ties the tents
  to a camp instead. Untested.
- Icon `data/graphics/icons/ornaments/bedouin_tent.png` (PNG only), rendered with `.misc_data/tools/ornament_icons/icon.js`
  from `bedouin_tent01`, rotY -90 like the tent ornament. `render_all.js` only scans `buildings/ornaments/`, so re-render this
  icon with `icon.js` by hand.
- Also listed in item/feedback targets: pools 1404000022 and 1404000852, 5 Nomad town hall / guildhouse items,
  feedback groups 142785 and 2001013, effect pool 190762, item search 26026. A new Nomad residence needs all of these.

## Needs: how a hacienda module gets its own needs

Vanilla mechanism: inside the population's `PopulationInputs` a `RequiredBuildings` list limits an entry to those residences.
File `A/population_levels/assets_nomads.xml`.

- Marketplace, dates, juice and rugs were limited to the regular residence 1404000016 when the camp was made.
- The quarters instead get:

| Need | Value | `MinPopulationAmount` |
|---|---|---|
| camp radius 1404008102 | SupplyWeight 5 | - |
| hummus 1404005087 | SupplyWeight 9, Amount 0.000078125, MoneyValue 50 | 300 Envoys |
| spiced tea 1400201044 | SupplyWeight 13, Amount 0.00012, MoneyValue 40 | 1000 Envoys |
| roasted chickpeas 1400201065 (instead of rugs; candied dates were tried first) | HappinessValue 12, MoneyValue 35 | 300 Envoys |

- The population thresholds match the unlock of those chains (hummus and roasted chickpeas 2.1, spiced tea 2.3).
- Supply sum: 5 + 9 + 13 + mosque 3 = 30 = `ResidentMax`. Keep that sum when you change a weight.
- **Design:** the quarters trade the easy, land-hungry Nomad chains for difficult ones and pay back in inhabitants, workforce and
  income. So the goods carry 22 of the 30 residents; camp and mosque alone give 8, fewer than a full Nomad house (10).
  Numbers: `orient-need-balance.md`, "Bedouin quarters against Nomad houses".

## Decrees

| # | Name | Effect |
|---|---|---|
| 1 | Camel Breeding | camel farm 1404000303 +25 % productivity |
| 2 | Oasis Gardens | date plantation 1404000159 and pomegranate farm 1404000300 +25 % |
| 3 | Desert Hospitality | +10 happiness for 1404000016 and 1404008101 |
| 4 | Bonds of the Tribe | +10 % workforce, quarters 1404008101 only |
| 5 | Desert Frugality | -25 % hummus, spiced tea and roasted chickpeas for 1404008101 |

Decree 4 was +15 % for all Nomads until 2026-12-21. Testers reported it was the only pick worth taking, so it was cut to
+10 % for the quarters; the info text 1404008143 says "of Bedouins" in all 13 languages. Untested in game.

## Unlocks and menus

- Trigger 1404000818 (stage 2.0, first Envoy) and creative trigger 1404000791 unlock camp, quarters and the radius product.
- Trap: the radius product 1404008102 was `<Locked/>` and never unlocked at first, so the need could not work. **Unlock the
  radius product with the building.**
- Trap: the hummus and roasted chickpeas pools (now on 2.1) and spiced tea (2.3) were once unlocked only through export triggers that also need
  1500 Artisans / 400 Shepherds / 1000 Elders. A need's goods must unlock on the stage where the need appears.
- The folder 1404008108 is last in the Nomads tier menu 1404000014 and sits in the City tab 1404000616 (before 1404001249).
  Folder modules use `IgnoreUnlockStateForCategoryVisibility` so they do not open the folder on their own, as in vanilla 7281.
- The camp was hidden for v0.6.1 (commit 805ec41c) and re-added afterwards.

## Creative copy (1404008107)

Built like the Ornamental Lighthouse 1404007003: both camp cfgs as variations, emblem icon, no `VariationIcons` (the camp's
model render was deleted in commit a3ab10c3), camp ambience sound 282235 and the logo mesh kept, `Murmur` None. In creative
menu 1404000614 after 1404007003, in trigger 1404000791, texts in 13 languages. Untested.

## Models and textures

- Variation 0: the 1404 "Oriental encampment", `I/buildings/military/south/small_oriental_military_camp/s_small_military_camp.cfg`
  (4x4; its atlas matches the 1404 icon). The 1404 model called `encampment03` is an empty placeholder: do not use it.
- Variation 1: `I/buildings/military/south/assassines_hideout/s_assassines_hideout.cfg` (4x4, same meshes, other textures).
  Its reference to a missing `s_assassines_hideout_metal.png` was pointed at `s_small_military_camp_metal.png`.
- The tents' fabric is in the `clfake` mesh. Flagpoles and banners are FILE children. Both cfgs lost their 4 corner
  `n_flagpole04` children; the hideout keeps the small `n_flag03_var01` on a tent.
- 16 defensive spikes (3-triangle pieces, UV about 0.42-0.48 / 0.20-0.38) were cut from `s_small_military_camp_lod0.rdm`
  (612 -> 564 triangles, with the `.misc_data/tools/rdm_compact` rebuild plus a list of triangles to drop). Both folders hold
  the identical mesh, and only the camp uses these cfgs. Untested.
- The menu icon is the emblem `data/graphics/icons/public_services/icon_orient_bedouin_camp_emblem.png`
  (`.misc_data/tools/monument_icon/bedouin_camp.js`). An earlier icon was a render of the cfg with `<Files>` stripped.

### Dark tent reskin

Design: traditional Bedouin colours (deep black, earthy brown, dark grey). **The ornamental tents 1404000379
(`A/buildings/ornaments/assets_tent.xml`) must keep their look**, so the module uses its own copies `G/bedouin_tent01` to
`G/bedouin_tent05`: cfg and ifo copied, only the diffuse references local, rdm/norm/metal still on the originals.

- tent01 black (blue/red curtain kept as an accent), tent02 brown, tent03 dark grey, tent04 black, tent05 brown.
- The camp's own diffuse files were replaced in place: `small_military_camp` atlas black (in both folders),
  `s_assassines_hideout_diff` brown. This also changes the creative copy 1404008107.
- Method: fabric = the texels under the CLOTH meshes (plus pale canvas in the MODEL mesh for tent03/04). Recolour in Lab:
  L = tone + 0.42..0.45 x (L - fabric median), keep 15 % of the a/b deviation, cap chroma.
- CLOTH rdms have a 60-byte vertex: P3f N3f G3f B3f T2f + 4 bytes. Untested in game.
