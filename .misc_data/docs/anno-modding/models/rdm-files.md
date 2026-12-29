# .rdm meshes

Coordinate, tangent and format conventions of `.rdm` files in any Anno 1800 mod, and how to edit them: with rdm4-bin through glTF, or directly at byte level, and what each way breaks. Texture channels are in [material-maps-and-night-lights.md](../textures-and-icons/material-maps-and-night-lights.md).

## Which way

| Task | Way |
|---|---|
| Edit a small mesh with one Meta block | rdm4-bin → glTF → rdm4-bin, then fix the tangents |
| Mirror, flip winding, shift, scale, replace geometry | Rewrite the bytes. No tangent flip and no extra bone |
| Large vanilla building | Check the number of Meta blocks first. rdm4-bin and Blender see only the first |

Working code in the Return to the Orient repo (`.misc_data/tools/...`):

- `.misc_data/tools/rdm_compact/rdmio.js`: reads header, Meta blocks, attributes and mesh instances. `rebuild.js` there rewrites a static mesh without hidden triangles and fixes the pointers. `samegeo.js` compares two meshes.
- `.misc_data/tools/rammed_earth_farm/mirror_rdm.js`: mirroring.
- `.misc_data/tools/stonewall/fixtbn.js`: repairs tangents after rdm4-bin.
- `.misc_data/tools/terrain_bake/bake.js`: bakes an offset or a tilt into the vertices.

## Coordinates and tangents

- `.rdm`, `.ifo`, `.fc` and `.cfg` share **one raw coordinate space**. Build your model in it and convert glTF -> rdm **without** `--negative-x-and-v0v2v1`; positions then match 1:1 with the dummies and boxes in the other files.
- One tile = 1.0, y is up, +x / +z in the plane.
- A glTF exported by rdm4 keeps the numbers, but shown in a viewer it is the **mirror image of what the game draws** (mirrored in x, because Anno is left-handed). This only matters for lettering and asymmetric detail: the vanilla prisoner portrait's chest number "2205" reads "5022" in game, so print text mirrored into the texture when you judge from the glTF.
- To get the game's look in Blender, draw raw (x, y, z) as Blender (x, z, y).
- **The game culls back faces.** Preview renderers often draw both sides and hide holes (a box whose floor faces down, slits in a hair model). Turn culling on in the preview and wind every triangle outwards; sheets need a real back side.
- Vanilla stores tangent = -dP/du and bitangent = -dP/dv (v runs down).
- Vanilla meshes contain both tangent-frame handednesses. When you patch a mesh, keep and transform the stored bitangent; do not recompute it from N x T.

## Vertex formats met so far

| Format | Bytes per vertex | Where |
|---|---|---|
| `P4h` | 8 | terrain cut-outs |
| `P4h_N4b_G4b_B4b_T2h` | 24 | most static buildings |
| `P4h_N4b_G4b_B4b_T2h_C4b` | 28 | some buildings (factory_03, agriculture_03) |
| `P4h_N4b_G4b_B4b_T2h_I4b` | 28 | walking figures, one joint per vertex |
| `P4h_N4b_G4b_B4b_T2h_I4b_W4b` | 32 | portraits, up to four weighted joints |
| 16-bone portrait heads | 56 | some portrait heads; rdm4 cannot write this format |
| cloth, buildings | 60 | [cloth-on-buildings.md](cloth-on-buildings.md) |
| cloth, ship sails | 68 | the same with a logo UV: [ship-hulls-and-sails.md](ship-hulls-and-sails.md) |

`P4h` = four half floats, `N4b/G4b/B4b` = normal / tangent / bitangent in four bytes, `T2h` = two half floats.

- Positions are **float16**: at height 8 to 16 the step is 0.008. "Just under the surface" is not enough to hide something; leave about 0.05.
- The `.cfg`'s `VertexFormat` can be 4 bytes short of the file's real vertex size. Trust the file.

## rdm4-bin

Two builds are in use:

- **0.6.0-alpha.1** comes with the VS Code extension "Anno Modding Tools" (`jakobharder.anno-modding-tools-*`), in its `external` folder next to `texconv.exe` and `AnnoFCConverter.exe`.
- **0.11.0-alpha.1** is the standalone build and the default of the Blender add-on io_annocfg. It panics with "Deref'd FilePtr" on DLC10 and eoy21 meshes. Use the 0.6 build for those.

```
to glTF:  rdm4-bin -i x.rdm -o outdir -s -e gltf        add -m anim/*.rdm -a for the animation
back:     rdm4-bin -i out.gltf -o x.rdm -g <VertexFormat from the .cfg> -s --no_transform
```

- Leave out `-s` for static meshes, otherwise it panics with "File does not contain a skin".
- The round trip is byte-identical for positions, normals, UVs, bone indices and weights. Only the tangent and bitangent bytes are recomputed. So you can edit straight from the shipped `.rdm` and need no source file.
- It keeps the primitive order, so primitive n = material n of the `.cfg`.
- It wants unique node names (some vanilla figures have two nodes called `bucketR_LOD2`).
- It cannot read a few meshes (for example `paperboy_01_paper`), cannot write 56-byte vertices, and cannot read some portrait animations (the colony02 residents' and those of the vanilla trader 100631), so those cannot be played back offline.
- An animated export lies on its back when the mesh has a joint above `Bip01` (`Dummy_LOD2`). That is a preview problem only. A converted clip that keys that joint is a real one: [converting-1404-units.md](../figures-and-feedback/converting-1404-units.md).

### Trap: an extra bone

On import, rdm4 promotes any non-joint node that carries the mesh into the skeleton. The export's `armature` container comes back as an additional bone (a 27th on portrait meshes). Existing bone indices survive, but the skeleton no longer matches the animation files. Without `--no_transform` it also prints a deformation warning.

Fix before converting back:

1. Move `mesh` and `skin` from the `armature` node onto the skin's root joint (`root`).
2. Reparent the armature's other children to that joint and make it the scene root.
3. Convert glTF → rdm → glTF and check that joint names and count match the original.

Plain Node scripts are enough for this glTF surgery.

### Trap: flipped tangents

- Both builds write the tangent (G4b) with the opposite sign to vanilla on glTF → rdm (checked against `agriculture_01_lod0`). Every round trip flips it.
- What it stores: T = -(glTF tangent), B = cross(N, T) * w = the glTF bitangent. The export always writes tangent w = 1 and drops B.
- For a new mesh from a glTF with its own TANGENT, 0.11 wrote T = −dP/du, which matches vanilla, but B = +dP/dv, which does not. Vanilla and the 1404/IAAM imports store B = −dP/dv.
- Fix for that case: negate the B4b bytes and set the z-sign flags. `fixtbn.js` does this and checks every triangle.
- For a pure winding or normal fix, patch the bytes instead. In 24-byte-vertex files written by rdm4 (`P4h_N4b_G4b_B4b_T2h`), vertices start at offset 696 and the u16 indices follow 8 bytes after the vertex block. Vanilla headers differ, so find the first vertex by its half-float position. Swap indices 1 and 2 of every triangle and set the normal bytes x, y, z to `255-b`.

## File layout

Checked on all 8 `electricity_01` LODs, skinned and static.

**Header pointers (u32)**

| Offset | Points to |
|---|---|
| 32 | Meta table, 92-byte entries |
| 36 | Materials list |
| 40 | Skeleton (0 when static) |
| 44 | Animation (in anim files) |

Arrays are `[u32 count][u32 element size]` followed by the data. Pointers are absolute and point to the data.

**Meta entry (92 bytes)**

| Offset | Content |
|---|---|
| +0 | Name |
| +4 | Vertex format: `[n][24]`, whose first u32 points to the descriptor array |
| +8 | A constant 20-byte struct |
| +12 | Vertex buffer |
| +16 | Index buffer (u16 or u32) |
| +20 | MeshInstances, 28 bytes each: start, count, material, then 16 zero bytes |
| +28..+51 | Bounding box min and max, floats |

**Vertex attribute descriptor** (16 bytes): `[id, type, ?, count]`

| id | Attribute |
|---|---|
| 0 | P4h position |
| 1 | N4b normal |
| 2 | G4b tangent |
| 3 | B4b bitangent |
| 4 | T2h UV |
| 5 | C4b colour |
| 7 | I4b bone index |

- Type 6 is half (2 bytes × count). Type 5 is one packed 4-byte element (N4b, G4b, B4b, count 1).
- The common format `P4h_N4b_G4b_B4b_T2h` has a stride of 24.

**Vertex rules**

- Normals decode as `b/255*2-1`.
- The 4th byte of N4b, G4b and B4b is a z-sign flag: 1 if and only if the z byte is below 128. No exceptions in 8 files.
- Handedness varies per vertex and has no flag, so the shader reads the stored bitangent. Vanilla stores T = −dP/du and B = −dP/dv.
- When only positions, or x of the directions, change, the 4th byte stays as it is. A change of the z byte changes the flag too (follows from the rule above).
- Winding is (i0, i1, i2), with e1×e2 agreeing with the normals.
- UV is the last two halves, origin top left. Sample the atlas without a V flip.

## Several Meta blocks

Large vanilla building meshes are split into blocks, each with its own vertices, indices and MeshInstances. The oil harbour `harbor_14*_lod0.rdm` has 4 to 6. Tier 1 has 1192 + 2428 + 579 + 2448 + 4593 vertices. Enbesa's water pump `riverslot_waterpump_main_01_lod0` has 175 blocks: 113 is the basin, 114 the feed trough, 173 all the water.

- **rdm4-bin reads only the first block.** 0.11 logs `ignoring 4 additional ... Meta`. 0.6 drops the rest silently.
- io_annocfg imports through rdm4-bin (`convert_to_glb` in `anno_objects.py`). Blender therefore shows only a fragment, and re-exporting writes back only that fragment.
- To read all blocks, use the Meta table, as `rdmio.js` does. Each block is contiguous: MeshInstances → vertices → indices. Without the table, scan for 28-byte arrays whose starts chain from 0 and whose counts add up to the size of the following index array.

**Splitting without loss:** copy the wanted Meta entries to the front of the table and lower its count. The table has `[u32 count][u32 92]` at offset 281 in the harbour files. rdm4-bin and the game then see only those blocks, and the rest stays behind as dead bytes. Each LOD file needs its own selection.

Example: in `harbor_14_04_lod0.rdm`, block index 2 holds all green oil tanks and the two small red ones. The first block, the one Blender shows, is only the red tanks.

## Patching a static .rdm in place

- The vertex block and the index block are each preceded by a `<count, element size>` pair. Find them by the known element sizes and take the **largest** matching buffer: some headers look like small buffers, and small meshes are mostly header, so do not search by coverage of the file.
- **Move vertices**: recompute positions only; vertex and index counts stay, so nothing else in the file changes.
- **Remove pieces** without changing the file size: collapse their triangles to points. Use it only as an intermediate step: collapsed triangles show as specks in the hover outline, see [hidden-geometry.md](hidden-geometry.md).
- **Reuse freed vertices and triangles** to paste a copy of another part (find separate pieces by connectivity first).
- **Material groups**: before the vertex block lies a `<count, 28>` table with records `<first index, index count, material, 0 0 0 0>`. Grow a group's index count to give it more triangles.
- **Making the file longer**: blocks are named by absolute u32 offsets. The order is group table, vertices, indices, then the material blocks. After adding vertices and triangles raise the index block's offset (one field in the mesh header) and every offset of a block behind the indices, and grow the last group's index count. `rdm4-bin` reads such a file back; compare the counts.
- Apply a shape change to **every level of detail**. A change made only on lod0 is fine only when the piece is too small to be seen further away.

### Which changes need a mesh copy

A placement in the `.cfg` can move, turn and scale, nothing else. You need an own mesh copy for: a mirror image, scaling per axis, pulling an edge further into a wall, closing open ends, and **any raised model whose material follows the terrain** ([terrain-adaption.md](terrain-adaption.md)).

Mirroring: [mirroring.md](mirroring.md).

### Closing the open end of a wall piece

1. Collect the in-plane edges that are used by only one triangle: together they are the outline of the section.
2. Triangulate it (ear clipping), on every level of detail.
3. Texture it like the large side face continued round the corner, so stone courses run on. Vanilla meshes use u > 1, the texture repeats.

## Rewriting geometry directly

For meshes with one Meta block. The index buffer directly follows the vertex buffer, and then comes a tail with materials, texture strings, skeleton and joint names. Everything in the tail is reached through absolute pointers.

1. Write head, new vertices, new indices, tail.
2. Add the length change to every pointer into the tail. Find them by scanning head and tail for u32 values that land on a plausible array. On `electricity_01_lod0` this gave exactly 12 pointers with no false positives.
3. Scan only on 4-byte steps from each section start. A byte-wise scan corrupted one mesh.
4. Update the counts and the bounding box. A wrong box is suspected to get models culled, see [world-map-meshes.md](../sessions-and-world-map/world-map-meshes.md).
5. Load the result in both rdm4-bin builds (`-s` for skinned meshes) and check that joint names are unchanged. The 0.6 build rejects long paths, so copy the file to a short path first.

Never ship an empty mesh. rdm4-bin panics on an empty MeshInstance.

### Mirror x → −x

- Flip the sign bit of the x half. Set the x byte of N, G and B to `255-b` and keep the 4th byte. Reverse the winding.
- The mirrored half keeps the vanilla T/B convention, and the winding agrees with the normals on all triangles.
- When you clip at the mirror plane, interpolate the attributes, renormalise N, G and B, and recompute the flag byte.

### Mirror z → −z

- Flip the sign bit of the z half and mirror the z byte of N, G and B (offset +2). Reverse the winding. Swap and negate the bounding box's z min and max.
- `.cfg`: negate `Position.z`, `Center.z` and `MeshCenter.z`. Rotations become (−x, −y, z, w).
- `.fc`: the same for orientations, without an extra 180° yaw, because actors face +x and a z mirror keeps that. `RotationY` becomes 2π − r.

### Animated meshes

Mirroring only the vertices is wrong. The skeleton and the animation files need the same rule.

- Mesh skeleton: header @40 → `[n][32]` entries, +0 → joints `[n][84]`. A joint has +0 name pointer, +4 translation xyz, +16 quaternion xyzw (inverse bind), +32 parent i32, +36 and +48 box min and max.
- Animation file: header @44 → `[n][48]` (+0 name, +4 joints) → `[n][24]` (+0 joint name, +4 frames) → `[n][32]` frames: quaternion xyzw, translation xyz, time.
- For x → −x, negate translation x and quaternion y and z. In the box, swap and negate x. Colours (C4b) stay as they are.
- Proven exact on the vanilla `heavy_02` kettles: glTF exports of the original and the mirrored mesh with animation, skinned at 25 points in time, differ by 0.
