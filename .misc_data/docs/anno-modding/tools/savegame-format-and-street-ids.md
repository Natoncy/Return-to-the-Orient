# Savegames: format, street IDs and why deleted saves come back

Scope: reading `.a7s` files, why street mods cannot be removed, and the Ubisoft Connect save cache.

## Format
- `.a7s` = RDA 2.2 archive with `meta`, `header`, `gamesetup` and `data` (`.a7s` each). Each is a zlib stream of FileDB **v3**.
- v3 node header: int32 size, int32 id. id >= 0x8000 = attribute, payload padded to 8 bytes; 1..0x7FFF = open tag; <= 0 = close tag.
- End of file: offset of the tag dictionary, offset of the attribute dictionary, then `08 00 00 00 FD FF FF FF`. Each dictionary is u32 count, u16 IDs, then NUL-terminated names.

| Where | Content |
|---|---|
| `gamesetup`: `ActiveMods/ModId` | int32 mod.io IDs of the active mods |
| `gamesetup`: `ActiveLocalMods/ModId` | ModIDs as text, or the folder name when a mod has no ModID |
| `data`: `MetaGameManager/GameSessions/<n>/SessionDesc` | `SessionGUID`, `SessionMap` |
| `data`: `SessionData/BinaryData` | one nested FileDB v3 document per session |
| nested: `GameSessionManager/WorldManager/StreetMap` | x, y, and `IDVar` = x*y u8 street IDs followed by x*y u32 variation data |

## Street IDs
- Roads, rails, quays, canals, field fences, ground plates and crossings carry `Values/Street/InternalID`.
- The save keeps only **InternalID modulo 256**. Removing the mod, or a clash with another mod's ID, breaks those tiles in every save that uses them.
- So never change or reuse an InternalID after release, and treat 400 and 144 as the same number.
- Vanilla uses 1 to 83, except 15, 16, 48, 49, 50, 64, 65, 66, 67, 69 and 79.
- Known use by mods: Return to the Orient 65, 66, 67, 69 and 102. Harborlife [Spice it Up] and New Horizons both use 119 and 120 and clash.

## Deleted saves come back
- The game also writes every save through Ubisoft Connect into its local folder `savegames/<account>/<product id>/<slot>.save`. That is a 40-byte header followed by the unchanged `.a7s`.
- There is one slot per company profile, holding its newest save, plus one slot for `accountdata.a7s`.
- When a profile folder is missing, the game writes the slot back. This happens with cloud sync switched off too. Deleting in Explorer alone therefore does not last.
- Delete saves in the game, or clear the slot files as well while game and launcher are closed. `uplay_backup` holds older copies made by the launcher.
- `accountdata.a7s` is an uncompressed FileDB v3 with options, key bindings, DLC state, play times, achievements, the list of active and disabled mods, and a mod.io login token. It has no list of saves. **Do not share this file.**
