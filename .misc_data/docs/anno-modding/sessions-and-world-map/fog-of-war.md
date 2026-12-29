# Fog of war as in the vanilla Arctic

Where the fog in the Arctic's northern corner is defined, how to add it to any session, and how to clear it for good.

## Where it is defined

- Shape: the map's `.a7t` (inner `gamedata.data`), `GameSessionManager`: `SessionSettings/HasFogOfWarGrid` = 01 and
  `WorldManager/FogOfWarGrid` {x, y = map size as int32, bits}. One bit per tile, row by row in y, x / 8 bytes per row, lowest bit
  first, 1 = fog. In the vanilla file the grid is the first child of WorldManager. `data/dlc03/sessions/maps/colony_03_sp/colony_03_sp.a7t` is the
  only one of 93 vanilla `.a7t` files that has it.
- Look: the Session asset's `<Undiscover>` (vanilla Arctic session 180045: `MaxHeight` 100, `UndiscoverTint` -4203521 = RGB 191 219 255). Shaders:
  `include/functions_undiscovered.fxh` (flat tint, fades out from MaxHeight to MaxHeight + 11), `fx/undiscovered.fx` (moving
  cloud noise, hard-coded to fade out at ground 14 - 25), `fx/undiscovered_blur.fx` (11 x 11 blur of the mask's edge).
- Behaviour: asset 140477 DiscoveryBalancing, `FogOfWarDiscoverRadius` 30. Objects up to 40 tiles outside the fog clear it
  too. Cells are hidden again once nothing is near.

## Using it in another session (confirmed in game)

- Writing the two entries into any map's `.a7t` works. The program looks for the island label `arctic_continental_island` only in
  session 180045 (or 180101, which is not in the assets); other sessions get island -1 and the grid is still read. What that
  island ID is for, and where HasFogOfWarGrid is tested, was not found out.
- `MaxHeight` is not a thickness. The fog is a tint on the surface; MaxHeight only lets ground above it show. Terrain that ends below
  MaxHeight is covered completely (120 over ground up to 116 shows next to nothing; about 60 - 80 would let summits
  stand out). High ground gets only the flat tint, no drifting clouds.
- Small grey slivers in the fog were seen once; cause unknown.
- Map sides on screen (compass table in [map-templates.md](map-templates.md)): north-west edge = highest y, west corner = low x / high y, north corner = high x / high y,
  east corner = high x / low y.

## Clearing it for good

No action edits the grid. Vanilla's Arctic quests keep a place open with a flare object (117437, 117630, 117631, 117642, 117643):
- `QuestObject/FogOfWarSpecialDiscovery` = radius in tiles; the circle stays open while the object exists, and only if
  `ActionSpawnObjects` made it (an object placed on the map does nothing).
- Spawn place: the action's `SpawnArea` = `ForceContextPosition` with the `ContextGUID` of an invisible PositionMarker that stands on the map
  (vanilla examples 117228, 117229, 117492). The marker is found by GUID, so one marker asset per place.
- The marker must stand in the fog or within 40 tiles of it, or the circle is not kept.
- The editor's maximum radius is 100, the game's code has none. Few large circles cost less than many small ones (every cleared tile is
  tested against them). For a straight edge towards remaining fog, put many circles in a line, their radius away from it.
- The circle also uncovers ground that is not fogged but not discovered yet.
- A large single circle (radius 1470 over a 2048 map) is built from this rule; not confirmed in game when written.

Fog and markers are part of the map: they need a new game, or a save that has not created the session yet.
