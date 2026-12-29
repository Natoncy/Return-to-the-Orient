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

## Sitting figures

A figure that sits needs something to sit on in the model. The animation alone leaves it in the air. Measured on vanilla files (the resident sit clips and the Arctic canteen `service_colony03_02`):

- Sitting is sequence 5500 / 5501 (`m_normal_sitdown_variant_02_01/02`, `f_normal_sitdown01/02`). In a `.fc` it shows as element 1 (`m_IdleSequenceID`) or in the binary list of element 12.
- The clip's origin is at the **feet**. The hips are 0.112 mesh units behind it, the underside of the thighs 0.124 to 0.135 above it.
- A building's figure is drawn at 0.55 (element 9 of its Loop0) times the folder scale, 1.3 close up ([own-figures.md](own-figures.md)). In tiles: the seat's top is **0.09 above the dummy**, the hips are **0.08 behind it**, against the direction the dummy faces.
- The canteen agrees: each of its eight guests has a bench 0.09 high from 0.10 to 0.02 behind the dummy, and the table 0.02 in front of it, 0.18 high. So a seat ends just behind the dummy, and a table over the feet is fine if its underside is 0.16 or more above the floor.
- The folder scale grows to 2.0 with the camera's distance, about the feet. A figure that fits close up sinks into its seat from far away. Vanilla has that too.
- **A building that takes over another building's `.fc` under a new model keeps the sitters and loses their benches.** List the dummies at which a sit sequence plays (where the figure starts, or the last walk target before it) and give each one a seat.
- A seat higher than 0.09: raising the dummy by half the difference splits the error between sinking in and hanging feet.
- Offline check per sitting dummy: the model's top at the point 0.08 behind it must lie 0.09 above it (0.035 either way was used as the limit), and nothing may reach between 0.035 and 0.13 above the dummy 0.02 in front of it. Run the same check on the vanilla building first: it must come out clean.
- Street walkers sit as well: `DummySit` in a FeedbackUnitClass's `AllowedReactions` uses dummies named `feedback_sit_N` in a `.fc` (`DummyIdentifier` `sit`). The other dummy reactions follow the same naming: `feedback_talk`, `feedback_react`, `feedback_trade`, `feedback_pray`, `feedback_fish`, `feedback_celebrate`, `feedback_workThink`, `feedback_workWall`. A building without such dummies offers walkers no seat.
- `DummySit` has `ApproachInDummyDirection` 0 and lasts 10 to 25 s (FeedbackParametersGlobal `InteractionInfos`). Children's classes usually lack it.
- Element 9's factor is per figure: 0.5 for nearly all vanilla actors, 0.45 to 0.6 for a few. Walkers use `UnitScaleFactor` 0.5. Read it per actor when you check.
- **Vanilla figures perch.** The thighs slope down to the knees. On a 0.09 seat the thighs lie on it and the seat of the body (0.048 mesh units under the pelvis joint) is 0.02 to 0.045 above it. A seat 0.115 high carries the body itself; the thighs then dip up to 0.02 into its front edge, which does not show. Checked on vanilla's hospital, town hall and police station benches.
- Pelvis joint above the feet / hips behind them, in mesh units, while seated:

| Clip | Sequence | Up | Behind |
|---|---|---|---|
| `m_normal_sitdown_variant_02_01`, `m_normal_sit_still_01` | 5500, 5502 | 0.234 | 0.112 |
| `m_normal_sitdown_variant_02_02` | 5501 | 0.248 | 0.112 |
| `m_normal_sitdown02` | 5501 on some figures | 0.206 | 0.130 |
| `f_normal_sitdown01` / `02`, `f_normal_sit_still_01` | 5500 / 5501, 5502 | 0.236 | 0.062 |
| `m_large_sitdown01` | 5500 | 0.204 | 0.102 |
| `m_small_sitdown02` | 5501 | 0.139 | 0.062 |

  Standing, the pelvis is at 0.33 (men), 0.35 (women), 0.21 (children). So women sit 0.03 further forward on the same seat, and a seat made for adults is too high for a child.
- **Vanilla has no clip for sitting on the ground.** All of the above hold the hips at bench height. The others found: `castaway_norm_sit_01..03` (on a lifeboat's thwart, pelvis 0.18 to 0.205), `sitting_beach_m_chair_01/02` (lying in a deck chair), `m_resident_normal_kneel` / `f_resident_normal_kneel` (kneeling, pelvis 0.15, from the quest units). A people that should sit on mats needs seats anyway, or clips of its own.
- A figure in a folder that `unit_scales.xml` does not name, sized 1.3 in its `.cfg`, is as large as a vanilla figure close up and needs the same seats. It does not grow with the camera's distance, so it never sinks in.
- **Adding seats without touching the model:** write the seats of a building into one small mesh of their own, each at its place and at the height of its floor, and name it as a second MODEL in the `.cfg` with the building's own `ADJUST_TO_TERRAIN_HEIGHT`. The height must be in the mesh: a MODEL that follows the terrain ignores the Y of its transform. Give the sitters `HeightAdaptationMode` 1 on land so both follow the ground.
- Vanilla lowers a sitter's dummy to meet a low bench (the hospital's are 0.03 under the floor). The feet go into the ground by that much.
- A script that places seats needs, per sitter: level floor under seat and feet, nothing of the model from the seat's back to the toes up to head height (0.4 with a topknot or hat), 0.24 to the next figure, off the ways the others walk. Prefer a seat the model already has under the hips; then the nearest free place.
- Do not judge "seated" by the dummy's name (`sitting_worker`, `static_inspector`): read the sequences its actor plays.
- The measures come from vanilla files and offline renders. Not confirmed in game with a mod's own model when written.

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
