# Adding storeys to a finished building

How to raise a building by whole storeys without remodelling it, and what goes wrong. Worked out on 1404 ambassador houses; the numbers are in [envoy-tall-houses.md](https://github.com/Natoncy/Return-to-the-Orient/blob/develop/.misc_data/docs/model-conversion/envoy-tall-houses.md). For levels, upgrade button and icon height see [floor-stack-levels.md](floor-stack-levels.md).

The build scripts are not in the repo. The method below is enough to redo them.

## Method

1. Pick a **band**: a horizontal slice of the wall (y0 to y1) that contains one full storey.
2. Pick a **region**: the x/z area of the block that grows.
3. Clip the triangles at the band's edges, copy the band upwards once per new storey, and lift everything above it by the band height.
4. Weld by position, then sort each connected piece into: repeat (walls), stay (keep on the old storey only) or top (lift with the roof).
5. Re-point UVs on the new storey where the copy would show something wrong.
6. Update the hitbox, bounds and icon height.

### What a new storey copies (project convention)

- Copy the floor below.
- Do **not** copy awnings, wooden boxes (mashrabiya), balconies or sheds.
- Banners move to the topmost new storey; the lower ones show plaster.
- Doors and floor-length windows become shorter windows with plaster below.
- An earlier version doubled the height with several storeys and was rejected. One storey per level looks right.

### Changing what a wall shows

- Each main wall is one quad mapped to one atlas strip. Cut the wall into vertical strips and shift each strip's `u` to another column of the **same rows**.
- **Better: re-point a whole face to another storey's rows of the same face** instead of tiling narrow strips.
- Plaster sources: look for columns with low variance in the same rows, and match the mean brightness of the surroundings. A source about 40 levels too bright was clearly visible. Sources 10 px wide or less, repeated often, look stripy.
- **Do not paint the atlas behind wooden parts.** The lattice and awning stripes are the wooden parts' own texture; painting there turned the awnings white. The same goes for the cut-out in house 03, which it shares with the plant pots (and the texture with the sultan's palace).
- Columns with alpha 0 (scalloped awning edges) cut holes in any wall that samples them.
- Baked shadows and soot that end up on a new storey can be divided out of the diffuse, but only where no other geometry uses those texels.

### Pitfalls

- **Overhangs left behind.** Regions must include frieze overhangs, parapet outer faces, tower merlons, cap ledges, signs and roof ornaments, or these stay at the old height ("invisible" wall tops, roof ornament too low).
  **Check after every build:** list the source triangles above the band that still sit at their original position. Only the intended parts may remain.
- **A region that is too big** grabs parts already raised by another pass. Give it an upper y limit.
- **Shared arrays.** If storey copies share the original vertex's `uv` array, a later change to one shifts all of them. Always assign a new array. This shifted a gallery texture twice.
- **Moving a corner vertex** by position also moves the neighbouring wall's vertex. Filter by the vertex's own atlas column. This gave a zigzag at each storey.
- **Clipping makes small wall pieces** that a bounds test assigns to the neighbouring block, which leaves a gap to the sky. Exempt the block's own wall planes.
- **Band top above a wall's top edge:** the wall counts as "bottom" and is not copied. Neighbouring walls may use bands at different heights if the height is equal; the corners stay closed.
- **1404 meshes do not model hidden faces.** Their copies then show holes: fill them with quads, or pull the bottom edge of a wall down to the storey line and move the atlas rows with it.
- **Welded buildings** (house 02) are one connected component, so regions must be vertex-bounds tests.
- **Awnings whose top edge pokes above the band** tear off unless they are forced to stay.

### Hitbox and bounds

- The 1404 imports' `Hitbox_1` never reached the mesh top (house 01: one unit short), so the new top storeys were not clickable. It now spans from its old bottom to the mesh top over the mesh x/z bounds, clamped to +-1.5.
- The Meta bbox is the same junk constant in all four original houses; it was unioned with the real bounds.
- In these cfgs `MeshCenter.z` has the opposite sign to the real mesh and the boxes are padded by about 0.1. Only y was changed.
