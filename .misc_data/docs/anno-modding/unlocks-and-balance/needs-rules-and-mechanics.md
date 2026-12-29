# Needs: design rules and engine mechanics

Design rules for population needs in any Anno 1800 mod region, and how the engine gates needs, skyscraper goods and Lifestyle goods.
Numbers are in [need-balance-formulas.md](need-balance-formulas.md).

## Design rules

Conventions for all mod regions of this team. Reason: vanilla's needs work this way, the mods should feel like vanilla, and they should stay playable without DLCs.
**Walk a need list through every rule before proposing it**: order it by unlock number and read the types in a row.

- First unlocks are single buildings or very simple chains. Chains grow with the unlock requirement.
- Basic = staples and basic public services. Happiness = nice to have.
- Public services usually have no input goods. They count as basic or happiness needs, not as a third kind.
- Needs fit the region, and the tier in theme and complexity (simple goods for the first tiers).
- Spread the types (public service, food, drink, clothes, others): not several of one type unlocked in a row, and spread across tiers.
- The first basic need is always a Marketplace or its local variant. The first happiness need is always a drink, usually alcoholic.
- Always at least as many basic as happiness needs.
- In a region's **first** tier the first unlocks are 2 basic needs, then a happiness need. Later tiers are free in how they start. In every tier basic and happiness unlock roughly alternately.
- A product is exactly one of: raw resource (farm, mine, coast, no input), intermediate good (never a need), final good (a need, never an input). Rare exceptions.
- Products from other regions are allowed, but make a chain harder.
- Using a DLC's product makes that DLC required in `modinfo.json`. Avoid it unless the DLC is already a dependency. Use as few DLCs as possible, and a required one should bring 2-3 products or more.
- The marketplace variant, the drink and the goods come from the region's own theme.

## Checks and constraints for a new tier

- Basic needs: the SupplyWeights must sum up to the residence's ResidentMax. Happiness needs: the HappinessValues of a tier sum up to about 20 (the Arctic differs, it uses heat). Vanilla numbers: [need-balance-formulas.md](need-balance-formulas.md).
- `MoodText` must be a short label like "Happy Farmer", not a sentence (seen in game).
- Players expect goods to appear as `ProductionChain` entries in the menu, like vanilla.
- Worth asserting in a build script: no need is used as an input; every need and every input is produced; every building is in exactly one stage; a stage belongs to one tier; a building only costs its tier's materials.
- If a tier's houses are built with a material that this tier makes itself, the first houses need another source: a trader that sells it from the start, or a money-only producer that unlocks with the first stage.
- A material needed for the upgrade to tier 2 must be producible by tier 1.
- Upgrade tiers: a second tier with double the residents per house keeps the first tier's needs from the first resident, and pays and uses twice as much per house.

### Lists with one entry per tier

Wherever a tier gets an entry in a vanilla list, the order must follow the tier order: PopulationLevelList, HappinessConfigs, Highscore, WorkforceMenu, IslandBarScene WorkforceOrder, GoodValueBalancing tiers, commuter harbour WorkforceToRegion, consumer and unlock product lists. How: "A fixed list order without `LoadAfterIds`" in [modops-and-mod-loader.md](../assets-and-modops/modops-and-mod-loader.md).

## How a need is gated

| Field in `PopulationInputs/Item` | Effect |
|---|---|
| `NoWeightPopulationCount` | need appears at this count + 1 of its own population |
| `FullWeightPopulationCount` | need counts fully at this count (convention: the next stage) |
| `AdditionalGlobalUnlockRequirement` (AGU) | one element: one other population + minimum count, combined (AND) with NoWeight. Vanilla example: the Scholars' phonographs |
| `RequiredFloorLevel` N | only in residences of that floor level (N = the residence's FloorStackOwner/FloorCount) |
| `RequiredBuildings` | only in the listed residences. Vanilla never lists more than 1 |
| `IsBonusNeed 1` | Lifestyle need |
| `ExcludePopulationFromMoneyAndConsumptionCalculation` | the residents *this need adds* neither consume nor pay |

- An AGU takes only population levels. It cannot check DLCs or built skyscrapers. Vanilla's own High Life needs have no AGU; they rely on the product's unlock.
- **Assumption, untested:** a need whose product is still locked is hidden. If players see needs they cannot fill, test this first.
- A need's production and the need itself are gated separately. Change the trigger count and the need count together.
- If two residences share one population level (for example a mod residence and a vanilla one), a "replacement" need has two halves: the new good with `RequiredBuildings` = new residence, and `RequiredBuildings` = old residence added to
  the vanilla need. Items that target the old residence, or change the effect of a replaced good, need a mirror as well.

## Skyscraper goods

- Vanilla puts skyscraper-only needs into the same population with `RequiredFloorLevel`. Example: the department store 135108 for Investors has SupplyWeight 1 and floor 1. It is a **basic** need.
- `RequiredBuildings` + `IsBonusNeed` is the wrong tool for it: the goods then appear under Lifestyle instead of basic needs. On vanilla's Investor bonus needs, `RequiredBuildings` only excludes the palace 406.

## Lifestyle (bonus) needs

- A Lifestyle need is an item with `IsBonusNeed 1`. No trigger or pool is involved. Vanilla gives it no NoWeight/FullWeight, so it shows from the tier's first resident once its one AGU holds.
- **Vanilla's gate** is the count at which the good's production unlocks in its home world. Felt: 600 Obreros (colony01 2.2). Soap: 300 Workers (moderate 2.2). Clay Pipes: 300 Elders (Africa 2.1). Penny Farthings: 500 Engineers (4.1).
  DLC goods gate on the DLC population (Artistas 5403, Tourists 601379). Some goods have a gate that is always met (Explorers: bread).
- Every vanilla tier gets one good from its own world's later progression (Jornaleros: Felt, Obreros: Typewriter).
- Reward scale: SupplyWeight 1-7, MoneyValue 0-58. ResearchValue only on the Scholars' needs. The bonus Amount is about 0.3-0.7 of the main consumer's Amount.
- **Popup groups:** the Lifestyle popup sorts goods by the list `//BonusNeeds/BonusNeeds/Item` (`<Category>` text GUID + `<Needs><Item><BonusNeed>`) in the ObjectmenuResidenceScene asset 25000118. It is not on the product and not in
  the executable. A new Lifestyle good needs an entry there. What happens without one was not checked in game.
  - Vanilla groups: 2288 Communication, 2289 Food and Drink, 2290 Health, 2361 Wealth, 4275 Research, 4837 Crafts, 6364 Delight. Icons: `data/ui/2kimages/main/icons/goods_categories/*_dark.png`.
  - New Horizons adds goods and two groups: 1414018246 "Homeland", 1414006643 "Import Goods".

```xml
<ModOp Type="add" GUID="25000118" Path="Values/ObjectmenuResidenceScene/BonusNeeds/BonusNeeds/Item[Category='2289']/Needs">
    <Item><BonusNeed>PRODUCT_GUID</BonusNeed></Item>
</ModOp>
```

## Goods for populations of other regions

- Gate the need by two counts: the consumer's own count (NoWeight + 1) and, by AGU, the count of the producing region's stage at which the good unlocks.
- Give the production only one unlock, in its home region. If the export pool sits only in the creative trigger, the good is unbuildable in normal games.
- If a chain needs a DLC input, the need still shows without that DLC but cannot be met, because an AGU cannot check DLCs.
