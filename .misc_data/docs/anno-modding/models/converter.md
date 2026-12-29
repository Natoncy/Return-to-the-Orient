# The Anno 1404 to 1800 building converter

How the converter works, the conventions its output must follow in Return to the Orient (the mod it was used for, "the mod" below), its known faults, and how to repair models that were already converted.

The converter (`Anno1404To1800BuildingConverter`) is a separate C# / .NET 8 project. For what it produced there see [converted-models-state.md](https://github.com/Natoncy/Return-to-the-Orient/blob/develop/.misc_data/docs/model-conversion/converted-models-state.md). It reads 1404 cfg XML and `.GR2` meshes and writes `.cfg`, `.ifo`, `.rdm` and textures. Fixes marked "converter" below were made in October 2026; check that your build contains them, an older one still has the fault.

## Running it safely

- `dotnet build` works. Build into a scratch folder with `dotnet build -o <scratch>/conv`.
- Copy `2gltf2.py`, `custom_maps/` and `copySelectedVertexIndices.py` next to the exe. The exe reads `config.json` from its current directory, and `custom_maps` / `2gltf2.py` from the current directory minus `bin\Debug\net8.0`.
- Relevant `config.json` keys:

| Key | Meaning |
|---|---|
| `DataPath1404` | main source, for the IAAM pack this is `<sbm>` |
| `DataPath1404Fallback` | second source, `<anno1404>` |
| `ReplacementPathPart` | where the output lands below the mod, e.g. `data\graphics\sbm_import` |
| `DataPathMod` | output root |

- **Point `DataPathMod` at a staging folder, never straight at the mod.** Then copy only the new files. Move what you keep out of the import folder into the mod's own building folders.
- **Keep the staging path short.** GDI+ `Bitmap.Save` fails with "A generic error occurred in GDI+" when a path exceeds MAX_PATH. `subst S: <staging>` helps; remove it with `subst S: /d`. In Git Bash that needs `MSYS_NO_PATHCONV=1`, otherwise `/d` is rewritten to a drive path and nothing is removed. Use a fresh folder per pass.

## Conventions for converted buildings

- **Brightness: `cDiffuseColor` 0.75.** Exceptions are water (0.287625 / 1.373 / 1.210194) and a few tints. The converter template writes 1 (decals 0.997), which looks far too bright in game. Set every grey material to 0.75 after each new promotion, or fix the template.
- **`cAlphaRef` 0.1** on building materials (vanilla uses 0.1 to 0.5). See "Alpha test" below.
- **Ground decals are PNG-only on purpose.** The converter notes "No dds: no ground is shown if generated": the 1404 ground patches are not wanted, and a texture without `_0.dds` was assumed not to load.
  - This is unsettled. One building's PNG-only ground does seem to show in game (two separate observations).
  - When copying converted buildings, keep grounds PNG-only and give real textures their `_0.._2.dds`.

## Faults and their fixes

### Models vanish when zoomed out: tiny MODEL scale

- **Cause (confirmed in game):** IAAM models its own meshes about 30 times too big and scales them by about 0.03 in the cfg. The game drops a mesh drawn at such a scale far too early.
- **Fix:** bake the scale into the mesh and write scale 1 (or s / baked scale) in the cfg. Confirmed on the palace arcade (`bogengang`), then applied to all IAAM models: 157 meshes baked, 86 FILE scales pushed down, 32 scaled child copies made.
- `<Scale>` on a FILE entry below 1 has to be pushed down into the child cfg: multiply the child's positions, scales and decal extents by it. If the child is also used at full size, make a scaled copy instead. Those are the `*_sNNN.cfg` files (NNN = scale x 1000, e.g. `s_window_s800.cfg`, `kleiner_stadtbrunnen_s500.cfg`).
- Check afterwards that the world bounds are identical before and after. 230 of 231 variations were; one differed by 0.075.
- Left alone: shared `1404_import` children at 0.45 to 0.95 (goods, flags, ruins, boats), vegetation cfgs with an empty FileName, and one mirrored cut-out at -0.45.
- **Converter:** bakes by itself now (`Model1404.BakedScale` = the smallest scale per model file if below 0.999, mesh named `<name>_sNNN`). **Gap:** FILE scales are not baked, because children are converted separately.

What was tried first and did **not** fix the zoom pop-out:

- Correct mesh bounds: better, not solved.
- `cAlphaRef` 0.1: still needed for thin masked parts, not the cause.
- Declaring a single LOD: no change.

### Wrong bounds

- Bounds came from raw obj vertices, so meshes scaled 0.03 in the cfg got bounds 30 times too big and floating about 30 m up. FILE-only cfgs got `MeshRadius` 0. Effect: models vanished at some zoom levels.
- **Converter:** vertices are placed with each model's scale, rotation and position first (obj to Anno = `(x, z, -y)`), plus already converted FILE children.

### LOD declaration

- The template wrote `MaterialLODInfos` `[0]` x 5 with only one rdm. A mesh whose name lacks `_lod0` has no other level to load. The template now declares one level (615 blocks were patched in the old output).

### Too dark: missing metal map

- The metal map (RGB metallic, alpha AO from the 1404 normal's blue) is written under the **normal** map's name (`wall_norm_256` becomes `wall_metal_256`). The cfg used to point at the diffuse name (`wall_01_metal`, which does not exist) or at the diffuse itself.
- A missing metal map renders **too dark**. Derive the path from the normal map. Without a normal map there is no metal map: set `METALLIC_TEX_ENABLED` 0. The same applies to mask, dye and height.

### Floating roofs: terrain adaption drops Position.y

- With `ADJUST_TO_TERRAIN_HEIGHT` 1 the game evidently ignores a MODEL's own vertical offset. IAAM sinks ambassador houses into palace parts (y -0.34 to -1.9) as roofs; they floated above the roof by that amount.
- Ruled out by rendering the converted data: GR2 node transforms (identity), winding, submeshes, alpha.
- **Fix:** write 0 for models with |Position.y| > 0.001, and for cfgs placed as FILE children with an offset anywhere above them. Vanilla buildings use 0 in 2,481 materials and 1 in 965. The converter does this for models only. Not confirmed in game when it was written.

### Alpha test

- 1800's ShaderID 8 cuts by diffuse alpha (`cAlphaRef`). 1404 shader 0 alpha-tested too. Other shader indices: 5 grass/ground/fences, 2 trees/plants, 1 cloth/water, 3 flags/waterfall, 6 soldiers.
- IAAM uses this on purpose: its `s_ambassador_house03_diff` alpha keeps only the roof terrace, cap and cornice, so a whole house reads as a roof decoration.
- Without an explicit value thin masked parts fade out at far zoom, where low texture levels average the mask down. The converter now writes 0.1 (vanilla's lowest common value).
- Hidden geometry has further side effects: [hidden-geometry.md](hidden-geometry.md).

### No hitbox

- About half of the 1404 ifos have no `IntersectBox`. The game then picks by mesh bounds, so a building with parts placed in front of it was "clickable from far away". The converter now writes one box over the BuildBlocker footprint up to the BoundingBox top. Not confirmed in game when written.

### Broken paths

- `/` in 1404 paths broke a `Split("\\")` and produced doubled paths like `.../rdm/data/graphics/...`.
- The SBM pack contains cut-off paths (`ata\graphics\...`) and model references with the extension cut off (`...oriental_crane_lod0.`).
- References of the form `sbm_import\props|buildings|landscape\X` meant the vanilla 1404 files and belong to `1404_import\X`.
- **Repair rule:** for a doubled path the right target is always the cfg's own `rdm/` or `maps/` copy. A same-named file in `1404_import` can be a different version: IAAM ships its own recoloured and masked `s_ambassador_house03_diff`, and swapping in the vanilla texture makes a whole house appear where only a roof should be.

### Two meshes with the same file name

- Some 1404 sources have `gr\<x>_lod0.GR2` (the house) and `gr\prop\<x>_lod0.GR2` (the props). The converter names the rdm by file name, so the prop mesh overwrote the house. Seen on IAAM's sugar cane and spice farms: both MODELs drew the prop (932 vertices instead of 1280/1374), and a black filler box (`bob_lod0`) that is normally hidden inside the house became visible.
- Not fixed in the converter. Planned: unique mesh names per building (prefix the folder: `prop_<x>_lod0`), convert the house again, re-point the first MODEL, recompute the bounds.

### Materials flattened

See [multi-material-meshes.md](multi-material-meshes.md).

## Other known gaps

- `m_InstancingModels` (trees, palms, grass, reeds, plant rows, some fence posts) have no `m_FileName` and come out as MODEL entries with an empty `<FileName>`. This also affects older plant and tree cfgs in `1404_import`.
- Child cfgs referenced through FILE are not converted. Look for missing ones and run again; the SBM pack took 3 passes.
- Some SBM sources are malformed XML: `<m_Files>` closed by `</m_Models>` (`o_bigpoller`, `o_bigpoller1`, `s_ziegelblock`) and a doubled `</Info>` in the footbridge_wood04 ifos. Repair copies in an overlay folder and run with `DataPath1404` = overlay, `DataPath1404Fallback` = `<sbm>`.
- Decal TexCoords slightly outside 0..1 crashed the crop (`suppentopf`); fixed in the converter.
- `stairs_bridges/orient/orient_stairs_1_var1.cfg` is referenced but does not exist in the SBM source (only `orient_stairs_1`).

## Repairing existing output without re-converting

Bounds and metal paths can be recomputed in place: take the vertices from the `.obj` the converter keeps (or rdm to glTF through `rdm4-bin`), apply each MODEL's transform, write MeshCenter/Extent/Radius, and re-point or switch off missing metal maps.

## Checking models without the game

The original helper scripts are not in the repo. What proved useful:

- A z-buffered render of the whole cfg with its FILE children, transforms composed, from four sides and top-down, with per-pixel alpha test against the texture. List each part's world bounds next to it. glTF/rdm `v` = 1 - obj `v`.
- A switch that ignores alpha (shows what casts shadows during construction) and a fixed camera, so before/after images can be compared pixel by pixel.
- A skip pattern for child names, to find which kitbashed child draws a given piece.
- Rendering every part with its **own** diffuse texture, to find which part holds a visible piece.
- **Top-down renders were mirrored compared with the game camera.** "Clockwise" read off such a view is anticlockwise in game. Check your tool's handedness before applying a turn. (In the tool used here, azimuth 225 matched the default in-game camera.)
- A small program using `granny2.dll` can print a GR2's art-tool units and its model and bone transforms.
- glTF from `rdm4-bin` keeps Anno's axes (no x flip).
- A texture cache keyed by path shows old textures after re-encoding a dds. Clear it.
