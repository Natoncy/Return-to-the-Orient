# Harbour and coast buildings: areas, paved quay, heights

What a fishery, harbour building or trading post needs so that it can be built on the coast, how the game paves and cuts the quay, and at what heights things stand. Read from vanilla files; the quay behaviour and the sea level were corrected after looking at models in game.

## Asset

- A fishery is a `FactoryBuilding7` with `Building/TerrainType = Water_Including_Coast` and `Blocking` = `GroundDecalAsset` + `GroundDecalInvisible` + `GroundDecalAssetExtra 100691` + `HasBuildingBaseTiles 1`. The template FactoryBuilding7 adds nothing for the coast by itself.
- The quay is the GroundDecalAsset: Old World 100446 / 101008, New World 102460 / 102459. Which pair a region or building lays: [buildings-quays-rails-monuments.md](../assets-and-modops/buildings-quays-rails-monuments.md).
- Enbesa and Arctic coast buildings use TerrainType `Coast`.
- Template `HarborOrnament` exists (Water_Including_Coast, AllowChangeVariation, quay 601492 / 601493, BlockWater). `OrnamentalBuilding` also has AllowChangeVariation 1.

## .ifo of the Old World Fishery (`coastal_01`)

+x points out to sea.

| Element | Where |
|---|---|
| BuildBlocker | x -2..9, z ±2.5 (11 x 5) |
| QuayArea | x -2..2 over the full width, plus two arms x 2..4 at \|z\| 1.5..2.5 |
| InvisibleQuayArea | x 1..2, \|z\| < 1.5 |
| WaterBlocker | x 2..9 |
| ExtraBlocker | x 4..7, \|z\| < 0.5 (its jetty) |
| PriorityFeedbackBlocker | round the house; no plain FeedbackBlocker |
| Dummies | `harbourblock01` (11.5, 0, 0), `transporter_spawn`, `special_feedback_loading`, `GeneratedItemSlot` |

New World and Enbesa fisheries follow the same idea with the quay to x 3 and the plot to x 9 / 14. The Fishery's mesh sits at a config offset of x +1, so its low jetty root is at x 2..3, not in the invisible row.

## Local axis: +x is the sea

- In the local frame of coastal and harbour buildings, **+x points to the sea** and the engine's shoreline is at about x = 0.
- Examples: a pearl diver derived from a fishery has land at −3..0 and its pier and WaterBlocker at 1..11. The `InvisibleQuayArea` of `kontor_01` starts at x 0.
- **To push a building towards the sea,** add to x in every `.ifo` position and in the `.cfg` (`Center.x`, `MeshCenter.x` and every `Position.x`: MODEL transforms, flags). Leave the `.rdm` alone.
- `<WaterBlocker>` only blocks ships, see [water-cutouts-and-canal-pipes.md](water-cutouts-and-canal-pipes.md).

## The quay is a tile system and is paved everywhere

**Every tile of QuayArea and of InvisibleQuayArea gets a piece of paved quay.** "Invisible" only means without the fence (config `special/quay_system_01/props_no_fence`). The pieces come from assets 100446 "Quay System Base" and 101008 "... Invisible" and are chosen by their neighbours (`data/config/street/quay_new.txt`, an 8 x 8 tile sheet; 601492 / 601493 "full corners" use `quay_base.txt`).

So a model lays **no ground of its own** on quay tiles and brings no ground decal. The settle-island ghost does not draw the quay ([ground-decals.md](../textures-and-icons/ground-decals.md)). Where two harbour buildings adjoin, their quays join.

Measured on the tile meshes at paving height:

- Along a free edge the paving ends **0.16 inside** the tile line.
- A corner tile (free on two meeting sides, quay on the other two and diagonally inwards) is **cut off**: less than its inner half remains. With u and v the distances from the two free edges, there is paving only where u + v >= 1.16.
- An arm one tile wide is 0.68 wide, ends 0.16 early and has both end corners cut by 0.2.
- A single tile is an octagon.

Rule: keep the outer triangle of every corner tile free of props, posts and roof corners **at all heights**, otherwise they float over water. Vanilla trading posts hide these corners under their own platform meshes.

### Quay areas (QuayArea + InvisibleQuayArea together)

| Building | Tiles |
|---|---|
| Fishery | x -2..2 full width + arms x 2..4 at \|z\| 1.5..2.5 |
| Trading post level 1 | x -2..5 over z ±3.5 + arms x 5..7 at \|z\| 2.5..3.5 (QuayArea says 4.5, the invisible area and vanilla's platform say 5: not confirmed in game) |
| Level 2 | x -2..4 full; tongue x 4..6, \|z\| < 1.5, plus tile (6..7, 0.5..1.5); wide arm x 4..8, z -3.5..-1.5; narrow arm x 4..8, z 2.5..3.5 |
| Levels 3 and 4 | x -2..4 full + arms x 4..8 at \|z\| 2.5..3.5 |
| Depot (10 x 4, x -3..7), harbourmaster (4 x 4), repair crane (5 x 5) | the whole plot |

Trading post plots: x -2..7 (level 1) or 8 over z ±3.5 plus a tongue to x 9 over z ±2.5. Ships moor at `loadingpier01` (10, 0, 0).

## Heights

- **The sea surface is 0.55 below a harbour building's y = 0.** The game sets every harbour and coast building that high over the sea: asset 2001241 `BuildingBaseTiles`, values `HarbourBaseHeight` / `HarbourTerrainHeight` / `HarbourFeedbackHeight` 0.55; island sea level is height 0.
- Do not measure this from objects placed on a trader island: those stand 0.75 to 0.84 up. Models built for 0.75 sat partly under water on a player's quay. Look for game constants in assets.xml before measuring placed objects.
- Vanilla jetty tops: Old World -0.2 (0.35 over the sea, its fishers at -0.19 to -0.21, nothing lower than the bearers at -0.45), New World -0.26, Enbesa -0.41. Piles reach down to -2.1.
- Waves and foam reach about 0.15 to 0.2 over the still surface. A deck 0.15 above it was awash, 0.25 barely clear. What people stand on should lie at 0.25 or more above the sea.
- A floating open boat needs floor boards or cargo above the water, or the sea shows inside the hull.

## Trading post cannon and war flag

- Template HarborWarehouse7 `Attacker/Turrets` = `special/harbor_04/harbor_04_turret.cfg` (TurnSpan 360) at the `.ifo` dummy `turret_0`; the war flag stands at `warflag`.
- Vanilla's places are on vanilla's own platform: level 1 (5.87, -1.01), level 2 (6.71, -2.54), levels 3 and 4 (6.85, -2.04). At 1, 3 and 4 that is beside the quay, over water. A model without that platform must move the dummies in its own `.ifo` (vanilla's pirate skin does so at level 1).
- Size: ring about 0.9 across, the barrel reaches 1.2 from the pivot, two gunners stand 0.4 behind it; it rests pointing +x. Keep that circle free of props.

## Fishery .fc

- `fishing_0..5` are the waypoints of **one** walking fisher (jetty end, quay, house, quay, jetty), not six anglers.
- `walk_0..6` = another round on the quay; `random_fisher_0..2` = standing fishers on the jetty.
- `fish_n` / `static_fish_n` = fish in its basin, `seagull_n`, `seagull_fly_n`, `feedback_ship_0` = in the water beside the jetty (4.8, 0, -1.9); `feedback_workFloor`, `feedback_sit` are generic.

A coastal building is easiest to make on the Fishery's plot with the Fishery's `.ifo` areas and `.fc`, only moving waypoints and dummies.
