# Hidden geometry: phantom shadows and outline specks

Why invisible triangles still show up in game, and how to remove them for good.

## The two effects

| Seen in game | Cause |
|---|---|
| Extra shadows with no model while a building is being built or demolished; the finished building is fine | Parts hidden by diffuse alpha. The construction/destruction shadow pass evidently does not alpha-test (inferred from the symptom) |
| Small filled specks floating in the hover/selection outline | Triangles collapsed to `(i,i,i)`. Each one is drawn as a speck at that vertex (seen in game) |
| Outline of a part that is not there (a yellow truss for a hidden roof) | Geometry whose diffuse alpha is fully transparent. The outline ignores alpha (seen in game) |

The IAAM/SBM models kitbash whole 1404 meshes and hide what they do not need with alpha (`cAlphaRef` 0.1, ShaderID 8). The palace main building carried a second palace, the corner tower a whole residence, the silo a half-timbered crop farm, the forester market stalls. Vanilla does not work this way: elsewhere in Return to the Orient only 4 vanilla meshes had a few transparent triangles.

## Rule

**Remove geometry by rebuilding the mesh without it.** Do not collapse triangles and do not rely on alpha.

An earlier pass collapsed about 30k transparent triangles in place. That cured the shadows and caused the outline specks. All those meshes have since been compacted. Do not repeat that method except as an intermediate step.

## Tool: `.misc_data/tools/rdm_compact` (Return to the Orient repo)

See its README for all commands. Usual order for a new IAAM promotion:

1. `scanmod.js <modRoot> [filter]` lists meshes with degenerate or zero-area triangles.
2. `batch.js <modRoot> <list> <workDir>` is a dry run: backup, rebuild, `samegeo`, and loading in both `rdm4-bin` builds. It installs nothing.
3. Copy `<workDir>/new/...` over the mod files.
4. `dropmodel.js` removes MODEL blocks whose mesh became empty.

`rebuild.js in.rdm out.rdm [tex0.png,...]` also drops triangles that are fully transparent in the given textures.

Things to know:

- **`ZERO=point` on anything that might be cloth.** `n_corsair_harbour_building_03_cloth.rdm` is entirely zero-area at rest; the default `ZERO=area` would delete it.
- Pointers are only searched on 4-byte steps from each section start. A byte-wise scan hit false values and corrupted `n_small_pool`, which made `rdm4-bin` panic.
- An empty MeshInstance makes `rdm4-bin` panic (`left != right`). Lower the MeshInstances count (at mi-8) and drop that material from the cfg MODEL, or drop the whole MODEL.
- A rebuild with nothing to drop is byte-identical on vanilla, New Horizons and mod meshes. That is a good self-test.

## Deciding what is invisible

- Alpha limit used: 25 of 255 (the game's 0.1 cut).
- Allowing up to 1% visible footprint per triangle removed the last floating shards; that 1% was only stray mask-edge pixels.
- If one rdm is used by cfgs with different diffuse textures, clean a copy per texture and re-point that MODEL. The hashed names such as `obelisk_1674a7_lod0.rdm` come from this. Include `_lodN` siblings.
- All IAAM meshes that were cleaned use material slot 0 only. Check this first ([multi-material-meshes.md](multi-material-meshes.md)).

A sub-part cfg can be a single prop: a FILE entry may reuse the parent's mesh with a texture that masks everything but one piece. The potter's second part was the whole house showing one floating wooden cabinet. Delete the FILE entry and the orphaned files then; no mesh edit is needed.

## Verify

- An alpha-tested render must be the same before and after (0 to 14 pixels difference per building at mask edges in the first pass; pixel-identical for a compact).
- `tinytris.js` reports 0 degenerate triangles and 0 orphans.
- Both `rdm4-bin` builds load the file.
- `danglingrefs.js` finds no missing files.
