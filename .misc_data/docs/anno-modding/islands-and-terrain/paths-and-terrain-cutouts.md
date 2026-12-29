# Bezier paths and terrain cutouts

Coastline, river and mine-cart splines in island files, and how models cut holes in the terrain.

## Bezier paths

- Coastlines (1003910), rivers (1001608), lakes (1001607) and mine-cart paths are objects with a `BezierPath` in gamedata. Search for `BezierPath`; the word "spline" appears nowhere.
- Work-area slots with a path: 100419, 1000253, 618 (mines) and 117742 (river station).
- Content: `Path/{[TangentScale], Minimum, Maximum, BezierCurve}`; each point has `p`, `i`, `o` and for coastlines `d`.
- The handles are derived from the points, so edit points only and recompute:
  - `dir_k = normalize(p[k+1] - p[k-1])`, at the ends the direction of the one segment
  - `o_k = ts * |p[k+1] - p[k]| * dir_k` and `i_k = -ts * |p[k] - p[k-1]| * dir_k`
  - `ts` = `TangentScale`; absent means 1/6 (coast, river). Slots write 0.3.
- `Minimum` / `Maximum` are the bounds of the points, not of the curve.
- Coast and river: `Position` = first point, no `Direction`.
- Coastline `d` is an axis pointing to the sea, constant along the spline. What the game does with it is unknown. How vanilla lays coastlines: [building-new-islands.md](building-new-islands.md).
- **Mine-cart path:** starts at the entrance model's dummy (cave local (1.30, 1.54, -0.36), mountain (-0.62, 0.18, 0)) and ends on the deposit slot (1000029 at local (0.5, 0); 614 and 116037 at (0, 0)). Points between are hand-laid, 0.2 to 1.2 m above ground.
- A cloned work-area slot keeps its donor's cart path. Refit the path to the new pair, or the cart runs at the old mine.
- The path between a river slot and its station: [river-slots.md](../assets-and-modops/river-slots.md).

## Terrain cutouts

A material with `CUT_OUT_TERRAIN=1` (or `CUT_OUT_WATER=1`) draws nothing. It marks pixels, and the terrain there is erased so that models behind show through.

| ShaderID | Shader | Marks where |
|---|---|---|
| 4 | `model_volume_cutout` | the terrain surface lies inside the closed mesh. Used by `terrain_cutout_sphere` (100962, cave entrances, radius 2.5 m x `Mesh/Scale`) and cave volumes |
| 5 | `model_cutout` | a front face is seen, with a 0.3 m bias to the camera. Used by `*_ground_cutout` |

- Models with `ADJUST_TO_TERRAIN_HEIGHT=1` bend with the ground, also ground cutouts: `y' = y + terrain(x, z) - objectY`, scaled by `1 - red vertex colour` when vertex-coloured adaption is on.
- Caves and pits pair a cutout with such a ground mesh.
- A cutout that "does not cut" may cut ground the camera cannot see, for example the far side of a ridge.
- Props are not cut: see the floating rocks in [mine-slot-geometry.md](mine-slot-geometry.md). Water cutouts: [water-cutouts-and-canal-pipes.md](../models/water-cutouts-and-canal-pipes.md).
