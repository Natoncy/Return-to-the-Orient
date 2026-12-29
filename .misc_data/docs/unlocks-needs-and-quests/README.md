# Unlocks, needs, menus, quests and texts

How content of the Orient becomes available, which needs and balance rules apply, and how menus, chains, quests, music and translations are set up.

Marks: **[general]** true for any Anno 1800 mod, **[orient]** specific to this mod, **[mixed]** both.

## Read this first

1. **A building in a menu is still locked.** It also needs an asset pool named by a tier trigger *and* by the creative trigger. Nothing warns you. (`unlock-triggers-and-reset.md`)
2. **Fired triggers never run again in a save.** New pool members stay locked in old saves until the reset submod is regenerated with a new run GUID. Do that for every release. (`trigger-engine.md`)
3. **Build menus list production chains, not factories.** A wrong or missing chain hides the building. (`build-menus.md`)
4. **Session enter/leave, movie and UI events desync multiplayer** when used as trigger conditions, even with a multiplayer check below them. (`multiplayer-safe-triggers.md`)
5. **Changing one unlock count touches many files:** story quest, need counts, export AGU, loading hint, `.misc_data/needs.md`. (`unlock-stages.md`)
6. **`Amount * 6` is not consumption per resident.** Use `Amount * 60 / ResidentMax`. (`need-balance-formulas.md`)
7. **Never unhide a build-menu folder**, and never preview the first entry of a tier tab or subfolder. (`build-menus.md`)
8. **A Scholar replacement need has two halves**, one of them in the after_other_mods submod. (`orient-needs.md`)
9. **Creative ornaments must be full assets**, not BaseAssetGUID clones. (`vanilla-unlocks-and-menus.md`)
10. **Do not give a text to an asset with TextOverride**, and do not export the old Excel sheet over the texts files. (`localization-rules.md`, `orient-localization.md`)

Much here is marked "untested in game". That is meant literally: test it before you build on it.

## Files

| File | | Covers | Read it when |
|---|---|---|---|
| `trigger-engine.md` | [general] | how triggers are stored, fired, repeated, re-registered; sub-conditions; reaching old saves | writing or debugging any trigger |
| `vanilla-unlocks-and-menus.md` | [general] | vanilla thresholds, monuments, incidents, previews, folders, tab order, creative groups, plantable trees | designing unlocks or menus for a region |
| `needs-rules-and-mechanics.md` | [general] | design rules for needs, gating fields, skyscraper and Lifestyle needs | proposing or adding a need |
| `need-balance-formulas.md` | [general] | consumption and income formulas, vanilla numbers per tier | setting Amount, MoneyValue, upkeep |
| `multiplayer-safe-triggers.md` | [general] | unsafe and safe conditions, finding desyncs, Lua hooks, Wwise states | adding event triggers, sounds or scripts |
| `localization-rules.md` | [general] | texts file format, naming patterns, checks, loading-tip format | adding or checking texts |
| `unlock-triggers-and-reset.md` | [orient] | unlock checklist, creative triggers, reset submod, incidents, unlock editor | adding a building, making a release |
| `unlock-stages.md` | [orient] | every stage with trigger GUID and count, monuments, ornaments, plants | moving or placing an unlock |
| `build-menus.md` | [orient] | tab GUIDs, preview and order rules, ornament tab, creative menu | adding a menu entry or ornament |
| `chains-and-building-costs.md` | [mixed] | chain rules and exceptions, allowed cost materials, no-electricity block, silk against New Horizons | adding a production building |
| `orient-needs.md` | [orient] | Nomad, Envoy, Bedouin, palace, Scholar and export needs | changing any Orient need |
| `orient-need-balance.md` | [orient] | applied and rejected balance packages, export values, balance tool | changing cycle times, prices, amounts |
| `quests-and-pilgrimages.md` | [orient] | story line, resident quests, voice lines, translation terms, reward pools | editing quests or pilgrimage rewards |
| `orient-localization.md` | [orient] | where texts live, check scripts, accepted gaps, loading hints | translating this mod |
| `orient-music-and-session-entry.md` | [orient] | Lua music, unmerged Wwise version, triggers on entering the Orient | touching music or the intro |

## Living documents next to this folder

- `.misc_data/needs.md`: current need lists with chains and counts.
- `.misc_data/unlocks.md`: content of every unlock stage, snapshot of 2026-10-29, partly outdated (see `unlock-stages.md`).
- `.misc_data/Quest console commands.md` and `.misc_data/Quest stories (EN-DE).md`: quest testing and texts.
- `.misc_data/todo.txt`: open points, enum IDs in use, required and optional DLCs.
