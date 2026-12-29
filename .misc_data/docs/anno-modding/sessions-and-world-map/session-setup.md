# Setting up a session: transfers, start map, late sessions, images

What a session needs around its map: which side ships arrive at, creative mode, AI settling, sessions created during a game, names, and the sizes of its pictures.

The map itself: [map-templates.md](map-templates.md). Region choice: [regions-and-enums.md](regions-and-enums.md). Markers and routes on the world map: [world-map-markers-and-routes.md](world-map-markers-and-routes.md).

## Travel times and arrival sides (`TransferData`)

- `Session/TransferData` items hold `Session`, `Duration` in ms and `Direction`. Without an entry the game chooses the side of the map itself. Entries for sessions of mods that are not installed are harmless.
- Ships from another session arrive 150 tiles outside the playable area, on the edge named by `Direction` in the TARGET session's `TransferData`, in the item for the session they come from. So a session's own items name the side of ITS map that faces the other session. The place along the edge is not known.

| Direction | Edge |
|---|---|
| SouthEast | low z (y) |
| NorthWest | high z |
| NorthEast | high x |
| SouthWest | low x (by elimination) |

- If only one edge has open sea, use that direction in every item of the new session.
- A new session needs items on both sides: its own TransferData for every other session, and a ModOp that adds it to each other session's list (with a `Condition="@<GUID>"` for sessions of other mods).

## Creative mode

The start list is asset 9470, `Values/GameSetup/Maps`. The game starts in the LAST map of the list (vanilla ends with the Old World 180023), so insert a new session before that item, not at the end. A start Kontor in the session: "Starter islands" in [map-templates.md](map-templates.md).

## AI settling

An `IslandLabel` such as `continental_island` keeps AIs from settling there (profile list `PreventFirstSettleIslands`). Give islands AIs may settle no such label. More: [ai-settling.md](../assets-and-modops/ai-settling.md).

## Sessions that are generated late

- A session opened by an expedition does not exist at the start of a game; it is created when the quest runs `ActionLoadSession`. A regular game loads no such session on its own. Anything spawned into it by a game-start trigger is lost. Use a trigger on the player's first arrival (inferred from an object that stayed missing).
- A test that opens such a session must load it as well as unlock and unhide it.

## Session names

A convention that worked: a made-up but fitting local-sounding name, like vanilla Enbesa (Amharic "lion"), not a plain place or region name from the atlas. Build it from a word of the region's language with a fitting meaning, check that no vanilla text and no other mod uses it, and keep the real geography in the story texts.

## Session images

| Image | Size | Note |
|---|---|---|
| Session button, `SessionList` 501680 `Background`, `data/ui/2kimages/main/assets/session_btn/session_btn_<x>.png` | **298 x 66** | at the vanilla size 224 x 52 the picture does not fill the button in game |
| World map card | 300 x 120 | alpha of vanilla `bg_worldcard_europe` |
| Statistics and session transfer strip | 340 x 56 | sepia like vanilla, alpha of `bg_btn_oldworld` |
| Trade route and quick navigation panel | 280 x 116 | art faded into parchment |

298 x 66 is what Kingsgrove (Taludas) and Return to the Orient use, and those fill the button. Scale the alpha of the vanilla `session_btn_moderate` up to it. The change was not yet confirmed in game for the mods that were converted later.
