# Copying vanilla models, and blurry converted textures

How to bring a vanilla building's files into a mod completely, and how to fix 1404/IAAM conversions that look blurry until the first close zoom.

## Copying a vanilla model into a mod

Learned on the oil harbour: 150 files and 43 changed paths per cfg.

- **A path in a cfg is not one file.**
  - For `x_lod0.rdm`, ship every `x_lodN.rdm`. LODs seem to be found by file name. The harbour cfgs have no `MaterialLODInfos` at all, and neither do about 70 % of the vanilla cfgs sampled. This is inferred, not tested in game.
  - Texture paths `x.psd` and `x.png` both mean `x_0.dds` to `x_4.dds` on disk.
- **Blender only needs the DDS files.** io_annocfg looks for `x_0.dds`, then `x_0.png`, and runs texconv itself when the PNG is missing (`get_texture` in `anno_objects.py`).
- **Merging several vanilla folders into one `maps/` can clash.** `harbor_14_mask` is different in the Old World (`harbor_14/maps`) and in Enbesa (`dlc06/.../harbor_14_colony_02/maps`), and the vanilla cfgs use both, depending on the tier. Compare checksums before you merge files with the same name, and rename one.
- **Copy only the model's own meshes and textures.** Include textures from other vanilla sets that the building mesh's materials use (for the harbour: quay and stairs of `quay_system_02`, the `harbor_15` silo).
- **Leave as vanilla paths:** props, particles, lamp and light sub-cfgs, `plane.rdm`, ruin decals (`building_rubble_decal`) and `effects/default_*`.
- **Rewriting paths:** edit the text as latin1 and keep CRLF and each line's slash style. `FileName` uses `\` and textures use `/`. Don't use Git Bash `sed`, because it strips the CRLF.
- If you keep a separate working copy for Blender, change both.
- Vanilla oil harbour tiers and meshes: 01 → `harbor_14_01`, 02 → `harbor_14_02`, **03 → `harbor_14` (no number)**, 04 → `harbor_14_04`.
- **An edited lod0 only shows up close** while lod1–3 are still vanilla copies. Delete or rebuild them after an edit.
- Before you open large vanilla meshes in Blender, read about Meta blocks in [rdm-files.md](rdm-files.md).

## Converted models look blurry until zoomed

**Symptom:** a model converted from Anno 1404 or the IAAM mod looks low-res at normal zoom. After one close zoom it stays sharp.

**Fix, confirmed in game:** replace every `name_N.dds` (N ≥ 1) next to a `name_0.dds` with a link file `name_N.dds.lnk`. Its content is the game path of `name_0.dds`, without a newline. The built-in mod loader resolves `.lnk` for any file type, not only `.xml`.

```
python .misc_data/tools/lod_links/make_links.py <folder> [<folder> ...] [--dry-run]
```

- The script is in the Return to the Orient repo and safe to run again. It skips links whose path would be longer than 152 characters.
- `cfg_textures.py <cfg|folder>` in the same folder lists every texture a model uses, including FILE children, with its tiers (for example `0,1L,2L`, where L is a link).
- Run it again after anything that writes new `_1` and `_2` files.
- To undo it, restore the files with git.

**Why it happens (best explanation, not proven):** at normal zoom the game streams a lower texture tier for every model. Vanilla has 230–460 texels per metre at `_0` and ships 5 tiers, so the lower tier still looks sharp. The 1404 conversions have 75–115, so their `_1` has only about 40.

**Cost:**

- These textures stay at `_0` all the time, the same state the game reaches after the first close zoom.
- Players on low texture quality lose the downscaling.
- Whether the engine keeps one copy or one per tier is not verified.
- The links are a workaround. The real fix would be textures with 2–3 times the resolution, which costs more data.

**Tried without effect in game:** baking the model Scale into the vertices, repacking to a 512 texture, and correcting the cfg bounds and the rdm bounding box. The texture data itself was clean.
