# How to restyle a texture or reskin a building

A tested recolour method, a script method for giving a whole vanilla building another material (stone walls, metal roof, straw), preview pitfalls, and how to turn marked screenshots into coordinates. Works for any mod; the colours and rules of Return to the Orient are in [orient-style.md](https://github.com/Natoncy/Return-to-the-Orient/blob/develop/.misc_data/docs/textures-and-icons/orient-style.md).

Colours are Lab unless stated otherwise. "Atlas" = the texture that several mesh parts share.

## Two facts to know first

- **The game keeps the hue but roughly halves the chroma.** Match a given hex colour in the texture and expect it duller in game.
- Ground-level surfaces read much lighter in game than building walls; aim darker.
- For a small visual glitch, find the exact cause and change only that (often a UV tweak). Rebuilding the mesh or texture usually changes a look people liked.

## Method

1. **Find the texels.** Rasterise every triangle that uses the texture into atlas space and classify by face steepness (wall, roof, floor), by mesh component, or by world height. UVs can tile past 0..1: wrap per triangle, or
   those faces are silently missed.
2. **Exclude shared texels.** Many atlases reuse one patch on several parts. Remove texels that other faces use, and grow the mask 1-2 px into unused texels only.
   After any texel-box exclusion, check that the selected faces really got painted.
3. **Recolour in Lab (Reinhard)** from *that piece's own median*. One global source mean pushed already-yellow plaster into saturated ochre. Keep the lightness detail.
4. **Weight by closeness** to the source colour, with a chroma gate (keeps whites) and an L gate (keeps dark wood).
   For noisy brick use a blurred score: per-pixel scoring turns single dark bricks into coloured specks.
5. **Protect windows and doors with pixel masks filled row by row.** Box masks leave box-shaped seams; without the row fill a frieze leaks between the mullions.
6. **New bands** (friezes, courses): take grain and dirt from the plaster above, shifted sideways past any window, otherwise the window outline shows as ghost lines. Repaint the gloss as well.
7. **Paint fill:** PatchMatch can pull in wrong content (it copied wood shutters into poster areas). Fill isolated quads with tiled plain plaster.
8. **Update the other maps:** normal, gloss (normal alpha) and **relief in the metal alpha**. See [material-maps-and-night-lights.md](material-maps-and-night-lights.md).
9. **Encode** each LOD with `-sepalpha`, changing only edited pixels ([texture-formats-and-lods.md](texture-formats-and-lods.md)).

Product variants of one building: copy cfg and ifo beside the source, swap one diffuse reference, and keep rdm, normal, metal and mask shared.
To avoid copying a large shared atlas for one prop, crop the part to a small texture and remap the mesh UVs onto the crop.

## Another material on the whole building

For repainting a vanilla atlas by script, found on some fifty buildings. Read it before hand-picking atlas rectangles.

1. Copy the vanilla `.cfg`, `.ifo`, `.fc` into your folder and point only the one material at your new maps.
2. From the mesh, find out for every texel which face it belongs to and where that face lies in the world.
3. Decide per UV island what it is: a **roof** face looks up, a **wall** face stands upright (|normal y| below about 0.3), everything else stays.
4. Paint the new material by **world position**, not by atlas position. Then stones and sheets have the same size on every face whatever its UV scale or rotation. Laying the pattern out from the atlas origin breaks it at every triangle.
5. Keep the vanilla texture's broad shading (soot, damp, edges) as a multiplier. For patterned sources (brick, planks, logs) blur the shade first so the old pattern does not shine through.
6. Paint a few texels beyond the faces' edges for the smaller mip levels.
7. Consider **all levels of detail**: far levels can use texels the near one does not (windows painted on plaster), and faces may run over the atlas edge.
8. Compare vanilla and reskin side by side, as an atlas picture and as a render.

### Choosing what to repaint

- With rectangles: an island counts only if its whole UV bounds lie inside **one** rectangle. Name whole wall areas; faces that cross the split between two rectangles stay vanilla.
- By colour (hue, saturation, value ranges): far better for atlases of hundreds of small pieces. Upright islands mostly of one colour are walls, and only texels of that colour are repainted, so stone dressings, windows and doors stay.
- A part that keeps its old colour is usually **just outside the hue or saturation range**. List the islands at that place with their median hue before you suspect another model or texture.
- Doors of brick-coloured wood need an explicit keep rectangle.
- Walls that lean inwards or roofs that are nearly upright need their own angle limits.
- Thin sheets whose two sides share texels: the island normals cancel to 0. Treat them as two-sided.
- Thatch and similar: normalising brightness by the island's median turns light parts white when one island holds dark and light material. Use the brightness of the texels around each point.
- Material names: a mesh can draw everything with one oddly named material (`01_ground`), several meshes can share an atlas, and the `.cfg`'s first model may be a moving part with the same material name as the building.
- The vanilla colour's alpha cuts out (straw fringes). Make it solid where you paint a hard roof.

### Signs

Do not leave an empty board or a random symbol. Keep the painted sign (border, emblem) and only swap the words:

1. Find the old lettering by its ink colour; print the ink mask per row to get its rows and columns.
2. Fill the erased area with the board's own colour.
3. Letter in a font of similar character. Signs can be upside down in the atlas.

English wording fits, vanilla signs are English too.

### Taking the source from another vanilla atlas

Reed walls, light thatch, sheet metal and ashlar can be cut from vanilla atlases together with their normal and metal maps. Windows in the source are covered by a piece of the same rows further along, blended over a few texels, so the courses run on.

### Colours

- **Desaturating:** parts you do not repaint can still clash. Reduce the saturation of one hue band on the untouched texels only.
- **Roofs and hats:** turn only the hue in HSV and keep saturation and value; the picture keeps its drawing and a dark cloth stays just as dark. A luminance-keeping change instead can come out much too bright. For an even new colour, flatten the baked light first.
- Metallic look comes from the metal map, not from the colour.

### Afterwards

- Reskinned buildings look less like their donor when mirrored: [mirroring.md](../models/mirroring.md).
- A reskin that copies the vanilla `.fc` again removes any figure changes you made in it. Patch the figures after the reskin step.

## Previews

- A small software renderer (orthographic, z-buffer, alpha test) on the real meshes is enough for before/after pictures. `.misc_data/tools/ornament_icons` in the Return to the Orient repo has a reusable one (`scene.js`, `render.js`).
- Apply `cDiffuseColor` (sRGB x tint^(1/2.2)). Many 1404 materials use 0.75, so the same texel looks darker there than on a vanilla material.
- To match one building's colour to another, compare *rendered* pixel medians, not texel values.
- Clear the decoded-texture cache after reinstalling a DDS (it is keyed by path).
- Draw the FILE sub-cfgs too; a preview without them misses roofs. Add a ground plane for plants, or sunk trunks show below the decal.
- Previews that ignore the metal alpha hide leftover relief. Check the sign of the camera pitch: a flipped sign renders from below.

## Turning marked screenshots into coordinates

Red lines drawn over a preview or an in-game screenshot are useful only after registration. Judging by eye badly underestimated the intended change (portrait bodies needed +25 to +40 units of half-width).

**Marks over a render you made**
- Convert `.webp` with GIMP or texconv (`-ft PNG`).
- Brute-force scale and offset that minimise the colour difference to your render, ignoring red pixels (one case: scale 0.5625, offset (-11,-5) against a 2560 px preview).
- Map the red pixels back through the render's projection to mesh x and z per height. Mind the stroke width (about 2 units). Red pixels on faces can be false hits.
- Re-render with the strokes on top to show the fit.

**In-game screenshots from above**
- Render the cfg top-down (+x right, +z down). Pick 3-4 landmarks in both images and least-squares fit an affine screen <- local map. Residuals were at most 9 px at about 103 px/unit.
- The fit can come out **mirrored** (det < 0, screen right about +z, screen down about +x). Cfg positions stay consistent with each other, so use the fitted inverse as it is.
- Fill a red loop by flooding the outside, map the interior to local coordinates, take centroid and bounds.
- The "top-down" game camera is still tilted and in perspective: awnings about 1 unit up sat about 65 px higher at 190 px/unit. For marks **on the ground**, calibrate on the four ground-decal edges
  (footprint from the `.ifo` BuildBlocker), not on roofs.
- To find a mirror axis, rotate the top-down render in 90° steps until it matches the screenshot.

**Marks on building parts**
- Render the candidate faces in distinct colours from the screenshot's camera angle.
- "Above that" usually means the forward-facing surface just above the painted part.
- When a marked area lies on a face that covers other parts too, select by interpolated height, not by whole faces.
- If 3D guesses keep missing, ask for a mark directly on the texture.
