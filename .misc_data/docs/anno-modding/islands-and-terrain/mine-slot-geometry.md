# Mine slot geometry

How mine slots, their work areas and the terrain fit together, measured on vanilla islands, and how to move a slot. The Orient's own slots are in [orient-mine-slots.md](https://github.com/Natoncy/Return-to-the-Orient/blob/develop/.misc_data/docs/islands-and-maps/orient-mine-slots.md).

Format facts: [island-files.md](island-files.md). Cart paths and cutouts in general: [paths-and-terrain-cutouts.md](paths-and-terrain-cutouts.md).

## Slot GUIDs per region

| Region | Mine slot | Work area |
|---|---|---|
| Old World, Enbesa-based islands | 1000029 | 100419 cave (1000253 mountain exists too) |
| New World | also 614 | 618; the cart path ends on the slot itself |
| Arctic | 116037 | 1000253 mountain |

Return to the Orient's islands have mine entrances without cart paths.

## How a mine slot is built

- An island mine is a placeholder **1000029** plus a cave work-area slot **100419** in the same `ObjectFolderID`. The cave slot is where the quarry is drawn. The generator replaces the placeholder with a deposit.
- The numbers below are for mines with the vanilla **cement mine** footprint (mining_06: front 3x3 at +-1.5, back block x 1.5..6.5, z +-2.5) and the clay-pit work area (the same mesh as the cement quarry `mining_06_slot_01`).
- **Mountain = local +x.** Direction d is a quaternion rotation of -d about y.
- Apart from the shared folder (and, for some ore mines, an ObjectGroup) nothing links slot and work area except names and consecutive IDs. The deposit slot is 3 x 3; the mine's `.ifo` also reserves a 5 x 5 entrance zone at local x 1.5..6.5.
- Mining blockers are only props and decals. The mountain is island terrain.
- Vanilla pairs pit work areas (WorkAreaCave, empty `AreaPathConfig`: clay 100418, cement 1010547) with the mining_06 building. A work area based on 1010549 (gold: WorkAreaMountain + rail `AreaPathConfig`) with this building did not show in game.

## Vanilla geometry rule

Measured on 296 mines in 35 vanilla moderate pool islands:

| Part | Rule |
|---|---|
| Slot | flat ground; Y = terrain at the slot centre (exact 1/128 value); front 3x3 slope <= 0.12, deviation <= 0.3 |
| Mountain foot (mean rise over z +-2.5 above 0.5 m) | local x **5.5** (p10-p90: 4.5-6.5). Rise about 0.13 at 4 m, 0.34 at 5 m, 0.9 at 6 m, 2.6 at 8 m |
| Cave position | local x **5.25** (4.75-5.75, about foot - 0.25), z within +-1.3, relative direction within +-0.8 |
| Cave Y | **terrain 1.5 m in front of the cave along its own -x** (fit error 0.13 m), so it sits near mine level, sunk about 0.3 m into the slope |
| Cave area | stays in the 8193 `AreaManagerData` block even if its tile is area 1 |

General slot rule: every vanilla clay, oil and ore slot has terrain slope <= 0.12 for a full tile in every direction. Work-area slots are the opposite (median 0.74): they belong on a hillside.

## Arctic mines

Measured on the 21 mine slots (placeholder 116037) of the eight vanilla islands `colony03_a01_01..08`, with the gold mine 116029 (`mining_colony03_01`). Heights were read on copies with all heights stretched 1.3 x; the values here are divided by that.

- Same footprint as the Old World's ore mines: front 3x3 (x, z +-1.5), back block x 1.5..6.5, z +-2.5, mountain = local +x. Level to local x 5, the foot at 5.5-6, about 1.8 up at 7 and 3 up at 9.
- The work area (slot 1000253, asset 116031: rail `mining_01/mining_rail_01.cfg` and a working place) lies 9-14 tiles away and 4-7 up, up to 10 to the side.
- **The rail is drawn by the game through the building.** It starts at the `.ifo` dummy `mining_ground` (0.55, 0.06, 0.02), runs along local z 0 and is about 0.8 up at x 3, 1.3 up at x 4 with z up to +-1.7. Keep the strip z +-0.4 from x 0.5 to the back of the model free, and do not move that dummy.
- The four glaciers `colony03_a02_01..04` have only gas slots (113750).
- **Upper end of the rail**, in the work area's own coordinates (+x looks down the slope): it ends at (-0.62, 0.24, 0) and passes about (1.2..2.2, -0.6..-0.95, 0). Carts appear and vanish at both ends, so a model needs something to hide them there: a tunnel mouth above, a shed below.
- Ground round the work area's origin at z 0, relative to it, not stretched back (median, min..max): x -1.5: 0.9 (-0.5..1.9); x 0: -0.9 (-1.4..-0.4); x 1.5: -1.7; x 2.5: -2.3 (-3.3..-1.6). A model of your own needs walls down to about -3.2 at its front and no terrain adaption.

## A mine head and rail carts of your own

- The building at the upper end is the `WorkArea` asset in the mine's `Slot/WorkArea` (Arctic gold: 116031). Copy it, give it your `.cfg` and set the mine's `Slot/WorkArea` to the copy. The slot objects on the islands stay as they are.
- **The carts are chosen by the work area,** not by the mine: `FeedbackSessionDescription/MineLorryConfig/LorryVariants` in the balancing asset 2001096, one item per work area (`MineToSpawnAt`, `LorryEmpty`, `LorryFull`). A copied work area needs its own item, or it has no entry there. The Arctic's balancing 142725 inherits this list; South America's 141486 has its own.
- `LorryEmpty` and `LorryFull` are `FeedbackUnitClass` assets (behaviour `INTERNAL_MineLorry`), each with one `TrafficFeedbackUnit` (`UnitType` MineLorry) that names the cart's `.cfg`. Arctic gold: 141574 / 141575 with the units 141572 / 141573.
- A cart is 0.63 long, 0.34 wide and up to 0.54 high, its length along x. Its wheels are separate models turned by an `ANIMATION_TRANSFORM` with condition 32, driven by sequence 2000: keep them and exchange only tub and load.
- Read from the game files; own mine heads and carts are not confirmed in game.

## Moving a slot

- "Back" and "move" are ambiguous. Agree on "toward the mountain" or "away from it" first.
- Move in whole tiles. Take the new mine Y from the exact height-map vertex, the cave Y from the rule above.
- Check at the new spot: front 3x3 all area 8193, deviation and gradient small, no slot, cave or ruin within 5 m, and no props in the pit (below).
- Write the change to `gamedata.xml` **and** the `.a7minfo` XML (mine `5D420F00`, cave `43880100`), then repack both. New games only.
- **Left** (seen from the building looking at the mountain) = mine local +z = world (-sin d, cos d). Assumes a left-handed world; not confirmed in game.
- **Rotating a work area:** change only the cave's `<Direction>` in the gamedata; `.a7minfo` stores no direction. Clockwise from above = Direction decreases. Untested in game.
- Do not try a move inside an existing save; see [savegame-scans.md](../tools/savegame-scans.md).

What the distance does: the closer the pit is to the hill, the deeper its terrain cutout bites into the mountain. On the Orient islands a mean hill height above the pit of about 0.6-1.1 m looked bad; after moves of 1 tile it roughly halves.

## Floating rocks in the pit

**Cause:** the work area hides terrain with two cutout meshes, but props are not cut. Pebbles, hill rocks and dead bushes inside the footprint float or show their buried underside.

| Cutout mesh | Range in cave-local space |
|---|---|
| `_volume_cutout` (ShaderID 4, absolute, cfg y +0.116) | x -1.71..2.44, z -2.46..2.64, y -0.61..2.96 |
| `_cutout` (terrain-adapted plane) | x -1.71..0.58 |

The pit's back wall is at local +x (the mountain side).

**Finding them:** rasterise each prop's `.rdm` vertices (all Meta blocks, quaternion xyzw, q v q*) against the cutout footprint on a 0.1 m grid. A part is visible if it is above the pit mesh top, taken both as absolute and as terrain-relative. Remove:

- pebbles with >= 0.05 m2 visible, or >= 50 % inside the footprint with anything visible
- rocks with >= 0.1 m2 visible
- dead or dry bushes and stumps with >= 0.05 m2 visible

Search rd3d `PropGrid` **and** gamedata `Prop` objects (117669 pebbles, 117647/117691 bushes). Mind the two parser traps in [island-files.md](island-files.md).

**A good way to find bad slots:** build a mine on every broken slot in a test game and match the save's mines to the island slots (method in [savegame-scans.md](../tools/savegame-scans.md)). In the Orient test all 50 marked mines matched exactly.
