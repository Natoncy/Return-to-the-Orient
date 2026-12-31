# Plants and farm fields: how vanilla makes them, how to make your own

How vanilla trees, bushes, flowers and field tiles are built (measured on the extracted files and read from the shader sources), and a recipe for own ones that hold up next to them. The files made this way were compared with vanilla in renders; loading them in the game is **not confirmed yet**.

## The main point

A vanilla plant is **not modelled leaf by leaf and not part of the building**. It is a separate prop made of a few large, see-through cards, each with a picture of a whole sprig, frond or plant. Leaves modelled as single polygons in a building's own opaque atlas look like cut paper: no alpha, no wind, no tint, too few leaves.

## Wiring

- A plant is a `.prp` (short XML with `</>`) of `Type` Plant, placed by `PropContainers` / `PROPCONTAINER` / `PROP` in the `.cfg` of the building or field.
- Files of one plant: `x.prp`, `x.ifo` (BoundingBox and MeshBoundingBox), `x_lod0.rdm` and further `_lodN.rdm`. The `.prp` names only `_lod0`; the others are found by name. The `.brp` next to vanilla props holds light probes; some vanilla props have none.
- `Colors` with `Count` 0 is safe. Tint colours act only where the foliage mask is set.

## Mesh

- Vertex format `P4h_N4b_G4b_B4b_T2h_C4b_C4b`, 32 bytes. `rdm4-bin` does not write the two colour channels: patch a vanilla `.rdm` of the same format, or write the file yourself ([rdm-files.md](rdm-files.md)).
- First colour: `ff ff ff 00` on leaves, `00 00 00 00` on trunks. Its x is the **foliage mask**: it switches on leaf flutter, tint and the fading of cards seen edge-on. Second colour: light probe; its use is commented out in the shader.
- Triangles vanilla spends:

| Plant | lod0 and down |
|---|---|
| jungle palm | 544 / 384 / 192 / 58 / 18 |
| bush | 34 to 1000 |
| ornamental flowers | 416 / 416 / 234 |
| whole field tile | 290 to 890, down to 8 to 64 |

- Normals point **up and outwards from the middle of the plant**, not along the card. That is what makes a pile of flat cards look like one round, softly lit bush.
- `prop_plant.fx` uses the stored tangent and bitangent as they are, and never flips the normal for back faces. So `DOUBLE_SIDED` 1 with single cards is fine.
- For far levels drop cards evenly and make the rest larger. Dropping them at random leaves holes.

## Cards

- One shared alpha atlas for many plants. About a quarter of it is opaque; `cAlphaRef` 0.3 to 0.7.
- Vanilla leaf green averages about RGB (60, 70, 38): dark and dull. Fresh greens look wrong next to it.
- Spread the colour of the plant into the see-through ground around it. Otherwise the smaller mip levels get pale rims.
- **Bushes: lay the cards like shingles on a dome**, feet at the rim and tips inwards, and close the top with a few lying cards. Cards that lean outwards are seen edge-on by the game's camera and leave slivers and holes.
- Let the cards overlap a lot and sink their feet a little into the ground.
- A way to get the pictures: model one sprig in Blender, render its colour (with ambient light) and its normals from above, and pack the pictures.

## Farm fields

- **Size: every crop and tree field is 1 x 1 tile. Animal pastures are larger.** Measured on the `BuildBlocker` of vanilla's `.ifo` files, with the farm's limit:

| Pasture | Tiles | Limit |
|---|---|---|
| Pig Sty 1010269's, Goose Field 112677 | 2 x 3 | 5 |
| Sheepfold 1010275 | 3 x 3 | 3 |
| Alpaca Pasture | 3 x 3 | 4 |
| Pasture (cattle), Husky Field 112683, Enbesa goats | 3 x 4 | 4 |
| Cattle Pasture (New World) | 3 x 4 | 6 |
| Watusi, Nandu | 4 x 4 | 5, 4 |

- Silos and tractor barns are 2 x 2 and 2 x 3. Check the plot before you choose a donor.
- **The farm's `ModuleOwner` differs too.** Crops: `ModuleBuildRadius` 0, `FarmType` PlantFarm, `HardFarmsConfig` 1 (grain) or 2 (hops), limits of 72 to 168. Animals: `ModuleBuildRadius` 7, `FarmType` AnimalFarm. A crop farm cloned from an animal farm needs all of these changed, not only another field. What `HardFarmsConfig` does is not known.
- `Building/BuildModeRandomRotation` 90 on the field asset turns the tiles at random (grain, caoutchouc). Leave it out when the tile has rows that go on in the next one (hops have none).
- A crop tile is one prop with the whole tile's crop, plus a Terrain `DECAL` of soil with extents 0.6 to 0.7, a little wider than the tile so that neighbours blend. `OnStreets` 1. 3 to 11 variations per field.
- Variations may differ in the soil as well as in the plants. A patch that stands out, such as snow, repeats visibly over a farm: make several, keep them small and off the tile's edge.
- **`FARM_FIELD_WIND` 1 is for low crops only.** It sends gusts over the field that push a point by up to about `5 * (height / 3.5) ^ 1.5` tiles: 0.15 at a height of 0.35, but 0.7 at 0.95. Vanilla sets 1 on grain, cotton and other low crops (up to about 0.8 high) and 0 on hops, orchards and caoutchouc. Trees with 1 swing wildly (seen in game); with 0 they get the calm wind of ordinary trees.
- A field's `.ifo` has the two boxes, `BuildBlocker` and `FeedbackBlocker`, both the full tile.
- **Enbesa's fields have two states.** Crop and soil sit in transformers with the condition 67108864 (irrigated); without it the tile shows dry grass on cracked soil. A field asset that borrows these models in a region without irrigation is therefore expected to look dried out (read from the `.cfg` files, not confirmed in game). Old World and New World fields have no such switch: `agriculture_colony01_02_field_01.cfg` is a good template.

## Adding fruit to a vanilla tree

- **Hang the fruit as a second `Plant` prop on the tree's own place**, with the same position, turn and scale, and model it in the tree's space (so the fruit is at its real height in the mesh, origin at the foot). The wind depends only on the prop's position, its scale and the height of the point, so fruit and tree should sway together (from the shader, not yet watched in game). `FARM_FIELD_WIND` must be the same as in the tree's `.prp`, and the fruit's first vertex colour 0, or it takes tint and leaf flutter.
- Several `.prp` files of a tree often share a mesh with other tints: one fruit prop per mesh is enough.
- The crown hides most places. In the jungle palms a bunch close to the trunk is seen from about 10 to 20 % of the camera directions; the best places are near the top (2.2 of 2.6), about 0.2 from the axis. Test it with rays through the fronds' alpha instead of guessing.

## Trees of your own or vanilla's?

Look first: base-game palms, banana plants (`data/graphics/props/terrain_props/building_deco_plants/building_deco_tree_colony_01.prp`) and jungle bushes are hard to beat. Own plants pay off for a species vanilla does not have.
