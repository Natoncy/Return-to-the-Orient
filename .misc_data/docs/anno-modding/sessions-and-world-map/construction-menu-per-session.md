# Showing and hiding construction menu entries per session

A session that borrows a vanilla region (no modded Region enum) shares that region's construction menu. This file covers
how to keep the menus apart, what was tried, and why. For the ready-made shared mod see
[session-based-regions.md](session-based-regions.md).

## Facts

- Locking a `ConstructionCategory` with `ActionLockAsset` does NOT hide its tab (tested in game, creative mode). Tab
  visibility follows the entries inside. Vanilla never locks category assets.
- So lock the menu entries themselves: buildings and `ProductionChain` assets (the Anno-Forge mods do it too). Locking also hides greyed-out previews.
  That was first inferred from vanilla trigger 269646, which has to unhide an entry again after locking it.
- To give back exactly what the player had, remember per entry whether it was unlocked. A negated `ConditionUnlocked`
  keeps an entry from being locked without that memory. 40 of the 138 vanilla Old World entries were unhidden but not
  unlocked in the case examined; there is no condition for "is unhidden", so previews come back only by copying the
  conditions of the triggers that unhide them.
- Hiding works in game, including entries of other mods, once the hiding mod loads last.
- **Restoring by running the unlock triggers again loses progress.** Most vanilla unlocks are "population of a tier >= N",
  often through an AssetPool, and counters are live values. An entry earned before residents were upgraded away stays
  locked. Without population triggers only 1 of 138 Old World entries could be restored that way. An exact restore needs
  memory per entry, or a record of the highest population. Do not derive this again.
- Keep in mind that vanilla also hands out unlocks while the player is in the borrowed session. Lock those again, but
  remember them.

## Selecting a visible tab

After a session change the previously selected tab may be hidden, so the menu shows nothing. No data or Lua call was
found that reads or selects the tab:

- Vanilla `KeyBindings` (GUIConfig 2001271): only `Interface.ToggleBuildmenu()`, statistics menus,
  `game.startBuild(GUID)` / `startBuildModule()`.
- Interface text source functions in the exe (strings next to `ToggleBuildmenu`): toggles, `JumpToSession`,
  `EnterState(int)`; nothing with a category.
- `game.*` Lua functions (strings next to `startBuildModule`): build and placement modes, camera, sound.
- The menu is halo UI (`CConstructionMenuTierButtonBehaviourObject`). `SelectedTabsGroupIndex` / `SelectedTabsButtonIndex`
  belong to another UI (category tabs of rdui). `OpenConstructionMenu` is an input action name.
- ConstructionMenu 25000035 has no default or fallback tab property.
- Untested idea: check in game whether closing and reopening the build menu picks a visible tab. If so, a Lua
  `ts.Interface.ToggleBuildmenu()` on entering the session might help (unknown whether it returns the new state).

## Doing it in XML: slots bound at load time

This worked offline and partly in game. It is superseded by the shared Lua mod, but the lessons hold.

- Remembering one entry needs one flag asset with its own GUID, and nothing keyed by an entry's GUID can be built at load
  time. So prepare a pool of slots (flags + triggers) and bind them to the menu entries by position with
  `Content` / `<ModOpContent />`. Per menu slot 2 flags + 5 triggers, per preview slot 1 trigger.
- Clear every flag on give-back, vanilla entries included, so that a give-back fires once per visit. A savegame made
  inside the session breaks if the mod list changes.
- A savegame keeps triggers as first registered, so the slot triggers must be refreshed on every session change (see
  [trigger-engine.md](../unlocks-and-balance/trigger-engine.md)). Symptom: one entry stayed visible because a saved
  trigger still held the entry an earlier mod list had bound.
- Give-back triggers inserted right after 130248 stand before the later vanilla unlock triggers and may take over the
  greyed-out tooltip. Not checked in game.
- Order used: hand-back at 0 ms, trigger refresh at 250 ms, hiding at 500 ms after `SessionEnter`.
- Preview slots that look only at direct `UnhideAssets` items miss most previews, because vanilla unhides through
  AssetPools. Direct / only through a pool: Old World 39 / 61, New World 20 / 64, Arctic 7 / 13, Enbesa 11 / 40. Follow
  pools two levels deep.
- Several copies in one savegame must recognise each other without knowing each other. Agree on a mark in the internal
  name of the session's own tabs; every copy skips marked tabs and the session locks its own entries outside. Without it
  one copy bound 59 of another copy's buildings. Skip preview triggers that reset on `SessionEnter` (they are the other
  copy's). Tested offline with two copies in both load orders.
- Suppressing the "new buildings" notification after every session change: restrict vanilla 501378 to region 5000005
  (world map) and show a copy of it only when an entry becomes unlocked for the first time (a "known" flag per entry, armed
  10 s after the first run). Lost that way: ornament-only unlocks (18 vanilla unlock actions), entries beyond the slots,
  re-unlocks after a relock; and on the world map the notification can show twice. Offline only.

### How many entries are there?

| Mod set | Old World | New World | Arctic | Enbesa |
|---|---|---|---|---|
| Vanilla menu entries | 138 | 106 | 35-36 | 176 |
| Vanilla preview triggers, direct only | 69 | 36 | 11 | 13 |
| Vanilla preview triggers, pools followed | 119 | 67 | 16 | 21 |
| 367 installed mods, menu entries | 425 | 190 | 117 | 229 |
| 367 installed mods, preview triggers | 107 | 49 | 28 | 27 |
| All of mod.io (1383 mods), menu entries | 1242 | 520 | 206 | 559 |
| All of mod.io, preview triggers | 382 | 206 | 65 | 94 |

- The mod.io row is an upper bound (925 downloads, 2080 mod folders, newest version of each ModID, applied in batches of
  150, with 1449 warnings and 91 errors). It leaves out "[Gameplay] Military Clash", which removes every Old World tab;
  with it the Old World has 44 entries. An exact cover would need 18,452 GUIDs; ModOp time was 24 s against 2.5 s for
  vanilla.
- A heavily modded real game had 20 tabs and 377 Old World entries.

### Hybrid that was rejected

Find "safe" unlock triggers at load time with Content and keep slots only for the rest: 0.67-1.0 s instead of 1.4-2.4 s,
and 358 of 377 Old World entries used the trigger path. Rejected because of the population finding above.

## Doing it in Lua

- `ts.Unlock.SetRelockNet(guid)` locks, `ts.Unlock.SetUnlockNet(guid)` unlocks, `ts.Unlock.GetIsUnlocked(guid)` reads (it
  can return true or 1; test for both). Called from a trigger through `ActionExecuteScript`.
- `ts.ToolOneDataHelper.GetUnlockTriggerForAsset` plus `ts.Conditions.RegisterTriggerForCurrentParticipant` runs an
  entry's own unlock trigger again (with the weakness described above).
- Give back something that is no menu entry by asking a twin: another asset that the same vanilla pool unlocks and that
  nobody locks. Unlocked twin and locked asset = give it back. Example: trading post levels 100511 and 269867 with the
  warehouses 100517 and 269869.
