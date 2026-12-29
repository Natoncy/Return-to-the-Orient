# Orient music and session entry

How the mod's background music starts per player without desync, what is retired, an unmerged alternative, and the triggers that run when the Orient opens.
General rules: `multiplayer-safe-triggers.md`. Files below `data/config/export/main/asset/assets_includes/` unless a full path is given.

## Current setup (Lua)

- `data/script/music/music.lua` (based on the AddCustomMusic template, v2) does everything locally on each PC:
  - It adds a handler to `event.OnSessionEnter`. In session 1404000000 and with 1404000859 "Music Unlock Fallback" unlocked it plays audio 1404000854, otherwise 1404000857 (stop).
  - `event.OnLeaveUIState` with id 63 (game left) stops the music.
  - It runs once right after loading, and blocks a second run for 5 seconds.
- `triggers/assets_music_triggers.xml` starts the script through the shared mod `shared_EventOnGameLoaded` (ModOp on its trigger 1500004636, `ActionExecuteScript`).
- Audio assets: `audio/music/audio/assets_audios.xml`, bank: `audio/music/soundbanks/`.
- **Do not delete** the `STRegionConfig/Mod3` entry in `assets_region.xml` that points at 1404000856. There is no such asset, and that is the point: it silences vanilla's default music.
- 1404005236 (AlwaysTrue) unregisters the old music triggers 1404000855, 0856, 0858 and 0860 in old saves. 1404000855 stays as a dummy so existing multiplayer saves keep working.
- `data/script/music/DEPR/` holds the retired scripts.
- Known issue: the music can collide with voice lines and special music such as a completed monument. A fix was judged to need changes to vanilla sound banks.

## Unmerged alternative: Wwise states (branch `mp_music_fix`)

Not on `develop`, untested in game. GUIDs there overlap with other uses on `develop` (1404005236, 1404005237), so do not merge it as it is.

- StateChoice 1404005235 `Natoncy_Orient` (Wwise 2856010307) in the group ST_region, set through `STRegionConfig/Mod3`.
- Bank 626769978: `SFX Mixxer` > `Orient_Music_Screen` 562288010 (switch on ST_screen: in_game, in_pause, in_camera_sequence, in_questbook; continue to play) > `Orient_Music_Region` 756607026 (switch on ST_region: Natoncy_Orient) > `Background Music` 247208028. Both switches are continuous with default
  None. `Play_Background_Music` = Stop + Play. The mixer also outputs to vanilla's MUSIC_ingame bus for ducking.
- The structure was built in a Wwise project without media and spliced into the shipped bank by `.misc_data/tools/wwise_audio/music_state_patch.py` (on that branch; it must run on the original bank).
- Per-assignment fades and ContinuePlay are `GroupingBehavior/PropertyList` in the `.wwu`. WAAPI 2019.2 cannot set them. ShortIDs in the `.wwu` can be set by hand to match a shipped bank.
- Start trigger: `ConditionTimer` 2000 + `ActionResetTrigger`, `UsedBySecondParties 0`, running `music_start.lua`, which posts Play once per loaded game (a flag kept in the OnLeaveUIState hook's closure, reset on UI state 63).
- To verify if it is ever used: vanilla music silent in the Orient, music stops on the world map, survives save/load and exit to menu, no sync error when one player opens the world map.

## Entering the Orient

| Trigger | Game | Does |
|---|---|---|
| 1404001001 | single player, not creative | movie 1404005227, names Al Zahir's island (1404000973) |
| 1404005229 | after the movie, not multiplayer | notification, sound, unlocks 1404000859, discovers the island |
| 1404005232 | creative | island name, sound, unlocks 1404000859, discovers the island |
| 1404005234 | any game that is not creative (named "Multiplayer") | island name; no movie |

- 1404005229 listens to `MovieFinished`, a local event. It is acceptable only because the movie plays in single player.
- **Worth checking:** by the files, only 1404005229 and 1404005232 unlock 1404000859, and `music.lua` plays nothing without it. A normal multiplayer game would then stay without Orient music. Inferred, not checked in game.
- All of these are left out of the reset submod on purpose.
