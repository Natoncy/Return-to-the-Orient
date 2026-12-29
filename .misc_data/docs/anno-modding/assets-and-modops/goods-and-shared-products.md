# Goods: vanilla goods, shared product mods, main factories

How to add or reuse goods so that they work in a region they were not made for and together with other mods.

## Reuse vanilla goods

- Convention: never create a good vanilla already has (example: Corn 120034 for maize). Check the vanilla Product list by
  name in English AND German: German catches synonyms (Mais = maize = corn). A build script can refuse own goods whose name
  equals a vanilla good's.
- Easily overlooked neighbours: Soap 1010203, Work Clothes 1010237, Cigars 1010259, Jewellery 1010250, Mail 535 / 536 /
  2524, Atole 25131 (corn porridge, Seeds of Change scenario good). An own good next to one of them needs a real difference.
- Vanilla "Water" 917 is abstract (FakeProductWater): it cannot be stored, so a drinking water good must be an own one.
- Internal names mislead: Coconut Oil 133095 is "Coconut Butter", Lobster 118728 is "Seafood", Calamari 5380 is "squid".
- Wood 120008 and Timber 1010196 are different goods.

### DLC locks

Check `Locked/DLCDependency` of every vanilla good before using it:

| Good | GUID | Locked behind |
|---|---|---|
| Calamari | 5380 | New World Rising (24963) |
| Lobster | 118728 | Land of Lions (410071) |
| Paper | 117702 | Land of Lions (410071) |
| Atole | 25131 | Seeds of Change (24961) |
| Coconut Oil | 133095 | not locked itself |

A locked good in a chain needs the DLC as dependency or an own good in its place. Using only the icon is free.

### Making a vanilla good in another region

- Add `;Region` to `Product/AssociatedRegion` and, if it is produced there, an Item with the RegionType to
  `ProductionRegions`. Give both ModOps a condition so that another mod's identical patch is not doubled.
- A building that makes a vanilla good must have `IsMainFactory` 0: vanilla has exactly one main factory per good, and
  Qurila's cross-region copies use 0 as well. With the
  donor's 1 the producers showed as empty nodes in their chains with an empty build-warning tooltip (infotip 25000020:
  unlocked, but WrongRegion or IsDuplicate). The fix is a best guess from data, not confirmed in game.

## Shared product mods

A good that other mods may use lives in a nested mod of its own (the pattern of Return to the Orient's
`Natoncy_sharedproduct_*`, for example agates):

- Product with region `Meta` and empty `ProductionRegions`, no storage list entry, no docklands.
- A conditional fake main factory (anchor 1010295), only added while no mod has a main factory for the good.
- A description Text (anchor 118750), text files for every language, the icon in the shared mod.
- `modinfo.json` with category "Shared"; a group mod that depends on all of them; the main mod depends on the group and
  lists all ModIDs in `LoadAfterIds`.
- Folder, ModID, ModName and asset Name use the full English name of the good (`agates`), not an internal key.
- Bump the version on every change. A script can keep a hash per good and bump the patch version when it changes.

What stays in the using mod, each with a condition: its region, the warehouse list 120055, the marketplace list 120057
(Arctic 120059), the region's product filter lists, and `IsMainFactory` 0 on the shared mod's fake when an own building
is the main factory. Two main factories for one good break the tooltips of its producers.

### The placeholder main factory and the warehouse list

- The placeholder's condition (`!//FactoryBase[...]/IsMainFactory`) adds it only if no main factory exists yet. So loading
  your main mod after or before such submods changes whether the placeholder appears. An asset that never writes
  `IsMainFactory` 1 is not seen by the condition.
- A shared good that adds itself to `StandardProductStorageList` 120055 shows up in the warehouses of every mod that ships
  it, even in mods that never produce it. Let the producing mod add the entry.
- A check worth running: each good has one definition, one main factory, one warehouse entry.
- Mods whose goods use AssociatedRegion `Meta` as a neutral placeholder count as goods of that region if a session is ever
  based on Meta.

### Using other authors' shared goods and farms

- Bundle the folder unchanged; never edit it. A newer copy from another mod wins through the version.
- Read the GUID, name, icon and dummies from the bundle instead of copying values.
- Known ones: Games (ModID `shared_goods_games`, good 1742100185, always-on dummy factory 1742101086) by Hier0nimus; Hemp
  (ModID `hemp-jakob`, good 1440224, fake 1500301134) and OW Hemp (ModID `ow-hemp-jakob`, farm 1500010124, field 1500010125,
  fertility 1500011340, needs `hemp-jakob`) by Jakob. The hemp fake's condition checks for its own GUID as product, so it
  is always added: set its `IsMainFactory` to 0. OW Hemp exists in several versions (1.0.5 is bundled in another released
  mod, 1.0.7 is newer).
- To farm such a good with an own building and workforce, reuse their field module, fertility and model and keep the own
  building. A buff that replaces the workforce is no alternative: `ActionBuff` cannot be limited to one session.

## Where the good must be listed

Which product lists a good belongs in, and what is missing from the UI without them: [product-lists.md](product-lists.md).
