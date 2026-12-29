# Items, recipe buildings and resident buffs

Three areas where correct-looking XML does nothing visible in game. True for any Anno 1800 mod. How Return to the Orient registers a new specialist is in [specialist-items.md](https://github.com/Natoncy/Return-to-the-Orient/blob/develop/.misc_data/docs/assets-and-guids/specialist-items.md).

## New items are locked until something unlocks them

- **Symptom:** a trader shows no items at all, without any warning.
- **Cause:** `properties.xml` gives the `Locked` property the default `DefaultLockedState 1`, and item templates carry an empty `<Locked />`. Traders (`OfferingItems` pools) silently skip locked items. A pool with only locked items is an empty shop. Confirmed in game.
- Vanilla trader items set `<Locked><DefaultLockedState>0</DefaultLockedState></Locked>` themselves (21 of 60 VehicleItems). The others are reward or quest items unlocked elsewhere.
- Way used in Return to the Orient: list the item in an AssetPool that a progression trigger unlocks. It never uses `DefaultLockedState 0`, because unlocks should follow progression.
- A `RewardItemPool` that points straight at items is fine (83 vanilla cases). The pool structure is not the problem.

## A public service with switchable recipes

- `RecipeBuilding` exists only on these templates: `Mall`, `Restaurant`, `TowerRestaurant`, `Multifactory`, `MultiBuffFactory`, `RecipeFarm`, `FreeAreaRecipeBuilding`. `BuffFactory` does **not** have it, so a plain public service cannot open the recipe book.
- **Use `Mall`:** BuffFactory + RecipeBuilding, `ProvidesPublicServiceNeed=1` by default, no bus.
- **Avoid `Restaurant`:** it has `BusActivation` with `ShutDownCompletelyWhenMissingBus=1`, a Tourist Season bus requirement.
- Vanilla department stores (for example 135103) show the pattern: `PublicServiceData` + `ProductionBuffs` (TownhallBuff GUIDs with productivity thresholds) + `RecipeList`.
- The build-menu building need not be `IsBlank`. It keeps working as the plain version. Every recipe still gets its own variant building, as in vanilla.
- Each variant is its own building asset with `SkipUnlockMessage`, unlocked by the same asset pool as the base.
- **Item effect targets and pools must list every variant GUID,** not only the base: 191501 (all public services), 7943, and any town hall items.
- **Grey square instead of the recipe icon:** the likely cause is a variant without a `ProductivityBuff`. All 45 non-blank Restaurant and Mall recipe buildings in vanilla have one, and the page icon apparently comes from the buff. Pointing the recipe at its own variant did not help, and the icon files were fine (PNG-only icons work too). An effect-free TownhallBuff with the icon was added as the fix. Not confirmed in game when written.

## A residents bonus needs additional supply

- **Symptom:** a buff with `ResidentsUpgrade` is active, its other effects show, but nobody moves in.
- **Cause:** `PopulationUpgrade/ResidentsUpgrade` raises only the residence's **cap**. Residents come from need supply.
- **Fix:** pair it with `InputBenefitModifier`, whose `AdditionalSupply` values add up to the same number. Vanilla always does: Hotel Manager 160 = 8 needs x 20, Specialists002 45 = 9 x 5, restaurant dishes +10 % with +1 per need.

```xml
<PopulationUpgrade>
    <ResidentsUpgrade><Value>2</Value></ResidentsUpgrade>
    <InputBenefitModifier>
        <Item><Product>120020</Product><AdditionalSupply>2</AdditionalSupply></Item>
    </InputBenefitModifier>
</PopulationUpgrade>
```

- Put the supply on a need that **every** targeted population level has. Add an entry for each level that lacks it, or spread it over several needs like vanilla.
- Live example: Honey Coffee, buff 1404003335 in `buffs/assets_coffee_house_buffs.xml`. In the Orient, Market 120020 covers Nomads and Envoys, Research Outpost 1404001116 covers the Orient scholars (they have no Market need), and Bedouin Camp 1404008102 covers the Bedouin tents, which use the camp instead of the Market. Untested in game after the fix.
