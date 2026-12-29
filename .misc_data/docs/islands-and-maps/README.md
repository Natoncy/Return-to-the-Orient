# Islands and maps

Islands, map template, deposits, terrain props, water, weather and dust effects, saves and cameras.

`[general]` = true for any Anno 1800 mod (some examples come from the Orient). `[orient]` = this mod's GUIDs, islands, scripts and decisions.

Paths are relative to the repo root. `AI/` = `data/config/export/main/asset/assets_includes/`. `<extracted>` = your extracted vanilla game data. FileDBReader, RdaConsole and texconv are external tools; scripts in the repo contain fixed paths to them that you must change.

## Read this first

1. **Never run `.misc_data/data/sessions/islands/pool/orient/extract_island_data.bat` casually.** It deletes the whole Orient island source folder and starts over from the vanilla islands.
2. **The source of an island is `gamedata.xml` + `rd3d.xml`/`rd3d.data` in `.misc_data/data/sessions/islands/pool/orient/<island>/`**, not the shipped `.a7m`. Edit there, recompress, repack, copy to `data/sessions/islands/pool/orient/`.
3. **Object changes reach new games only.** Slots, work areas and placed buildings are baked into a save when the session is created. `rd3d` props and the contents of graphics files do reach running games.
4. **The `.a7minfo` slot list must match the gamedata** (ObjectId, GUID, position). Nothing regenerates it for you.
5. **Two parser traps:** about 37 % of rd3d prop instances have an extra `<AdaptTerrainHeight>` line, and objects in a folder have `<ObjectFolderID>` between `<ID>` and `<Position>`. A strict regex silently skips both.
6. **`mapimage.png` is upside down** relative to object coordinates.
7. **An island gets no deposits at all, without any log line, if no mine set allows its type** (Normal or Starter).
8. **"Move a mine" means away from the mountain** (mine local -x), 1 tile, unless the request names another direction.
9. **Do not move built objects inside a save.** The one attempt broke the save.
10. **After re-exporting the map template, check its sea-area grid.** The patch script does not read the current file layout.
11. **Do not bring back the heat mirage or the Arctic snowdrift effect.** Both were tried and rejected.

## General files

| File | Covers | Read it when |
|---|---|---|
| [island-files.md](../anno-modding/islands-and-terrain/island-files.md) [general] | file set, decode/encode/pack, tool traps, coordinates, height, area IDs, object IDs, `.a7minfo`, what reaches a save, restyling scenery, mirroring | you change anything in an island file |
| [map-templates.md](../anno-modding/sessions-and-world-map/map-templates.md) [general] | `.a7tinfo` island slots, Starter islands, compass, sea-area ID, RDA repacking | you place islands or re-export a session map |
| [mine-slot-geometry.md](../anno-modding/islands-and-terrain/mine-slot-geometry.md) [general] | measured vanilla mine geometry, moving and rotating slots, floating rocks in the pit | mines look wrong or a slot must move |
| [mine-and-fertility-sets.md](../anno-modding/islands-and-terrain/mine-and-fertility-sets.md) [general] | how the generator picks deposits, vanilla set structure, wiring a fertility | you design sets for a region |
| [lakes-irrigation-river-slots.md](../anno-modding/islands-and-terrain/lakes-irrigation-river-slots.md) [general] | lake recipe, irrigation overlay, river-slot panels | you touch water, irrigation or river slots |
| [vegetation-and-props.md](../anno-modding/islands-and-terrain/vegetation-and-props.md) [general] | regrowing vegetation, prop shaders, what removes props | you add ground cover, or props vanish or stay |
| [weather-and-post-effects.md](../anno-modding/effects-and-audio/weather-and-post-effects.md) [general] | wind-driven particles, snowdrift, mirage, `SessionFilter` order | you work on weather, post effects or session-bound actions |
| [savegame-scans.md](../anno-modding/tools/savegame-scans.md) [general] | reading `.a7s`: objects, unlocks, mod list, streets, city names | you debug from a save |
| [cameras-and-world-map.md](../anno-modding/sessions-and-world-map/cameras-and-world-map.md) [general] | camera sequences, movies, world map camera | you add an intro or change the world map |

## Orient files

| File | Covers | Read it when |
|---|---|---|
| [orient-map-and-islands.md](orient-map-and-islands.md) [orient] | island list, source and shipped folders, pack scripts, map template content | first, before any Orient island edit |
| [orient-mine-slots.md](orient-mine-slots.md) [orient] | every slot move and why, removed pit props, the silver mine's work-area model | you move an Orient mine or edit its quarry |
| [orient-deposits-and-fertilities.md](orient-deposits-and-fertilities.md) [orient] | set and fertility GUIDs, new-fertility checklist, "no mines" reports | you add a deposit or fertility, or mines are missing |
| [orient-water-and-river-slots.md](orient-water-and-river-slots.md) [orient] | lakes, river slots, Agate Collector and Agates | you touch these |
| [orient-sand-dust.md](orient-sand-dust.md) [orient] | the dust patches, the failed blowing-sand versions, vegetation setup | you change the dust or add buildings that should hide it |
| [orient-trader-islands.md](orient-trader-islands.md) [orient] | Madame Kahina's skin, Karim's island (Kidusi Anitoni), his older fortress island (branch) | you edit a trader island |
| [orient-intro-and-world-map.md](orient-intro-and-world-map.md) [orient] | intro movie and triggers, camera sequences, the shared world map mod | you change the intro, map limits or ship routes |
