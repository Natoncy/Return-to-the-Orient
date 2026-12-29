# Mirroring, stretching and carving islands

Recipes for changing the shape of an existing island, what has to change with it, and the mistakes that cost the most time. Formats: [island-files.md](island-files.md), [terrain-height-and-meshes.md](terrain-height-and-meshes.md).

## Mirroring an island

New x = S - x, z unchanged. Sources: a full pass over 22 Orient islands that was later reverted (passed a file comparison, never checked in game), and other mods' mirrored islands that loaded in game.

- **Everything has to go along:** gamedata, `.a7minfo`, rd3d and the whole `_gamedata` folder. In detail: terrain, node bounds, material maps, tints, bit maps, water infos and flow, props, objects, slots, meshes, height pages, tint pages, minimap images, the IrrigationManager static tile grid
  (sparse 32x32 blocks, x omitted when 0), `AirBlockerGrid`, the `Prop` objects in the area documents, and the editor camera bookmarks.
- Block-compressed maps need their blocks flipped, not just reordered.
- Page files get renamed, so replace `_gamedata` as a whole. Keep a log of mirrored islands: doing it twice undoes it. A good test is that mirroring twice gives the original.
- Missing tint pages on unaligned levels (m_04, m_05) can be filled by a 2x DXT1 index zoom from the coarser level.
- Mirror the shipped `.tmc` nodes instead of regenerating them.
- For new games only: saved islands keep their old objects.

### Directions

A plain reflection (Direction d -> -d) keeps an object's local z axis and flips x. So the rule depends on which local axis the object faces along:

| Object | New Direction |
|---|---|
| Faces along local **x**: slots and buildings, mine slots 1000029 / 116037 with work areas 100419 / 1000253, waterfalls 100961 and 119855 | pi - d. The quaternion (x, y, z, w) becomes (z, w, x, y): reflect, then turn 180 degrees about y |
| Everything else: props, normal objects without an x side, editor beziers (River, CoastLine) | -d |

- With -d alone every mine turns away from its hill.
- 22 mine slots had no `Direction` (= 0); mirroring must insert Direction = pi after `Position`.
- The river slot and its work area stay a rigid pair (work area at slot-local x = +1); they are not mirrored one by one.
- **Tilted waterfall sheets:** right-multiply the half turn (`reflect(q)` times yaw pi). Left-multiplying turns the sheet upward and gives a white foam blob in game. Even after that fix a white sheet stayed; which local axis the water flows along was never settled.
  The way out was to drop the tilted waterfall meshes and keep the upright ones.

### Finished scenery: turn each model the better way

An island full of kit parts (walls, stairs, piers, a large composed building) can be mirrored although the models themselves cannot:

- Sample every placed model's surface and compare it with itself flipped left-right and front-back about its box centre. Left-right symmetric: Direction -d. Front-back symmetric: pi - d, quaternion (z, w, x, y). Prefer -d unless the other is clearly better.
- **Shift models whose box is not centred on the origin:** by -2 x box centre along the flipped local axis, times the scale. Otherwise joints open by twice the offset.
- **Check loose rocks (PropGrid) next to stairs, walls and paths.** They are turned too, not mirrored, and boulders are lopsided: two of them ended up on top of a staircase. Shift them by hand.
- What fits neither way needs a mirrored mesh. On a vanilla third-party island with 1200 objects that was one irregular ground cover.
- **Mirror about a diagonal** by mirroring x -> S - x and changing the map element's `Rotation90`: 2 -> 3 (or 0 -> 1) mirrors about x + z = const of the island file, so a harbour on that diagonal keeps its coast.
- Write positions in the unmirrored layout and mirror as the last build step. Hand-placed lists then stay valid.

Checked in renders and by mirroring back, not in game.

### Height pages: the mistake to avoid

- **Symptom:** streaky shadows on the ground around buildings, seen up close. One side of a settlement is fine, the other bad; it depends on the slope, and it affects every building on mirrored terrain.
- **Cause:** each level of the `.ctt` pyramid was mirrored with `s -> w - s`. The coarse levels land 1, 3 and 7 fine texels off, so the drawn ground is shifted 7 fine texels against the coarse heights that buildings and shadows use. The error is slope x 0.22 units: too low on one side of a rise, too high on the other.
  Measured on one stretched island: 27 % and 28 % of the land more than 3 cm off, mean 9 cm, 99th percentile 80 cm.
- **Fix:** the true mirror of a finished page is texel `t -> 528 - t`. Decode the vanilla page and reverse every level with `s -> w - 1 - s`. This reflects the whole pyramid exactly (verified to 1e-11), one fine texel beside the true mirror. Then patch the 1-texel rest and the copy's own coarse heights, keeping `page - coarse` as in vanilla.
  Encoding new pages works too (error figures in [terrain-height-and-meshes.md](terrain-height-and-meshes.md)). The fix was not yet confirmed in game when this was written.
- Wrong leads followed first: session and island ambient, oversized swapped props, prop order, cloud shadows, missing `.bfg` files. Asking early for a screenshot of a good and a bad spot found the cause (slope, which side).
- **Unsolved case:** mirroring an Arctic island, or stretching its heights 1.3 x, gave jagged spikes along a lake's ice ledges, where the height-page detail and the cliff meshes disagree. Also stretching the page's detail `ScaleFactor` did not cure it. The spikes were there with the mirror alone, so the mirror code is the suspect
  (perhaps the page error above; not checked).

## Stretching heights

Stretch only above the beach so the coast keeps working: `h' = 1 + k (h - 1)` for h > 1 (used with k = 1.3).

## Carving or raising terrain

1. Express the change as a height **difference** that is added to the terrain, not as new absolute heights. The ground's own bumps stay, and the change can be undone exactly if the difference is stored (a stamp file next to the tool). A re-run first subtracts the old difference.
2. Apply it to all five places that store height, tilt the `.tmc` normals by the slope of the difference, and move props and objects in the area.
3. For the `.ctt` pages use the **bilinear reading of the changes made to the coarse samples** as the delta. Then `page - coarse` stays what it was. Applying your analytic shape directly leaves mismatches.
4. Let the build stop when the stamp is older than the settings.

**A ground cover object over a pit** (excavation covers): models with terrain adaption drop into the pit below it. Two ways out, both untested in game:

- Keep the cover: raise only the two coarse height maps (gamedata `TerrainManager/HeightMap`, rd3d `CoarseHeightMap`) and `MaxYArray` to a little under the cover and leave the `.ctt` pages, so the drawn ground stays hidden.
- Turn the cover into terrain: sample its surface at every height-map vertex, take the higher one of cover and ground with a soft crease between, and write that to both coarse maps, `MaxYArray`, the `.tmc` vertices and normals and the `.ctt` pages.
  Then repaint (the pit's rock and mud lie under the new sand), delete the objects and PropGrid instances whose top is below the new ground, and take the objects out of their groups too.
- `mapimage`, `gamemapimage` and `activemapimage` keep showing the old ground until they are retouched.

Terrain cannot be cut with an object, except for the visual holes in [paths-and-terrain-cutouts.md](paths-and-terrain-cutouts.md). A local dent at run time is only possible as a raised ring of earth on top of the ground (terrain adaption: [cfg-files.md](../models/cfg-files.md)).

### Placing water or lava in a carved bowl

- Work the surface height out from the carved terrain: below the lowest point of the rim, with a disc wide enough that its edge is buried in the wall all around.
- Objects spawned on it: see the height note in [spawning-objects-by-trigger.md](../engine-and-exe/spawning-objects-by-trigger.md).

## Finding a level spot for a marker

Take tiles above the beach whose 3 x 3 heights differ by less than 0.75, then choose the tile furthest from any tile that is not level. The flat tile nearest to the middle of all land ended up at a mountain's foot.
