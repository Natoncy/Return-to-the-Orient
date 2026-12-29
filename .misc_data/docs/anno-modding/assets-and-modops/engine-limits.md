# Engine limits and enums

What asset XML can and cannot do in Anno 1800: ships, sockets, buffs, permits, once-per-island limits, radius blocking and text sources. True for any mod. Checked against the vanilla assets, templates and datasets and the strings in `Anno1800.exe` (October 2026).

## Ships and items

- **No item effect adds ship cargo slots or tonnage.** Only `SocketCountUpgrade` exists in `ItemContainerUpgrade` (`AdditionalSlotAmount` = item sockets of Town Halls and similar). The closest cargo effects are `IgnoreWeightFactorUpgrade` (a full hold does not slow the ship) and `LoadingSpeedUpgrade`.
- Ship items (ShipSpecialist, VehicleItem, ActiveItem, ItemSpecialAction) have no `ItemEffect` property. Many take their allocation from the template (ShipSpecialist -> Ship), not from the asset.
- Active items keep their effect in `ItemAction/ActiveBuff`.
- Target pools: 191454 all ships, 193982 all tradeships NEW, 191458 all warships, 4146 all AirShips, 102492 all airships (used by the scenarios).

## Sockets and buffs: what reaches how far

- A building socket's `SocketScope` can only be `Radius` or `ModuleOwner` in practice. The exe enum is StreetDistance / Radius / ModuleOwner / Local. **A socketed item cannot reach a whole session from a building.**
- Item **sets** go up to `BuffScope Session`. Example: museum set "pirates" 191128 -> VehicleBuff 191146 on all warships.
- Player-wide buffs come from the trigger action `ActionBuff` (`AddBuff` 1; removal = `AddBuff` 0 or omitted).
- `ItemSocketSet` has only the fields SetBuff, BuffScope, RegionSetBuff and ReapplySetEffect. There is no threshold for partial sets.
- No vanilla building item buffs vehicles.
- There is no generic way to mirror "any socketed item". ModOp `Content` is absolute only, so one XPath ModOp cannot write a matched asset's own GUID. Set, buff and trigger assets per item cannot be made at load time; other mods' items need their own generated assets.

## Templates and properties

- No vanilla asset carries a property that its template lacks (0 of 95,288). Do not rely on that working. Add the property to a template instead.
- **Mod templates work:** `templates.xml` with `ModOp Template="X" Type="addNextSibling"` and a full copy of the template plus the extra property. The game loads them. Adding a property to an existing template through `Type="add" Path="/Properties"` is used too.
- One exception seen in game: `ItemContainer` on a `Slot` asset works although the template does not list it. It is also the main suspect for a crash, see "Radius overlap" below.
- Trigger variables (`ActionModifyVariable`) only feed chances and timers, not conditions.
- `UpgradeList` holds only buffs. A building's GUID changes through `Monument/UpgradeTarget` or the trigger action `ActionSetObjectGUID`.

## Build permits

- Only templates with the `BuildPermit` property use permits: BuildPermitBuilding, BuildPermitModules, TradeShipPermit, ReplenishPermit and the `*_BuildPermit` variants of factory, farm, free-area building, landing stage and residence. No Monument or HarborOffice template has it.
- Triggers grant permits with `ActionAddResource`, `Resource` = the GUID of the permit building. Vanilla examples: aquafarm 24658, scholar residence 114445, World's Fair modules.
- `BuildPermitGroup` is a pool shared by several GUIDs (regional variants of the High-Tech pier).
- A permit covers a global or per-region maximum, not a limit per island.

## Text sources and counting

- **DataSources in texts have no arithmetic** and no if/else. Only `[Selection Object ...]`, `[AssetData(X) Text|Icon|Int]` and similar lookups.
- `BuildingsWithGameLogicCount(GUID)` counts one GUID (the exe function takes one int). A `ConditionThreshold` therefore cannot add up the stages of a monument. Vanilla never uses `ConditionThreshold`.
- An area-specific lock/unlock pair of threshold triggers that register each other **loops endlessly** as soon as both states exist on different islands.

## Once per island: `BuildingUnique`

Set in the asset (the template needs the `BuildingUnique` property):

```xml
<BuildingUnique>
    <Uniques>
        <Item><UniqueType>Mod16</UniqueType><UniqueScope>Area</UniqueScope></Item>
    </Uniques>
</BuildingUnique>
```

- `UniqueType` is a **fixed enum**: VisitorHarbor, Monument01, Headquarter, CoalHarbor, OilHarbor, WorkforceConnector, Palace, PalaceMinistry, ResearchCenter, Dockland, TourismMonument, HighLifeMonument, Hacienda, AirshipPlatform, PostModule, the two airship platform modules, and Mod1-Mod20.
  - In the extracted datasets the entry with id 54, between Mod9 and Mod11, is also named `Mod12`. So `Mod12` appears twice and `Mod10` not at all. Avoid both.
- `UniqueScope`: None, Area (island), Session, Game (vanilla uses Game for its Palace).
- **The Mod enums are a pool of 20 shared by all mods.** Serp asks modders to keep them for "once per session" cases. So:
  - Reuse an enum you already hold when the two buildings can never stand on the same island (scope Area, `AssociatedRegions` that do not overlap).
  - Vanilla types that only occur in the Old World, such as TourismMonument or CoalHarbor, are free to reuse in a mod region.
- Enums seen in other mods: Mod3 = Taludas' trading company, Mod9 = Palace of Enbesa, Mod16 = Return to the Orient.

Enum-free alternatives published by Serp (his `CodeSnippets.md`, "Limit a building to once per Island"):

| Variant | How | Problem |
|---|---|---|
| New code | Lock/unlock trigger pair on `ConditionThreshold [AreaManager ... BuildingsWithGameLogicCount]` | The author marks it **multiplayer incompatible** (it follows the island the local player looks at). It also looped when a building's stages had different GUIDs |
| Old code | A hidden product as build cost, one per island, credited by an `A7_QuestDummyQuest` in an always-true QuestPool | Needs `shared_ObjectDummies_serp`. lion053's sulfur submod uses the same pattern |

## Radius overlap: `SocketScopeRadiusOverlapCategory`

`ItemContainer` with `SocketScope` Radius and an overlap category forbids placing or moving an object whose radius overlaps the radius of another object of the **same category**. The radius is drawn in game.

- The rule is **symmetric**. There is no one-way option: the property is one enum (dataset 1907), and no other `ItemContainer` field changes it.
- Values: None, Guildhouse, Townhall, HarborOffice, Postbox, PassengerKiosk, Mod1-Mod20 (with the same `Mod12` / missing `Mod10` naming).
- For "A is blocked by B, but B is not blocked by B": give B a radius smaller than half its minimum spacing, and let A's radius do the work.
- Whether the distance is measured centre to centre or by footprint is not verified.
- It works on a `Slot` asset too (confirmed in game), but do not use it there. Generating a **new** session crashed twice with it, after `Session finalization finished` and before `Finished creating new session`. That is the step where slots are spawned. Loading old saves worked. Vanilla never gives a Slot an `ItemContainer` (0 of 23). The cause was suspected, not proven.
- The crash left no dump and no Windows event. The game log shows the phase; compare it with an older run that did generate a new session.
