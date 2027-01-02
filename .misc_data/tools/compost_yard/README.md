# compost_yard

Builds `data/graphics/buildings/colony01/compost_yard/` from the vanilla Hacienda fertiliser works. Background: `.misc_data/docs/orient-buildings/compost-yard.md`.

1. Decode the four vanilla ground textures `ground_fertilizer_module_01_{diff,norm,metal,height}_0.dds` to PNG (`texconv -ft PNG -f R8G8B8A8_UNORM`) into one folder.
2. `node build.js <vanillaRoot> <pngDir> <workDir>` writes the meshes, `.cfg`, `.ifo`, `.fc` and the new ground PNGs (into `workDir`).
3. `bash ground.sh <workDir> "<texconv command>"` turns these PNGs into `_0.._2.dds`. Only needed when the ground changed.

`layout.json` holds props, moved people, click boxes, dummies and walkable areas in final coordinates (x, z from -1.5 to 1.5).
