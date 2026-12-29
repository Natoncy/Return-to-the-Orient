# Island files

How Anno 1800 island files are built, decoded, edited and packed: containers, coordinates, areas, grids, objects, owners and slots. Read before writing a tool that reads or changes island files.

Heights, `.tmc` and `.ctt` are in [terrain-height-and-meshes.md](terrain-height-and-meshes.md), ground materials and tints in [ground-materials-and-reskinning.md](ground-materials-and-reskinning.md),
mirroring and carving in [mirroring-stretching-carving.md](mirroring-stretching-carving.md), making new islands in [building-new-islands.md](building-new-islands.md).

## The files of an island

- `.a7m` is an RDA container with `gamedata.data` + `rd3d.data`. `gamedata` = objects, slots, grids, gameplay height map. `rd3d` = terrain visuals and the `PropGrid`.
- `.a7minfo` = metadata: `ObjectMetaInfo/SlotObjects`, `ActiveMapGrid`, `ActiveMapRect`, and `MapSource/SourceMap` (the utf-16 path of the `.a7me`).
- `_gamedata/<island>/` = map images, `.tmc` terrain meshes, `.ctt` height pages (folder `normalmaps/`), tint pages. Page and chunk files are named `<x index>x<z index>`.

Examples below come partly from the Orient islands, whose layout and scripts are in [orient-map-and-islands.md](https://github.com/Natoncy/Return-to-the-Orient/blob/develop/.misc_data/docs/islands-and-maps/orient-map-and-islands.md).

## FileDB, the container format

Used by `rd3d.data`, `gamedata.data`, `.a7minfo`, `.tmc`, the inside of `.ctt`, and the documents nested in `AreaManagerData`.

| Version | Layout |
|---|---|
| v1 | Stream of int16 ids. `0` closes a tag, `1` is the implicit `None` list entry, `1..0x7FFF` opens a tag, `>= 0x8000` is a value followed by a LEB128 (7-bit) byte count and the bytes (`0x8000` = `None` value). Name dictionary at the end (varint count, then name + NUL + int16 id; tags first, then attributes), its int32 offset last |
| v2 | Node = int32 size + int32 id; values zero-padded to 8 bytes; the closing token of the root is optional. Tables = int32 count, int16 ids, names, padded to 8. Trailer = tag table offset, attribute table offset, int32 8 (block size), int32 -2 |
| v3 | As v2, plus int32 0 and int32 (node count + 1) after the tables; the trailer ends with -3 |

- **Which version is it?** Look at the last 8 bytes: `08 00 00 00 FE FF FF FF` = v2, `08 00 00 00 FD FF FF FF` = v3, anything else = v1. Compress with the version the file has.
- Vanilla `gamedata.data`, `rd3d.data` and `.ctt` payloads are v1. Exceptions among the moderate and colony01 islands: `colony01_d_06` is v3, `colony01_d_15` to `_20` are v2. `.tmc` files come in all three versions, most are v1. The Orient's repacked islands are v2.
- The newer decoration islands also lack `StreetMap` and `VarMapData`, and may store `AreaIDs` as a sparse block grid (`SparseEnabled`, 16 x 16 tiles, block mode 1 = header, 2 = uniform, 0 = end).
- A v1 document ends with one extra `00 00` that closes the root. FileDBReader rejects a file without it.
- **FileDB leaves out default values.** A missing `x` or `y` means 0, an object without `<Direction>` has Direction 0. A tool that rewrites directions has to *insert* the tag (after `Position`).
- Vanilla `colony01_d_19` contains a stray, unflagged tint page (`0/2x5.dds`).

## Decode, edit, pack

```
FileDBReader decompress -f gamedata.data -c 2 -i Island_Gamedata_V2.xml -y     # v1 files: -c 1
FileDBReader decompress -f rd3d.data     -c 2 -i Island_RD3D.xml -y
# edit the xml
FileDBReader compress -f gamedata.xml -o data -c 2 -i Island_Gamedata_V2.xml -y
FileDBReader compress -f rd3d.xml     -o data -c 2 -i Island_RD3D.xml -y
RdaConsole pack -v 2 -f gamedata.data rd3d.data -o <island>.a7m -y -n
```

- `.a7minfo` of the Orient (v2) round-trips with `FileDBReader compress -c 2` and no interpreter; `-c 1` gives a wrong file there. (The Orient batch files pass the `a7tinfo.xml` interpreter.)
- **Check the node sizes when you repack a vanilla (v1) island.** The stock `Island_Gamedata_V2.xml` turns `DisablePropGridHandling` and `IsInitialized` from 1 into 4 bytes, and `EscortMetaID`, `MetaID` and `Collector` from 8 into 4.
  Add `Convert` lines for them (`Byte` and `Int64`). Test: repack the untouched file, decompress both without an interpreter (also the nested `AreaManagerData` documents) and compare.
- `gamedata.xml` can be kept as the real source: recompressing it gave a `gamedata.data` byte-identical to the content of the shipped `.a7m` (checked on 23 islands),
  and packing reproduced the shipped `.a7m` byte for byte. Twelve XMLs differ from a fresh decode of the shipped file only in `ByteCount`, the indentation of
  the filter nesting and trailing blank lines (round-trip artifacts).
- Repacking with a data file of a new modification time changes 3 trailing directory bytes (timestamps). Verify by extracting and comparing, not by hashing the `.a7m`.
- If you patch `gamedata.data` directly, regenerate the XML, then recompress and repack, so that data == compress(xml). FileDBReader numbers the nested area
  documents' tags differently, so the bytes differ while the content is equal.
- FileDBReader's **interpreted mode can drop nodes**; the raw mode is lossless but slow. (The round trips above were checked for the Orient islands only.) An own reader/writer of about 200 lines of Python round-trips every vanilla island document byte-exactly and is worth having.
- FileDBReader takes many `-f` files in one call: about 50 ms per page instead of about 250 ms.

### Tool traps

- `FileDBReader compress` without `-y` fails quietly if the output exists ("File already exists") and leaves the old file in place.
- `RdaConsole extract/pack` crashes ("The handle is invalid", in Console.Clear) when its output is captured. Run it with its own console:
  `Start-Process -Wait -PassThru -WindowStyle Hidden`, quote the path arguments.
- `Start-Process -WorkingDirectory` cannot take a path containing `[Addon]` (read as a wildcard). Pack in a temp copy. Use `-LiteralPath` elsewhere, and `glob.escape` in Python.
- `RdaConsole extract` works only on a copy renamed to `.rda`. On a `.a7m` it silently extracts nothing.
- PowerShell variables ignore case: `$p` and `$P` are the same variable, and so are `$s` and `$S`. This wiped a path variable once.
- **Files held by another program:** copying an `.a7m` can fail with "user-mapped section open", and writes right after copying, or many parallel writes inside the mods folder, hit passing `OSError 22` / `WinError 5`. Retry after a moment, or build in a scratch folder and copy over with retries.
- The running game locks the `.tmc` files: close it before rewriting islands, or write aside and move in later.
- Never overwrite existing island copies without an explicit force option, so hand edits survive.
- Island copies are big: 48 islands plus a trader's island came to about 620 MB, mostly `_gamedata`.

## Coordinates

Checked against the vanilla moderate pool and the Enbesa pool.

- World units: x and z in `[0, S]` (S = `TerrainManager/WorldSize`), 1 unit = 1 tile, y = height. The coast lies at 0 to 1.25 units.
- Grids are row-major: rows run along z, x runs across, starting at low z. Vertex grids (heights) have `2S + 1` samples per row, one every 0.5 units.
- **Bit grids** are least significant bit first; rows are padded to 32-bit words (`ceil(x / 32)` little-endian uint32 per row). Forgetting the word index does no visible harm on a 128-tile island and scrambles every larger one.
  Some carry uninitialised padding bits, so do not compare them byte for byte.
- **`_gamedata/<island>/mapimage.png` is stored vertically flipped.** It covers the whole island square at 512x512 and row 0 is the HIGH z edge:

  ```
  x_tile = px / w * WorldSize.x
  z_tile = (1 - py / h) * WorldSize.y
  ```

  Proof: with the flip no land tile falls on the image's black out-of-map area; without it 3257 do (colony02_l_03). Do not check this by plotting coastal
  objects and judging by eye: a coastal ring on a roughly convex island looks plausible either way.
- `gamemapimage` covers the `ActiveMapRect` at 2 px per tile plus a border of 128 px per side, so its size is `2 * rect + 256` (checked on 10 vanilla islands, off by at most 4 px).
  `activemapimage` follows no clear scale (1024x1024 for a full 320-tile island and for a full 128-tile one). Use `mapimage.png` for coordinates.
  Minimap images exist as BC7 `.dds` with mips (`_0.dds` ...) plus `.png`.
- **Height:** gamedata `TerrainManager/HeightMap` is a `(2*WorldSize+1)^2` grid of int16 (some tools show uint16). `Y = value / 128`, sampled bilinearly at
  `(x*2, z*2)`. Reproduces stored slot heights to RMS 0.002. It is **not** flipped; it agrees with object coordinates.
- **Directions:** the world is left-handed with y up (top view: x to the right, z up). `Direction` d is a yaw in radians and corresponds to a quaternion rotation of -d about y:
  `Mesh/Orientation` = `(0, -sin(d/2), 0, cos(d/2))` in xyzw. Write both. Clockwise seen from above = Direction **decreases**.
  Local (x, z) of an object goes to island `(x cos d - z sin d, x sin d + z cos d)`. Buildings and slots face local +x.
  The left/right and clockwise statements rest on the handedness assumption; for mine slots they were not confirmed in game.
- Drawing Anno coordinates unchanged in a right-handed viewer (three.js, Blender) mirrors the island. Put the island in one group with z scaled by -1 instead of converting data.
- Do not derive a direction from a screenshot whose camera angle is unknown: one correction made that way went the wrong way. Render a top-down preview with the island axes and a grid, and discuss positions on that.

The browser tool `.misc_data/tools/island_slot_picker.html` (Return to the Orient repo) implements the coordinate rules.

## Areas

`AreaIDs` is a uint16 little-endian value per tile (`val` holds byte pairs).

| Value | Meaning |
|---|---|
| 8193 (0x2001) | the buildable island: low land plus a strip of coastal water more than 10 tiles wide (harbour room, height below about 0.3) |
| 1 | mountains and other unbuildable land; on Enbesa, the Arctic and many Old World islands also the open sea |
| 0 | open sea on the other islands |

- Islands that cannot be settled have only area 1; the Orient's trader island has no `AreaIDs` at all.
- There is no buildability grid. A tile is buildable when it is 8193, land, inside the active map, not river, and not inside a slot's `BuildBlocker`. Water bits and the painted ground do not prevent building.
- River tiles (`RiverGrid`) keep area 8193 and count as land.
- Harbour water carries 8193 too. If you turn that water into land it becomes buildable: set it to 1. (Not confirmed in game; whether running saves pick it up is unknown.)
- `AreaManagerData` holds nested FileDB documents, one per area ID (`<None>8193</None>`, `<None>1</None>`). An object belongs into the entry of the area its tile lies in. Each entry has the buckets
  `EditorObject` (position markers, herds, bird flocks, rivers, coastlines), `Prop` and `GameObject` (buildings, visual objects, turrets); an empty one reads `<objects />`.
  Exception: mine work-area slots (caves) stay in the 8193 block even when their tile is area 1.

Which land vanilla makes buildable: [building-new-islands.md](building-new-islands.md).

## Other grids and layers

| Layer | Content |
|---|---|
| `Water` (gamedata) | marks **land**, not sea: any corner of the tile above sea level (96-99.7 % match). The minimap and ship paths use it, see [minimap-and-map-pictures.md](../sessions-and-world-map/minimap-and-map-pictures.md) |
| `RiverGrid` | authored channels |
| `TreeMap`, `HerdGrid` | authored; clear them where land goes under water |
| `AirBlockerGrid` | authored, one bit per tile, see [airship-no-fly-zones.md](../sessions-and-world-map/airship-no-fly-zones.md) |
| `EnvironmentGrid` (n/4) | Old World: 1 sea, 2 beach, 3 rocky coast, 4 building land, 6 mountain. Enbesa uses 5 for beach and building land and 11 for mountain |
| `AmbientMoodGrid` (n/8) | counts one mood dataset per environment cell |
| `SpawnAreaPoints` | key byte -> groups of tile indices. 2 deep water, 3 / 4 / 5 shallow water, 6 beach, 10 / 11 unbuildable land |
| `IrrigationManager` | see [lakes-irrigation-river-slots.md](lakes-irrigation-river-slots.md). Decoration islands have an empty grid without a size attribute |
| rd3d `WaterInfos`, `WaterFlow` | look of the water, see [lakes-irrigation-river-slots.md](lakes-irrigation-river-slots.md) |
| rd3d `GritMap2`, `SlushMap`, `TintsMap` | BC5 (16-byte blocks), BC4, DXT1; see [ground-materials-and-reskinning.md](ground-materials-and-reskinning.md) |
| rd3d `AllNormalMapLevels`, `TintMapLevels` | which pages exist per level: index `z * width + x`, files `XxZ` |

After a full reshape reset the layers that keep the old island's pattern: `GritMap2`, `WaterInfos`, `WaterFlow`, `TintsMap`, the tint pages, and gamedata `HerdAreas`.

## Objects

- **Object `ID` (8 bytes):** for game and editor objects the top 16 bits = `0x8000 | 4 * sector`, with `sector = (z // 64) * (n // 64) + x // 64`; the next 16 bits vary per editing session; the low 32 bits count up. 88-98 % of vanilla objects follow this, the rest sit in a
  neighbouring sector. A wrong sector does not stop slots from working. Props have `0xC0xx0001...`. The same high words recur across islands.
- **New object:** deep-clone an existing object of the same kind, since node content differs by template. Change guid, ID, Position, Direction, ParticipantID and Mesh. For the ID take the high 4 bytes of another object of the same document and the next free low counter.
  Fields of an `EditorObject`: guid, ID, ObjectFolderID, Position, Direction, ParticipantID, Mesh.
- **IDs freed by deleted objects get reused** by later editor passes: clay, oil and mine slots took the IDs of deleted vanilla river slots. Before re-adding vanilla objects check every
  `<ID>` and every ObjectGroup reference. Stale vanilla ObjectGroups can survive a deletion and then point at the object that reused the ID.
- Named object groups list object IDs twice. Remove both when you delete an object.
- To re-add vanilla objects: decode the vanilla `.a7m` of the island, copy the objects verbatim after checking that their IDs are still free, recompress, repack.
- `Variation` is an index into the asset's variation list, so a copy of a multi-variation asset must keep the vanilla order.
- Object scale is a uniform float inside `<Mesh>`, absent when 1; for `Prop` objects it is a 24-hex-digit vec3.
- `VisualQuestSessionObject`s are hidden with `Mesh/InitialVisibility 0`.
- Props and placed objects carry their own absolute y and must be moved with the ground.
- `Prop`-template game objects (trees, dry bushes such as 117647) sit in `AreaManagerData/<area>/Data/Content/AreaObjectManager/Prop/objects`. Each has `guid`, `ID` (int64), `Variation`, `Position`,
  `Direction`, `ParticipantID/id` 8 and a `Prop` node with hex-float `Rotation`/`Scale`/`Color`, `RenderFlags` 1 and `DisablePropGridHandling` 1.
- The rd3d `PropGrid` holds only `.prp` instances. No decoded island has a `.cfg` there. Prop files are listed in `PropGrid/FileNames`; instances refer to an index, so swapping a name in place keeps every position.
- Prop size: `.ifo` BoundingBox, top = `Position.y + Extents.y`. `tree_dead_ground_01` has an empty box although it has a mesh.

### Parser traps

- About 37 % of rd3d `PropGrid` instances carry an extra `<AdaptTerrainHeight>True</AdaptTerrainHeight>` after `<Color>` (pebbles, stumps, palms, `empty.prp`, water plants). A regex without it silently skips them.
- Objects inside an ObjectFolder have `<ObjectFolderID>` between `<ID>` and `<Position>` (26 `Prop` objects on s_02 alone).

### Owner of a pre-built island

- Every object has `ParticipantID/id` (int16, the number of the ParticipantID enum in `datasets.xml`). Vanilla: the trader Eli (third party 07) 21, neutral objects 8, General_Enemy 9, `Mod1` to `Mod20` = 171 to 190.
- Replacing only the harbour GUID by a copy with another `DefaultParticipant` does **not** change the owner. Seen in game: island name, owner name, portrait and goods stayed vanilla Eli's. Rewrite `ParticipantID/id` on every object that belonged to the old owner.
- Vanilla names NPC islands with `ActionSetIslandName` (trigger 114065), using an `Island` asset that refers to the map label.

### `.a7minfo` SlotObjects

Slots are listed in the gamedata `AreaManagerData` documents and again here. Change or remove both, with their work areas and cutouts. Each slot has `ObjectId` (int64 LE hex), `ObjectGuid` (int32 LE hex) and `Position` (3 float32 LE). It stores **no direction**. Slots are grouped by slot type id:

| Key | Slot type | GUIDs (hex as stored) |
|---|---|---|
| 1 | Random (generator placeholders) | 1000029 mining (`5D420F00`), 100417 clay, 100849 oil |
| 3 | WorkAreaMountain, includes river work areas | vanilla 117742 (`EECB0100`), Orient 1404003913 (`4966AF53`) |
| 4 | River | vanilla 117741 (`EDCB0100`), Orient 1404003905 (`4166AF53`) |
| 15 (`0F00`) | WorkAreaCave | 100419 (`43880100`) |
| 16 | Oil, finished deposits | only seen on campaign islands |

- The random *pools* use only keys 1, 3 and 15 plus river slots. Hand-made campaign islands do store finished deposits: `campaign_colony01_prosperity_01` has 13 Oil Fields (101062) + 13 pumps (100524) under key 16.
- Slots of other regions: [mine-slot-geometry.md](mine-slot-geometry.md).

## What reaches an existing save

| Change | Running game | New game |
|---|---|---|
| gamedata objects: slots, work areas, `Prop` objects, buildings, markers, animals, GUID swaps | no, baked in at session creation | yes |
| rd3d props (`PropGrid`) | yes, seen in game | yes |
| terrain (rd3d and `_gamedata`) | yes: one source reports that island files are read at every game start and changed ground shows in any save. Another had left this open | yes |
| map template: island order and positions, playable area, deposits | no, a save keeps its own copy | yes |
| asset values of a GUID the save already contains (for example the model `Filename`) | expected, not verified | yes |
| `.cfg`, texture, `.rdp` contents | yes | yes |

Seen in practice: a save showed the clean new river slot (swapped before the save started) next to the old grassy work area (swapped after). So a mirrored or moved island in an old save would get new ground under old objects: treat such changes as new-game only.
