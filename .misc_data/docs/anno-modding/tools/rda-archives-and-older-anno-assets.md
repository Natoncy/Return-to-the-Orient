# RDA extraction and assets from Anno 2070 and 2205

Scope: unpacking the archives in the right order, scripting RDAExplorer, and format differences when reading models, portraits or terrain of the older games.

## Scripting RDAExplorer
- Run it in **32-bit** PowerShell; its `zlib.dll` is x86.
- Load `RDAExplorer.dll` with `Assembly.UnsafeLoadFrom`, because downloaded files are marked as coming from the web.
- Use `RDAReader.ReadRDAFile()` and write each `RDAFile.GetData()` yourself. `RDAFileExtension.ExtractAll` calls `Console.Clear()` and fails without a console.
- RdaConsole needs `-n` on extract when its output is not a real console.

## Archive order (later overrides earlier)
| Game | Order |
|---|---|
| 2070 | Data0-5, language archives, addon0/1, addon language archives, patch1-9, then `exedata.rda` last (its gui data is newer than patch3's). `checksums.rda` and `addon_checksums.rda` are not real archives |
| 2205 | data0 to data18 by number, then the language archives |

- In 2205 the archive number decides, not file times. data12 contains 67 shader files with older times than data11's.
- Languages do not collide in 2070; each has its own folder under `data/loca`.

## Models and portraits
- Transforms of bone-linked parts are relative to an unscaled bone. A part's own scale is therefore absolute.
- Get the bind pose with `rdm4-bin -i x.rdm -s`: inverse bind matrices are in the glb, and BoneID = skin joint index.
- 2070's hologram shader 11 is additive. In 1800, use a texture with alpha = brightness.
- 2205's black market trader portrait is a Bink 2 video. RAD Video Tools' `binkconv` decodes it, without alpha.
- Some 2205 meshes use vertex formats with 8 or 12 bones, which no vanilla 1800 model uses. Whether 1800 shows them is untested.

## 2205 terrain compared with 1800
- `normalmaps/` are real DXT1 normal maps: R = nx, G = up, B = nz, rows = z. `base.dds` has 4 px per tile, pages L2 / L1 / L0 have 8 / 16 / 32 px per tile, named `<x>x<z>` or `<x>_<z>`. Moon sectors have L0 on about 15 % only.
- 2205 draws the set's `CliffDiffuseTexture` where `grit.y * (1 - saturate(ny + CliffSlope)^16)`, sampled with `GritTiling`; the tundra shader inverts it to flat ground. 1800 does not draw it.
- 2205 has no second grit pass. Use `GritEnabled` 0 for its materials in 1800.
- The open sea floor is a flat filler (mostly -8 m; also -6.8125 and -5.578 in some sectors) that meets the real ground in walls of up to 8 m. 2205's opaque water hides it, 1800's does not.
- Tints use the same encoding in both games and can be copied. Undeclared empty material entries need alpha 0.
- `t_flow_01` looks like gravel by name but is pale, streaked bare rock (erosion gullies). An Old World rock material such as `m_mountain_05` replaces it well, gravel does not. For `t_stones_03`, `a_hill_12` fits.
- Building areas are stored as `AreaDistribution`.
