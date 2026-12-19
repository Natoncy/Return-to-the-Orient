# window_lights

Night-only point lights in front of the larger glow-mask windows, the way vanilla residences do it: the glow mask
itself lights nothing, vanilla adds `data/graphics/props/lights/street_lamp_01.cfg` as a FILE entry next to a window.

    node build.js   <modRoot> <scratchDir> [--apply] [--only <regex>]   # dry run without --apply
    node preview.js <modRoot> <scratchDir> <regex>...                   # top-down PNGs + inside/outside check
    node survey.js  <modRoot> <scratchDir> [regex]                      # every glow window with its area

`build.js` maps each lit mask texel to 3D through the lod0 mesh (MODEL transforms applied), groups them into windows
and adds one FILE per chosen window, named `window_light_NN`. A rerun removes those entries first, so it is
repeatable; everything else in the cfg is left alone.

Rules (constants at the top of `build.js`):

- window area at least 0.03 tile², lit in all three mask channels, not on a roof; residences always get their
  biggest window (from 0.012)
- biggest windows first, lights at least 1.3 apart, at most one per 4.5 tiles of footprint and 10 per cfg
- windows within 1.0 of a light the cfg already has are skipped
- window of 0.15 tile² or more: `street_lamp_01_bright.cfg`, else `street_lamp_01.cfg`
- the light sits 0.1–0.3 outside the wall (0.07 if something is in the way, else the window is skipped)
- `AdaptTerrainHeight` follows the cfg's models (`ADJUST_TO_TERRAIN_HEIGHT`)
- skipped: `scholar_residences` (vanilla lights on the estates), cfgs a `ui/` cfg pulls in (world map), ships

`preview.js` reads `report.json` from the last build: grey = height map, yellow = windows, cyan = lights that were
already there, red = new lights with their range.

Applied 2026-12-19: 195 lights in 76 cfgs. Not tested in game.
