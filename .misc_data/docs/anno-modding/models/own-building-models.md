# Making own building models that sit well next to vanilla

What separates a scripted or hand-made building from a vanilla one, a working method (vanilla texture patches, one baked atlas per building, four levels of detail), sizes, and the Blender pitfalls on the way. Models made this way were judged in game as nearly on par with vanilla. Assembling from vanilla parts instead: [building-kits-and-palaces.md](building-kits-and-palaces.md).

## What makes a model look foreign

A first set of buildings shared one clean procedural atlas (64 materials in cells of 512). They looked low poly, uniform and all the same colour. The cause was not the triangle count alone: **vanilla atlases are photo based and carry baked occlusion and grime.** What fixed it:

1. Use **patches cut from vanilla atlases** as source materials (wood, thatch, reeds, rock), not painted noise.
2. **One unique atlas per building**, unwrapped at world scale, so no two walls are identical. Only roof courses tile.
3. **Bake ambient occlusion from the whole model** and work it into the colour map.
4. Add dirt where stone or wood meets the ground, worn edges, slightly irregular shapes, several materials and colours per building.
5. A ground decal of real earth with the building's baked contact shadow ([ground-decals.md](../textures-and-icons/ground-decals.md)).

Rough numbers that worked: about 13k / 10k / 4k / 1.6k triangles for a large building's four levels, about 285 px per tile, atlas 2048 wide and 1024 to 2048 high, metal at half and mask at quarter size. Small ornaments: atlas from 256 x 256 upwards, still at least 250 px per tile.

## Scale and orientation

- Useful sizes: a person is about 0.3 high, a door 0.4, a storey 0.4 (1 tile = 1.0).
- **Mirror image**: the game shows a model as the mirror image of Blender's view (same numbers, left-handed axes). Buildings do not care, but letters, numbers and script do. Lay writing out mirrored in Blender (on a wall with outward normal n, the reader's right in the game is n x UP) and flip preview pictures left to right so they show what the game shows. Axes and conventions: [rdm-files.md](rdm-files.md).
- **Faces are one-sided.** A parapet or roof wound the wrong way is invisible from one side.
- **Fire** is a particle effect at the source of the flames, never a yellow mesh. Embers and lamps can be glowing geometry.
- **Cloth** is a CLOTH piece, not mesh: [cloth-on-buildings.md](cloth-on-buildings.md).
- **Walkable ground** is generated from the mesh: [blockers-and-gates.md](blockers-and-gates.md).

## Method

- Write each building as a script (one module per building, shared primitives and parts). Rebuilding all of them after a change to a shared part is then one command.
- Build every level of detail from the same script. Islands need names that are **the same at every level**, or far levels show wrong textures.
- Look-alike pieces (posts, planks, stones) can share one island: it saves space, everything gets sharper. Do not share the **top** faces of deck planks, the shade of whatever stands on the first plank repeats along the deck.
- Print warnings from the build: faces whose texture lies mirrored (wrong shading), islands without a place in the atlas, parts outside the plot.
- Fires, lamps, people's places, click boxes and blockers are marks in the script, not hand edits in the `.cfg` / `.ifo` / `.fc`.
- First-person check without the game: perspective camera at eye height 0.3 with back-face culling on. It shows what a preview from above hides, for example a figure that is just a box with octagon eyes.

### Files of a vanilla-like building

| File | Content |
|---|---|
| `.cfg` | models with LODs, material, lights, particles, props, terrain decal, sequences (1000 stand, 3000 work) |
| `.ifo` | BuildBlocker, FeedbackBlocker (walkable ground), one IntersectBox + DamageImpact per solid part, dummies |
| `.fc` | people, fire dummies, birds |
| `rdm/` | lod0..3 |
| `maps/` | diff, norm, metal, mask as `_0.._4.dds`; metal and mask may be smaller |

A quick way to a complete `.ifo` / `.fc` is to take those of a vanilla building with the same plot and move every dummy to your model. **Taking people and dummies from a vanilla building also takes its animals.** A chicken run built from the goose pen shows geese until figure and sequences are swapped (chicken = 1000042).

## Baking and Blender pitfalls

- Blender 3.5.0 bmesh: writing a **second UV layer** overwrites the first. Keep source coordinates in a corner float_vector attribute and read it with an Attribute node.
- Two coincident faces (front and back of a sheet) bake black occlusion. Offset the back by 4 mm.
- Baking object by object took 6 minutes; joining the bake objects first took 1.5.
- Several Cycles bakes at once run out of memory or hang (three parallel were fine, four were not, on one machine). They can also fill the graphics card and bake **black without an error**. Check the result, fall back to the CPU, and bake one at a time.
- Previews that cache a converted vanilla file under the same name as your own show the wrong model. Separate the cache folders.
- Image saving can fail on Windows with "Invalid argument" while a viewer or scanner holds the file; retry.

## Procedural route (simple buildings)

A hand-made pipeline also works: a painter that writes diff / norm / metal / mask for a grid of materials, a small bmesh toolkit (box, tube, lathe, slab with shared vertices and islands placed into the atlas cells) and a layout script. It is quick, but see the first section for how it looks beside vanilla.

## Working with several agents or people

One module per building, shared modules read-only while the group works, a written guide with coordinates, parts and checks, and one worked example. Copying a small shared block into each group's files is fine, but note which files import each other: change one, rebuild its group.

## Skins for vanilla buildings

How a Skin asset is built is an asset matter. For the model side:

- One `Skin` asset per upgrade level, all with the same name, each entered in the vanilla building's `Values/Object/Skins/SkinList`.
- A building without a `<Skins>` of its own inherits one; a list of its own **replaces** the inherited list, so copy the inherited entries in. Use conditions so that a list another mod made meanwhile is only added to.
- Keep the same BuildBlocker (and QuayArea), and keep the dummies other objects use at their vanilla place (for the Sky Trading Post 112726 / 116003 / 116004: the airship's `loadingpier*` dummies).
