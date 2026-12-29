# Model files: .cfg, .ifo, .rdm, .rdp

File formats, conventions and placement rules for buildings, ships and effects. Converting Anno 1404 models, exporting from Blender and larger geometry makeovers are in [model-conversion](../model-conversion/README.md).

`<extracted>` is a folder with the extracted vanilla game data (it contains `data/graphics/...`). Other paths are relative to the root of the "Return to the Orient" mod. Scripts named `.misc_data/tools/...` are in that repo. Several have the path to the extracted data, `rdm4-bin` or `texconv` hardcoded, so adjust it before the first run (see [tools-and-checks](../tools-and-checks/README.md)).

## Read this first

- **No XML comments in `.cfg` or `.ifo` files.** A model placed after a comment did not appear in game. ModOps XML may have comments.
- **A cloned building with a different `.cfg` needs an empty `<Mesh/>` in its asset.** Without it, the building has no preview and cannot be placed or clicked.
- **`ADJUST_TO_TERRAIN_HEIGHT` 1 drops the MODEL's `Position.y`.** Roofs float. Bake the offset into the mesh.
- **`MaterialLODInfos` is a mapping, not a set.** A short list hides submeshes. Declare only LOD levels whose files exist.
- **`rdm4-bin` and Blender read only the first Meta block of a mesh.** Large vanilla buildings have several, and re-exporting writes back only the first.
- **`rdm4-bin` flips tangents on the way back to `.rdm`.** Without the armature fix it also adds a bone.
- **Connector dummies sit on the tile just outside the BuildBlocker.** Water consumers use `watersupply_connector`, sources use `irrigation_connector`.
- **On coastal buildings +x is the sea.** The shoreline is at about local x = 0.
- **`<WaterBlocker>` blocks ships. It does not hide water.** Hiding water takes a cutout material or a game object.
- **Generated files undo fixes.** After a generator rewrites textures or cfgs, run `lod_links` and `terrain_bake` again.

## Files

[general] = true for any Anno 1800 mod. [orient] = this mod's buildings, numbers and decisions. [mixed] = both.

| File | Scope | Covers | Read it when |
|---|---|---|---|
| [cfg-files.md](../anno-modding/models/cfg-files.md) | [general] | Comments, `<Mesh/>`, transforms and quaternions, terrain height, LOD material lists, visibility conditions, rotating parts, lights, glow | You edit or generate a `.cfg` or clone a building |
| [ifo-files.md](../anno-modding/models/ifo-files.md) | [general] | Rail and canal connectors, click hitboxes, cart markers, coastal axis | You edit an `.ifo`, or a building can't be clicked, connected or reached |
| [rdm-files.md](../anno-modding/models/rdm-files.md) | [general] | rdm4-bin, byte layout, several Meta blocks, tangent rules, mirroring, animations | You change geometry |
| [vanilla-copies-and-blurry-textures.md](../anno-modding/models/vanilla-copies-and-blurry-textures.md) | [general] | Copying a vanilla model into a mod, LOD files, converted models that look blurry until zoomed | You localize a vanilla model or add a 1404/IAAM model |
| [water-cutouts-and-canal-pipes.md](../anno-modding/models/water-cutouts-and-canal-pipes.md) | [general] | Hiding ocean water, the vanilla cutout plane, river mouths, canal pipes and troughs | Water shows where it shouldn't, or a building needs a canal connection |
| [ship-hulls-and-sails.md](../anno-modding/models/ship-hulls-and-sails.md) | [general] | Hull water cutout, player logo on sails | You edit a ship |
| [particles-rdp.md](../anno-modding/effects-and-audio/particles-rdp.md) | [general] | `.rdp` format, shader behaviour, placing effects | You edit or place particles |
| [world-map-meshes.md](../anno-modding/sessions-and-world-map/world-map-meshes.md) | [mixed] | Defects in the Kingsgrove terrain meshes and the fix in the shared world map mod | You touch world map terrain |
| [orient-model-status.md](orient-model-status.md) | [orient] | What was baked, fitted, moved and linked, per building; open and untested points; project rules | You edit an existing building or ship of this mod |
| [orient-canal-outlets-and-riverbeds.md](orient-canal-outlets-and-riverbeds.md) | [orient] | Noria outlet, canal inlets of the consumers, the cutout planes on the islands | You edit one of these buildings or an island riverbed |
