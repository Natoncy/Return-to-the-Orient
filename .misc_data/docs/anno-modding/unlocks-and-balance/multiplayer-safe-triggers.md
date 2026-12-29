# Multiplayer-safe triggers

Which trigger conditions desync a multiplayer game, which are safe, and how to do per-player things without triggers. True for any mod.

## Cause

Trigger state is synced game state. A condition that is true only on the PC of the player who did something fires or registers on one peer only, and the game reports a sync error.

| Condition | Multiplayer |
|---|---|
| `ConditionEvent` `SessionEnter` / `SessionLeave` | **unsafe**: fires only on the PC of the player who switched. SessionLeave also fires when the world map opens |
| `ConditionEvent` `ProfileLoaded`, `MovieFinished`, `LeaveUIState` | same class, avoid |
| `ConditionGUIEvent` | same class, avoid |
| `ConditionActiveSession` (996 vanilla uses) | synced, safe |
| `ConditionTimer`, `ConditionAlwaysTrue` | synced, safe |

- Vanilla never uses SessionEnter or SessionLeave.
- **A `ConditionIsMultiplayer` SubTrigger does not help.** It is registered when the main, local condition fires, and that registration is itself the desync. Put the synced condition first: main `ConditionActiveSession`, then SubTriggers for multiplayer or creative mode.
- If a local event is unavoidable (for example "movie finished"), make sure the thing that causes it, such as `ActionPlayMovie`, happens only in single player.

## Finding a desync

The game writes a `report.bin` on each PC. Compare host and client: the first simulation trace line that exists on only one side names the culprit, for example "Register condition ... type: IsMultiplayer, guid: ...". Ignore the call-stack blocks, which differ on every PC.
Script (Return to the Orient repo): `.misc_data/tools/desync_analysis/desync_diff.py host_report.bin client_report.bin [--all] [--context N]`, with an example result in `desync_report.txt` next to it.

## Per-player things belong outside the trigger system

**Lua hooks** (found as strings in the executable, all local):
- `event.OnSessionLoad`, `OnSessionLoaded`, `OnSessionEnter`, `OnCameraSequenceEnd`, `OnLeaveUIState` (id 63 = game left). There is no OnSessionLeave or OnEnterUIState.
- `system.start(fn, label)` starts a coroutine that is resumed per game tick.
- Lua UI-state IDs are not the `GUIState` dataset numbers.
- Wrap event handlers in `pcall`: an error inside one crashes the game without a message.
- Guard against registering a hook twice (check the table before `table.insert`), and use globally unique names for functions and keys.

**Wwise states** set by the engine on each PC:
- `MetaSoundConfig` 9899005: `STRegionGroup` 203339 "ST_region" (Wwise ID 3349761223), with `STRegionConfig/<Region>/State` per region.
- `STScreenGroup` 203372 "ST_screen": in_game 203364, in_meta (= world map), in_pause 279182, in_camera_sequence, in_questbook, in_loading, in_title, in_bink..., in_newspaper.
- Any sound bank can listen: group and state IDs are FNV-1 hashes of the lowercase name, so groups with the same name in your own Wwise project match.
