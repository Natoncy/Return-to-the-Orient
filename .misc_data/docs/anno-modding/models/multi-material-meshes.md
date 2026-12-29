# Multi-material meshes flattened by the converter

Why some converted models show scraps of the wrong texture, how to detect it and how to split the mesh.

## Symptom and cause

- Symptom: part of a model shows pieces of an unrelated texture (windows on the lighthouse platform, bazaar-texture scraps on a stall's back panel).
- 1404/IAAM GR2 meshes can have several material submeshes. `evegr2toobj` shows them as `g` groups in the obj (`01`/`03`, `17 - Default`/`21 - Default`), in the order of the 1404 cfg's material list.
- The converter writes **one** MeshInstance with material 0 for all triangles. The cfg still lists both materials, but slot 1 is never used. The second group therefore samples the first texture with UVs made for the second.

## Detection

Convert the source with `evegr2toobj.exe <src> <dst>` (Windows paths). IAAM sources are `<sbm>/data/graphics/iaam/.../gr/*.gr2`.

1. List each mesh's material count in the cfg against the slots the rdm uses. `cfg materials 2, rdm uses 0` is suspicious. Vanilla meshes with several slots show `0,1`.
2. **That alone is not proof.** Convert the source GR2 to obj and count the `g` groups. Only 2 or more groups mean a real fault.
3. Check that the obj triangle order matches the rdm (UVs are v-flipped in the obj).
4. To see which group belongs to which texture, plot a group's UVs over each texture. The right one lines up with the painted features.

Single-group meshes that look suspicious but are fine:

- `s_footbridge_wood01_4x1` (IAAM quay wall). IAAM draws it twice; the second MODEL's texture is fully transparent on those UVs, so it never rendered. Only the look of the first counts.
- `s_sultan_mosque_unfinished_00/01/02`.

## Fix

- Keep group A (the first cfg material) in the original rdm.
- Put group B in a copy of the rdm and add a duplicate MODEL that points to it, with the two materials swapped.
- Splitting by collapsing the other group's triangles keeps the file layout identical, so no pointers need fixing. Then compact both files, because collapsed triangles show in the hover outline: [hidden-geometry.md](hidden-geometry.md).
- **Split first, clean hidden geometry afterwards.** If transparent triangles were already removed, the second group was judged against the wrong texture. Start from the mesh as it was before the clean-up.

Meshes fixed in Return to the Orient: [converted-models-state.md](https://github.com/Natoncy/Return-to-the-Orient/blob/develop/.misc_data/docs/model-conversion/converted-models-state.md).

Preview tip: if a converted texture ships only as `_0.dds`, read that. Falling back to the vanilla path rendered such parts grey.
