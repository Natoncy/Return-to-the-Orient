# Triggers and unlocks: engine behaviour

How Anno 1800 stores, fires, repeats and re-registers triggers, and why content stays locked. True for any mod.

## Why a new building never appears

- Most buildings inherit `<Locked/>` from their base asset. Being in a `ConstructionCategory` is not enough: an `ActionUnlockAsset`
  must name the asset or an `AssetPool` that contains it.
- **The failure is silent.** The ModOps apply, the mod loader log shows no warning, the asset exists, but it never becomes buildable. It is
  easily mistaken for a region, slot or cost problem.
- **Monument upgrade stages need an unlock each.** The MonumentColony, Monument and Hacienda templates are `<Locked />`, and vanilla unlocks every
  stage of the World's Fair, Research Center and Arctic monument explicitly. Stages are in no ConstructionCategory, so check the `UpgradeTarget` GUIDs too.
- Products of public services can be `<Locked/>` as well, and then the need never works.
- AdditionalModule and PalaceModule set `DefaultLockedState 0` and need no unlock.
- Unlock new content through triggers rather than with `DefaultLockedState 0`, so that one mechanism covers new and old saves.
- Creative mode needs its own unlocks. Vanilla uses creative-only triggers: 10126 InitCreativeMode, 10138 DLC6, 12953 DLC7, 15217 DLC7+6, and pool 13978
  "Creative Mode asset pool FarmModules". There are no AIs in creative mode.

Facts from savegame analysis and the game executable; the "tested" ones were seen in game.

## In the save
- Auto-registered triggers sit in `ConditionManager/Conditions` under the key `AutoRegister<GUID>_<n>`, one per participant
  (AIs too, unless `UsedBySecondParties` is 0). Each keeps a **copy** of its action lists and thresholds.
- A fired trigger is removed. Nothing records that it fired, and loading never re-registers it. Pending conditions keep the
  same UniqueID across loads.
- A trigger GUID that is new to a save registers itself on load.
- Pools are expanded when the action runs, and the unlock state is stored per member. So pool members added by an update stay
  locked in saves where that trigger already fired.
- Symptom: a new pool member is locked (dark circle with a badge in the chain popup) while older members of the same pool are
  unlocked. Fix: re-run the triggers in old saves with a small reset submod (see the ActionRegisterTrigger section below).

- **So changing a trigger's file does not change a running game**, triggers that reset included. In one save a stored trigger still held its old target while the files bound another one. Ways around it: "Reaching old saves after a mod update" below.

## UnhideAssets does not re-lock

UnhideAssets does not re-lock an unlocked asset (tested in game). Assets shared between an earlier unlock pool and a later
unhide pool are fine. Do not read meaning into `LockState` numbers in a save without an in-game check: a wrong conclusion was
once drawn from a value of 1.

## ActionRegisterTrigger
- It builds the AutoRegister key and looks it up. With `UnregisterTrigger 1` it removes that condition.
- If the condition exists, it is re-created fresh (no duplicate).
- If it does not exist (already fired), a new non-auto instance is registered, which fires again when its condition holds.
- A re-registered trigger whose condition is now false stays pending, and every re-run adds one more.

## Sub-conditions
- SubTriggers are registered only after the main condition succeeded.
- `SubConditionCompletionOrder`: *Parallel* = all at once, all must succeed. *Linear* = the next is registered when the
  previous one succeeded. *MutuallyExclusive* = the first success ends the others and the parent, so it works as an OR.
- There is no OR condition template; this order is the only OR.
- MutuallyExclusive cannot be mixed with AND-ed conditions in one trigger. For "A and (B or C)" write two triggers. Example in
  Return to the Orient: the typewriter stall has 1404001263 and 1404004024.
- Internal results: 0 = success, 1 = failure, -1 = pending. A SubTrigger may have its own TriggerActions (vanilla 14231).
- Negation, as in vanilla: `<ConditionPropsNegatable><NegateCondition>1</NegateCondition></ConditionPropsNegatable>`.
- `ConditionActiveSession` and `ConditionActiveRegion` have no `ConditionPropsNegatable` in `templates.xml`, and vanilla never negates
  `ConditionActiveSession`. A mod can still write the block into it; whether the game honours it is not confirmed. Safer: use flags for "elsewhere".

## Repeating triggers
- Vanilla pattern (111797): state as main condition + event SubTrigger + `ActionResetTrigger`.
- "Timer, then look once" (works in game, see `triggers/assets_sand_dust_triggers.xml` in Return to the Orient): `ConditionTimer` as main condition
  with MutuallyExclusive order, two SubTriggers (the check and its negation), and `ActionResetTrigger`.

- **Relock pattern** (vanilla): 269645 "Unlock PalaceMinistry" unlocks and registers 269646 (`AutoRegisterTrigger` 0), which locks, unhides (this keeps the preview) and registers 269645 again.

## Actions and what they cannot do
- Useful actions: `ActionNotification` (inline SideNotification), `ActionExecuteScript` (`ScriptFileName`, Lua), `ActionSetAudioState`, `ActionPlaySound`,
  `ActionLoadSession`, `ActionRegisterTrigger`, `ActionResetTrigger`.
- `ActionLockAsset` has only `LockAssets`; `ActionUnlockAsset` has Unlock and Unhide Assets and Groups. There is no "hide" action, no condition "is unhidden", and
  no session value in `Locked/Scope`.
- `ActionLockAsset` with a negated `ConditionUnlocked` avoids locking something that is unlocked without having noted it.
- `ActionBuff` has only BuffAsset / AddBuff / BuffProcessingParticipant / BuffTimeout / AffectedParticipant: it cannot be limited to one session.
- A regular game loads no DLC or mod session until something calls `ActionLoadSession` (vanilla does it when an expedition quest starts). A test that opens a
  session must load it as well as unlock and unhide it.
- Notification 501378 ("new buildings") shows on EVERY unlock of a menu entry, repeated unlocks included.

## Flags
- Flag assets are `FeatureUnlock` (anchor 133179). Do not put them next to 130248: vanilla unlock triggers in that group have `AutoRegisterTrigger` 0 and still
  run, so the group seems to be registered as a whole (assumption).

## Other
- `UsedBySecondParties` 0 in `TriggerSetup` makes a trigger run for human players only.
- Player counters are live values. Vanilla has no "highest population ever" counter, so a population trigger that runs again only unlocks if the threshold is met
  right now.
- Delayed actions outlive their trigger. They are stored in `ConditionManager/ActionByID`. They run in whatever session the player is in by then (left again at once,
  or switched while paused). Let the delay only set a "pending" flag; a second trigger with pending + active session (100 ms timer reset) does the work. Clear a
  stale "pending" at the next session change.
- Condition syntax: `IsBaseAutoCreateAsset` means the template default, which is AlwaysTrue for a Trigger. Any other
  condition needs an explicit `<Template>`.
- Conditions on local events break multiplayer: see [multiplayer-safe-triggers.md](multiplayer-safe-triggers.md).
- `PopulationByLevel` counts population levels. Skyscraper residences are counted with `ObjectBuilt`. Using PopulationByLevel
  on residence GUIDs (6018xx) was a real bug in the market-stall triggers. Vanilla never does it.

## Reaching old saves after a mod update

Three techniques follow from the above.

**1. One reset trigger per release** (used by Return to the Orient, untested in game there):
- Ship a trigger with a **new GUID per release**, AlwaysTrue. A GUID new to a save registers on load and fires once.
- Let it `ActionRegisterTrigger` one body trigger, which re-registers all unlock triggers in order, some time apart (`ActionDelayedActions`).
- Already fired triggers register again and fire with the current pool contents. Pending ones are re-created without a duplicate.
- Leave out triggers with side effects (movies, notifications, island names).

**2. Revision in the key.** Give all stage triggers new GUIDs whenever one of them changes, and keep the old GUIDs reserved. Simple, but old saves keep the old
triggers as well, so plan for new games.

**3. Refresh worker.** A clock trigger that never changes registers a worker trigger (`AutoRegisterTrigger` 0, always-true condition, next to anchor 10138). The
worker runs `ActionRegisterTrigger` twice per trigger: first with `UnregisterTrigger` 1, then without. The game then rebuilds each trigger from the files.
- Timing used: 250 ms, after an immediate hand-back and before a hiding step at 500 ms. Not confirmed in game.
- The version these notes come from starts the clock on `SessionEnter`, which is not multiplayer-safe. Use a synced condition instead, see
  [multiplayer-safe-triggers.md](multiplayer-safe-triggers.md).
