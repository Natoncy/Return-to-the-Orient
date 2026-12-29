# Material maps, normal channels and night lights

What each texture channel does in the model shader, and how night windows are lit.

`<extracted>` = your extracted vanilla data tree.

## Channel overview

| Map | RGB | Alpha |
|---|---|---|
| `_diff` | colour | cutout (models) or blend mask (decals) |
| `_norm` (models) | R,G = normal XY, **B = always-on glow mask** | gloss |
| `_metal` | R = metallic; mostly black on walls | **ambient occlusion** |
| `_height` (`cHeightMap`) | R = parallax height, only with `HEIGHT_MAP_ENABLED` 1 | - |
| `_mask` (`cNightGlowMap`) | night windows, one group per channel | - |

- Normal maps are **OpenGL style** (green = up in the image). No green flip is needed.
- Some normal maps have **blue = 0** (z is rebuilt by the shader), others carry z. When you mix texels of two maps, write z where it is missing. On a material with `GLOW_ENABLED 1` that would glow (follows from the glow rule below), so leave blue at 0 there.
- An old-format vanilla material can have diffuse alpha below 1 on solid walls. It does not cut by it, so a preview must not either.
- Normal, metal and mask maps may be smaller than the colour map. Resize before combining them texel by texel.

## `_metal` alpha: ambient occlusion that keeps the old relief

- Shader source: `functions_pbr.fxh` reads metallic from red and the ambient occlusion from the alpha of `cModelMetallicTex`. Parallax reads the red channel of `cHeightMap` and is switched off without `HEIGHT_MAP_ENABLED` (`model_pbr.fx`, `functions_parallax.fxh`).
- **Symptom:** you repaint a brick wall as smooth plaster in diffuse and normal, and the game still shows brick rows.
  **Cause:** the untouched metal alpha still holds the brick pattern. Software previews that ignore this map look fine, so they do not reveal it.
- An earlier reading of this symptom was that the metal alpha is the parallax height, even with `HEIGHT_MAP_ENABLED 0` and `default_height.png`. The shader source contradicts that. The fix is the same either way.
- **Fix:** whenever a reskin removes or changes relief (bricks, stones, planks), edit the metal alpha under the same mask. Set it to a plane at the old
  surface level (about the 75th percentile of the old field, so the wall does not get darker or sink) with at most +-3 of soft noise. Encode with `-sepalpha`.
- If the material has `HEIGHT_MAP_ENABLED 1`, flatten the height map as well.
- A missing metal map renders too dark. Metallic parts mirror the blue scene and look blue-grey.

## `_norm` blue is a day-and-night glow

- With `GLOW_ENABLED 1` any pixel with B > 0 glows day and night, in diffuse x `cEmissiveColor`. Vanilla uses this only for things such as ship lanterns.
- Values below 0.35 are damped (squared, `FixBC7GlowArtifacts` in `functions.fxh`), so faint compression noise does not glow visibly.
- Night-only light goes through `cNightGlowMap` with `NIGHT_GLOW_ENABLED 1`.
- **Symptom:** windows are yellow by day. **Check first:** the blue channel of `norm_0.dds`, before touching the cfg. 1404 conversions can carry B = 255 on the windows; zero it and re-encode.

### Props that glow by accident

- Every vanilla `.prp` has `GLOW_ENABLED 1` with emissive 2. The glow mask is the blue channel of the prop's normal map: 0.00 under ordinary props, 0.05 under the lamp post's lantern.
- `storage/huge_beer_barrel_01` has blue 0.97 (an old three-channel normal map) and shines white all over at night.
- Fix (not confirmed in game): ship an own copy of the `.prp` with `GLOW_ENABLED 0`; a bare `.prp` without `.brp` / `.ifo` is enough.
- Before using a prop you have not used yet, sample that channel at its UVs.

## Normal-map slope signs

OpenGL style is the rule for models, but check atlases that were converted or have an unusual layout. Measure the sign on the atlas you edit; measured so far (h = height, k = strength):

| Atlas | Red | Green | Notes |
|---|---|---|---|
| 1404 sugarcane plantation (palm lumberjack) | 128 - k dh/dx | 128 + k dh/dy, y down in the image | B and A are 0; k about 45 matched vanilla's spread |
| Vanilla canal atlas | 127.5 - k dh/du | 127.5 - k dh/dv | B 0, gloss in A |
| `electricity_01_ground_norm` (ground decal) | u slope, falls with dh/du | v slope | B about 0, flat = 127 |
| Enbesa fuel station ground | full xyz in RGB (B about 250) | | not the XY + gloss layout |

- **How strong is vanilla's relief?** Standard deviation of R and G on brick walls (`factory_06_norm`): 33/26 at `_0`, 30/20 at `_1`, 25/13 at `_2`. A painted wall with thin joints had only 11/16 and looked flat.
  One pixel wide joints vanish in the smaller mips: add slopes of the blurred height (radius about 2 px) for a wide bevel, let single stones stand out by different amounts, and add some noise.
- Mirroring a normal map in u needs `R' = 254 - R` on the mirrored part. Diffuse, metal and height mirror plainly.
- 1404-import normals may have alpha (gloss) 0 everywhere.
- A normal map that is (0,0,0,0) under a repainted area means bent normals and zero gloss, not "flat". Flat is about (127,127).
- If you repaint a glossy band, repaint the gloss in the normal alpha too, or the old band still shines through.

## Night-glow masks

- The cfg names `cNightGlowMap` = `<name>_mask.png`; ship BC1 `_mask_0.._N.dds`, one per diffuse LOD file.
  A lit material also has `GLOW_ENABLED 1`.
- Shader facts (`data/shaders/include/model_common.fxh`):
  - Each building instance picks **one** of the R, G, B channels at random. White = always lit; windows in separate channels = different windows per instance.
  - The grey level is the switch-on order, brightest first.
  - The colour is hard-coded: greyscale(diffuse) x (0.9, 0.3, 0), or x (0.75, 0.7, 0.45) when electrified, times `cEmissiveColor`.
  - It is emissive plus bloom only and lights nothing around it.
- **Windows far too bright at night? Darken the glass in the diffuse, not the mask.** The mask works like a switch: at full night the shader shows `saturate(4 x mask)`, so 25 % grey is already full brightness. The glow then shows the
  brightness of the diffuse texel. `cDiffuseColor` has no effect on it, `cEmissiveColor` does (it is a gamma value: 1.333 = 1.9 times, 2.0 = 4.6 times).
  - Vanilla skyscrapers (`monument_05`, `residence_tier05_*`): panes pure white in the mask, bars black. Glass under them has a linear luminance of about 0.06 (median), 0.15 to 0.29 (90 %). `cEmissiveColor` 1.0 to 1.333.
  - Bright things that must stay bright by day (clock dial, lamp glass) need a mask below 64. Values below 0.35 are squared first, so the shown share is `min(1, 11.4 x mask^2)` with the mask from 0 to 1.
- Vanilla production buildings use grey or white masks. Vanilla residences put windows in R, G or B separately. The hand-made 1404-import masks are pure white on openings.
- Automatic window detection is only a candidate finder (pixel F1 about 0.27 against hand-made masks). Always pick by eye.
- After converting a model, check that every `cNightGlowMap` path exists; dead references are common.
- Tools in the Return to the Orient repo: `.misc_data/tools/night_glow` (mask builder and browser painter) and `.misc_data/tools/window_lights`.

## Light spilling from windows

- The glow mask lights nothing, so vanilla adds point lights as FILE entries next to windows:

| File | Range / use |
|---|---|
| `data/graphics/props/lights/street_lamp_01.cfg` | range 1.3, intensity 0.7, night only through `DAYNIGHT_TRANSFORM` |
| `data/graphics/props/lights/street_lamp_01_bright.cfg` | brighter, used for windows from 0.15 tile² |
| `data/graphics/props/lights/lantern_01.cfg` | 0.4 |
| `data/graphics/props/lights/wall_lamp_01.cfg` | 1.0 |
| `data/dlc06/graphics/props/lamps/street_lamp_02_01.cfg` | small torch on a 0.4 high pole, fire + light, night only |

- These files are light only; the visible lamp post is a separate prop ([vanilla-props.md](../models/vanilla-props.md)). Spot lights and searchlights: [cfg-files.md](../models/cfg-files.md).
- Vanilla farmer estates carry 1-3 lights, each 0.05-0.25 outside the wall in front of a (mostly white-mask) window at window height, with
  `AdaptTerrainHeight` 1 on the FILE.
