# Placing people on a building

How to find good feedback spots for a building that has none. General method and lessons; the Orient spot list is in [orient-building-people.md](https://github.com/Natoncy/Return-to-the-Orient/blob/develop/.misc_data/docs/feedback-units-and-audio/orient-building-people.md).

## Where spots come from

1. **1404 script dummies**, if the building is a 1404 conversion (conversion rule in [converting-1404-units.md](converting-1404-units.md)). Not every 1404 building has them: residences have none, and farmers worked on field "work" dummies, not at the building.
2. **A top-down height map** of the `.cfg`. Follow FILE sub-cfgs, handle several blockers, drop cloth meshes.
   - Ground spots: clear ground inside the BuildBlocker, next to a wall.
   - Roof spots: flat patches without cloth.
   - Render the result with the spots marked before you install it.
3. **A twin building.** If a building is a reskin or mirror of another, diff the two height maps. 0 cells different → reuse the spots, or mirror them (x → -x, yaw → 180° - yaw).

## Lessons

- Check 1404 "center" dummies against fountains in the height map.
- Height maps can lie: invisible tall geometry over open ground, mirrored meshes that read unreliably, models with lod2-only meshes that a lod0 render misses.
- An in-game top-down screenshot can be registered instead. In the case used: screen right = +x, screen down = -z, about 200 px per metre. Measure your own.
- A hammering figure must stand very close to its object (0.08 from the mesh outline at hammer height).
- Minimum distances between places and walks: "Figures standing inside each other" in [fc-file-format.md](fc-file-format.md). Free cells can come from the same scan that makes the walkable ground: [blockers-and-gates.md](../models/blockers-and-gates.md).
- Keep workers who swing tools at least 0.9 m apart. Clearances of 0.14-0.24 m to walls were accepted.
- On crowded footprints, spots slightly outside the blocker (0.25-0.35 m) work for customers and visitors.
- If a building model was shifted along an axis, its original dummies did not move with it.
- Terrain mode: see HeightAdaptationMode in [fc-file-format.md](fc-file-format.md).

## Loops that look right

| Role | Loop |
|---|---|
| Prayer | 1021 |
| Talk / look at | 1010, 1011 / 1040 |
| Customer | buy 2201, stand, talk, look |
| Bench worker | 3003, 3004 |
| Hard labour | 3009 sledgehammer |
| Children | 1000, 1001, 1030 |

Do not mix units that only have a few sequences (traders, special workers) into talk loops.

If props or people hover: `ADJUST_TO_TERRAIN_HEIGHT` 1 on a MODEL drops its transform Y, so a lift set there has no effect. The offset must be baked into the mesh: [terrain-adaption.md](../models/terrain-adaption.md).
