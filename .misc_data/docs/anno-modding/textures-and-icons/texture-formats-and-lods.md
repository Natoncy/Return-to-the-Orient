# Texture formats, LOD files and encoding

Which file types to ship for models, icons and logos, and how to encode them so the game shows them correctly.

`<extracted>` = your extracted vanilla data tree (the folder that contains `data/`).

## What to ship

Convention used in Return to the Orient; the reasons apply to any mod.

| Kind | Ship | Do not ship | Why |
|---|---|---|---|
| Model and terrain textures | `<name>_0.dds`, `_1.dds`, `_2.dds` ... | a source `.png` beside them | dead weight |
| Icons and other UI images (monument drawings, event backgrounds) | the `.png` named in the XML | `_0.._3.dds` | extra copies are dead weight |
| **Player logos** | `.png` **and** `_0.._3.dds` | - | exception, see [player-logos.md](player-logos.md) |
| Textures that a cfg names as `.png` and that have no `_0.dds` | the `.png` | - | it is the only copy (typical for converted 1404 ground decals, `*_ground_diff_0_0_W_H.png`) |

- Keep editable sources outside the shipped `data/` tree.

## How the engine resolves texture paths

- Asset XML and cfg files name `x.png` or `x.psd`. The engine strips the extension and loads `x_<lod>.dds`.
- `_0` is full resolution. `_1.._3` are successive halvings. Each is its own DDS **with its own internal mip chain**.
- These files are graphics-quality tiers, not mipmaps. That is why vanilla ships several files per image.
- Vanilla UI images are BC7 (DXGI format 98). No `.png` exists in the RDAs for nearly all of them, although vanilla does ship a few real ones (credits).
- `_cm`-suffixed names want `BC7_UNORM_SRGB`.
- **Open point: does a bare `.png` icon load?** The finding "PNG only renders nothing" came from player logos. About 340
  `IconFilename`/`RecipeImage` references (shared product icons, icons from other modders, museum items) point at a
  `.png` without `_0.dds`, so asset icons probably do load from `.png`. This was not verified either way in isolation. Goods icons
  do: one 128 px PNG, converted by the mod loader, showed everywhere ([goods-and-population-icons.md](goods-and-population-icons.md)).

Byte sizes are a reliable fingerprint of a correct BC7 LOD chain:

| Image | `_0` | `_1` | `_2` | `_3` |
|---|---|---|---|---|
| 512 px (large player logo) | 349700 | 87556 | 22020 | 5636 |
| 256 px (portrait tile, ship icon) | 87556 | 22020 | 5636 | 1540 |
| 128 px (small logo, normal icon) | 22020 | 5636 | 1540 | 516 |

## Encoding with texconv (model textures)

```
texconv -sepalpha -f BC7_UNORM -m 0 -y -o <dir> x.png
```

- **Always pass `-sepalpha` when the DDS has mips.**
  - Symptom: the building looks fine up close and turns dark when zoomed out.
  - Cause: without it, texconv builds the mips through WIC, which premultiplies colour by alpha. Normal maps keep gloss in alpha, and
    1404-import normals have alpha 0 almost everywhere, so every mip below level 0 comes out near (18,17,0) instead of (127,121,0).
  - The top level, headers and file sizes look correct, so the usual checks miss it. Decode every internal mip to RGBA8 and compare the means:
    a normal map should stay near (127,121) at every level.
  - Diffuse maps with high alpha barely change. Alpha-cutout atlases and normal maps break.
- **The Linux build of texconv (Anno Modding Tools 2.7.0) ruins PNG input**, even with `-sepalpha`: it turns the colours into linear values and multiplies them by
  alpha, level 0 included. A flat normal map came out near 8 instead of 128, diffuse maps far too dark. It cannot write PNG reliably either ("requires WIC").
  - Fix: give it an uncompressed RGBA8 DDS (DX10 header, DXGI 28) with a finished mip chain and leave out `-m`. The result then matches the source at every level.
  - BC7 runs on the processor there: a 2048 map takes minutes. `-bc q` (mode 6 only) takes seconds, mean error about 1.5 of 255.
  - Pillow reads BC7 and BC1 DDS files, so the check needs no other tool.
- `-f BC7_UNORM -m 0` gives headers and sizes identical to vanilla. A round trip costs about 0.1 mean error.
- **Pillow destroys normal maps when shrinking**: `Image.resize` weights RGBA colours by alpha. Gloss in alpha is about 0 on hair and matt parts, so the normals there are wiped out in `_1` .. `_4`: pixelated light in game while `_0` looks fine.
  Resize every channel on its own, compare the levels with each other to find damaged maps, and rebuild them from the masters (result in game not confirmed when written):

```python
Image.merge("RGBA", [c.resize(size, Image.LANCZOS) for c in im.split()])
```

- Make the `_1`, `_2` ... PNGs yourself first (box halvings of `_0`). Vanilla's own lower levels are box halvings too (mean error about 1.2).
- To keep texels outside an edit exactly as they were: level k = original level k + (halved edit - halved original).
- Cutout props with an alpha reference need coverage-preserving mips, for example `--keep-coverage 0.303` for a prop with `cAlphaRef` 0.303.
- Decode for inspection: `texconv -ft PNG -o <dir> <file.dds>`. texconv also reads `.webp` screenshots.
- texconv is a Windows program: give it Windows paths, not `/c/...` paths. Batches started from Git Bash have silently written nothing because
  of path quoting; run batches from PowerShell.

## Encoding with annotex (UI images)

- `annotex -f=diff -l=4 name.png` writes `name_0.dds` .. `name_3.dds` in BC7 with vanilla's file sizes. Author at the `_0` size.
- **Its DDS header is incomplete** (checked on the annotex of the VS Code extension 2.6.0). The mip chain and the mip count are there, but the flags are not:

| Header field | Vanilla icon | annotex |
|---|---|---|
| flags (offset 8) | 0xA1007 | 0x81007, no `DDSD_MIPMAPCOUNT` |
| depth (offset 24) | 1 | 0 |
| caps (offset 108) | 0x401008 | 0x1000, no `DDSCAPS_MIPMAP` / `DDSCAPS_COMPLEX` |

  Symptom blamed on it: an icon is blank when drawn small (warehouse tiles) but fine in the construction menu, because the game then uses only the top level. Fix: patch the header to vanilla's values.
  Unresolved: goods icons in another mod stayed blank in the warehouse list and ship cargo slots even with a header identical to vanilla's; there a single PNG fixed it. Use the PNG for goods icons.
- annotex writes into its **working directory**, not next to the input. Run it with the PNG's folder as working directory,
  or stray DDS files end up in the mod root.
- It appends `_<lod>` to the full base name: pass `name.png`, not `name_0.png`.
- Avoid `annotex -f=rga` for normal maps: it is lossy (mean error about 5.7) and names outputs by cutting 4 characters off the base name.

## Blurry until you zoom in: `.dds.lnk`

Converted 1404 and IAAM models look blurry until a close zoom, because the game streams the low tiers first. For those models `_1.dds`/`_2.dds` are replaced by
`name_1.dds.lnk` files whose content is the game path of `name_0.dds`. The mod loader resolves the link, so every tier shows full resolution without duplicated data.
Tool in the Return to the Orient repo: `.misc_data/tools/lod_links/make_links.py <folder> [--dry-run]`.
If you regenerate the texture of such a model, only `_0.dds` has to be written.

## Testing

- The mod loader indexes files when the game starts. New texture files added while the game runs are not seen: "no change in game" usually means restart.
- Preview tools that cache decoded DDS by path show the old texture after an install: delete the cache entry.
