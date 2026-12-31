# Making own figures: structure, size, clothes, loads

How a walking figure is built in the game's files and what to watch when you give it a new body, clothes, tools or size. Based on a set of own figures that showed and moved correctly in game. The clothing advice comes from faults seen there; most of the corrected versions were only checked offline by playing the vanilla animations in Blender. Bodies from Anno 1404: [converting-1404-units.md](converting-1404-units.md).

Figures belong to **two systems**: walkers the session spawns (TrafficFeedbackUnit) and the people a building's `.fc` places. Replacing only one leaves vanilla people in the other. See [vanilla-units-and-street-traffic.md](vanilla-units-and-street-traffic.md).

## How a figure is built

- One small mesh (250 - 400 vertices, each bound to exactly one joint of a Bip01 skeleton; format `P4h_N4b_G4b_B4b_T2h_I4b`), one 512 px diffuse map, no normal map. Non-square BC7 unit textures exist in vanilla (1024 x 512 works well: donor layout left, own parts right).
- Adult mesh height of the vanilla Arctic bodies: 0.64.
- `.cfg`: MODEL 0 = body (mesh + animation list + one material); further MODELs = tools, each a mesh bound to one joint of its own plus one animation file per body animation, played as a parallel track of the sequence.
- SEQUENCEs (walk 2000, stand 1000, work 30xx) name per track a model and one of its animations. PROPCONTAINERs hang props on a joint (hats: one of several at random).
- **Every unit `.cfg` needs an `.ifo` next to it**, or it does not show as a building's figure ([converting-1404-units.md](converting-1404-units.md)).
- Animations address joints **by name**; every vanilla mesh has its own bind pose and joint order. "Normal" and "muscular" bodies (workers, residents, male and female) use the same 29 `Bip01` joints and share animation files; "large" (stout) and "small" (children) have their own.
- **Keep the donor's skeleton and bind pose** and every vanilla animation works on your mesh. A vanilla figure can only be replaced if its animations move every joint your body is bound to.
- A PROPCONTAINER's or BONELINK's BoneID is an **index in the body mesh's joint list** (Head = 10 muscular, 9 normal, 14 stout women). Re-number it when you change the body, or the hat hangs on a hand. Check for hat containers also before you model a hat into the mesh, or the figure wears two.
- The bag carrier's mesh (`production_generic_worker_03`) hangs below a root joint turned otherwise than the other muscular bodies' (`Dummy_geselle_01_LOD2` against `Dummy_LOD2`). In Blender the shared animations lay it on its back. Giving it the usual root, with `Bip01` turned back to match, cures that.
- Level of detail files go by name (`_lod0/1/2`); a name without suffix has one level.
- Tools: model them as they are carried, y up, the bearer facing +x, right hand at -z, bound to the vanilla tool's joint and lying where the vanilla tool lies. They then move exactly like the vanilla one.
- Some skeletons are of a different size altogether (Enbesa's musicians are half height and drawn at 3.3). They cannot take a normal body; use another figure's sequence instead.

### Swapping only the body

1. Copy the vanilla figure's `.cfg` and `.ifo` and swap only the first model's mesh and material. Every animation and tool stays.
2. "Large" and "small" figures cannot take a normal body (their animations carry other proportions); replace the whole figure instead.
3. Make an own Inhabitant asset per copied `.cfg`, then patch the GUIDs in your copy of the `.fc`.

## Size

Three things decide how big a figure looks:

- **Half size everywhere.** The game draws every walker at half its mesh size (FeedbackParametersGlobal 2002022 `UnitScaleFactor` 0.5). It is global, never change it.
- **The folder.** `data/config/engine/unit_scales/unit_scales.xml` lists folders with ScaleStart / ScaleEnd / DistanceStart / DistanceEnd:

| Folders | Scale |
|---|---|
| `data/graphics/units/inhabitants`, `data/dlc03/graphics/units/inhabitants`, `data/dlc06/...`, `data/dlc12/...`, `data/dlc04/graphics/units` (also dlc08, dlc11), `data/cdlc10/graphics/units`, `data/graphics/units/3rd_party`, `data/graphics/campaign/units`, `data/graphics/vehicle/animal_handler` and others | 1.3 at camera distance 15, 2.0 at 60 |
| `data/graphics/units/wildlife`, `data/dlc06/graphics/units/wildlife` | 1.1 at 1, 1.6 at 60 |
| `data/graphics/quest/objects`, `data/dlc03/graphics/quest/quest_unit_groups` | 0.65 at 15, 1.0 at 60 |
| some other quest unit folders | 1.0, or their own values |

  A figure in a folder the list does not name stays at 1.0 and looks 1.3 to 2 times too small. Write own figures below `data/graphics/units/inhabitants/<mod>/`. (Read from the file; the folder fix was not seen in game yet when written.)
- **The figure's own `.cfg`.** `<Transformer>` right after ConfigType, `ORIENTATION_TRANSFORM` / `Scale`, on **every** MODEL. Vanilla does it too (bear 1.3, Enbesa's tractor drivers 1.3).

Figures at vanilla size looked too small next to detailed own buildings in one mod, and a model scale of 1.3 was the correction. A fixed 1.3 only matches vanilla close up, not zoomed out, so check the folder first.

When you scale in the `.cfg`:

- A bone-linked prop follows the joint but not the model's scale: scale Position and Scale of hat containers as well.
- Walk and run cycles must become longer by the same factor, or the feet slide. An ANIMATION's `<Scale>` is its time scale (walk cycles are 1.28 s long, Scale 0.4 plays them in 512 ms = the track's EndTime). A SEQUENCE's Speed is playback and movement speed in one, so ground per cycle = EndTime.
- A unit's `.ifo` lists every sequence: Duration = longest EndTime / Speed, Looped, Speed. Write it anew when sequences change.

Comparing meshes offline says nothing about the size in game: compare in a screenshot, or read `unit_scales.xml`.

## Clothes on a body that moves

- **Fit clothes to the real surface.** Rings laid as ellipses round a 300-vertex body stand off the hips or let the body come through. Cut the body's outline at the height you need and fit each ring direction by direction; pull it taut over hollows (convex hull) and let the top ring clear what lies right below it.
- **Things round the neck** (garlands, cords, straps): move every point along a ray from inside the trunk to just beyond the outermost body surface, and bind it to the joint of the triangle under it (pelvis, spine, neck, clavicles; never head or arms). Bound to one spine joint they sink into the chest when an arm is raised, because the upper chest hangs on the clavicle joints.
- **Skirts:** no middle column bound to the pelvis, or a stepping leg comes through the front; let the columns beside it follow their own thigh.
- Cloaks and capes bound to the spine show raised arms coming through; give them only to figures without raised-arm work, and make them wide enough for hanging elbows.
- Flat flaps standing off the body read as odd squares. Taper them, lay them on the body and give them folds.
- **Children:** adult clothes, a drawn chest or a grown-up hairstyle on a small body reads as a shrunken adult.
- Test with the vanilla animations in Blender: walk, work with tool, greet, bow, cheer, dance, carry.

## Loads

- Who carries how in vanilla: [vanilla-units-and-street-traffic.md](vanilla-units-and-street-traffic.md).
- To change how something is carried, rewrite those sequences to the walk and stand of a figure that carries the way you want and lay your load where that figure's tray or basket is at the start of its walk animation. The facing differs between animations (the vendor's faces +x), so read the place from the tool.

## Telling two tiers apart

At street distance only silhouette, colour and pattern read. Decide a vocabulary per tier (for example undyed cloth and bare heads against printed cloth, headdresses and capes) and never mix it. Tools and buildings then follow the same list.
