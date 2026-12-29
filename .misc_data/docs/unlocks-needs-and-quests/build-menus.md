# Build menus of the Orient

How the construction menu is built, what gets a preview, how entries are ordered, and how the ornament tab and creative menu work.

Files: `construction_categories/` below `data/config/export/main/asset/assets_includes/`. The region menu itself is a merge into vanilla
25000035 (`RegionMenu/Mod3`) in `construction_categories/assets__index.xml`. Being in a menu is not enough to be buildable: see
`unlock-triggers-and-reset.md`. How vanilla menus behave: `vanilla-unlocks-and-menus.md`.

## Production entries are chains, not factories

- `BuildingList` items for goods are `ProductionChain` GUIDs, for example 1404000158 (mosaic chain). The Mosaic Workshop 1404000157 and the Clay
  Pit 1404001285 are in no ConstructionCategory at all: the player reaches them by opening the chain.
- So when a factory is missing from the menu, look in `production_chains/` first, not in `construction_categories/`.
- Farms without inputs (Date Plantation 1404000159, Camel Farm 1404000303, Pomegranate Farm 1404000300) are listed directly.
- To surface a new production building: write a `ProductionChain` in `production_chains/`, put its GUID in both the `by_tier` and the `by_type`
  menu file, and unlock the chain through an AssetPool.
- A chain may name buildings of other regions, for example 1010560 Quartz Sand Mine, purely to show where goods come from. They stay
  unbuildable in the Orient unless `assets_associated_regions.xml` adds `Mod3` to them.
- Use `<TextOverride>` to a vanilla chain or product to inherit its name in every language, as `assets_orient_oil_chain.xml` does.

## Current layout

| Tab | GUID | File |
|---|---|---|
| Nomads / Envoys / Export / Scholars | 1404000014 / 0015 / 0884 / 1404001114 | `by_tier/` |
| Materials / City / Needs / Harbour / Culture | 1404000619 / 0616 / 0620 / 0618 / 0617 | `by_type/` |
| Harbour 1 / Harbour 2 | 1404000215 / 1404000615 | `subcategories/` |
| Market stalls, airship platform, trading company | 1404000372, 1404001249, 1404003204 | `subcategories/` |
| Bedouin Camp, Research Outpost, Sultan's Palace | 1404008108, 1404008109, 1404004216 | `subcategories/` |
| Ornament groups, creative menu | 1404004860-863, 866, 1404000614 | `subcategories/`, creative file |

- Culture holds the lighthouse 1404004800, the Grand Mosque 1404000323 and the Research Outpost and Sultan's Palace folders. Market stalls are
  Mall buildings and stay in the normal menu.
- Turbans (chain 1404000299) are in no Envoy tab: no regular Envoy needs them. The Scholars tab has its copy 1404001140.
- The acid and silver smelter chains were taken out of the menus and no longer exist as own chains. Both buildings are reached through the
  chains that use them (flotation concentrate 1404000887; sabers, hookahs, chandeliers).
- 1404005050 is the Oud chain (New Horizons only). Without New Horizons it is a missing GUID in the Export and Needs tabs.
- The Nomads tab also contains three chains named "AI only" or used for AI settling (1404004104 river noria, 1404004108, 1404004116).

## Orient preview (unhide) rules

Project convention, in force since 2026-12-06. It replaced a stricter rule ("nothing inside a subfolder is unhidden"). Untested in game.

1. Every building and chain gets an unhide exactly **one unlock trigger before** it unlocks.
2. Exception: whatever unlocks **first** in a tier tab or in a subfolder gets no preview, because a tab or subfolder must never show with
   only locked entries. Examples: Fast Street 1404005165 (Envoys tab), Research Outpost (Scholars tab), Export tab and its first chains.
3. A building in a subfolder may be previewed when it is not the first one there. Monster Gun 1404004115 is previewed at 2.3 and the shipyard 1404009700 at 2.5,
   behind the Pier (2.1) in Harbour 2.
4. By-type tabs and ornament tabs do not count for this and get no extra or removed previews. So Pearl Diver, Oil Harbour I and Oil Storage, which are
   direct entries only in the Harbour type tab, have no preview.
5. Depot and Harbour Office are previewed at 1.1: Harbour 1 is already open, because the vanilla Quay 101339 unlocks through New World progress.
6. The Sultan's Palace folder is not previewed, because vanilla does not preview its Palace and Hacienda sets.
7. A conditional unlock trigger gets an unhide twin with the same sub-triggers one stage earlier: 1404001690-1404001697.

Interpretation, not confirmed by the project owners: the order is 1.0 ... 2.8, then Skyscraper 1.1 / 1.2 / 2.1 / 2.2, and 3.0 has no "previous" trigger.

Why the stricter rule existed: previews of the Pocket Watches stall and the airship buildings showed a broken subfolder button in game. The mod then
unhid the folders 1404000215 / 0615 / 0372 directly, and locked folders 1404001249 / 1404003204 through pools, which vanilla never does. That may be the real cause.
**Never unhide a folder asset**, and test in game when changing previews inside subfolders.

- When a pool mixes subfolder entries with other content, the unhide list is written out member by member without the folder and its first entries
  (sabers 765, oil 871, marzipan 781, rose water 786, coffee 767, chandeliers 766, lokum 5022). When you add a member to such a pool, add it to the unhide lists too.
- The Old World trading company docks (pool 1999005649) are not previewed either.
- The unlock side still uses the whole pool, so pending triggers in old saves unlock the same things.

## Orient ordering rules

- **Tier tabs**: plain unlock order. The skyscraper stages sit between 2.8 and 3.0.
- **Type tabs**: function blocks, sorted by unlock inside each block, like vanilla.
  - City: streets, houses and warehouse, services, then Fire, Police, Hospital in that fixed order, then Trade Union, Harbour Office, Town Hall, then hacienda and airship.
  - Needs: tier chains, then export chains, then the Scholar block last (Oud, which is NH-only, stands at the very end).
  - Harbour: quay, depot, office, crane, pier, shipyard, trading company, oil storage, oil harbour, oil chain, pearl diver, defences.
- Every tier entry also exists in a type tab, tier copies included. The oil pieces are listed separately and also inside the oil chain.
- **Tier copies in the Scholars tab**: 1404004878 hummus, 4879 pomegranate juice (farm, canal, noria, like the bath house chain), 4880 spiced tea, 4881 hookahs, 4882 chandeliers,
  1404001139 kaftans, 1140 turbans, 1142 seafood stew, 1143 rugs, 1138 leather shoes. They stop the tab from opening with an earlier tier.
- The New World Quay 101339 also gets an Orient 1.2 unlock.

Audit method: walk the region menu of the merged assets, resolve each entry's unlock and unhide triggers with pools expanded, and flag forbidden, missing or
early previews per tier tab and subfolder. Entries from other regions inside chains show "only vanilla unlock", which is expected.

## Ornament tab

The Orient uses New Horizons' system: a separate ornament mode (`RegionMenu/Mod3/OrnamentsMode`) with themed groups, instead of one ornament group in the normal
menu (the Arctic and Enbesa way). `OrnamentsSource` and `OrnamentsCategory` list the same groups. Vanilla uses Source = by origin and Category = by type.
Not confirmed in game by the notes.

| Group | GUID | Name text | Content |
|---|---|---|---|
| Park | 1404004860 | 500067 | Palm Trees copy, two palms, bush, grass |
| Countryside | 1404004866 | 11643 | tent, small ruin, silo, storage tower, large ruin, obelisk |
| City | 1404004861 | 500068 | palm, canopies, statue, jugglers' camp, fountains |
| Paving | 1404004862 | 114435 | places 01-04, prayer ground |
| Fences & archways | 1404004863 | 501491 | walls, junction, fence, watchtower, city wall set, harbour tower 1404004801 |
| Creative | 1404000614 | 10140 | see below |

- A new ornament goes into the fitting group plus its unlock trigger and creative, never into 1404000793 or Culture.
- 1404000793 has an empty list and is in no menu. It is kept for its text "Oriental Ornaments", which the creative copies use as BuildingCategoryName
  and partly as ConstructionMenuText. Do not delete it.
- Group names are vanilla TextOverrides, so they need no translation. 12712 would fit Paving but is untranslated. Vanilla has no standalone "Desert" text.
- Unlocking the group categories in triggers is redundant, but it matches the existing pattern.
- Storage tower 1404004248 (`buildings/ornaments/assets_storage_tower.xml`) has two 2x3 variations, red dome and green dome. Both use the same footprint `.ifo`, MODEL scale 1 and ADJUST_TO_TERRAIN_HEIGHT 1, so they sit identically.
- The former Development group 1404004865 and Harbour ornament group 1404004864 are deleted; both GUIDs are free. The finished monuments are reachable only by building them.

## Creative menu 1404000614

`construction_categories/assets_orient_construction_menu_creative.xml`, first made as a copy of Enbesa's creative category 10245.

- Vanilla creative groups are shared by all regions. Each item lists the regions it is meant for, and the menu apparently shows each session only its own items
  (inferred from vanilla, not verified). So an Orient-only item can go straight into a shared group with `AssociatedRegions` Mod3.
- **Missing `;Mod3` means unbuildable in the Orient.** `assets_associated_regions.xml` adds it to many vanilla creative items. The Grain Field 13914 lacked it once.
- **Creative ornaments must be full Template assets, never BaseAssetGUID clones.** Clones did not show up in game, even in new games, although the save had them unlocked
  and the menus listed them. Vanilla's creative menus contain 314 creative items and no clone. Copy the complete vanilla asset and change only the intended fields, then compare
  copy and original field by field. (That the full copies fix it is not confirmed in game.)
- An entry that unlocks in normal play (Envoy house 1404000017) carries the ignore flag, so it does not open the creative menu.

**Oriental Ornaments copies** (`buildings/ornaments/assets_orient_creative_ornaments.xml`)
- 65 full copies, GUIDs 1404004510-1404004574, one for each vanilla creative ornament with BuildingCategoryName 15315 "Enbesa Ornaments". Category is 1404000793, region Mod3, TextOverride to the text
  the original shows.
- 1404004220 lists only the Docklands copies. The New World originals no longer get Mod3, and the extra unlock of 132525 was dropped.
- The Docklands copies also use the New World quay: 22441/22472 were mapped to 132528/132529.
- Groups: Palace 1404004501 (vanilla 12779), Hacienda 4502 (14588), Beach 4503 (14652), Bright Harvest 4504 (14792), Docklands 1404004220 (14234), ruins copy 1404004574 (10283).
- One pool per DLC of the original: 1404004500 (Beach + ruins, no optional DLC), 4505 Palace, 4506 Hacienda (Seeds of Change), 4507 Bright Harvest, 4508 Docklands. Only 4500 and group 4503 are unlocked by
  1404000791, the rest by the creative DLC twins. New creative content from an optional DLC goes into that DLC's twin.

**Field ornaments** (`buildings/ornaments/assets_orient_creative_fields.xml`, not tested in game)
- 1404004221 date, 4222 almond, 4223 silk, 4224 rose, 4225 pomegranate, 4226 pistachio: full copies of 13934 (ornamental Sugar Cane Field, fence plate 101058), in the shared group 13977 Fields.
- 1404004227 camel: copy of 13992 (Goat Module, plate 117680), because the camel field models are a goat-pen copy. It is in 13975 Pastures.
- Each has a TextOverride to its field module, its farm's icon, the module's own field `.cfg` files (from `farmfields/assets_*_field.xml`) and `<Mesh/>`.
- Regions are `Moderate;Colony01;Africa;Mod3`: groups 13977 and 13975 are listed by exactly those four creative menus (10140, 10166, 10245, 1404000614). The Arctic has none.

The menu also has vanilla groups (10284, 13011, 13911, 13975, 13977) and the mod's creative versions of the Grand Mosque 1404004400, lighthouse 1404007003, Bedouin Camp 1404008107, palace group 1404004246 and museum
modules 1404004720.
