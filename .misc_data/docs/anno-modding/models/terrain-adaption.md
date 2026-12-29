# Terrain adaption: parts that follow the ground

How `ADJUST_TO_TERRAIN_HEIGHT` and its relatives work for models, props, sub-configs and cloth, how to raise a part that adapts, and how to keep plants from swaying. Any Anno 1800 mod.

## Costliest traps

- With `ADJUST_TO_TERRAIN_HEIGHT` 1, every MODEL puts **its own origin** on the ground. A roof lifted by its Transformer drops to the ground floor. Inside walls it then looks as if the part does not show at all.
- Parts included through `<Files>` keep the flags of their own `.cfg`. If those have terrain adaption 0, nothing follows the ground.
- Baking height into a plant mesh makes it sway wildly.

## Models

`ADJUST_TO_TERRAIN_HEIGHT` 1 on a material makes the model follow the ground. **The MODEL's `Position.y` then has no effect.**

- Shader: `newY = vertexY + terrain(x, z) - objectPosY` (`shaders/include/model_base.fxh`). `objectPosY` is the height of the model's origin, so the transform's height cancels out.
- Vanilla residence materials have it at 1. Over all vanilla buildings it is 1 in 965 materials and 0 in 2,481.
- Vanilla combines adaption freely with x/z offsets, yaw and scale, but never with tilt, and only with tiny Y offsets. Of 229 raised models in vanilla building configs only one follows the ground.
- Mixing 0 and 1 in one building splits it on slopes.
- Switching everything from 0 to 1 makes parts float that are lowered by `Position.y`, even on flat ground. This is typical for the roofs of 1404/IAAM conversions.

**Raised parts: switch adaption off for that part, or bake the offset into the mesh.**

- Yaw only: `v.y += Ty / Scale`, then set `Position.y` to 0.
- Tilted: bake the whole rotation and scale into positions and normals, then use an identity transform.
- If one mesh is used at different offsets, make one copy per offset.
- Do it for all `_lodN` files (the `.cfg` names only lod0) and also shift the mesh bounding box: float32 min xyz / max xyz at meta + 28, where meta = the uint32 at offset 32 ([rdm-files.md](rdm-files.md)).
- Most meshes store half-float positions. Cloth meshes store float positions (P3f).
- Copy each part's MODEL / CLOTH / PROPCONTAINER entries into one flat `.cfg` and set the flag there, instead of nesting kit files.
- Effects such as a fire bowl can stay in `<Files>` with `AdaptTerrainHeight` 1. They kept their height in game.

`.misc_data/tools/terrain_bake` in the Return to the Orient repo does the baking:

```
node survey.js                              what would need baking
node bake.js [--only <substring>] [--apply] dry run without --apply
node verify.js                              land cfgs still at 0 or still offset
```

A script that rewrites a cfg later undoes the bake. Run it again afterwards.

Leave these alone:

- `AdaptTerrainHeight` of FILE, LIGHT, PARTICLE and PROPCONTAINER entries. Vanilla never sets it to 1 on a PROPCONTAINER. FILE with 1 and a big Y offset is normal in vanilla.
- DECAL materials.
- FILE sub-cfgs that are placed with a Y offset (windows, ladders, foundations).
- Mine work areas on a slope. With adaption, scaffold and fences were lifted into the air. Vanilla has only the rock mesh at 1.
- Models at the water's edge (harbours, quays, piers, canals, river slots). They stay at 0.

### Tall buildings: rigid, with a foundation

With 1, every vertex follows the ground below it, so a tower visibly leans on a slope (seen in game). Vanilla skyscrapers, the skyscraper monument and `service_09` use **0** and have walls that go on below y 0; on a slope that part shows on the downhill side.

| Vanilla mesh | Plot width | Lowest y |
|---|---|---|
| `residence_tier04_01`, `residence_tier05_01` | 3 | -0.5 |
| `service_09` | 6 | -0.89 |
| `monument_05_04` (only one material, `ground`, has 1) | 8 | -1.0 |

Set the lights and other `FILE` entries fixed to the building to `AdaptTerrainHeight` 0 too, and let the bounding boxes start at the foundation's lower edge.

## Props

- For props, terrain adaption is bit 0 of `Flags`.
- The shader adds the prop's own Position.y back after following the ground (`AdaptPropToTerrainHeight` in `functions_prop.fxh`). So put the height into the **prop**, and keep its container at y 0 with scale 1. Vanilla does this with raised trees in `palace_hall_01_v2`. Height in the container's Transformer lets the props fall to the ground.

## Plants that sway

- `ComputeWind` (`functions.fxh`) swings by `saturate(y / 3.5) ^ 1.5` of the vertex height in the mesh, times the prop's `Scale.y`. A mesh baked to a greater height swings at full strength.
- To stop a plant from moving: lower its mesh until its top is at the origin and raise the prop's Position.y by the same amount. Not yet confirmed in game.
