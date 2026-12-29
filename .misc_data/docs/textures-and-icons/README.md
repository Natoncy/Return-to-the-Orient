# Textures and icons

Texture formats, recolours and restyles, ground decals, streets and canals, icons, portraits, monument and recipe art.

Paths are relative to the repo root unless noted. Scripts in `.misc_data/tools` hardcode the locations of the extracted game data and of external tools (texconv, annotex, rdm4-bin): adjust them to your setup.
"Untested in game" means exactly that; many restyles were only checked in rendered previews.

## Read this first

1. **Encode every mipped DDS with `texconv -sepalpha`.** Without it normal maps get black mips and the building turns dark when zoomed out. The full-size level looks fine, so you will not notice up close.
2. **A reskin that removes relief must also flatten the `_metal` alpha** (ambient occlusion). Otherwise the old bricks still show in game, although your preview is clean.
3. **Model textures ship as `.dds`, icons as `.png` only.** Player logos are the exception and need both, or banners and sails are blank.
4. **Windows lit by day** come from the blue channel of the `_norm` map, not from the cfg.
5. **Repainting grass is not enough.** Also set `HasDetails 0` and `DetailMeshEmpty 1`, or the 3D blades stay.
6. **No teal in new art, and small fixes keep the existing look** ([orient-style.md](orient-style.md)).
7. **Colours change in game:** hue stays, chroma roughly halves, and ground surfaces look much brighter than walls. Calibrate from in-game screenshots.
8. **A copied portrait asset can be locked forever** without a warning. Use a plain `<Locked />` and add it to CreateGameScene 500769.
9. **Do not run `.misc_data/tools/portrait_1404/submods.js` as it is.** It writes the old folder layout into the mod root.
10. New files are indexed at game start: restart the game before judging "no change".

## Files

[general] = true for any Anno 1800 mod, [orient] = specific to this mod, [mixed] = both.

| File | Scope | Covers | Read it when |
|---|---|---|---|
| [texture-formats-and-lods.md](../anno-modding/textures-and-icons/texture-formats-and-lods.md) | [general] | what to ship, LOD files, texconv and annotex, logos, `.lnk` tiers | you create or convert any texture or icon |
| [material-maps-and-night-lights.md](../anno-modding/textures-and-icons/material-maps-and-night-lights.md) | [general] | metal alpha, glow channel, normal signs, night masks, window lights | a surface looks wrong in game, or you add night windows |
| [ground-decals.md](../anno-modding/textures-and-icons/ground-decals.md) | [general] | decal layout, grass removal, quilting, ghosts | you touch the ground under a building |
| [restyle-method.md](../anno-modding/textures-and-icons/restyle-method.md) | [general] | recolour method, preview pitfalls, reading marked screenshots | before any restyle |
| [mirroring.md](../anno-modding/models/mirroring.md) | [general] | mirroring mesh, cfg, ifo and ground | you mirror a building |
| [street-ids-and-crossings.md](../anno-modding/textures-and-icons/street-ids-and-crossings.md) | [general] | street InternalIDs, adapt groups, bridge files, crossings | you add a street, canal or bridge |
| [icon-rendering.md](../anno-modding/textures-and-icons/icon-rendering.md) | [general] | icon sizes, camera, light, variation icons, emblem style | you make an icon |
| [portraits-general.md](../anno-modding/textures-and-icons/portraits-general.md) | [general] | portrait and logo picker, 1404 portrait conversion | you add a portrait or logo |
| [monument-and-recipe-art.md](../anno-modding/textures-and-icons/monument-and-recipe-art.md) | [mixed] | construction drawings, recipe drawings and arrows | you add a monument or recipe |
| [orient-style.md](orient-style.md) | [orient] | style conventions and palette | before any new or changed art |
| [orient-texture-state.md](orient-texture-state.md) | [orient] | clean-up exceptions, night masks and window lights in this mod | you add textures, masks or lights |
| [orient-ground-decals.md](orient-ground-decals.md) | [orient] | acid plant, oil tanks, Kontor deck and ghost | you change one of these grounds |
| [orient-streets-and-canals.md](orient-streets-and-canals.md) | [orient] | road, bridge and canal assets and skins | you change an Orient street or canal |
| [building-restyles-industry-and-residences.md](building-restyles-industry-and-residences.md) | [orient] | smelters, oil, Elmore, harbour, towers, lighthouse, scholar residences | you change one of them |
| [building-restyles-workshops.md](building-restyles-workshops.md) | [orient] | manufacturer, smith, roasteries, bakeries, distillery, weavers; which asset uses which cfg | you change one of them |
| [building-restyles-farms.md](building-restyles-farms.md) | [orient] | farms, field modules, labs, lumberjack, agar orchard | you change one of them |
| [orient-icons.md](orient-icons.md) | [orient] | icon tools, chosen turns, emblems | you add or redo an icon in this mod |
| [orient-portraits.md](orient-portraits.md) | [orient] | portrait submods, Nomad and Envoy meshes | you edit a portrait in this mod |
