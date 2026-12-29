# Orient textures: state of the clean-up, night masks and window lights

What was already done across the mod's textures, which exceptions exist, and which parts are untested.
General rules: [texture-formats-and-lods.md](../anno-modding/textures-and-icons/texture-formats-and-lods.md), [material-maps-and-night-lights.md](../anno-modding/textures-and-icons/material-maps-and-night-lights.md).

## Texture and icon files

- Project convention: model and terrain textures ship as `.dds` only, icons and UI images as `.png` only, player logos as both.
- The clean-up (commit `a3ab10c3`) removed 666 texture `.png` (695 MB) and 563 icon `.dds`. The path check and a cfg texture check showed nothing newly unresolved. 32 PNGs committed after their DDS were pixel-identical to them.
- `.gitignore` ignores `data/graphics/**/maps/*_0.png`. Editable sources belong in `.misc_data/data/graphics/...`.
- Kept as PNG because no `_0.dds` exists: about 180 ground decals (`*_ground_diff_0_0_W_H.png`) and the `place_01` maps.
- Left alone on purpose: vendored `data_shared_mods_*` content and the map images under `data/sessions`.
- A few files still break the convention: `_0.._3.dds` of the storage tower, rammed earth and Sultan's Palace icons, and `.png` files in the lighthouse `maps` folders.
- `.misc_data/tools/xml_path_check` counts an existing `.png` as resolved. `ornament_icons/scene.js` resolves `<base>_0.dds` first, then `.png`.
- Player logos: `data/ui/2kimages/main/profiles/playerlogos/{large,small}/player_logo_orient_*` (caravan, mosque, oasis, sabres, crescent, scale). Crescent, scale and the trader's minimap icon `icon_minimap_trader_orient` are drawn by `.misc_data/tools/player_logos/make.py`. The DDS of the first four were stripped once, which left them blank on banners and sails; they were regenerated (`annotex -f=diff -l=4`), untested in game.
- Many 1404 and IAAM models use `.dds.lnk` files for the lower tiers. If you regenerate such a texture, only `_0.dds` has to be written.

## Night-glow masks

- Tool: `.misc_data/tools/night_glow` (README). Hand-picked rectangles are in `masks.json`. To add a mask, add rectangles and rerun `build.js`; it never touches materials that are already lit. `painter.js` is a browser painter for hand-made masks. `lib.js` has `ddsToPng`.
- 19 masks were generated and 76 materials in 39 cfgs wired, reusing `ambassador_house03`, `sultan_residence` and vanilla masks where the UV layout matched. Skipped: palace glass, tents and noisy IAAM tiling textures. Untested in game.
- Dead mask references fixed: storage tower `speicher/prop.cfg` and the crates of `sultan_mosque_unfinished_02` (glow switched off), and the palace `sultanspalace/haupthaus.cfg`, which now uses
  `1404_import/buildings/public/south/mosque/maps/s_mosque_mask.png` (its `ks_mosque_diff` is a recolour of the same 1404 atlas). A scan of all masks was clean afterwards.
- The Oriental Trading Ship (`data/graphics/vehicle/orient/orient_cargo_ship`) had yellow stern windows by day: the normal map's blue was 255 exactly on the night-mask windows. Blue was zeroed and `norm_0.dds` re-encoded (BC7_UNORM, `-sepalpha`, 11 mips). Untested in game.

## Window lights

- Tool: `.misc_data/tools/window_lights` (README has all rules). It added 195 FILE lights named `window_light_NN` to 76 cfgs: windows of at least 0.03 tile², `street_lamp_01`, or `_bright` from 0.15.
- **Rerun `build.js --apply` after a cfg is regenerated or a mask changes.**
- Skipped: scholar residences (vanilla lights), world-map sub-cfgs, ships. Untested in game; the thresholds are a judgement call.
