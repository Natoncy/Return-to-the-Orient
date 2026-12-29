# Building new islands that look and work like vanilla

Measured shapes and practical lessons from generated, converted and hand-made islands: shores, harbour beaches, building land, and defects seen in game with their causes. Status is given where something was not confirmed in game.

## Getting an island into the game

- Add `RandomIsland` assets with `ModOp Type="addNextSibling"`. The asset has no size field; the size comes from the map file.
- To test one island quickly, point the existing `RandomIsland` assets of the same size at your file.
- Newly generated islands with slots and props loaded and worked in game.
- On a shipped island of the right size, replace the fields instead of writing all files from nothing. Then reset the leftover layers (list in [island-files.md](island-files.md)).
- Placing it in a session: [map-templates.md](../sessions-and-world-map/map-templates.md). Size limits and land wider than 768 tiles: [terrain-height-and-meshes.md](terrain-height-and-meshes.md).

## Vanilla shore profile

Low shores of all regions, and the beaches of large islands measured separately (they agree):

| Distance from the waterline | Low shores | Trading post beaches |
|---|---|---|
| 8 tiles out | | -2 m |
| 5 tiles out | -1.7 m | |
| 3 tiles out | | -1.1 m |
| 1 tile out | -0.36 m | |
| 1 tile in | 0.22 m | |
| 3 to 14 tiles in | 0.5 m, then almost level (median 0.5-0.7 m, 75 % below about 1.0 m) | 0.5 m at three tiles, then level |

## Coasts a trading post can be placed on

Measured on vanilla large islands and Crown Falls.

**Symptom:** no place for a trading post, although there is buildable shore. Ragged coasts with short pieces of buildable shore and zigzag Coastline objects on the waterline are not enough.

- **Beaches:** three per large vanilla island (35-87 tiles long; Crown Falls 65-120). Nearly straight, facing a direction of the grid, bends under about 20 degrees. A trading post fits at 80-95 % of the places along them.
- **Trading post** (1010517): 7 tiles wide, from 2 tiles behind its origin to 9 in front (the last 2 only 5 wide, `kontor_01.ifo`). Every tile must have AreaID 8193 and not be river; back on land, front in water.
- **Coastline object** (1003910), one per beach: points 5-12 tiles apart, about 2.5 tiles INLAND of the waterline at 0.3-0.5 m, `d` = the seaward grid direction on every point.
- **The tiles the waterline crosses count too:** vanilla gives them AreaID 8193 and the dry bit. A script that tests one corner per tile for "above water" leaves a strip one tile wide out, and then a trading post fits nowhere (0 of 72 places on a beach copied exactly, 70 with the strip).
- Practical: building land down to the waterline without a gap, at least 15 tiles of harbour water in front, no props on the sand or in that water, no rocks behind it.
- Whether the game itself needs the Coastline objects was never isolated; both were fixed together.
- **Test after every coast change:** slide the 7 x 11 footprint along each beach in the exported files and count the places that fit; run the same test on a vanilla island for comparison.

## New islands as a collage of vanilla pieces

Whole mountains, coasts and beaches cut from shipped islands, turned by quarter turns, moved up or down and joined. Looks far more natural than generated mountains. Checked on the written files and in pictures, not yet in game.

- **What a quarter turn changes** (+x becomes -z, `np.rot90` of arrays indexed [z, x]): positions and path points turn; `Direction` gets smaller by pi/2; mesh `Orientation` is multiplied from the left with a yaw of +90 degrees; the path vectors `i`, `o`, `d` turn; `u0` and `w` of a river stay. Rivers and coastlines have their points in the world and take no `Direction`.
- **Carry objects whole.** Copy the complete object (mine slot with its work area and cart path, river, waterfall, coastline) and only move it; heights follow the new ground. Cut a coastline to the part of its piece that shows.
- **Joints:** let each point belong to one piece, move both sides by half the height difference and fade that out over about 45 tiles, then smooth 2 tiles. Wide cross-fading makes ledges, because it mixes in ground from beyond a piece's outline.
- **Raising or lowering a mountain:** change only its smoothed height (blur of about 9 tiles). Scaling the full height turns the foot into a smooth dome.
- **A mountain that ends at its window's edge** must sink below its neighbour before that edge, along a wandering line, so that the visible foot is a contour. Cut off while still a few metres higher, it ends in a dead straight cliff. Hill-shaded close-ups without colours show such lines at once.
- **Snow and pale peak rock** must follow the height on the new map, or they end in straight lines where a mountain was lowered.
- **Under water** a piece's shallows must run out before its window ends, or a straight step shows through the water.
- **Building land must stay one area.** Joined pieces leave plains behind cliffs and flat pockets high in the mountains. Test it on the finished map: tiles side by side, or a straight line over a river the player can bridge (lying on the same river is not enough, it may fall over a cliff in between). Join large parts with a gentle ramp, give small pockets no building land.
- **Coasts that are only a cut edge** need a new shore; an uneven beach 13-42 tiles deep, wider where the cut was higher, looks natural.
- Crown Falls carries props from its own DLC (three cypresses, one rock). Replace them if the mod should run without it.
- Tiles far outside the playable area can do without fine height pages (no level 0 beyond about 48 tiles, no level 1 beyond 160) and with a coarser mesh. That saves more than half of the file size.

## Which land vanilla makes buildable (AreaID 8193)

- 90-98 % of flat (slope up to 0.22), dry ground, whatever its material, as one connected part, with slopes up to about 0.4 where needed.
- Building land reaches the waterline on flat shores: about two thirds of the first land tiles, where the slope is about 0.3.
- Harbour water is about `n^2 / 30` tiles for map size n: 4,700-5,000 on a 384 map, 1,300 on a 192 map.
- The harbour strip must cover bays too. Water further from every shore than the strip width shows in game as a hole in the harbour area.
- Method that worked: take the flat ground, close small gaps, join the parts with corridors along the cheapest paths, and guarantee room for a Sky Trading Post (10 x 15 tiles with the Old and New World model, 12 x 16 in the Arctic).
- Enbesa and the Return to the Orient islands use terraced flat building land.

## Defects seen in game and their causes

| Symptom | Cause and fix |
|---|---|
| Dry river bed | `WaterInfos` opacity missing ([lakes-irrigation-river-slots.md](lakes-irrigation-river-slots.md)) |
| Mountains are smooth domes | no fine detail in height page levels 0 and 1 |
| Smooth rock cones around mines | mine site pasted with a wide height blend. Take whole rocks, blend only the broad shape, and first look for places whose ground already fits the site |
| Grey instead of sandy beach | Old World material ID 23 or 1 used instead of 20 |
| One flat ground colour | material set shipped as `.xml` ([ground-materials-and-reskinning.md](ground-materials-and-reskinning.md)) |
| Streaked walls at the map edge | edge values repeated beyond the source. Mirror the data instead and fade over about 48 tiles |
| Block-shaped underwater walls | source sea floor with steps. Blend ground deeper than 2 m into a blurred copy (sigma 4 tiles) and drop fine detail there |

The fixes for river water, mountains and mines were not yet seen in game when this was written.

## Terrain taken from another source

- Keep the open sea sloping: a flat filler floor that meets sculpted ground makes stair-step walls that clear water shows. A 16-tile slope kept to -1 m or lower hides it and leaves the real ground untouched.
- Extend the active map over all ground above your sea floor value, then recompute `ActiveMapRect`.
- Do not paste mine sites into ground that must stay unchanged. They cut into it.
- Reusing Old World materials on foreign terrain gave a near-vanilla look: copy header, tiling and sharpness from `terra_01`, keep the source's painting.
