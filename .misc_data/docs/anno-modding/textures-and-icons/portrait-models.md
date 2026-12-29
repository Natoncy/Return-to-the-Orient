# Portrait models: reskinning, combining and converting

How to copy, repaint and recombine the 3D portrait busts, the faults that show in game and their causes, and converting portraits from Anno 1404 and 2205. Where a portrait is set and how the picker works: [portraits-general.md](portraits-general.md).

Mostly checked in software renders; the picker facts come from game screenshots. `<anno1404>` = extracted Anno 1404 data.

## Meshes and cameras

- The model shader (ShaderID 8, ALPHA_BLEND 0) alpha-tests the diffuse, so hair and feather cards work. Vanilla `resident_tier04` and `ai_04` have 10-15 % of their surface on transparent texels.
- A static MODEL with the same transform lines up with the bust's chest, because `neutral_bone` stays at rest. Keep added geometry off `Bone_Head`, or it nods with the head.
- Camera scale: the profile camera gives about 96 px per world unit at 2000x1070. For the picker camera, almost orthographic, about 178 px per scene unit in a 1070 px high shot was measured. They are separate measurements; measure your own view.
- The idle animation turns the head further than the mesh shows, so measure positions in a screenshot.
- The mesh is drawn mirrored in x compared with its glTF export: print text mirrored into the texture. A tattoo or scar moved to "the left" in the preview ends up on the right.

## Placement and size

- Put the head where the vanilla-based portraits have it: eyes at about 4.15 scene height, eyes to chin about 0.91 scene
  units. Portraits converted from other games (Anno 2205) fill the frame: 1.4 times too large and about one unit too low.
- A bust that is moved up or scaled down may show its cut edge. Pull the edge vertices straight down (to about 0.64 scene
  height), only the strip below the frame is stretched.
- Recompute the boxes in `.cfg` and `.ifo` after moving a model.
- The 2D tile needs the same head size as the others: [portraits-general.md](portraits-general.md).

## Copying a portrait for a reskin

- Copy the model folder (`.cfg`, `.ifo`, `.bfg`, `rdm/`, `maps/`) into your mod and rewrite the paths. Also copy textures the `.cfg` borrows from other portraits. Animations and `data/graphics/effects` can stay vanilla references.
- Textures: `<name>_0.._4.dds`, BC7_UNORM, level n = master at 1/2^n size, each file with its own full mip chain, DX10 alpha mode field zeroed like vanilla.
- The variation texture is shared by several small parts; one island can serve three pendants.
- Vanilla skin is baked nearly black towards the back and in places the portrait camera does not see. A changed skin tone leaves ragged spots there.
- To remove paint or tattoos from a face, copy the same pixels from a sibling portrait with the same UV layout and clean skin (for the two island warriors: 122414 has paint, 122416 `story_island_portrait_03_diff` has none). Comparing two such siblings also gives a clean mask of what differs (cloth against skin).
- Wrap a face tattoo round a vertical axis by angle. A flat projection from the front runs over the ears.

## Hair, beards and hats from another character

- Look at the **source portrait next to your result first.** On many characters only the top of the hair is a loose piece; fringe, ear locks, sideburns and nape are sculpted into the head mesh. Moving only the loose cap gives a hard edge high on a bare forehead, and no amount of pushing fixes it. Cut the sculpted parts out of the head mesh as well.
- Heads differ by up to 0.2. Warp the hair by what the skin next to it needs to lie on the new skin; leave the back of the head.
- For a beard, look up the new shape along **rays from inside the head**. Nearest-point projection makes the beard end at the chin. Extend the zone to the throat, or it looks cut off.
- Add the hair as a second animated MODEL in the `.cfg` on the same skeleton (same joint order and bind pose) with a twin track per sequence. Rigid on `B_Head`, blended to the body along braids.
- To remove the old hair, cut it with alpha 0 in the diffuse map. The skull below may be open: close it with a dome. The game culls back faces, so slits appear that a two-sided preview hides.
- Hidden parts must lie at least 0.05 under the skin: positions are 16-bit (steps of 0.008 at head height), and a rim just below the surface comes out as a dark sliver.
- **Compare the metal maps.** One character's hair can be 22 % metallic with low alpha, another's 0 %. Mixed on one head, the metallic part mirrors the blue scene and looks blue-grey in game. Software previews ignore this map.
- Matching colour: order the source's texels by brightness and map them onto the target hair's colours.
- To find where something pokes through, render the suspect part in a signal colour, close up.
- The brow of a face mesh has only a handful of vertex rows; the frown is painted. Reshaping the mesh there draws new creases.

## Swapping clothes and parts

- To put a character into another portrait's clothes, keep the character's own model, rig and animations, empty the triangles
  of his clothes and add the other portrait's shirt mesh as a second MODEL on his skeleton. Then the shirt uses the other
  portrait's textures as they are. Body bones have the same names in the rigs compared, face bones differ, so a shirt can
  change rigs and a face cannot.
- A high collar hides that there is no neck below it: an open collar needs a neck from another portrait.
- Repainting a modelled coat as a shirt does not work: lapels and neckcloth stay visible as shapes.
- Loose pieces (hair bands, earpieces) are removed by emptying their triangles. The freed vertex and triangle slots are the
  cheap way to add small geometry to a 16-bone `.rdm`, because rdm4 cannot write that format. Skin added pieces rigidly to
  the head bone and use a free corner of the sheet for their texture.
- Clothes made separately are bound to the body's skeleton so that all animations keep working; check the ends of every animation.
- Look up documented dress before dressing a figure of a real people, and note which parts are less certain.

## Repainting

- Zones taken from a source texture's colours or seams need not follow the body. Draw garment edges on the mesh (3D
  positions) and check them against it, for example where cloth ends and an arm begins, and keep arm bands below the armpit.
- Keep a portrait symmetric and clean at the seams. Check both sides and all edges before showing it; collars often exist
  on one side only.
- Skin: arms may sit on the body material and face and neck on the head material, with different tint, gloss and metallic
  sheet. Match them by eye in the game.
- To give a face another portrait's skin tone, shift the head sheet with one gain per channel so that the lit front of the
  face matches. Matching the median of the whole sheet made a face with baked light and shade pale and pink. Render both side
  by side to judge.
- A painted hairline may start in front of the hair model and leave a strip of bare scalp. Paint the scalp and the padding
  beside it.
- **Oily skin**: too much gloss. One source had more than twice the gloss of another (cheek 118 against 52); times 0.38 was chosen.
- Recolouring a hat or cloth: change only the HSV hue, keep the painted saturation and brightness; it stays believable and a dark cloth stays just as dark. For an even new colour, flatten the baked light first.

## Light and shadow faults

- **Dark jagged patches with the straight edges of triangles, looking like shadows**: check the smaller mips of the normal map. `texconv -m 0` weights the colours by alpha; a normal map's alpha is the gloss, so at gloss 0 the normals in every smaller mip become 0. Always add `-sepalpha` for normal maps, but not for colour maps with a cut-out alpha, whose hidden colours would bleed in. The largest mip is fine, so a check of the full-size picture finds nothing, and decoding with `texconv -m 0` rebuilds the mips: cut the stored mip out of the file to look at it. Applies to every model, not only portraits. Confirmed in game on a portrait.
- **No switch for shadows**: no shader reads `cModelShadowBias`, and `CastShadows` was only found on particles. The diffuse alpha is no way out either, ShaderID 8 cuts the visible model by it too.
- **Pixelated light on hair in game, fine at level 0**: damaged normal map levels, see Pillow in [texture-formats-and-lods.md](texture-formats-and-lods.md).

## Portraits ported from Anno 2205

- They fill the frame: 1.4 times too large and about one unit too low, see "Placement and size".
- **Pale glass eyes**: a cornea on the glass shader (`cGlassReflectivity` 0.6) in front of the eye mirrors the sky, and the eyeball material is metallic and glossy. No vanilla portrait has a cornea. Remove it from the mesh, make the eyeballs non-metal and barely glossy, recolour the iris. **Confirmed in game.** Other ported 2205 portraits probably have the same fault. (Lowering `cGlassReflectivity` to 0.15 instead was tried but never confirmed in game.)
- Suit lamps: switch `GLOW_ENABLED` off.

## Converting Anno 1404 portraits

The conversion scripts are in the Return to the Orient repo, `.misc_data/tools/portrait_1404` and `portrait_body` (detailed READMEs). 1404 portraits are busts; there is no full body in the game data. Chain:
1. Nexus Buddy 2: `.gr2` -> `.cn6` (mesh) + `.na2` (world matrices at 60 fps).
2. Blender 3.5 with `io_import_cn6` / `io_import_na2` -> `.glb`.
3. `rdm4-bin -sa ... --no_transform` -> `.rdm`.

**Traps**
- **Headless Nexus Buddy:** build an x86 exe with `csc` that references NexusBuddy2.exe.
  - The form constructor throws in `Available.Startup` when the registry value `HKCU\Software\Firaxis\Tools\ToolAssetPath` points to a folder without `Assets`. Catch it: `NexusBuddyApplicationForm.form` is already set, only `new GrannyContext()` is missing.
  - It needs the legacy-v2 app.config, leaves `temp[anim]open<digits>.gr2` in the temp folder, and exports `.na2` at 60 fps by default, not the animation's 120.
- `io_import_cn6` deletes the root bone. Root-only vertices stay static (glTF `neutral_bone`); root+head vertices follow the head.
- `io_import_na2` never keys bone 0 (the 1404 animations turn the root about 30°) and keys only location and rotation.
- **Scaled or mirrored bones come out wrong:** a mirrored bind matrix (det < 0) is off by 20-150 units in every frame; a head scale of 1.29 moved a face by 5-10.
  Exact fix before Blender: rewrite each `.na2` matrix as `RestRigid * IWT * W(t)` (`na2rigid.js`), where RestRigid is the chain of the `.cn6` local position + quaternion. No weights need dropping.
- rdm4-bin converts only the **first glTF mesh**: merge sub-meshes first. It names export buffers `buffer0..n.bin`: give each export its own folder, or they overwrite each other.
- Bone names in `.cn6/.na2` are UTF-8 (`strähne_links`): keep the bytes (read and write as latin1).
- **Sick Emperor:** Granny crashes (access violation) when sampling any animation on his mesh. The 64-bit file is not the cause (the addon's 64-bit meshes work); resave, BR2 rebuild and `IGrannyCurve.Sample` all fail.
  Give him the healthy Emperor's animations, retargeted per bone as motion relative to the parent about his own pivots (`na2retarget.js`); his medals stay at rest. Moving each pivot as the Emperor's moved pushed an eyeball out of the mask's eye hole.
- The base-game portrait `player` has an all-black placeholder texture. The Venice addon's two (`<anno1404>/addondata/graphics/units/portraits`) use a newer `SkinBone_*` rig. The Spy's 1404 cfg plays talk clips in his idle moods; use his own `*_idle` files.
- Turned busts (Lord Northburg, Sick Emperor) and their tiles: [portraits-general.md](portraits-general.md).

**Adding a lower body:** extrude the bust's bottom rim straight down in a recentred, de-turned frame. Search the rim on still triangles only (the Witch's hair strands reach the rim). Carry the rim colours down and fade them into a wide average; a dark belt with a buckle sat at eyes +190..204, hips at eyes +238 mesh units.
