# .cfg files

Rules for graphics `.cfg` files in any Anno 1800 mod: what breaks them, transforms, LOD lists, render flags, conditions, linked and animated parts, spot lights. Following the ground is in [terrain-adaption.md](terrain-adaption.md), glow and window lights in [material-maps-and-night-lights.md](../textures-and-icons/material-maps-and-night-lights.md).

## No comments

- Never write `<!-- ... -->` into a `.cfg` or `.ifo`. Generators must not emit them either.
- What happened: a cistern MODEL was added to a fire station cfg with a comment line right before its `<Config>`. The cistern did not appear in game, while everything else in the file rendered.
- The comment was the only odd thing. No vanilla `.cfg` and no other mod `.cfg` checked contains one. It was removed, but that this fixed the cistern was not confirmed.
- ModOps asset XML is read by the mod loader and may contain comments.

## Cloned buildings need `<Mesh/>`

When an asset copies another through `BaseAssetGUID` (or `Template`) and changes `Object/Variations/Item/Filename` to another `.cfg`, it must also declare an empty `<Mesh/>`.

- **Symptom without it:** the building keeps the base asset's geometry. No build preview, it can't be placed or clicked.
- **Evidence:** vanilla 101267 (New World clay pit, derived from 100416) declares `<Mesh />`. So do the New Horizon Mod2 clay pit and the cfg-overriding buildings of Return to the Orient. Its clay pit was once the only one without it and was completely broken.

Two other mistakes in the same kind of clone:

- `FactoryBase/IsMainFactory` is inherited as 1 from Old World factories. Set it to 0 for a building that is only a Tier1 member of a production chain.
- Inherited `Cost` often lists goods of the base region, such as timber 1010196. If they are not products of the new region, the building can never be afforded.

## Transforms and quaternions

- `ORIENTATION_TRANSFORM` quaternions, and inline PROP rotations, rotate by the standard **q·v·q\*** in cfg coordinates.
- A child is placed as `world = P.p + P.q·(P.s·local)`. FILE children compose the same way.
- `qrot`, `compose` and `apply` in `.misc_data/tools/ornament_icons/scene.js` (Return to the Orient repo) do exactly this.
- **How it was checked:** the Blender add-on io_annocfg (`convert_to_blender_coords` in `anno_objects.py`) maps location (x,y,z) → (−x,−z,y) and quaternion (w,x,y,z) → (w,x,z,−y). That is the conjugation of a standard rotation by this improper axis change. With q\*·v·q, every rotated vanilla part would look wrong in Blender. Not checked directly in game.
- A rotation about y by angle a puts (x, z) at `(x cos a + z sin a, -x sin a + z cos a)`.
- A FILE's own position is **not** scaled by its scale: a point v of the sub-config lands at `pos + R(s * v)`.
- **Bounding boxes in vanilla `.cfg` / `.ifo` files are not exact**, and a wall is rarely where the box ends (cornices, sills and bands stand out). Take positions from the mesh. Example: a kit entrance ends at x 0.385 where the box says 0.443, which left a gap between door and wall.
- An entrance or door set in front of a wall needs a back edge that reaches into the wall (0.09 was enough), because the leaf has to stand in front of sills and bands (up to about 0.05).
- **Decal footprint:** local corners (±Extents.x, 0, ±Extents.z), with u along +x and v along −z, pushed through the composed transform. Use it to find a rotated child decal that sticks out of the BuildBlocker.
- To move a building, change the MODEL transforms in the `.cfg` and shift the `.ifo` by the same amount. Don't edit the `.rdm` for that.

## MaterialLODInfos

`<MaterialLODInfos>` has one `<i>` per LOD (`_lod0` to `_lod4`). Each `<Indices>` list maps that LOD mesh's material slots, in order, to positions in the model's `<Materials>`.

- It is a mapping, not a set. Vanilla ship skins (schooner, monitor, gunboat) use `[0,1],[0,0],[0,0]`, and `spring_banner` uses `[0,1,1]`.
- **A list that is too short hides submeshes.** A mesh with 3 materials and the list `[2]` renders only slot 0, with material 2's textures.
- An empty `<Indices></Indices>` means that LOD does not exist. Vanilla single-LOD models use `[[0],[],[],[],[]]`.
- **Declare only levels whose files exist.**
  - Missing LOD files are tolerated only when the mesh is named `*_lod0.rdm`. 28 vanilla models list 5 LODs with only `_lod0` on disk.
  - With any other name (`wall.rdm`, `herrenhaus_lod1.rdm`), five levels make the mesh **vanish when zoomed out**. This was seen in game on imported IAAM buildings, while a gate whose mesh was named `_lod0` stayed visible.
  - Vanilla never pairs a name without `_lod0` with extra levels (60 such models, all single-level).
- Vanilla cfgs give the block to every model or to none (the strongman tower has none; `harbor_04` has it on all, with `[0][][][][]` on its skinned soldiers). Adding it to guests that did not render did not make them appear, so it is not proven that this matters.
- These facts come from a scan of all 8737 vanilla cfgs. A Blender export can corrupt the lists, see [model-conversion](https://github.com/Natoncy/Return-to-the-Orient/blob/develop/.misc_data/docs/model-conversion/README.md).

## Render flags and shared default maps

- `RenderPropertyFlags` bit 256 goes with alpha cut-out materials (`cAlphaRef` > 0): 226 of 1472 vanilla building configs have it, 214 of them with such a material. Add it when your building uses fences, leaves or other cut-outs.
- Starting values are best copied from the vanilla building you stand in for: Tier 1 residence 131200 (with cut-outs 131456), worker residence and pub 196736.
- A shared default texture (`default_model_mask.png` and similar) can sit in several slots of one material. When you exchange a texture path, replace it only in its own tag and only in materials that show your atlas.

## Sub-configs, sequences, Decals

- A building's `.cfg` may have no mesh at all and only place other configs (the vanilla Depot does). To reskin it, reskin the parts and write a new outer config that names them.
- A production building's sequences are 1000 (stand) and 3000 (work). Its `.fc` maps the building state to them, see [fc-file-format.md](../figures-and-feedback/fc-file-format.md).
- Copying the donor's sequences into a different model: keep only track elements of Type 2 (conditions). Type 0 (animations) and Type 1 (particles) name things that are not in your config.
- A residence's yard is a `<Decals>` config of Type Terrain with its own material and no mesh: [ground-decals.md](../textures-and-icons/ground-decals.md).
- `.bfg` beside a `.cfg` holds baked light probes (ProbeGrid), no texture paths and no cached config; `.brp` is the same for a prop. Both can be left out for an own model. (Bridges are different, their geometry is in the `.bfg`: [street-ids-and-crossings.md](../textures-and-icons/street-ids-and-crossings.md).)

## Visibility conditions

`VISIBILITY_TRANSFORM` and `COLOR_TRANSFORM` entries in a `<Transformer>` depend on a `Conditions` value:

| Value | Meaning |
|---|---|
| 67108864 (0x4000000) | Canal connected |
| 4096 | Building gets water (`Watered`) |
| 100663296 | Used by the DLC10 connect-only pipe, with state 67108864 → alpha 1 and `StartInvisible 1` |
| 33554432 | Burnt ruin ground. Skip these models in any render |

**A building as mere scenery** (its cfg on a placed `VisualObject`): such an object is assumed to have no canal, water or production state, so conditional parts would keep their unconnected look and wheels would stand still.
In a cfg copy set `Conditions` 67108864 to 0 and swap the sequence IDs 1000 and 3000. For canal pieces add the game's canal water plane as an object of its own. Checked in files and renders only, not in game.

## Rotating parts

Spinning meshes and lights need no skinning. These facts were read from vanilla cfgs and were not confirmed in game when they were written down.

- Put `<Config><ConfigType>ANIMATION_TRANSFORM</ConfigType>` into the `<Transformer>` of a MODEL, LIGHT or FILE.
- Fields: `Rotation.x/y/z` in radians, `RotationSpeed`, and `Oscillation` (0 = continuous, above 0 = swing). The prison spotlight swings with z 0.349, speed 1.3, oscillation 20.
- After an `ORIENTATION_TRANSFORM` it acts in the local frame. `logistic_02` does this on a FILE: position and yaw, then a swing around y.
- No sequence is needed (`3rd_party05_wheel.cfg` has none).
- To keep a mesh and its light beams in sync, put both into one sub-cfg and animate the FILE entry.

## Parts linked to a bone

- `BONELINK_TRANSFORM` (ModelID = index in `Models`, BoneID) placed before an `ORIENTATION_TRANSFORM` means the placement is in that **bone's space**, not in the building's. Treat it separately in every tool that moves or mirrors things.
- Links can form a chain (dust on the ox's bone on the mill).
- Mirroring linked and animated parts: [mirroring.md](mirroring.md).

## Spot lights

- **A spot light (Type 2) points down (−y) by default.** The `harbor_07` floodlights have an identity rotation.
- Beam direction = heading about y times rotation about x by `-(90 - degrees down)`. Vanilla's own tower lights are built exactly so.
- The sweep is an `ANIMATION_TRANSFORM` with `Rotation.z`.
- To light every lamp of a model, find the lamps from the geometry (triangles whose UVs lie on the lamp glass's colour) and put one light on each. A single generic light file next to a tower with several lamps does not match them.
- Rx(−90°), q(−0.707107, 0, 0, 0.707107), turns it to +z. q(0, 0.707107, 0.707107, 0) turns it to −z.
- Lights work inside FILE sub-cfgs, as in the brazier cfgs.
- Night only: add a `DAYNIGHT_TRANSFORM` to the light's `<Transformer>`. `VISIBILITY_TRANSFORM` conditions are optional.
- Reference: the vanilla lighthouse, `<extracted>/data/graphics/buildings/3rd_party/3rd_party_questobject/3rd_party_questobject_lighthouse.cfg`. Spot light with Rx(−90°), animation z 2.617994 × speed 0.1, Range 30, Theta 0.0698, Phi 0.2007, Volume 0.3, texture `shared_textures/lights/lightbeam_floodlight3.psd`, TextureVolume 1.

## Visuals that depend on a socketed item

No engine state ties a socketed (non-culture) item to a building's cfg:

- `CultureUpgrade/ChangeModule` only swaps museum and zoo modules.
- `ItemEffect/BuildingDecoration` (Mercier posters, 142628) scatters cfgs over target buildings at random.
- `VisualEffectWhenActive` works only for activated items such as fireworks.
- Building sequences are only 0/1000 (idle) and 3000 (work).

A possible workaround is a set buff on the building, a `ConditionIsBuffed` trigger and `ActionSetObjectVariation`. Vanilla does this on labelled quest monuments.

- Object conditions in standalone triggers need `ObjectSession`, which quests supply in vanilla. Without it, `ConditionIsBuffed` never fired.
- `ObjectFilter/ObjectUseParentConditionObjects` exists, but vanilla uses it only in tutorial hints.
- Item and set buffs appear in the object's `UpgradeList@UpgradeGUIDs` in save games. Tractor BuffFactory buffs do too.
- A simpler way is a second variation with `Building/AllowChangeVariation` = 1, so the player switches the look.
