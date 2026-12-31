# Regions and enum values for an own session

Choosing the region a session uses or borrows, why there are only three free mod regions, what is known about `Meta`, and enum values that can collide between mods. Read from vanilla data unless marked otherwise. Exe facts apply to the build with PE timestamp 2024-11-11 (file dated 2024-12-05). VA = 0x140000000 + RVA.

## Short answers

- Can I add `Mod4` to Region? **No.** Use Mod1, Mod2 or Mod3, or borrow a vanilla region. Almost all mod sessions reuse a vanilla region.
- Does editing `datasets.xml` add enum values? **No.** It is an export for tools; the exe has its own table.
- `Mod4` and higher exist only in other enums, for example `UniqueType` (Mod1 to Mod20).

## Vanilla regions

| Region | GUID | RegionID | Notes |
|---|---|---|---|
| Old World | 5000000 | Moderate | has RequiredSoundBanks; no SlotBuildings or FeedbackDescription node of its own |
| New World | 5000001 | Colony01 | own SlotBuildings, no RequiredSoundBanks |
| Arctic | 160001 | Arctic | HasHappiness 0; see [arctic-region-facts.md](arctic-region-facts.md) |
| Enbesa | 114327 | Africa | no RequiredSoundBanks |
| World map | 5000005 | Meta | almost empty asset, only a `RegionViewModel` |

- The template `SessionArctic` defaults its Region to 5000000: always set the region yourself.
- A borrowed region shares the construction menu, music state, item and traffic data of that region. Keeping the menus apart: [construction-menu-per-session.md](construction-menu-per-session.md).
- Vanilla `VisualObject`, islands and buildings carry their own `AssociatedRegions`; a copy needs the session's region.

## Checklist for any new region

- About 100 containers in the vanilla assets are tables per region, for example `RegionMenu`, `PinButtonRegions`, `GUIDRegionReplacements`, incidents, `RegionStreets`, `STRegionConfig`. To find them, list every element that has children named after regions, then compare rows.
- Rows missing for your region are a common cause of empty menus.
- `AssociatedRegions`, `AssociatedRegion` and `ResourceSetCondition/AllowedRegion` are flags: append `;<Region>`, do not replace.

## The Region table in the exe

- 8 name pointers at VA 0x14519CED0 (file offset 0x519C4D0): Meta, Moderate, Colony01, Arctic, Africa, Mod1, Mod2, Mod3.
- The value is an int16 equal to the slot: Mod1 = 5, Mod2 = 6, Mod3 = 7. 8 means "count", -1 means invalid. `datasets.xml` (DataSet "Region", id 279) lists 9 / 10 / 11 for the mod regions, which does not match the exe.
- 67 references in 25 functions; FromString 0x14213E300, ToString 0x14213E3B0. About 21 are inlined serialisers of fixed 8-element arrays inside structs. `AssociatedRegions` parses into a `bitset<8>` with a range check.
- A ninth region would need other struct layouts in many places, which cannot be hooked in practice.
- The same method answers the question for other enums: find the name table, then search the code for references to it and group them by function.

## Meta (slot 0)

- One session uses region 5000005: 180039, the world map.
- Meta is the default of every Region field: building `AssociatedRegions` defaults to `Meta;Moderate;Colony01;Arctic`; `PopulationGroup7/Regional`, `ProductionRegions/RegionType`, `MapTemplate/TemplateRegion` and `MonumentConfiguration/Region` default to Meta. So anything left at its default belongs to Meta too.
- Vanilla fills `<Meta>` rows in some per-region tables (`RegionPathColors`, trade route `FilterPerRegion`, item filter lists, AI `DefenseStructuresAir`). Slot 0 is a real row.
- The exe compares the current session's region asset with 5000005 (0x14168D520, 0x14168D54A) and then treats it as the world map. Session GUID 180039 is hardcoded in about 70 places.
- Among published mods at the end of 2026, no session used Region 5000005 and no Region asset had `RegionID` Meta.

### Basing a playable session on Meta

It should load, but shares its slot with the world map and all defaults. **Built twice as an offline test, not confirmed in game.** Which Region asset wins when two share a `RegionID` was not traced. What it needed:

- A copy of the Old World Region values and sound banks on 5000005.
- A Meta row copied from the Moderate row in the vanilla per-region tables that lack one: 41 tables in one build, 46 in the other. In the first, menu tabs and workforce lists were emptied, ornament tabs kept, and buildings Meta does not have left out.
- `;Meta` on shared vanilla buildings (dirt road, paved street, quay street, all four trading posts, 773 Old World ornaments) and on 26 wild animals.
- Skipped on purpose: AI profile tables, Old Nate's ItemCrafter, MetaSoundConfig STRegionConfig (a music row would also apply on the world map).
- All ModOps idempotent, so that any number of mods can ship the same folder. Nothing mod-specific may own the region. Result: 0 warnings on vanilla, and applying the folder twice gives a byte-identical file.
- Risks: the world map check above; no region filter button for Meta in the trading post; mods that use `Meta` as a neutral placeholder count as goods of this region; Session Based Regions 1.0.0 has no Meta host. New game needed.

## Enum values that can collide

Keep a generated list of every enum value and InternalID the mod claims, like a GUID list. The community registry (`anno-mods/GuidRanges`) links pages for mod enums and InternalIDs; those links returned 404 when checked, so ask before treating a value as final.

- **UniqueType:** Mod1 to Mod20, for buildings that may exist once. Late in 2026 published mods left 5, 8, 9, 17, 19 and 20 unused. Mod10 belongs to New World Seat of Power, Mod16 to Return to the Orient. Check again before you take one.
- **ParticipantID:** Mod1-Mod20 (Ids 171-190 in `datasets.xml`) are reserved for mods. A survey of local and released mods found in use: Mod1, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12 (Return to the Orient: 8, 9, 12), in other tags also 2, 13, 14, 15.
  Another mod can take a value at any time: survey again before claiming one.
- Alternative: vanilla participants of a scenario, for example the Seasons of Silver ones GGJ_Isabel 121, GGJ_OldNate 122, GGJ_SA_ResidentTier01 123, _AtWork 124, GGJ_SA_ResidentTier02 125, _AtWork 126, GGJ_Fisherman 129, GGJ_Maya 131.
  - Vanilla already has a profile for each: 139000 Isabel, 137931-137934 the scenario's Jornalero / Obrero, 137935 Old Nate, 139617 Fisherman, 139993 Maya. An own profile with the same participant is a second one; remove the vanilla one with
    a ModOp so that the game cannot pick it.
  - Taken: `GGJ_OldNate` by Return to the Orient (removes 137935; nothing else in `assets.xml` refers to that profile).
  - Accepted side effect: that scenario is then not playable with the mod (dangling references in CharacterNotifications and DefaultPlayerProfile).
- `Event_character_01_Arctic` (41) is in the enum, but no vanilla asset uses it (searched in `assets.xml`), so nothing has to be removed. No known mod uses it now.
- Island files store a participant as its `datasets.xml` Id. Read the Id from that file instead of computing it.
- **Street InternalID:** vanilla uses up to 83; released mods 90-302 with gaps (210-229 were free in one survey). Own copies of a road need an own value. Copies that reuse the vanilla InternalIDs (1, 2) did not work in game. Using the vanilla roads themselves needs neither.
- **SlotType** per region: see [deposit-build-button.md](../islands-and-terrain/deposit-build-button.md).
- **Keyboard shortcuts:** the numpad operator keys are free except NumpadSubtract, which vanilla also binds to "Decrease Game Speed". A double binding is untested.
