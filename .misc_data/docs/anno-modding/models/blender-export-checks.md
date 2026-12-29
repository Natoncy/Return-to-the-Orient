# Checks after a Blender (io_annocfg) export

What the io_annocfg add-on (seen with Blender 3.5) breaks when it exports a `.cfg` or `.rdm`, how each fault looks in game and how to repair it.

## Checklist

Diff the exported files against the version before the session:

1. `MaterialLODInfos`: as many entries as before; several materials need several indices.
2. Model order against every `ModelID` (Sequences, particle `BONELINK_TRANSFORM`).
3. No non-identity transform on a model whose rdm was exported with "Export Anno Model".
4. No `.glb</FileName>` anywhere.
5. Every material **leaf**, not just the model list: textures (`cModelDiffTex`, `cHeightMap`), `GLOW_ENABLED`, `ADJUST_TO_TERRAIN_HEIGHT`, `WindRipples`, `WIND_RIPPLES_ENABLED`.
6. The rdm: vertex format and stride, skeleton pointer, Meta bbox, compared with its sibling LODs.
7. Face orientation: not inside out.

## Faults in the .cfg

| Fault | Symptom | Repair |
|---|---|---|
| **Repeated leaf tags collapse.** `XMLPropertyGroup.to_node` uses `find_or_create`, so `<Indices><i>0</i><i>1</i><i>2</i></Indices>` comes back as `<i>2</i>` | Only one submesh renders ("invisible"), or "broken UVs" | Restore the `MaterialLODInfos` block. Happens on every export of a multi-material model |
| **Models are re-sorted** alphabetically; `ModelID`s are written verbatim | Animations and particles sit on the wrong model | Restore the model order. Harmless only if nothing uses ModelIDs |
| **FileName points at `.glb`** instead of `.rdm` | Model invisible | Fix the extension |
| **Flags change**: `GLOW_ENABLED` 1 to 0, ground `ADJUST_TO_TERRAIN_HEIGHT` 1 to 0, `WIND_RIPPLES_ENABLED` 1 to 0 with `<WindRipples>` lost | No glow, ground or cloth wrong | Restore from the old cfg |
| **DECAL loses `cModelDiffTex` and `cHeightMap`**, although the PNG exists | "Ground not showing" | Restore the lines |

Harmless: flags written twice with the same value, and backslashes in prop paths (vanilla has them too). Keep the file's line endings; `heavy_orient_02.cfg` was LF, not CRLF.

## Transforms applied twice

- "Export Anno Model" bakes the object's world transform into the rdm. The cfg export writes the same transform again.
- A negative scale also bakes the mesh inside out (only positions are transformed, faces are not flipped) and writes `<Scale>-1`, which no vanilla cfg uses.
- Example: the pearl farm `coastal_orient_01`, cut down from vanilla `coastal_colony01_01_lod0`. All 2385 vertices were vanilla plus the cfg Position (-0.336563, 0, 0.554367), and the cfg kept that Position. Symptoms: the pier clipped into the clay and the feedback units stood off to the side, although the `.fc` was untouched.
- Repair: zero the model's Position in the cfg. Check by nearest-vertex matching against the vanilla rdm; the Meta bbox of an exported rdm is unreliable.

## Materials on the wrong faces

- Happens on import when the rdm's MeshInstances are not numbered 0, 1, 2 in order. Vanilla `fertilizer_module_01_lod0` stores building/ground/conveyor with materials 2/1/0. Blender makes slots in part order, the add-on fills slot i with cfg material i, and the building gets the scrolling conveyor material.
- "Export Anno Model" then writes instances 0, 1, 2 in slot order and bakes the swap into the rdm. Symptom: wrong textures, or texture scroll on the wrong part.
- Repair: reorder that model's `<Materials>` in the cfg to the rdm's slot order. Do not patch the rdm; then Blender re-imports it consistently.
- `rdm4-bin -v` prints the MeshInstance list.

## Faults in the .rdm

| Fault | Symptom | Repair |
|---|---|---|
| **Skinning dropped**: format `P4h_N4b_G4b_B4b_T2h` instead of `..._I4b` (stride 24 instead of 28), bones per vertex 0 instead of 1, skeleton pointer (at offset 40) = 0 | The mesh stands still while its outline and bone-linked particles animate | Take the pre-export rdm and copy only the changed positions into it |
| **Static lod0 beside skinned lod1-3 plus wrong Meta bbox** (y max 1.90 instead of 3.22) | "Flickers a lot, only when zoomed in" | Same: copy the 8-byte `P4h` of each vertex into the old rdm (same vertex count and index buffer), then recompute the bbox |
| **Inside out**, winding and normals both reversed | Only single-sided parts show it | Reverse the winding and negate the normals in place |

The exporter also re-encodes N/G/B on every vertex, so a small vertex edit is best carried over as positions only. To check orientation, compare each connected part's face directions with the vanilla part.

## Face orientation in Blender

Inferred from code and data, not confirmed in Blender itself:

- rdm files store triangles counter-clockwise relative to outward normals (true for every vanilla and mod mesh checked).
- The add-on mirrors X on import without flipping faces. Models that export correctly should therefore show **red** (back faces) outside in the Face Orientation overlay.
- "Recalculate Outside", or flipping everything to blue, makes the export inside out.
- After a mirror: apply All Transforms (Ctrl+A), compare the colours with untouched models, and flip only what differs.

## Working copies and .glb files

- Blender reads from its own data root, often a second copy of the mod's graphics. A repair must go into both copies, or the next export brings the fault back.
- On import the add-on converts `x.rdm` to `x.glb` beside it **only if no .glb exists**. After patching an rdm, delete the `.glb` or rebuild it with `rdm4-bin --input x.rdm -n --outdst .`; otherwise Blender keeps showing the old mesh.

## Seen on

heavy_orient_02, 03, 04 and 05, the market stalls' `_props.cfg` (`n_market_stand02`, `market_stand_05`) and `coastal_orient_01`. All were repaired.
