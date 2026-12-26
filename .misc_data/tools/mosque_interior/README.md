# Grand Mosque prayer hall

Interior of the finished Grand Mosque (`s_sultan_mosque`, 1404000327 and the creative ornament 1404004400): walls, painted domes, carpets,
mihrab, minbar, bookshelves, a three-ring chandelier, plus lights, walk areas and worshippers. The outer model is not touched.

Axes: +y up, +z = mihrab wall, courtyard at -z, one tile = 1. Blender shows (x, z, y).

| Step | Command | Result |
|---|---|---|
| 1 | `python atlas.py <work>/tex <s_sultan_mosque_diff_0.png>` | painted source atlas (geometric ornament only, no writing) |
| 2 | `python mesh.py <work>` | `interior.npz`: `model.py` builds the hall and packs the 4096 x 2048 bake atlas |
| 3 | `bake.py` in Blender 3.5: `setup(W)`, `bake(W)` (over MCP: `later(bake, W)`, one minute) | `<work>/bake/` |
| 4 | `python compose.py <work>` | `maps/s_sultan_mosque_hall_{diff,norm,metal,mask,height}_{0,1,2}.dds` |
| 5 | `python install.py <work>` (add `check` to only check) | mesh, light files, entries in `s_sultan_mosque.{cfg,ifo,fc}`, `walk.png` |

`<work>` needs `s_sultan_mosque_lod0.rdm`, its diffuse as `s_sultan_mosque_diff_0.png` and `orig.npz` (P, N, UV, I of that mesh, see `rdmio.load`).

## Checks (in Blender after `setup(W, full=True)`)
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
- Worshippers are extra dummies of the group `grandmosque_prayer`. Running `install.py` again replaces its own entries.
- Baked OpenGL normals need the green channel flipped. Blue = always-on glow (windows, lamp glass), mask = lamp light at night.
- **No direct sun on the hall** (settings and maths at the top of `rdmio.py`). The game pushes its far shadow test 1-2 tiles forward, so low sun
  shone through the walls and flickered; thicker walls do not help. The material therefore has a constant height map of 16 with self shadowing
  on, which makes `ParallaxSelfShadowing()` return 0. Lamps, ambient light and glow are not affected. It ends about 45 units from the camera
  (`maxParallaxDistance` in the game's `model_pbr.fx`), and real sun through the doors is blocked as well.
- That switch also shifts the texture lookup, so tangents, normal map (`lean()`) and UVs belong together: always run `compose.py` *and* `install.py`.
