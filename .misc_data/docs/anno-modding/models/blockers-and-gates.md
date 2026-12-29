# Blockers, walkable ground, gates and dragged fences

What BuildBlocker, FeedbackBlocker and the other `.ifo` areas mean, how to generate walkable ground, how vanilla builds gates with a free passage and walls that join. Read it whenever you write an `.ifo`; connectors, hitboxes and the cart marker are in [ifo-files.md](ifo-files.md).

## FeedbackBlocker means "people CAN walk here"

**A `<FeedbackBlocker>` polygon marks ground that passers-by (feedback units) and the player in first person may walk on. It does not block them.** The name suggests the opposite and it is an easy mistake.

- Evidence: on ten vanilla buildings only 0 to 7 % of the FeedbackBlocker area lies on something solid. Vanilla draws bands along the plot's edge (0.25 to 0.5 wide, on a 0.25 grid) plus free yards, never over the building.
- The New World market is one polygon = the whole plot (a plaza), plus 11 PriorityFeedbackBlocker polygons whose meaning is not established.
- Of 431 vanilla buildings 339 have FeedbackBlockers only, 16 have PriorityFeedbackBlockers; the median share of the plot is 62 %.
- Symptoms when it is inverted (polygons round the solid parts): in first person you cannot walk on or around the building, and people of the `.fc` get pushed to the same rim points and stand inside each other.

- First person should reach everywhere units can wander, so interiors use the same polygons: [building-interiors.md](building-interiors.md).
- Not known: whether first-person walkers follow the height of platforms.

### Generating it from the geometry

1. Scan the lod0 mesh in 5 cm cells.
2. Level surfaces up to 0.34 high and at least 1 tile² with room to stand are floors people walk on at that height.
3. Anything between 0.10 and 0.36 above floor or ground is in the way, except things smaller than 12 cells (posts, poles).
4. Closed-in ground counts as blocked. Also mark ground nobody should cross although nothing tall stands there.
5. FeedbackBlockers = the free ground reachable from the plot's edge, written as overlapping rectangles (up to 48, largest first, 0.1 grid).
6. Put the `.fc`'s people on the nearest free cell: 0.16 apart when standing, 0.08 for waypoints. Distances and faults to check: [fc-file-format.md](../figures-and-feedback/fc-file-format.md).

Draw the plot from above with polygons and people before testing in game.

## The other areas

- **BuildBlocker** = the plot. The size of a residence or public building is only the `.ifo`'s BuildBlocker; enlarging one from 6x4 to 6x5 needed no change in the asset. For an ornament the asset's OrnamentUnit has to match it.
- **IntersectBox** = click box, one per solid part. Fitting them: [ifo-files.md](ifo-files.md).
- Dummies: `infolayer` (icons above the building), `transporter_spawn` (cart), `quest_spawn_0`, `turret_0`, `warflag`, and so on.
- Harbour areas (QuayArea, WaterBlocker ...): see [coast-buildings-and-quay.md](coast-buildings-and-quay.md).

## Gates with a free middle tile

Vanilla pattern (Old Town gate, asset 6007, DLC `cdlc09`, `wall_gate_v01`):

- `.ifo` with two BuildBlockers on the outer tiles and a FeedbackBlocker on the middle tile (the walk-through).
- Two terrain decals, at x -1 and +1, none on the free tile ([ground-decals.md](../textures-and-icons/ground-decals.md)).
- The asset is a plain ornament with the arch `Blocking` and `OrnamentUnit` 3. It has **no** InfluencedByNeighbors, no variation pools and no random rotation. The dragged wall lists the gate in its own neighbour joins, not the other way round.
- The player can then build a road through it.

Other vanilla 3x1 gates with a free middle tile: 269784 (industrial wall gate), 25168 (Hacienda gate), 9334 (CDLC10 WallsGate), 41521 (CDLC15 fence gate). 6009 is the large 4x1 gate with only the outer tiles blocked.

## Dragged walls and fences

- Ornament donors that work: Enbesan Fence 130703 (dragged), its gate 130708 (three tiles in a row, middle free for a road), campfire 130722 (single ornament), plain one-tile ornament 102104.
- One model per tile, picked and turned by the game from the neighbours. The order of the asset's Variations is **straight, end, corner, cross, tee**. The edges they reach (measured): straight +x -x, end -x, corner +x -z, cross all four, tee +x -x -z.
- A sixth piece for a tile without neighbours is named by the asset's DontCare pool (Variation 5).
- `InfluencedByNeighbors` lists the assets a piece joins to.
- Arms must end exactly at 0.5 from the tile's middle (the tile edge), with the same cross-section in every piece.
- Walls whose sections can be demolished need **closed ends**, or the player looks into the hollow mesh.
