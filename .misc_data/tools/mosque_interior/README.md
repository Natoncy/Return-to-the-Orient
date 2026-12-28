# Grand Mosque prayer hall

Interior of the finished Grand Mosque (`s_sultan_mosque`, 1404000327 and the creative ornament 1404004400): walls, painted domes, carpets,
mihrab, minbar, bookshelves, a three-ring chandelier, book stands, a dikka (gallery) and kursi (chair) at the entrance, two shoe racks inside the entrance, plus lights,
candle flames, walk areas and worshippers, and the basin with water in the courtyard. The outer model is not touched.

Axes: +y up, +z = mihrab wall, courtyard at -z, one tile = 1. Blender shows (x, z, y).

| Step | Command | Result |
|---|---|---|
| 1 | `python atlas.py <work>/tex <s_sultan_mosque_diff_0.png>` | painted source atlas (geometric ornament only, no writing) |
| 2 | `python mesh.py <work>` | `interior.npz`: `model.py` builds the hall and packs the 4096 x 2048 bake atlas |
| 3 | `bake.py` in Blender 3.5: `setup(W)`, `bake(W)` (over MCP: `later(bake, W)`, one minute), or without an open Blender `blender -b --factory-startup -P headless.py -- <work> <this folder> bake` | `<work>/bake/` |
| 4 | `python compose.py <work>` | `maps/s_sultan_mosque_hall_{diff,norm,metal,mask,height}_{0,1,2}.dds` |
| - | `python washclip.py <work>` (only after changing the clip) | `units/orient/1404/wash/`: clip and units of the men washing at the courtyard fountain |
| 5 | `python install.py <work>` (add `check` to only check) | hall, basin and water meshes, light and candle files, entries in `s_sultan_mosque.{cfg,ifo,fc}`, `walk.png` |

`<work>` needs `s_sultan_mosque_lod0.rdm`, its diffuse as `s_sultan_mosque_diff_0.png` and `orig.npz` (P, N, UV, I of that mesh, see `rdmio.load`).

## Checks (in Blender after `setup(W, full=True)`, or `headless.py` with `holes`, `poke`, `outside`)
- `python overlap.py <work> interior.npz`: surfaces lying in each other, which flicker in the game. Last run 63 pairs, all tiny corners or hidden; none may be on a visible wall.
- `holes()`: game-culled rays from inside must not reach the sky except through the doors. Last run 1 of 216,000 (a hairline seam).
- `poking()`: no point of the hall may lie outside the mosque. Last run 0 of 178,483.
- `outside()`: rays from around the mosque must not meet the hall except through the arcade. About 1 in 3,000 does, through hairline
  seams of the 1404 mesh. The outer drum floats 5 cm above the roof; a gold collar (radius 1.44, the square wall is at 1.52) stands behind that slit; compare renders with and without the hall after changes.

## Rules
- `fit()` in `model.py` pulls every dome vertex 0.10 inside the outer skin (ray cast on the original mesh). Keep it when changing domes.
- The game draws front faces only: the mosque has none towards the hall on its arch walls, hence `lining()`.
- `ADJUST_TO_TERRAIN_HEIGHT 1` like the mosque: vertices follow the ground, so heights are baked and the floor is finely divided.
- FeedbackBlocker polygons are where feedback units *and* the first-person player may walk. `AREAS` in `install.py`; `check()` tests them
  against everything between y .06 and .42 and that all are reachable from the courtyard.
- Worshippers are extra dummies of the group `grandmosque_prayer`. They must be named `grandmosque_prayer_0, _1, _2 ...` without gaps: the game looks
  them up by that name, and every unit without a match stands on the first dummy, inside the others. Running `install.py` again replaces its own entries.
- Worshippers stand on rug centres: `RUG(i, j)` in `install.py` repeats the carpet grid of `model.py`, so change both together.
- Neighbouring arch frames must not share a wall strip (the central and side arches did, and flickered).
- `setup()` hides everything that is not part of the bake: the default cube of a fresh Blender stood in the entrance and left the columns black.
- The dikka floor is at .96 (user: half of the first version), so it shows through the door arches and has a finished back. It is one closed platform (user); its railing (1.24) stays below the small chandelier, which hangs .4 higher than the others (lowest point 1.79); people walk under it, so its columns stay out of `AREAS`.
- The shoe racks stand inside, behind the balustrades (`RACK`), as part of the hall mesh. If they ever go outside into the sun again they need a mesh of their own (`plain=True`), without the height map and with a default normal map.
- The qibla wall has no relief (`qibla()` in `compose.py`). Do not lay the 'white' photo over tiles: its inlaid curves look like dents.
- Shoes are wedges like the feet of the Orient units (6 points at their scale of .5).
- Basin spray (`SPRAY` in `install.py`) is the block of `s_fountain_01.cfg`, smaller. Emitter y = water height - 2.2 x scale, see the comment there.
- Benches and taps round the fountain (`BENCH`, `SEATS`, `basin()` in `install.py`) belong to the basin mesh and stand on its step (y .117), between basin and columns, so the walk areas stay as they are.
- The men on them are asset 1404002076 (group `grandmosque_wash`), sequence 1000 = sitting still, 3000 = washing. `sit` in `BENCH`, `TAP` in `washclip.py` and the tap height in `basin()` belong together: hands at unit height .25 = .125 above the step.
- Baked OpenGL normals need the green channel flipped. Blue = always-on glow (windows, lamp glass), mask = lamp light at night.
- **No direct sun on the hall** (settings and maths at the top of `rdmio.py`). The game pushes its far shadow test 1-2 tiles forward, so low sun
  shone through the walls and flickered; thicker walls do not help. The material therefore has a constant height map of 16 with self shadowing
  on, which makes `ParallaxSelfShadowing()` return 0. Lamps, ambient light and glow are not affected. It ends about 45 units from the camera
  (`maxParallaxDistance` in the game's `model_pbr.fx`), and real sun through the doors is blocked as well.
- That switch also shifts the texture lookup, so tangents, normal map (`lean()`) and UVs belong together: always run `compose.py` *and* `install.py`.

## Barefoot worshippers

- `python barefoot.py <work dir>` paints bare feet on nomad01, envoy01 and envoy02 (copied from nomad02, who is barefoot anyway) and writes `data/graphics/units/orient/1404/bare/*.{cfg,ifo}`.
- Units 1404002070-073 (`assets_inhabitant_building_feedback.xml`). User rule: only inside the prayer hall. Never use them in another .fc.
- `install.py` puts them on the group `grandmosque_hall`. The courtyard (`grandmosque_prayer`) keeps its shoes. The front man stands on the axis (x 0), not on a rug; the lone imam in the courtyard was removed (`install.py` drops his group).

## Crowded version for pilgrimages

- `s_sultan_mosque_pilgrimage.{cfg,ifo,fc}` is the same model with 170 people instead of 35: 60 in the hall, 88 in the courtyard, 18 under the arcades, 4 at the fountain. `install.py` writes it every time from the finished normal files; never edit it by hand.
- It is variation 1 of the monument 1404000327. The three pilgrimages (1404000329-331) ask for it with `MonumentVariations` / `VariationIndex` 1, like the stadium 6121; without an event the game shows variation 0. Keep `RandomIdleVariations` empty, else the crowd could show up on normal days.
- Spots: `CROWD_HALL` (rug centres), `CROWD_YARD`, `CROWD_ARCADE` in `install.py`. `clear()` drops every spot where a bowing man would touch something solid. Free on purpose: the middle axis of the courtyard, the side gates, the rugs behind the doors and the front row (leader only).
- Hall = barefoot units, courtyard and arcades = units with shoes, as in the normal version.
