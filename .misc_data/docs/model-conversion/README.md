# Model conversion and geometry work

How Anno 1404 buildings get into this mod, how converted or vanilla meshes are rebuilt (mirroring, extra storeys, interiors, cut-outs), and what goes wrong on the way.
For the plain file formats (`.cfg`, `.ifo`, `.rdm`) see [../model-files/README.md](../model-files/README.md). For which building came from which source see `.misc_data/orient_building_sources.md`.

Placeholders in these guides:

- `<extracted>`: extracted vanilla Anno 1800 data
- `<anno1404>`: extracted vanilla Anno 1404 data
- `<sbm>`: extracted SBM/IAAM pack (community asset pack for Anno 1404, 1404-format `.GR2` + cfg)

## Read this first

1. **Diff the `.cfg` after every Blender (io_annocfg) export.** The exporter silently collapses `MaterialLODInfos`, re-sorts models, applies transforms twice, drops skinning and can write `.glb` file names. Most "model invisible" reports came from this. [blender-export-checks.md](../anno-modding/models/blender-export-checks.md)
2. **Never hide geometry by collapsing triangles or by diffuse alpha.** Collapsed triangles show as specks in the hover outline; alpha-hidden parts cast shadows while the building is under construction and show in the outline. Remove them with `.misc_data/tools/rdm_compact`. [hidden-geometry.md](../anno-modding/models/hidden-geometry.md)
3. **A tiny `<Scale>` on a MODEL makes it vanish when zoomed out.** Bake the scale into the mesh. [converter.md](../anno-modding/models/converter.md)
4. **Terrain adaption drops a MODEL's own `Position.y`.** Models with a vertical offset need `ADJUST_TO_TERRAIN_HEIGHT` 0. [converter.md](../anno-modding/models/converter.md)
5. **Converted materials need `cDiffuseColor` 0.75**, not the converter's 1, or the building is far too bright next to the others. [converter.md](../anno-modding/models/converter.md)
6. **The converter merges multi-material meshes into material 0**, so the second texture's parts show scraps of the first. [multi-material-meshes.md](../anno-modding/models/multi-material-meshes.md)
7. **IAAM folder and file names lie.** `prop.cfg` can hold a whole house and `heuhaufen` is a granary. Look at a render before moving or deleting anything. [iaam-pack-notes.md](../anno-modding/models/iaam-pack-notes.md)
8. **A skyscraper level without a `nextFloor` dummy in its roof `.ifo` has no visible upgrade arrow.** [floor-stack-levels.md](../anno-modding/models/floor-stack-levels.md)
9. **Extra storeys: list the triangles that did not move after each build.** Forgotten overhangs stay at the old height. [storey-insertion.md](../anno-modding/models/storey-insertion.md)
10. **Barefoot units belong only inside the Grand Mosque**, and an interior must never poke through the outer model. [mosque-interior.md](mosque-interior.md)

## Files

[general] = true for any Anno 1800 mod. [orient] = this mod's GUIDs, buildings, files and decisions. General files may still name an Orient building as an example.

| File | | Covers | Read it when |
|---|---|---|---|
| [converter.md](../anno-modding/models/converter.md) | [general] | The 1404 to 1800 converter: running it, conventions, bugs fixed and open, repairing output, previewing without the game | You convert a 1404 building, or a converted one is dark, bright, floating or vanishing |
| [multi-material-meshes.md](../anno-modding/models/multi-material-meshes.md) | [general] | Meshes with several materials flattened to slot 0: detection, splitting, false positives | A converted model shows scraps of the wrong texture |
| [hidden-geometry.md](../anno-modding/models/hidden-geometry.md) | [general] | Alpha-hidden and degenerate triangles, `rdm_compact` | Phantom shadows, specks or odd outlines; any new IAAM promotion |
| [iaam-pack-notes.md](../anno-modding/models/iaam-pack-notes.md) | [general] | What the IAAM/SBM pack's misleading file names really contain | You pick or convert a model from the pack |
| [blender-export-checks.md](../anno-modding/models/blender-export-checks.md) | [general] | io_annocfg import/export faults, symptoms and fixes | Before and after any Blender session |
| [mirroring.md](../anno-modding/models/mirroring.md) | [general] | What a mirrored building needs, checks | You mirror a building |
| [storey-insertion.md](../anno-modding/models/storey-insertion.md) | [general] | Raising a building by whole storeys: method and pitfalls | You add a storey |
| [floor-stack-levels.md](../anno-modding/models/floor-stack-levels.md) | [general] | `FloorStackOwner` levels, skyscraper button, icon height | You add residence levels, or an icon sits inside the roof |
| [building-interiors.md](../anno-modding/models/building-interiors.md) | [general] | Walkable interiors: walk areas, sun leak, event crowds, new unit clips | You build an interior |
| [vanilla-props.md](../anno-modding/models/vanilla-props.md) | [mixed] | Vanilla ware props, vehicle scale, finding free floor; the market stalls that use them | You dress a building with vanilla props |
| [converted-models-state.md](converted-models-state.md) | [orient] | Which of these repairs are already applied here, and what is open | Before repairing models in `1404_import` or `buildings/orient` |
| [iaam-assets.md](iaam-assets.md) | [orient] | Which buildings use IAAM files, promotions, per-building fixes (palace, lighthouse, fountain, silo, tents, cistern) | You touch `buildings/orient/sbm` or anything built from IAAM parts |
| [envoy-tall-houses.md](envoy-tall-houses.md) | [orient] | Envoy levels 2 and 3: GUIDs, bands, regions and atlas columns per house | You change the Envoy houses |
| [mirrored-buildings.md](mirrored-buildings.md) | [orient] | The six mirrored production buildings and the Elmore mixer | You edit one of them |
| [mosque-interior.md](mosque-interior.md) | [orient] | The Grand Mosque's prayer hall, washing benches, pilgrimage crowd | You edit the Grand Mosque |
