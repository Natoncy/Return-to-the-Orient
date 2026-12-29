# Mirroring a building (x -> -x)

What has to change in mesh, animation, cfg, ifo, fc and ground so that a building is a true mirror image, and how to check it. The buildings mirrored in Return to the Orient are in [mirrored-buildings.md](https://github.com/Natoncy/Return-to-the-Orient/blob/develop/.misc_data/docs/model-conversion/mirrored-buildings.md).

A negative `<Scale>` in the cfg is not an option: no vanilla cfg uses one. Mirror the data instead. Mirror one axis only; flipping front/back and left/right together is just a 180° turn.

Reskinned copies look less like their donor when mirrored. Two copies of a half-building put back to back with the second turned by 180° show a "split and rotated" roof texture at the joint: mirror the mesh, not the texture.

## What to change

| File | Change |
|---|---|
| `.rdm` | In every LOD: flip the sign bit of position x, N/G/B x byte -> 255-b, reverse the triangle winding. Byte rules, z mirror and animated meshes: [rdm-files.md](rdm-files.md). Meshes converted from Anno 1404 can store 0 in the 4th N/G/B byte (no z-sign flag): leave it |
| Skeleton, `anim/*.rdm` | Same rule for joints and frames, see [rdm-files.md](rdm-files.md). Vanilla `.anim` files cannot be mirrored |
| `.cfg` | Negate Center.x, MeshCenter.x and every Position.x; rotations (x, y, z, w) become (x, -y, -z, w). Covers models, props, lights, particles, bounds and decals |
| `.ifo` | Negate every x position and rotation y/z. Reverse the corner order of the BuildBlocker and FeedbackBlocker polygons. Mirror the MeshHeightmap rows. This also moves the transporter spawn |
| `.fc` | Dummies x -> -x and yaw a -> 180° - a, paths included. Exact quaternions: [fc-file-format.md](../figures-and-feedback/fc-file-format.md) |
| Ground decal | u runs along +x, so flip the image horizontally in every LOD; the normal map also needs `R' = 254 - R` ([ground-decals.md](../textures-and-icons/ground-decals.md)) |
| Model textures | Diffuse, normal, metal and mask stay: mirroring the mesh does not change its UVs. Lettering then reads mirrored |
| `.bfg` | Drop it |
| Asymmetric child cfgs and props | A mirrored copy beside the original. What cannot be mirrored is set at the mirrored place and flipped along the local axis in which it is more symmetric. Symmetric clutter can stay as it is |

## Animated and linked parts

- A mesh with its own skeleton and `.rdm` animation can be mirrored completely (checked on a vanilla kettle mesh). Otherwise move the animated multi-bone model as **one unmirrored piece**.
- Leave everything linked by BONELINK or OBJECTLINK to an unmirrored machine untouched.
- Negate the turn of an `ANIMATION_TRANSFORM`. Doing it wrong looks like "the animation runs backwards" (this cause was read from the files, not confirmed in game).

## Copies or in place

- Edit in place only if no other building uses the files. Otherwise write `_mirror` copies and re-point the cfg.
- To mirror one half onto the other: cut the mesh at the plane, mirror the kept half, and do the same for cfg, ifo and fc. The skeleton and animations can stay, with bones no vertex uses (done on one building, not tested in game). Single helpers (transporter spawn, rail points, infolayer) stay where they are.

## Checks

- Mirroring twice gives identical bytes.
- Winding agrees with the normals on 100% of triangles.
- Skinned models: the animated mesh is an exact reflection over the whole clip.
- The `.fc` decodes with AnnoFCConverter.
- A top view equals the flipped original (under 0.2% different in one batch, except one ruin-wall texture).
- To map a screenshot line to a model axis, rotate a top-down render in 90° steps until it matches. For example at yaw 0 screen right is +x, at yaw 180 it is -x; in both cases a vertical line means x -> -x.
