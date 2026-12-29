# Using Session Based Regions (Panther) in a session mod

The shared mod that keeps the construction menu of a borrowed region apart from an own session's menu. State: version
1.0.0. Source: https://github.com/Panther-Mughil/Session-Based-Regions (folder `Source/`). At the time of these notes
GitHub had only alpha releases and 1.0.0 had to be taken from the source folder. ModID `session_based_regions`.
MIT licence; CREDITS.md asks mods that use it to credit Panther and link the repository. Keep LICENSE and CREDITS.md in
the bundle.

## How it works

- `scanner.lua` finds the active mods from `mod-loader.log`, reads each mod's `data/sbr/enclave.json` when a savegame loads
  and builds the hide sets from the menu ModOps of ALL active mods. Entries of unknown mods are hidden too.
- In a described session it locks the borrowed region's menu entries and those of every other described session.
  Everywhere else it locks the session's own entries and gives the others back.
- `sbr.lua` is gate and ledger (state files in the game's `logs/`). `sbr_features.lua` adds two features: a
  unified Streets tab (Streets Unified is built in, no off switch, vanilla roads are always unlocked in every session)
  and no right-click menu inside such a session.
- The consumer supplies no trigger GUIDs any more (earlier versions used baked-in fragments per mod).

## enclave.json, format 1

| Field | Content |
|---|---|
| format_version | 1 |
| mod_id, mod_name, name | ModID (letters, digits, underscore only), mod name, session name |
| session | GUID of the session asset |
| host | old_world, new_world, enbesa, arctic, new_horizons_asia or return_to_the_orient. There is no host for region `Meta` |
| tiers | `{"key": population level GUID}` |
| tabs, menu | lists of `{"guid", "name", "unlock"}` |
| other, keep_visible | accepted by the format; not used here |

Unlock rules:

| Rule | Meaning |
|---|---|
| `"start"` | there from the first visit |
| `"entry"` | the same for tabs and submenus |
| `{"tier": key, "count": N}` | your own trigger unlocks it. The shared mod runs that trigger again on each visit and unlocks directly when the highest population ever reached covers N |
| `tier_good` | accepted by the format; not used or examined here |
| `"own_trigger"` | unlocked by your trigger without a population. That trigger is not run again; only the lock state is remembered, in a file outside the savegame |

- GUIDs must have 7 to 10 digits and lie outside the shared mod's own block 2001229960-2001229999. No GUID twice. The file
  may have at most 262,144 bytes.
- A quest-unlocked stage can be written as tier with count 1: whoever had a resident of the tier has had the stage.
- **A mistake skips the whole file and only shows in `logs/SBR.log` in the game's install folder**
  (`enclave_skip ... reason=...`). Check the same rules in your build, and read the log after every test. A file `logs/SBR_debug.on` switches on a
  debug log (`logs/SBR_debug.log`).
- The format document is no longer in the repository; it is in its history as `docs/enclave_file.md`.

## Design that goes with it

- Two triggers per stage: a menu trigger (session condition; lists entries directly, then their pools) and a state
  trigger (goods, chain buildings, tier; never a menu entry). See
  [vanilla-unlocks-and-menus.md](../unlocks-and-balance/vanilla-unlocks-and-menus.md).
- First-stage entries = `start`; the shared mod unlocks them itself and never runs their trigger again, so that trigger
  must fire on every visit if it is to show the next stage's previews.
- Leave menu entries out of your creative-mode trigger: the shared mod unlocks them in the session and nowhere else.
- Only menu entries can be hidden. Upgrades and building levels need an own lock/back Lua pair with two triggers, and the
  twin trick from [construction-menu-per-session.md](construction-menu-per-session.md). The same goes for a DLC building shown in
  place of a listed one, such as Empire of the Skies' post office in place of 112684.
- Bundle the folder unedited. To update: replace its contents, check that the format version is still 1, start a new game.
  Old savegames need a new game after a change of mechanism.
- Roads: vanilla roads are always unlocked everywhere, so use them directly instead of copies. Undoing the unified Streets
  tab from a sub-mod (menu patch plus changed script copies) was tried and did not work in game.

## Testing it offline

The original `scanner.lua` runs under lupa and reports accepted / skipped files; `sbr.lua` can be driven through round trips
(late and early game, normal and creative) with a mocked `ts`. Set `SBR_SCAN3_LOADER_LOG`, `USERPROFILE` and `HOME` to a test
folder, otherwise it reads the real loader log. In game, both files of a two-mod setup were accepted and the hide set was
applied on entry without errors (creative mode, read from `SBR.log`).

## Earlier generation, for reference

The first public prototype (`Anno_Session_Regions`, 0.1.0-alpha) hid tier tabs only, restored by registering unlock triggers
again and used an offline list of mod entries. The 0.1.0 betas added a population catch-up; 1.0.0 replaced the baked lists
with `enclave.json`. The separate `Streets_Unified` companion shared its ModID with the Anno-Forge copy, so the loader kept
the higher version.
