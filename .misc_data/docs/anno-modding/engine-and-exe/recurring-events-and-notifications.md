# Recurring events: seasons, buffs, icons, weather, notifications

Scope: how to build a repeating event (seasons, eruptions, monsoons) from triggers, how to tell the player, and which vanilla systems do not work outside their scenario.

## Season loop
- Pattern of New Horizons and of a mod with four phases: phases are worker triggers with a `ConditionTimer`; each registers the next. A buff with `BuffTimeout` equal to the phase length shows the time left.
- Every phase first sets the full state (delete all looks, spawn one; remove all buffs, add one). Then a missed step cannot leave two looks behind.
- What New Horizons' seasons consist of: two alternating `ConditionTimer` triggers, a visible buff whose `BuffTimeout` is the countdown, hidden effect buffs (a fake input product on farms), icons through a hidden quest, an extra tooltip line in `export.bin`, banners in an in-session and an out-of-session variant, and Lua weather.
- An end condition (for example "a temple stands") is checked at the phase borders and also by a trigger with a short reset, so building it ends a running phase at once.
- Balancing a boost against a loss: minutes x percent must add up to zero over one round. Example: 5 x -25 + 5 x -100 + 25 x +25 = 0.
- For testing, shorten the timers in a separate test submod with ModOps on `ConditionTimer/TimeLimit` and `ActionBuff/BuffTimeout`. Never put test values into the main mod.

## Buffs on buildings
- Productivity on chosen buildings: a `GuildhouseBuff` with `EffectTargets` and `FactoryUpgrade/ProductivityUpgrade` (percental), added by `ActionBuff`.
- Buff icons sit on the object menu's parchment: pale icons such as the fire incident icon are barely visible there. The `3dicons` folder works better.

## Icons above buildings
| Way | Result |
|---|---|
| `Buff/AddedInfolayer` on the season's buff (vanilla uses it only on ship buffs) | current choice; not confirmed in game on buildings |
| Hidden quest with `FakeQuestObjective` and `FakeMinimapPings` (New Horizons' way) | shows the 3D icon, but also an **empty dark plate** on the field |

- The plate is the infolayer's 2D marker. Vanilla `InfoLayerIcon`s nearly always have a `Text`, and the 2D-only ones an `IconFilename`; one with neither draws an empty plate.
- Vanilla models: `data/graphics/ui/infolayer3d/building_productivity_low_02.cfg`, `building_productivity_extrem_low.cfg`, `super_productivity_green_a7.cfg`.
- Safe anchor for a hidden quest that is in no pool: vanilla quest 152264. Set `QuestTrackerVisibility` to `Never` and suppress its messages.

## Notifications
- A notification from a trigger (`ActionNotification`) can **never jump** to a place. The action builds the note without a location (read in the exe: 0x1415333E0, 0x1415330E0), and all 323 vanilla trigger side notes set `HasJumpLocation` 0 although the default is 1. Fire, riot and illness notes can jump because the incident system passes the object. Untested ways out: borrow a harmless incident, a quest tracker entry (Serp's quest dummy pattern), or a character note with a `TextSource` camera button.
- Big banner: `MainNotification` with `Title`, `NotificationMainIconAsset`, optional `Icon01`, `BackgroundAnimation` (`data\ui\video\ui_alpha\fx_falling_particles_a.bk2`) and `NotificationAudioAsset` 0, laid out like the Seasons scenario's. The **body** text is the big line and must fit on one line (one or two words); `Title` is the small line above it.
- Banner only in the session, small note elsewhere: register two worker triggers, one on `ConditionActiveSession`, one on the same with `SessionBlacklist` 1. The one that fires unregisters the other.
- A side note reads best as one line "Name: state".

## Weather
- `ts.Weather.ForcePreset(<n>,1)` in Lua switches the WeatherFeature preset (0 default, 1 storm, 2 apocalyptic). Seen working. Set it only while the player looks at the session (check `session.getSessionGUID()`) and put 0 back on leaving.
- There is no vanilla ash weather.

## Dead end: the eco system of the Eden Burning scenario
It cannot run in a normal game. Read in the exe of 2024-12-05:
- `CAreaEcoSystemManager` activates (0x1407900E0, flag at +0x40) only if the scenario check 0x140845360 passes: the active scenario from the game setup (0 in a sandbox game) must have `ScenarioMetaInfo/ScenarioType` `GreenGameJam`, and only for the first island of a game (global area id 0x1462D6DF4).
- The update (0x1407901E0) returns while the flag is off; `SetFeaturePaused` only sets the pause byte (+0x41).
- The island bar eco display (`IslandBarPollutionScene` 764, `PollutionBarData`) is native UI on the same manager. The `EcoQuality*` and `IslandHealth` counters stay 0.
- No asset, session property or Lua call enables it.

## Reading the exe
- Strings are plain in the file. Parse the PE sections, find rip-relative references to a string, take function bounds from the exception directory, then run `dumpbin //nologo //disasm:nobytes //range:0xA,0xB` (double slashes for Git Bash).
- `.text` is plain; the 300 MB `.text1` is the copy protection.
- Property names: a table of name pointers at `0x145F0AAE8 + (id - 0x13B) * 8`. Known ids: 0x112 Blocking, 0x13B Attackable, 0x13C Attacker, 0x13D Bombarder, 0x14E Infolayer, 0x152 Mesh, 0x15B Pausable, 0x15D Projectile, 0x164 Seamine, 0x167 ShipIncident, 0x16F Walking, 0x2CC Pirate, 0x328 IncidentInfectable, 0x34E UpgradeList.
- Cfg parser: 0x141CC5E55 puts Center / Extent / Radius at +40 / +4C / +58 and MeshCenter / MeshExtent / MeshRadius at +5C / +68 / +74; `MeshRadius` default 0x141CC6010. Dust: 0x141CC4080. Drawing reads the Mesh box at 0x141CC271B, 0x141C690D8, 0x141CCA98F.
- Tooltip expressions are plain strings in `data/infotips/export.bin`, for example `[AreaManager EcoSystem SoilQuality]`, `[IsEcoImpactCausedBy([RefGuid])]`, `[Scenarios ScenarioGUID]`.
- All addresses belong to the exe of 2024-12-05.
