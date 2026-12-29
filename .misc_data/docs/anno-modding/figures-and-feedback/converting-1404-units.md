# Converting Anno 1404 units and their animations

How to bring Anno 1404 people into Anno 1800: rigid rebind onto Anno 1800 skeletons, animation retarget, dummy conversion, and every failure on the way.

Placeholders: `<anno1404>` = extracted Anno 1404 data, `<extracted>` = extracted vanilla Anno 1800 data. Tools: rdm4-bin, Nexus Buddy (gr2 reader), annotex (DDS). The conversion scripts were not kept;
the methods below are complete enough to redo them. Related code in the Return to the Orient repo: `.misc_data/tools/portrait_1404/` (gr2 → na2 → glb chain, `nbdriver/NbDriver.cs`).

## Mesh: rigid rebind

- 1404 unit meshes and 1800 resident meshes are both rigidly skinned 3ds Max Bipeds: one bone per vertex, 1800 vertex format `P4h_N4b_G4b_B4b_T2h_I4b`.
- Move each vertex from its bone's 1404 bind frame into the same bone's 1800 bind frame (from the glb inverse bind matrices), × s ≈ 0.75 (children 0.86).
- 1404 bones the 1800 rig lacks (skirt Bone03/05, water salesman Bone01) go to the nearest existing ancestor. On the normal-female rig the skirts therefore follow the pelvis rigidly (known, cosmetic).
- The stout 1404 Biped's root is `Bip m dick`; rename it to `Bip01`.
- Build the output glb on the target's own vanilla body rdm as template (rdm4 `-s` export), armature un-parented, duplicate bone names suffixed. Vanilla `normal_f_01` has two identical `bucketR_LOD2` bones that make rdm4 panic.
- Then `rdm4 -s --no_transform -g P4h_N4b_G4b_B4b_T2h_I4b`.
- Some 1404 meshes are stored in other units: belly dancer about 30×, clay pit worker about 29× too large. The dancer (s = 0.025) works because her clips share the units (hip 0.33 m = template). The clay pit worker also has a custom `Bone01…`
  rig.
- Female normal rigs have a second material slot (`texture_02`); unify all materials of a converted body MODEL.
- Some units have two meshes with different textures (coffee worker: body `_diff`, baby bag `_equipment_diff`). Check which texture belongs to which mesh.

Checks that passed: joint order, bone count and rest bounds equal vanilla per skeleton; winding equals vanilla (CCW); posed joint positions identical under the same clips.

### Reading 1404 unit meshes

Nexus Buddy's mesh reader crashes on 1404 units: their BoneIndices are Granny type 20 (UInt32), which its struct table gives length 0. The fix was a dump that reads the vertex layout itself and writes the bind-pose OBJ, the bone per vertex
and the skeleton. The repo's `NbDriver.cs` does not contain that dump.

## Every unit .cfg needs an .ifo

**Confirmed in game: a unit `.cfg` without an `.ifo` next to it does not render as a building feedback actor.** Copy the `.ifo` of a unit on the same rig. (One unit, the stout bazaar trader, once showed without one in one building; unexplained.)

## Animations

- **1800 resident rigs are 1404 Bipeds**: 31 bones `Bip01 …`, same hierarchy; vanilla 1800 anim rdms even carry 1404 `buerger01` .max paths. The normal 1800 rig's bind orientations equal the 1404 guest's bone for bone. The muscular rig's differ (up to 0.27).
- **Retarget formula: 1800 bone world = TURN · 1404 bone world.** Copy every bone's local rotation 1:1 from the world matrices (conj(parentWorld) · world). TURN = Bip01 rotated -90° about Y (1404 clips face -z like the bind, 1800 clips face +x). Bip01's
  translation × k = 0.328/0.431 = 0.76 (pelvis heights). Other translations and Dummy01/02 come from an 1800 template clip.
- Do **not** add a bind-delta step. The mesh rebind already absorbed the rest-pose difference. Some 1404 bodies (nomad01) are modelled arms-down, others in T-pose, and the bind-delta version left their arms in T-pose.
- Bip01's channel is clip-space on every rig, including muscular and large_f, whose Bip01 hangs under `Dummy_LOD2`.
- Chain: gr2 → NbDriver → `.na2` → write the clip into an rdm4 glb of the 1800 mesh → `rdm4-bin -s -a --no_transform -g P4h_N4b_G4b_B4b_T2h_I4b_W4b` → `anim_0.rdm`. The rdm4 anim round trip is lossless (keys identical, only the .max header text differs). Bone axes were within
  0.04° of the source.

### Track-list traps

- rdm4's glb puts mesh + skin on an `armature` node that parents Bip01, and glTF → rdm then writes a 32nd `armature` track (vanilla clips: 31). Make the mesh node and Bip01 separate scene roots before converting.
- **Bodies lying flat in game:** rdm4 adds an idle track for every channel-less skin joint. On the muscular and large_f rigs that produced a `Dummy_LOD2` track (muscular rest = -90° about X) that tipped the body over in game. Vanilla clips have none. Make Bip01 a scene root and
  keep only its subtree as skin joints (remap the vertex joints). Track lists must equal vanilla: 31, large_f 35 with Bone01-04. The same body looking flat in Blender was the real symptom, not a Blender quirk.

### Sequence mapping

1404 sequence names (`_SEQ_*` in the 1404 `cslapi`): 1000 WALK01, 2000 STAND01, 5000 IDLE01, 7000 CHEER, 7500 LOOKAT, 8000 HOMAGE, 8500 GREET, 8700 BUY, 8800 TALK, 9000 PROTEST, 13000 PANICRUN, 14000 DEMO_WALK, 15000 DEMO_STAND, 17000 DONATE.

They were mapped onto the 1800 sequences 1000/1001-3/1010/1011/1020/1021/1030-32/1040/1041/1050/1052/1060-62/1090/1091/2000-04/2010/2100/2101/2200/2201/4000/5300-02 where the 1800 sequence is body-only (229 clips). Sequences with props keep their 1800 clips.

**Use standard sequence IDs.** Units with new IDs (6100+, 6199) showed no actor in game, while vanilla IDs on the same file did.

## Clean-up of converted cfgs

- **Hats and crates above heads:** Enbesa hats are `PROPCONTAINER`s on the head bone (`props/orient/hats/`), and there are also South American `clothing_elements/south_american_hat_*` containers and the with_pot `stuff_carried` crates and pots. All head props were removed; spine buckets and baskets stay. Muscular
  rigs offset the glTF joint index by one against the `.cfg` BoneID (`Dummy_LOD2`), so match by prop name too.
- **Floating tools:** special units copied from a Tier 1 resident `.cfg` keep tool MODELs (hammer, shovel) that vanilla work sequences drive. Once those clips are replaced the tools hang in the air. Strip such cfgs to MODEL 0 with no PropContainers, empty Particles and only their own sequences. Converted
  residents keep their prop sequences.
- After a swap, scan all cfgs for the old body rdms and for textures under `units/orient/inhabitants/*/maps`.

### Two-sided bodies

32 of the 39 1404 bodies are open shells, so there were holes from behind (for example between the legs of envoy04's robe).

- Append a reversed copy of every triangle to the index buffer of the **original** rdm. Vertices, skeleton and inverse bind matrices stay byte-identical.
- Find the pointers by building the mesh with rdm4 twice (as is and doubled) and diffing. They sit at unaligned offsets in the joint table, 37-42 per file. An aligned scan found only 7 and broke rdm4's parser.
- A glTF round trip is not usable here: it flips tangent signs and adds an armature joint.
- Untested in game when noted. The 7 closed meshes are unchanged.

### Unit size

- Converted people looked too small next to vanilla ones, although nothing in their own files shrinks them. **Probable cause, found later:** the game enlarges figures by folder (`unit_scales.xml`), and units outside the listed folders stay at 1.0. See "Size" in [own-figures.md](own-figures.md); not verified on these units. Measured heights: 1404 bind 0.64-0.72; vanilla Old World 0.661, New World 0.647, Enbesa 0.643-0.649, Santa 0.742. Skinned posed height: vanilla 0.632, 1404 body + vanilla clip 0.639, 1404 clip 0.654.
  Feedback scale is 0.5 everywhere in vanilla (`UnitScaleFactor`), and no per-unit asset scale property exists. The lost hats make up part of the impression.
- Applied fix: `ORIENTATION_TRANSFORM` **Scale 1.2 on MODEL 0** of the unit cfgs (not on vehicle drivers). Vanilla only scales prop models like this, never a body. Risk: bone-linked props may not follow the scale (untested when noted).
- When you place such a unit's body directly as a MODEL, use 0.5 × 1.2 = 0.6.

## Converting 1404 feedback spots

- Anno 1404 has no feedback file. A script per building, `<anno1404>/data/ai/buildings/<name>.csl`, spawns units at `.ifo` dummies: `_createObjectVariationAtDummy(..., GUID, variation, hid, "guest", index, -1)` → dummies `guest01…`, then sets an idle sequence (`_SEQ_WORK01` …). GUID names are in
  `<anno1404>/data/ai/cslapi.xml`. The unit's 1404 cfg maps sequence IDs (6000-6002 work, 2000 stand) to gr2 clips.
- 1404 `.ifo` integers / 4096 = metres, same axes as the converted building.
- 1404 people face their dummy's **-z**, Anno 1800 actors face +x: **yaw_1800 = yaw_1404 + 90°**.
- Some dummies belong to 1404 event scripts (bazaar: water, prophet, thief); ignore them.
- Check "center" dummies against fountains: `center01` of the academy of wisdom is the middle of the courtyard fountain. More on spots: [placing-people.md](placing-people.md).
