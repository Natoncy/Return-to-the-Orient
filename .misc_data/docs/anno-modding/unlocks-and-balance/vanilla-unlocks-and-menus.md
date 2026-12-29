# Vanilla unlock order and build-menu behaviour

What vanilla Anno 1800 does with stages, previews, folders, monuments, incidents, trees and shared creative groups, and how to build the same progression
for an own region or session. Use it as the yardstick for any mod region. Read from vanilla data. Trigger mechanics are in [trigger-engine.md](trigger-engine.md).

## Stage triggers and pools

- Every region uses "intermediate <region> x.y" `Trigger` assets. 1.0 is `ConditionAlwaysTrue`; the others are `ConditionPlayerCounter` with `PopulationByLevel`
  (Context = population level, CounterAmount = N). The x.0 stage of a new tier uses N = 1.

| Region | Triggers |
|---|---|
| Old World (moderate) | 130248-130256 (1.0-2.4), 130216-130233 (3.0-5.4) |
| New World (colony01) | 130236-130246 (1.0-2.4), 130247 (2.4.1); last one in the file: 4801 (2.4.3, AP tower) |
| Arctic | 112644-112651 |
| Enbesa (Africa) | 114331-128215 |

- Each trigger has one `ActionUnlockAsset`: `UnlockAssets` = this stage's asset pools, plus single buildings, residences and item pools; `UnhideAssets` = the
  NEXT stage's pools. Unhidden but not unlocked = shown greyed out in the menu.
- Pools are `AssetPool` assets (`AssetPool/AssetList/Item/Asset`). Example 130056 "asset pool fish" = product + building; 140028 schnapps = chain + goods + all
  chain buildings. They sit about 12 % into `assets.xml`, right after 4801.
- The tooltip of a greyed-out entry takes the population from the entry's unlock trigger (infotip text source
  `ToolOneHelper UnlockRequirements([RefGuid]) AT(i) Icon/Text/Guid/Value`).
- Every Old World entry has a second unlocker: creative-mode copies 11822-11854 (`ConditionIsCreativeMode`, same names) at about 98.7 % of the file, AFTER the
  real ones. If the tooltip takes the first trigger in file order, other unlockers must come later. Which rule the game uses is unconfirmed. The creative copies
  unlock the same pools, so they do not settle it.

## Building the same for an own region or session

- One `AssetPool` per menu entry except residences: entry, chain buildings, fields, goods. Put them next to 130056.
- Name the stage triggers like vanilla ("intermediate <tier> 1.1 - 50 <tier>") and insert them right after 130248, so that they are the first unlockers in the
  file. Insert every other trigger that also unlocks menu entries after 4801.
- List a stage's entries directly AND through their pools. If only a later trigger names the entry directly, the preview tooltip may show that trigger's
  condition instead of the population (suspected, not settled).
- A line of stages may fork (tier A leads to both its upgrade and another tier). Then a stage must be able to name which stages it previews instead of always the
  next one in the list.
- If menu entries must exist only in one session, use two triggers per stage:
  - a menu trigger with a session sub-condition: entries, pools, previews of the next stage
  - a state trigger without session condition: goods, chain buildings, warehouse upgrades, tier and workforce; never a menu entry
- A stage that unlocks through a story quest needs a fallback trigger (population), otherwise the content is unreachable where the quest cannot run, for example
  in multiplayer when the quest is in the single-player story pool.
- Creative mode needs its own trigger that unlocks everything.

## Population thresholds

| Population | Steps |
|---|---|
| Jornaleros | 50 / 100 / 200 / 300 |
| Obreros | 1 / 300 / 600 / 1000 / 1500 |
| Elders | 1 / 300 / 600 / 1000 |
| Investors | 1 / 750 / 1750 / 3000 / 5000 |
| Scholars | up to 4000 / 7000 |
| Artistas | up to 4000 / 6000 |

- The New World also has side triggers for Flak, Flame Tower, AP tower, Hacienda, fertiliser and airships.
- High Life: skyscraper level 1 is shown at 3000 Investors and unlocked at 5000. Goods for a skyscraper level unlock at 1 and 15 built houses of that level
  (`ObjectBuilt`, trigger 136120 and its neighbours).
- Stage of common New World buildings: Trade Union 1.1; Quay, Depot, Harbourmaster 1.2; Fire Station, Repair Crane, Mounted Guns, Flak 1.3; Police, ornaments, Palm
  Trees 1.4; Paved Street, medium Warehouse and Trading Post, Town Hall, Hacienda, Fertiliser Silo 2.0; Pier, Cannon Tower, Flame Tower 2.1; Hospital, Airship Platform, oil 2.2;
  large Warehouse and Trading Post, Anti-Armour Gun, museum 2.4. Ornaments come in three batches (1.4, 2.1, 2.3).

## Monuments and haciendas

- The Hacienda unlocks at the entry of the middle tier (1 Obrero), the Palace at the entry of the top tier (1 Investor).
- A region's big monument opens one stage per population step, each shown one step earlier: World's Fair at 1/750/1750/3000/5000
  Investors, Arctic monument at 1/100/300/750 Technicians.
- Research Center (300 Elders) and Stadium (6000 Artistas) unlock all stages at once.

## Incidents

Incidents are FeatureUnlocks with `ConditionUnlocked`. In the Old World they start with a building of a certain stage: fire and explosions with the Pub (the Fire
Station's stage), riots with the School (one stage after the Police), illness with the University (one stage after the Hospital). Enbesa and the Arctic key on the institution itself.
Vanilla never keys on a pool GUID.

## How vanilla shows entries and folders

- An entry is unhidden exactly one stage before it unlocks. The last stage of a tier unhides nothing, so x.0 items appear without a
  preview (New World 1.4 = 130240 and 2.4 = 130246 have no UnhideAssets).
- DLC side unlocks come as unhide/unlock trigger pairs: Flak 2047/2048, Post 6614/4317, Flame Tower 1797/1798, AP tower 4800/4801.
- Folders (tabs, subfolders) show as soon as one entry inside is shown or unlocked. Their own `<Locked/>` state does not drive visibility: the template
  default is `DefaultLockedState 0`, and the Nomads and Scholars tabs are never unlocked in normal games.
- `IgnoreUnlockStateForCategoryVisibility` on an entry keeps it from opening its folder. Vanilla uses it for Hacienda and airship modules and for the
  residences inside the locked creative menu 10140. So even a locked folder must flag entries that unlock normally elsewhere.
- All 134 vanilla subfolders carry `<Locked>`. 11 folder assets are in UnhideAssets lists (the park and city ornament folders per tier) and 41 in
  UnlockAssets. Harbour subfolders preview their entries without touching the folder. The Palace set 7431 and Hacienda set 7281 are not previewed.
- "The first item in a folder is never previewed" is **not** a vanilla rule. Medium Harbour (3.0), Large Harbour (4.0) and Palace (5.0) open
  unpreviewed only because they open at x.0. Small Harbour, Big Harbour, Docklands, Airship and Beach do preview their first item.
- A tier tab holds only its own tier's entries. Goods reused by a later tier get a copy of the chain (Artista sewing machines 6623, electricity 7305).

### Order inside tabs

- Tier tabs are in plain unlock order (Enbesa strictly; the New World adds DLC chains, Zoo and Museum at the end).
- Type tabs keep function blocks, sorted by unlock inside each block:
  - City: streets, houses and warehouse, services, then Fire, Police, Hospital (a fixed order), then Trade Union, Harbour Office, Town Hall, then Hacienda, Airship.
  - Needs: tier chains, then side and DLC chains, then the next population's block last.
  - Harbour: quay, depot, crane, pier, then Docklands or oil (Enbesa: storage before harbour), then coastal production (Pearl Farm, Fish Oil), then defences.
- Every tier entry is also in a type tab. Tier folders such as Small Harbour may be inlined there, and tier copies are listed too. Fuel sits in Consumables.

## Ornament tabs

- Old and New World have a separate ornament mode in the region menu; the Arctic and Enbesa use an ornament group inside the normal menu.
- In that mode vanilla uses `OrnamentsSource` = by origin and `OrnamentsCategory` = by type. New Horizons (Mod2) uses five themed groups (Grass Set, Harbor, Asia City, Gravel Set, Paving Set) and
  lists the same groups in both.

## Creative menus

- Creative categories: 10140 Moderate, 10166 New World, 10245 Enbesa. The Arctic has none.
- Vanilla creative groups are shared by all regions: Palace 12779, Hacienda 14588, Bright Harvest 14792, Beach 14652, Docklands 14234, Pastures 13975, Fields 13977. Each item lists the regions it is meant for, and the menu
  apparently shows each session only its own items (inferred, not verified). An item without the region in `AssociatedRegions` is unbuildable there.
- **Creative ornaments must be full Template assets, never BaseAssetGUID clones.** Clones did not show up in game, even in new games, although the save had them unlocked and the menus listed them. Vanilla's creative menus contain
  314 creative items and no clone. (That full copies fix it is not confirmed in game.)

## Plantable trees

- A Tree asset is plantable only in a region whose `Region/Trees` block names it in a LeafTrees or FirTrees slot. Otherwise it is greyed out with an empty build warning. Vanilla: Old World 80174/80175, New World 133885/133886,
  Enbesa 133887/133888, Arctic 133889. The Tree template has DefaultLockedState 0.
- Palm Trees 133886 is Tourist Season content (DLC 410084), and vanilla checks that DLC.
- Plants of the New World park group unlock at 300 Jornaleros (pools 134882, 130195). A later region cannot gate them with its own triggers; use full copies instead.

## Production entries are chains

- Build menus list `ProductionChain` GUIDs for goods, not factory GUIDs. When a factory is missing from a menu, look at the chain that names it.
- A chain may name buildings of other regions, only to show where goods come from.
- A chain has at most root + Tier1 to Tier3. Infrastructure suppliers (oil harbour, rails, power plant, canal and pump) appear in vanilla chains too. Convention
  in this team's mods: optional booster modules are not shown.

## Milestone banners

"AGE OF ..." and "NEW CITY STATUS ..." come from BannerBalancing 142358 (`CityLevelBanners`): a `LockableNotification` for the age (first resident, title text
21535) and a `Notification` for the city status (title text 16981), both with subtitle 265159, plus a banner video. The words must fit after the title in every
language ("ZEITALTER DER", "EDAD DE LA").
