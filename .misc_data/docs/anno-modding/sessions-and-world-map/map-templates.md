# Map templates

The files of a session map: island slots and types, placement, compass, starter islands and the sea-area grid. Session assets around the map: [session-setup.md](session-setup.md). The Orient map's own content is in [orient-map-and-islands.md](https://github.com/Natoncy/Return-to-the-Orient/blob/develop/.misc_data/docs/islands-and-maps/orient-map-and-islands.md).

| File | Holds |
|---|---|
| `.a7tinfo` | the island slots: position, size, type. FileDB V1 |
| `.a7t` | RDA with `gamedata.data` (about 94 MB for a 2880 map): terrain, session data, camera sequences, fog of war. No island slot tags |
| `.a7te` | an editor chunk list |

## Editing island slots (`.a7tinfo`)

```
FileDBReader decompress -f x.a7tinfo -i a7tinfo.xml -y
FileDBReader compress   -f x.xml -c 1 -i a7tinfo.xml -o .a7tinfo -y
```

An unchanged round trip is byte-identical.

- `TemplateElement` with `ElementType` 1 = random island (`Size` + `Config/Type/id`), 2 = ship start, no type = fixed island (`MapFilePath`, `Rotation90`, `IslandLabel`).
- Starter = `<Config><Type><id>Starter</id></Type></Config>`, Normal = `<Type />`.
- Update `ElementCount` when you add or remove an element.
- Island types (`RandomIslandConfig/value/Type/id`): 0 Normal, 1 Starter, 2 Decoration, 3 ThirdParty, 4 PirateIsland, 5 CliffIsland ([cliff-islands.md](cliff-islands.md)).
- Fixed deposits and fertilities per island (`MineSlotMapping`, `FertilityGuids`): [mine-and-fertility-sets.md](../islands-and-terrain/mine-and-fertility-sets.md).
- **Map template changes only show in a new game** (positions, order, playable area, deposits, placed objects): saves keep their own copy.

## Placing islands

- **Island and ship start positions must be multiples of 8.** All 1908 positions in vanilla `.a7tinfo` files are. With 1-tile positions the islands' terrain was invisible in game (a warehouse floating on water). Let the build refuse other values.
- At most 127 islands on a map, decoration included. An island is at most 768 tiles wide; larger land and touching islands: [terrain-height-and-meshes.md](../islands-and-terrain/terrain-height-and-meshes.md).
- Vanilla keeps every island box inside the playable area. Continents are the exception.
- Base-game frame `moderate_snowflake_ll_01`: 2560 tiles, playable 200 to 2360. The Enbesa map has only 1430 playable tiles. Arctic frame: [arctic-region-facts.md](arctic-region-facts.md).
- The order in the template matters for the trade map's hover lines and the minimap's owner colours: [minimap-and-map-pictures.md](minimap-and-map-pictures.md).
- An island pushed into a corner sits on the tip of the minimap diamond. About 176 tiles from both edges looks better.
- A session keeps the ambient of the map frame it was copied from. Set it to the ambient of the islands.

### Laying out many islands as spiral arms

- Sort by land area counted on each island's `mapimage.png`, not by the 64 / 128 / 192 box.
- Deal islands to the arms in turn, settleable islands and decoration islets separately. Spread the settleable ones over about 75 % of each arm, so the player has a reason to sail there.
- What reads as a spiral: start radius about 100, 140 degrees of winding, a sideways zigzag that shrinks from 0.55 of the box at the core to 0.15 at the tip.
- What reads as concentric rings instead: optimising for compactness, or arms that start tangentially at a radius of 160 to 260.

## Compass

North = +x +z, **east = +x -z** (positions written as x, z). The engine is left-handed: in a top view x points right and z up, and the minimap is turned 45 degrees counter-clockwise.
Kahina at 2224/2096 is in the north. A test island at 2312/304 appeared in the east corner of the minimap in game, which confirmed this.

| Corner | x | z (also written y) | Edge between | Side |
|---|---|---|---|---|
| North | high | high | North and East | north-east = high x |
| East | high | low | East and South | south-east = low z |
| South | low | low | South and West | south-west = low x |
| West | low | high | West and North | north-west = high z |

- East and west were seen in game by a second source too. That source had inferred north = (x min, z min) without seeing it; the Kahina position and the Arctic's fog corner (high x / high z) contradict it.
- The map editor's view is misleading here; one first reading put an island in the exact opposite corner. Whether a pattern drawn with z up appears mirrored in game was not verified.

## Starter islands

A creative-mode start Kontor needs more than the Starter mark:

1. The template slot is Starter. Alone, this left the Orient's slots unsettled in creative mode.
2. The pool islands' `RandomIsland/IslandType` includes Starter. Vanilla and New Horizon use `Normal;Starter`. The combination is untested in game.
3. Mine sets and fertility sets must allow Starter islands, otherwise the island gets no deposits and no fertilities. See [mine-and-fertility-sets.md](../islands-and-terrain/mine-and-fertility-sets.md).

Ruled out as the cause: a map-generator session (`SessionSouthAmericaRandom` + `MapGeneratorInput`, `IsUsedByMapGenerator`). `SpawnStartShipAndKontor` is 0 in New Horizon too.

## Sea area ID (`.a7t`)

Symptom: the ship's move-target buoy can be placed on an island.

- **Vanilla rule:** the template's session-wide `AreaIDs` grid (2880 or 2048 squared) is filled with **one value, which equals the key of its only `AreaManagerData` entry** (the sea area).
  `moderate_ll_01`: all 1, key 1. `colony01_l_01`: all 2, key 2.
- The Orient template had 0 everywhere with key 1, so the open sea pointed at no area. Inside each island's square the island's own values are stamped in.
- **Fix:** fill the grid with 1. Applied 2026-11-23, and the grid in the current `orient_wadi_al_zahir.a7t` is still 1 everywhere. The effect on the buoy is untested in game. Expected but not tested: the bug
  happened only when the ship was out in the open sea, not when it sat inside an island's square.
- Ruled out: the 23 island files carry vanilla HeightMap, Water, AreaIDs, RiverGrid and terrain `.tmc`; the region asset has every field Africa 114327 has; the Orient cargo ship uses `PathPlannerLayer Water`.
  Other differences from vanilla templates look irrelevant: no `DynamicObjectGroupCollection`, an extra empty `CSelectionCursorManager`.
- Saves store no `AreaIDs` grid (area IDs there are `local<<6 | sessionIndex`, sea = local 0 in every session). So the grid is rebuilt at load, probably from the template, and the fix may reach existing saves (not verified).

**After every re-export of the template from a map editor, check the grid again.**

- `.misc_data/tools/map_template_sea_area/patch_template.js <orig.a7t> <out.a7t> --patch` (Return to the Orient repo) did the original fix. It expects the older layout: FileDB V1 inside a compressed RDA block. It finds the grid by the bytes
  `3f00 0d80 04 400b0000 0e80 04 400b0000 0f80 80c0f407` followed by 16,588,800 bytes. The fill changes 8,294,400 bytes and moves no offsets.
- **The current Orient `.a7t` is different:** since the camera sequences were added it is FileDB **V3** in an **uncompressed** RDA block, so the script stops with "unexpected block layout". To check or patch this layout, search for an int32 size of
  16,588,800 followed by an int32 attribute id (`0x800f`); the grid starts right after these 8 bytes and, being a fixed size, can be overwritten in place.

### RDA repacking

- `RdaConsole pack` cannot compress (`-n` only hushes output). That is why the shipped `.a7t` is 94 MB; compressed it was 412 KB.
- `patch_template.js` writes a single-file RDA 2.2 itself: 792-byte header (first block offset, u64, at 784), zlib level 1 data, zlib directory entry (560 bytes: name 520, offset, compressed size, size, timestamp, 0),
  32-byte block header (flags 1, n 1, dirSize, 560, next = EOF). RdaConsole extracts the result fine.
- Decode for reading: extract the `.a7t` renamed to `.rda`, then `FileDBReader decompress -i map_Gamedata.xml` (about 1 minute, 120 MB of XML).
