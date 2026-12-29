# Mine sets, fixed deposits and fertility sets

How the map generator chooses deposits and fertilities, how the map template fixes them, and how vanilla builds its sets. The Orient's sets are in [orient-deposits-and-fertilities.md](https://github.com/Natoncy/Return-to-the-Orient/blob/develop/.misc_data/docs/islands-and-maps/orient-deposits-and-fertilities.md).

## Mine sets

- The generator picks a `MineSlotSet` whose `ResourceSetCondition` matches the island (region, island type, difficulty, resource amount) and walks its `MineSlots` up to the island's mine budget. **Order matters:** the first entries are the most likely to be placed.
- **If no set for the region matches the island type, the generator places nothing and logs nothing.**
- `AllowedIslandType`: vanilla values are `Normal`, `Starter`, `Normal;Starter`, `CliffIsland` and `Normal;Starter;CliffIsland`. Mine and fertility sets both filter by it.
- Each slot in a set must also be in its placeholder's `RandomMapObject/Replacements`:

| Placeholder | Kind |
|---|---|
| 1000029 | mining |
| 100417 | clay |
| 100849 | oil |

- Finished Old World deposits: coal 1010500, iron 1010501, zinc 1010503, copper 1010504, limestone (cement) 1010505, clay 101061, oil 102498.
- There is **no per-group concept for oil**. Oil candidates lie in patches of 9, but in no ObjectGroup or ObjectFolder (those only bind an ore mine to its work areas), and `RandomMapObject` has no cluster field. The count override picks single slots island-wide,
  so patches fill partially. Vanilla's all-or-nothing oil fields are authored fixed deposits.
- Vanilla rolls at most one clay deposit on a small Moderate island (`MapGeneratorSlotCountOverride`).

Vanilla mine sets:

- New World Starter sets 141554 Balanced, 141494 Clay Focus, 141555 Gold Focus, 141556 Oil Focus always have clay, gold and oil within the first 4 slots (Clay Focus has oil 4th).
- New World Normal sets 141561 Balanced, 141557 Gold no Oil, 141558 Oil no Gold, 141559 Oil and Gold no Clay.
- The Arctic's only gold set, 116032, allows `Normal;Starter`; its gas set 114286 allows `CliffIsland`. Arctic islands placed as `Cliff` therefore keep empty mine places while their gas slots are filled. Cure: name the deposits in the map template (below).

## Fixed deposits in the map template

- `.a7tinfo`: `MineSlotMapping` per island is a list of pairs (slot object id int64, Slot asset GUID int32; 0 = the place stays empty). An empty list lets the game roll the slots.
- **Name every mine, clay and oil place of the island.** What happens to places you leave out is unresolved: one source says they are filled at random, another that any entry fixes the whole island. A complete list avoids the question.
- Mountain and cave work areas (1000253, 100419) are slot objects in the same list of the `.a7minfo`, but no places for a deposit. Leave them out of the mapping.
- The object ids come from the island's `.a7minfo`, `ObjectMetaInfo/SlotObjects` (ObjectId 8 bytes little-endian signed, ObjectGuid 4 bytes). They change with each generation of an island: a template from an older run points at deposits that no longer exist.
- A script that chooses slots should do so deterministically (for example crc32 of the island label), otherwise every build gives another map. Leave ThirdParty and Decoration islands unmapped.
- Fertilities work alike: explicit `FertilityGuids` with `RandomizeFertilities` 0. Without a fertility list the game picks a FertilitySet; an empty list means none.
- Changing deposits needs a new game: a savegame keeps its old deposits, on which a changed building may not fit ([deposit-build-button.md](deposit-build-button.md)).

## Fertility sets

Vanilla structure:

- Old World and New World sets never use `AllowedIslandSize`. There is one group per `AllowedResourceAmounts` value. Each Medium set is its Low set plus one fertility, each High set adds one more. `AllowedIslandSize` appears only on Arctic and Enbesa *Starter* sets.
- Fertilities per island (Low/Medium/High): New World 4/5/6, plus sometimes 1 DLC fertility (Herbs 6250, Orchid 6251). Old World and Enbesa 2/3/4.
- The New World has 8 sets per amount. Sets 1-5 are `Normal;Starter` without Priority and all contain Banana 120040, the first-tier staple. Sets 6-8 are Normal only with Priority 5. What Priority 5 does exactly is unverified.

## Rules for a new region or island type

- Whenever an island type, difficulty or resource amount is used in the map template, check that at least one mine set **and** one fertility set of the region allows it. Otherwise those islands stay empty, without a log line. This includes `CliffIsland` ([cliff-islands.md](../sessions-and-world-map/cliff-islands.md)).
- A new fertility goes into five places:
  1. the Fertility asset plus MinimapScene 500204 `FertilityOrder`
  2. the region's `AllowedFertilities` (every vanilla region and New Horizon list all of theirs; the effect of a gap was never tested)
  3. the fertility sets of every resource amount
  4. the farm's `Factory7/NeededFertility`
  5. the seed item: `AddedFertility` = the **fertility** GUID, `EffectTargets` = the **farm** GUID
- To see what an existing game got, read `MineSlotMapping` and `FertilityGuids` in the save ([savegame-scans.md](../tools/savegame-scans.md)).
