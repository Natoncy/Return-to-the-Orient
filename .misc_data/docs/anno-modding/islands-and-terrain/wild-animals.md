# Wild animals: which species appear on an island

How the game picks herds and bird flocks, and how to restrict or place them. The rules were read from the data files; the points marked "seen in game" were tested.

## How auto-spawning chooses

- Species filter on each herd or flock asset: `AnimalBase/AutoSpawn_Regions` (region enum), `AutoSpawn_AmbientZones` (North / South; where the zone comes from was not found in island, map or ambient files) and `AutoSpawn_RelativeProbability`. The template default for regions is `Moderate;Colony01`.
- There is **no species list per session**. A mod with its own region value can filter by it (Return to the Orient: dromedary herd 1404000174 with `AutoSpawn_Regions` `Mod3`, plus `;Mod3` added to some vanilla animals). A mod whose session uses a vanilla region gets that region's animals.
- The region asset (5000000 and so on) names an `AnimalDescription`: Moderate 140492, New World 141553, Arctic, Africa 118236. It holds densities only, plus `SpecialIslandTreatment/Item` with `IslandAsset`, `AllowHerdAutoSpawning` and `AllowBirdFlockAutoSpawning`: a switch per island, no species.
- `IslandAsset` is an asset of the template `Island` whose `NameOfIsland` is the island's map label. Decoration islands need such an asset too if they are to be listed.
- `SpecialIslandTreatment` does not exist in vanilla's 140492. Add it conditionally, then add items, so two mods can share it.

## Hand-placed animals

- Island files: gamedata `AnimalManager` holds only `HerdAreas` / `HerdGrid`, the places herds may walk.
- Herds and flocks can also be placed as `EditorObject` with the herd asset's GUID. Placed animals ignore region and probability. Seen in game: placed parrots and donkeys appear.
- Vanilla's gorilla herd 1000074 has probability 0 and exists only where placed (11 on `colony01_l_04`). A copy with probability 0 therefore appears only where you place it.
- Copied vanilla islands bring their placed animals along, for example goat 1003248, deer 1000938, bear 1003224, wild horse 1003226, seagull 1000071 and crow 103043 on `moderate_s_02/03/06/07/10`, `moderate_d_13` and `moderate_3rdparty07_01`; `colony01_s_01` has a gorilla.
- FishFlock Small_Lake 80108 belongs to lakes: [lakes-irrigation-river-slots.md](lakes-irrigation-river-slots.md).
- A savegame keeps the animals it already has. Test with a new game.

## Recipe: only chosen animals on your islands

1. List every map island in `SpecialIslandTreatment` with both switches 0.
2. In the island copies, swap the GUIDs of placed animals you do not want.
3. Add a herd to every herd area without one, and one flock per group at the largest herd areas (copy a placed object, new ID, see [island-files.md](island-files.md)).
4. Make it idempotent, so hand edits to the islands survive.

## Useful GUIDs

| GUID | Animal |
|---|---|
| 1003248 | goat herd |
| 1003226 | wild horse herd (contains a unicorn cfg) |
| 1003229 | wisent herd |
| 1003225 / 1003228 / 101326 / 1003227 | elk / wolf / fox / sheep |
| 102440 / 1000076 / 102441 | parrots: lime green and yellow / pink and yellow / purple and lime green |
| 1003237 | pigeon |
| 1000071 / 102443 | seagull / New World seagull |
| 1003250 / 1003240 / 1003241 / 103043 | pelican / vulture / stork / crow |
| 1000041 / 1000135 / 1000141 | pig / cattle / horse: template `LandAnimal` (farm walkers), there is no vanilla herd |

Farm animals as wild herds: copy a vanilla `Herd` (goat, wisent, wild horse) and replace its `AnimalCFGs` with the files from the LandAnimal's `Object/Variations`, probability 0. A pig herd made from the goat herd keeps the goat's audio loop. Not confirmed in game: whether pig and cattle models animate correctly as herds, and where pelicans end up.
