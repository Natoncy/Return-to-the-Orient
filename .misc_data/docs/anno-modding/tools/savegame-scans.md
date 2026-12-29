# Reading savegames

How to inspect an Anno 1800 save (`.a7s`): placed objects, unlocks, mods, streets, island names. Examples use Orient GUIDs.

Saves are in the game's documents folder under `accounts/<account id>/<profile>/`. You need a script that can walk a FileDB tree (Node or Python, no extra tools). A 200 MB save walks in about 1 second.

**A raw byte search for a GUID is useless.** It mostly hits the per-participant unlock tables (about 45 hits at a fixed stride). Walk the tree.

## Format

1. `.a7s` is an RDA 2.2 container with four one-file blocks (flags 0): meta, header, gamesetup and, **last**, `data.a7s`. With AnnoRDA.dll use an instance: `(New-Object AnnoRDA.Loader.ContainerFileLoader).Load($path).Root.Files`. There is no static `Load`.
2. `data.a7s` is plain zlib (level 9, header `78 DA`). Inflated it is FileDB **v3**: trailer `08000000 fdffffff`, tag and attribute dictionary offsets at len-16 and len-12, entries = int32 size + int32 id. Id 0 closes a tag, ids below 0x8000 open one, others are attributes padded to 8 bytes.
3. Each session is an embedded FileDB document in `MetaGameManager/GameSessions/<1>/SessionData@BinaryData`.

RDA layout: each 32-byte block header (flags, n, dirSize 560, decompressed size, next) has its 560-byte directory entry right before it (name 520 bytes, then offset, compressed size, size).

## Where things are

`@` marks an attribute.

| What | Path |
|---|---|
| Placed buildings | session: nodes under `AreaObjectManager/GameObject/objects` with an int32 `guid` |
| Buildings of one island | session: `AreaManagers/AreaManager_<AreaID>/.../GameObject/objects` |
| Island placement | session: `GameSessionManager/MapTemplate/TemplateElement/Element`: `MapFilePath`, `Position` (int32 x, z), `Rotation90`, `MineSlotMapping` (slot GUIDs placed), `FertilityGuids`, `RandomIslandConfig` (`Type.id` 1 = Starter) |
| Map file | session: `MapTemplate@Filename` (UTF-16) |
| City names | session: `GameSessionManager/AreaInfo/<n>@CityName` (UTF-16) or `@CityNameGuid` (stock name) |
| Active session | `MetaGameManager/PeerToSessionMap/<1>@CurrentlyActiveSession` |
| Triggers | `MetaGameManager/ConditionManager/Conditions`, with their actions (`UnlockAssetGUID`, `UnhideAssetGUID`) |
| Streets and rails | session: `GameSessionManager/WorldManager/StreetMap`. They are **not** objects |
| Rail topology | session: `AreaManager_N/AreaRailwayManager/RailwayNodeGraph` (nodes with int32 x, z `Position` and `IsPersistent`) |
| Removed props | session: `WorldManager/RemovedProps` |

- **StreetMap:** `x`, `y` (int32) and `IDVar` = x*y bytes of street InternalID (row-major, index z*x + x), followed by x*y uint32 variation values.
- **RemovedProps** is a per-tile bitmap of the map size (2880 squared on the Orient map), least significant bit first, index z*W + x. Construction clears the footprint plus ring 1 fully and ring 2 partly.
- There is no stored building-occupancy grid. `PathManager` is empty.

### Finding an island by its player-visible name

Take the entry `AreaInfo/<n>`: the name is in `@CityName`, or look up `@CityNameGuid` in the texts (Orient: `data/config/gui/texts_english.xml`, for example Mharesh 1404000089, Rasha 1404000067, Fraita 1404000104, Tabarya 1404000073). The area ID is that entry's `PassiveTrade@AreaID`, which can be
**2 bytes** long. The buildings are then under `AreaManagers/AreaManager_<AreaID>`. The island file is in the template element's `MapFilePath`.

### Matching a built mine to its island slot

A mine on a slot appears as the deposit plus the built mine at the same Position (Orient silver: 1404001281 + 1404001300). No other copy of the position exists. Convert island to session coordinates with

```
session = Element Position + R(local)
Rotation90  0: (x, z)    1: (S-z, x)    2: (S-x, S-z)    3: (z, S-x)      S = island size
```

Trying all four rotations and taking the one that matches also works.

### Unlock table

`MetaGameManager/ParticipantUnlockManager/UnlockData/Data/<1>` holds `value@id` (participant, human = 0) and `LockState` pairs: an unnamed int32 GUID followed by `value/value@value`.

| Entry | Meaning |
|---|---|
| GUID **absent** | **unlocked** |
| 0 | still locked |
| 1 | not "locked": an unlocked asset that a later UnhideAssets touched got 1 and stayed buildable |
| 2 | unclear |

Proof: in one save the human's farmer residence and a test-unlocked session were absent, while the investor residence and never-unlocked towers were 0. The table stores only member GUIDs, never the AssetPool GUID. The human's table lists only touched assets (about 1,900 entries, AIs about 5,600).

### AI records

In the session document, the object with `ConstructionAI@SessionGUID` and `ParentParticipantID` holds:

- `Settlement/SettleHandler/SettleMission`: assigned ship, `SettleLocation@AreaID`, `KontorPos`, `KontorRot`
- `BuildabilityCache/CachePerIsland/<area>/CoastErros` (spelled so): failed kontor coast spots

### Mod list of a save

Block `gamesetup.a7s` (zlib -> FileDB), `GameSetupManager`: `ActiveMods` = repeated `ModId` attributes, uint32 **mod.io ids**; `ActiveLocalMods` = ModID strings of manually installed mods (folder name if there is no ModID). The same data is in `header.a7s` under `CorporationProfile/GameSetup`.
**Read this list instead of guessing the mods from asset GUIDs.**

## Do not move built objects in saves

A save in which built mines were moved in place was broken; the cause is unknown. **Fix the island files and test in a new game.** These format facts are still right, for reference:

- Fixed-size attributes such as `Position` (3x float32) can be overwritten inside the inflated outer document at BinaryData offset + inner offset, without any size or offset changes.
- To replace the data block: keep the bytes before `data.a7s`, write new zlib data, then the directory entry with the new compressed and full size, then the block header with next = EOF, and patch the previous block's `next`.

What does reach a running game is listed in [island-files.md](../islands-and-terrain/island-files.md).

## Finding a stored trigger

To see a stored trigger,
search its GUID as little-endian int32; the GUIDs of its conditions and actions follow within a few hundred bytes.

File format details, street IDs and the save cache: [savegame-format-and-street-ids.md](savegame-format-and-street-ids.md).
