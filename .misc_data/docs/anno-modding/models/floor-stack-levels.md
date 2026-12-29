# Residence levels with FloorStackOwner

How to give a residence upgrade levels with the skyscraper button, and why the upgrade icon depends on a dummy in the roof's `.ifo`. The Envoy houses that use this are in [envoy-tall-houses.md](https://github.com/Natoncy/Return-to-the-Orient/blob/develop/.misc_data/docs/model-conversion/envoy-tall-houses.md).

## Setup that works

It follows the explorer residence of the "White and Cold" mod:

- Add `<FloorStackOwner />` to the **template** in `templates.xml` if it lacks it (`ResidenceBuilding7_Colony` does).
- The **base** house has only `UpgradeTargetGUID` and `AddFloorCost`.
- Each **level** has `FloorCount` (1, 2) and `Components` with BigFloor, MediumFloor and TinyFloor. Each needs one `FloorVariations` entry per Object variation, with a `FloorCFG` and a `RoofCFG`.
- The visible building can be one full model as the Object variation. Floor and roof cfgs are then empty (MAIN only); the roof's `.ifo` still carries the icon height.
- List every level in 7233 `ResidenceUpgradeFeature/BuildingsExcludedFromDefaultVariationRule`, like every vanilla skyscraper level, so a house keeps its variation on upgrade.
- Vanilla pattern for comparison: `residence_tier04` 1010346 to skyscrapers 601888 and up. `FloorCount` counts as 0 when absent; the variation index carries over.

**Failed attempt:** `FloorStackOwner` added directly in the asset values of the base house, with the template left as it was, made the upgrade from the tier below crash and stopped the models from cycling. Removing it fixed both in game; that the missing template entry was the cause is inferred. Duplicate variation entries do not matter.

## The button

- The construction-menu button is vanilla asset 30728 `FloorUpgradeInAllRegions` (DLC 410085). It must be unlocked by a trigger.
- The shared mod `jakob-skyscraper-button` ("Neutral Skyscraper Button") provides a neutral upgrade icon and an infotip naming the target level. It unlocks 30728 only together with Jakob's terraced-house mods, so other mods must unlock it themselves.

## Icon height: the `nextFloor` dummy

Read from the game's exe in November 2026. Addresses, to check again: 0x140D599A0 floor height (fallback read at [+0x3C4]), 0x140D58820 / 0x140D58EA0 build the stack, 0x140D595A0 refreshes the icon, 0x14104B190 returns the icon position.

- A floor's height is the `nextFloor` dummy's y in its `.ifo`. Without that dummy the object's own height is used (probably the bbox top).
- The stack is the base's `nextFloor`, plus one floor `nextFloor` per floor; the roof sits on top.
- For a `FloorStackOwner` with at least one floor, the icon (upgrade arrow, need icons) is at

```
x = roof.nextFloor.x
y = stack + roof.nextFloor.y + 0.3
z = roof.nextFloor.z
```

- That position is set **only if the roof `.ifo` has a `nextFloor` dummy**. Without it the icon stays at about y 0.3, inside the house.
- In this case the `infolayer` dummy and `Infolayer/AdditionalYOffset` are ignored.
- With no floors (`FloorCount` 0, normal houses) the icon is exactly at the `infolayer` dummy, or at the bbox top + `AdditionalYOffset` (default 2) if there is none. Vanilla skyscrapers set 0, which has no effect there.

Vanilla skyscrapers have no infolayer dummies. Every base, floor and roof ifo has `nextFloor`, and the roof's sits at the roof top (`residence_tier04_01_02_roof`: 0.344).

Symptom when it is missing: no visible upgrade arrow on a level that has a next one. White and Cold's explorer levels have no `nextFloor` either and show the same fault. The fix was untested in game when written.
