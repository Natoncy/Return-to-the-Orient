# Anno 1800 modding knowledge

What holds for any Anno 1800 mod: file formats, engine behaviour, measured vanilla values, techniques and tools. Collected while building several mods. It is not official documentation.

- **This folder is identical in several repos,** and at least one is public. Keep it free of unannounced mods, personal details and absolute paths. Copy a change to the other repos you have.
- "Untested", "inferred" or "not confirmed in game" means exactly that.
- Exe addresses belong to the build with PE timestamp 2024-11-11.
- Paths that start with `.misc_data/` are in the [Return to the Orient](https://github.com/Natoncy/Return-to-the-Orient) repo, which also serves as the main example.
- `<game>`, `<extracted>`, `<documents>` and similar are placeholders. See [tools/programs-and-game-data.md](tools/programs-and-game-data.md).

## Read this first

1. **Every `.xml` in a mod is a patch,** never a replacement file. -> [modops-and-mod-loader.md](assets-and-modops/modops-and-mod-loader.md)
2. **A clone must come after its `BaseAssetGUID`,** and it silently inherits model, workforce and more. -> [cloning-assets.md](assets-and-modops/cloning-assets.md)
3. **`ModDependencies` does not order loading.** `LoadAfterIds` does. -> [load-order-and-bundled-submods.md](assets-and-modops/load-order-and-bundled-submods.md)
4. **A menu entry does not unlock a building.** It needs a trigger and an asset pool. -> [vanilla-unlocks-and-menus.md](unlocks-and-balance/vanilla-unlocks-and-menus.md)
5. **Existing saves keep old triggers.** -> [trigger-engine.md](unlocks-and-balance/trigger-engine.md)
6. **Map and island changes usually need a new game.** -> [island-files.md](islands-and-terrain/island-files.md)
7. **`FeedbackBlocker` marks where people can walk,** not where they are blocked. -> [blockers-and-gates.md](models/blockers-and-gates.md)
8. **No XML comments in `.cfg` files.** -> [cfg-files.md](models/cfg-files.md)
9. **Street IDs are saved modulo 256** and can never be changed after release. -> [street-ids-and-crossings.md](textures-and-icons/street-ids-and-crossings.md)
10. **Validate ModOps offline before you start the game.** -> [validating-patches.md](tools/validating-patches.md)

## ModOps, templates, UI (`assets-and-modops/`)

| File | Covers | Read it when |
|---|---|---|
| [modops-and-mod-loader.md](assets-and-modops/modops-and-mod-loader.md) | Patch rules, `Content`, conditions, list order, speed | You write or debug a ModOp |
| [load-order-and-bundled-submods.md](assets-and-modops/load-order-and-bundled-submods.md) | `LoadAfterIds`, versions, unbuilt submods | A ModOp works offline but not in the game |
| [cloning-assets.md](assets-and-modops/cloning-assets.md) | `BaseAssetGUID` order, silent inheritance | You clone a vanilla asset |
| [engine-limits.md](assets-and-modops/engine-limits.md) | Ships, sockets, permits, once per island, radius blocking | You wonder whether XML can do something |
| [goods-and-shared-products.md](assets-and-modops/goods-and-shared-products.md) | Reusing vanilla goods, shared product mods, main factories | You add a good |
| [product-lists.md](assets-and-modops/product-lists.md) | Kontor, consumer, unlock and workforce lists | A good is missing in the UI |
| [items-recipes-and-buffs.md](assets-and-modops/items-recipes-and-buffs.md) | Locked items, recipe buildings, resident buffs | A trader is empty or a buff does nothing |
| [buildings-quays-rails-monuments.md](assets-and-modops/buildings-quays-rails-monuments.md) | Quays, ground decals, rails, monument stages | A harbour, rail or monument building misbehaves |
| [building-skins.md](assets-and-modops/building-skins.md) | Selectable skins, trading post skins | You add a look to a vanilla building |
| [river-slots.md](assets-and-modops/river-slots.md) | Station, channel bridge, slot pairing | You make a river-slot building |
| [ui-panels-and-tooltips.md](assets-and-modops/ui-panels-and-tooltips.md) | Hardwired panels, slot buttons, tooltip icons | You change UI |
| [dlc-gating-and-previews.md](assets-and-modops/dlc-gating-and-previews.md) | When a DLC dependency is needed, DLC GUIDs, creative twins | You use DLC content |
| [ai-settling.md](assets-and-modops/ai-settling.md) | How AI players pick and place buildings | AIs do not settle |

## Triggers, menus, needs, texts (`unlocks-and-balance/`)

| File | Covers | Read it when |
|---|---|---|
| [trigger-engine.md](unlocks-and-balance/trigger-engine.md) | Triggers in saves, sub-conditions, refreshing old saves | Content stays locked |
| [vanilla-unlocks-and-menus.md](unlocks-and-balance/vanilla-unlocks-and-menus.md) | Stage triggers, pools, menus, milestone banners | You plan the unlock order |
| [multiplayer-safe-triggers.md](unlocks-and-balance/multiplayer-safe-triggers.md) | Unsafe conditions, finding a desync, Lua hooks | You use events or session switches |
| [needs-rules-and-mechanics.md](unlocks-and-balance/needs-rules-and-mechanics.md) | Design rules for needs, need gating, Lifestyle | You propose or change needs |
| [need-balance-formulas.md](unlocks-and-balance/need-balance-formulas.md) | Consumption, income, vanilla yardsticks | You set numbers |
| [chains-and-building-costs.md](unlocks-and-balance/chains-and-building-costs.md) | Chain rules, cost rules | You make chains or set costs |
| [localization-rules.md](unlocks-and-balance/localization-rules.md) | Text files, naming, checks | You add texts |

## Buildings and ships (`models/`)

| File | Covers | Read it when |
|---|---|---|
| [cfg-files.md](models/cfg-files.md) | Transforms, LOD lists, conditions, lights | You edit a `.cfg` |
| [ifo-files.md](models/ifo-files.md) | Rail and canal connectors, hitboxes, cart markers | Clicks, rails, canals or carts misbehave |
| [rdm-files.md](models/rdm-files.md) | Mesh conventions, formats, `rdm4-bin`, byte patching | You touch an `.rdm` |
| [blockers-and-gates.md](models/blockers-and-gates.md) | `FeedbackBlocker` (walkable), gates, dragged fences | You write an `.ifo` |
| [own-building-models.md](models/own-building-models.md) | Looking vanilla, sizes, baking, skins | You make a building from scratch |
| [building-kits-and-palaces.md](models/building-kits-and-palaces.md) | Vanilla kit parts, palace, Enbesan palace kit | You assemble from vanilla pieces |
| [plants-and-farm-fields.md](models/plants-and-farm-fields.md) | How vanilla plants and field tiles are built, field sizes, making own ones | You need plants or a farm field |
| [vanilla-props.md](models/vanilla-props.md) | Prop looks, lamps, service flags, trees, wares | You choose props |
| [vanilla-copies-and-blurry-textures.md](models/vanilla-copies-and-blurry-textures.md) | Copying vanilla models, `.lnk` fix | A model looks blurry or you localize one |
| [converter.md](models/converter.md) | The 1404 converter, faults, repairs | You convert a 1404 building |
| [iaam-pack-notes.md](models/iaam-pack-notes.md) | Misleading names in the IAAM pack | You pick a model from it |
| [blender-export-checks.md](models/blender-export-checks.md) | Export faults and repairs | Before and after a Blender session |
| [multi-material-meshes.md](models/multi-material-meshes.md) | Flattened submeshes | A part shows the wrong texture |
| [hidden-geometry.md](models/hidden-geometry.md) | Phantom shadows, outline specks | Invisible parts show |
| [mirroring.md](models/mirroring.md) | Mesh, cfg, ifo, fc and ground | You mirror a building |
| [storey-insertion.md](models/storey-insertion.md) | Adding storeys | You raise a building |
| [floor-stack-levels.md](models/floor-stack-levels.md) | Residence levels, icon height | A residence gets levels |
| [building-interiors.md](models/building-interiors.md) | Walkable interiors, sun leak | You give a building an inside |
| [terrain-adaption.md](models/terrain-adaption.md) | Following the ground, raised parts, sway | Parts float, drop or sway |
| [coast-buildings-and-quay.md](models/coast-buildings-and-quay.md) | Coast assets, quay tiles, sea heights | You build on the coast |
| [water-cutouts-and-canal-pipes.md](models/water-cutouts-and-canal-pipes.md) | Hiding sea water, canal pipes | Water shows on land |
| [water-sheets-and-waterfalls.md](models/water-sheets-and-waterfalls.md) | Flowing water models | You build a river or waterfall |
| [ship-hulls-and-sails.md](models/ship-hulls-and-sails.md) | Water line, sails, logo, ship values | You make a ship |
| [cloth-on-buildings.md](models/cloth-on-buildings.md) | `CLOTH` settings, pin flags | You add banners or awnings |

## Textures, ground, streets, icons, portraits (`textures-and-icons/`)

| File | Covers | Read it when |
|---|---|---|
| [texture-formats-and-lods.md](textures-and-icons/texture-formats-and-lods.md) | File types, DDS encoding, headers | You ship any texture |
| [material-maps-and-night-lights.md](textures-and-icons/material-maps-and-night-lights.md) | Texture channels, glow, night windows | You edit normal, metal or mask maps |
| [restyle-method.md](textures-and-icons/restyle-method.md) | Recolouring, whole-building reskins | You restyle a building |
| [ground-decals.md](textures-and-icons/ground-decals.md) | Orientation, reach, edges, grass, paving | You touch the ground under a building |
| [street-ids-and-crossings.md](textures-and-icons/street-ids-and-crossings.md) | Street IDs, bridges, crossings | You add streets or canals |
| [icon-rendering.md](textures-and-icons/icon-rendering.md) | Camera and light for ornament and ship icons | You render icons from models |
| [goods-and-population-icons.md](textures-and-icons/goods-and-population-icons.md) | Goods, population and workforce icons | You make UI icons |
| [monument-and-recipe-art.md](textures-and-icons/monument-and-recipe-art.md) | Construction drawings, recipe art | You draw either |
| [player-logos.md](textures-and-icons/player-logos.md) | Logo files, logos in the world | A logo is blank |
| [portraits-general.md](textures-and-icons/portraits-general.md) | Where portraits are set, picker, tile | You add a portrait |
| [portrait-models.md](textures-and-icons/portrait-models.md) | Reskinning and combining, 1404 and 2205 models | You change a 3D portrait |

## People and animals (`figures-and-feedback/`)

| File | Covers | Read it when |
|---|---|---|
| [fc-file-format.md](figures-and-feedback/fc-file-format.md) | Format, states, loops, fire dummies | You edit a `.fc` or nobody shows up |
| [placing-people.md](figures-and-feedback/placing-people.md) | Finding spots | You place people |
| [people-in-cfg.md](figures-and-feedback/people-in-cfg.md) | People built into a `.cfg` | People from the `.fc` do not work |
| [own-figures.md](figures-and-feedback/own-figures.md) | Structure, size by folder, clothes, loads | You make figures or they look too small |
| [converting-1404-units.md](figures-and-feedback/converting-1404-units.md) | Rebinding, retargeting, dummies | You convert 1404 people |
| [vanilla-units-and-street-traffic.md](figures-and-feedback/vanilla-units-and-street-traffic.md) | Unit GUIDs, sequences, street walkers | You pick or spawn vanilla people |
| [animals-and-carts.md](figures-and-feedback/animals-and-carts.md) | Cart animals, scale | You swap a cart animal |

## Particles, weather, voices, music (`effects-and-audio/`)

| File | Covers | Read it when |
|---|---|---|
| [effects-in-cfg.md](effects-and-audio/effects-in-cfg.md) | Construction dust, culling, tracks, vanilla effects | An effect does not show |
| [particles-rdp.md](effects-and-audio/particles-rdp.md) | `.rdp` format, editing, shader | You edit or write particles |
| [fire-and-torch-particles.md](effects-and-audio/fire-and-torch-particles.md) | Flame sizes, torch recipe | You add fire |
| [lighting-profiles-and-snow.md](effects-and-audio/lighting-profiles-and-snow.md) | Light profiles, falling snow | You set a session's light |
| [weather-and-post-effects.md](effects-and-audio/weather-and-post-effects.md) | Wind, snowdrift, mirage, `SessionFilter` | You use weather effects |
| [wwise-soundbanks.md](effects-and-audio/wwise-soundbanks.md) | From mp3 to a working bank | You build a soundbank |
| [wwise-buses-and-music.md](effects-and-audio/wwise-buses-and-music.md) | Buses, ducking, loudness, session music | You add music |
| [ambient-voices.md](effects-and-audio/ambient-voices.md) | Random resident voices | Buildings speak the wrong lines |
| [resident-voice-lines.md](effects-and-audio/resident-voice-lines.md) | Portrait and click speech per tier | You give a tier its own lines |

## Island files and ground (`islands-and-terrain/`)

| File | Covers | Read it when |
|---|---|---|
| [island-files.md](islands-and-terrain/island-files.md) | Containers, FileDB, packing, coordinates, owners, saves | You read or write island files |
| [terrain-height-and-meshes.md](islands-and-terrain/terrain-height-and-meshes.md) | Height rule, `.ctt`/`.tmc`, active map, limits | You change heights |
| [mirroring-stretching-carving.md](islands-and-terrain/mirroring-stretching-carving.md) | Reshaping recipes | You alter an existing island |
| [building-new-islands.md](islands-and-terrain/building-new-islands.md) | Shores, harbour beaches, buildable land | You make an island |
| [ground-materials-and-reskinning.md](islands-and-terrain/ground-materials-and-reskinning.md) | Material sets, tints, cliffs, prop swaps | You retexture an island |
| [paths-and-terrain-cutouts.md](islands-and-terrain/paths-and-terrain-cutouts.md) | Splines, cart paths, holes in the terrain | You edit coasts, rivers or caves |
| [lakes-irrigation-river-slots.md](islands-and-terrain/lakes-irrigation-river-slots.md) | Water look, irrigation overlay, river slots | You work on water |
| [mine-and-fertility-sets.md](islands-and-terrain/mine-and-fertility-sets.md) | Generator sets, fixed deposits | Deposits or fertilities are missing |
| [mine-slot-geometry.md](islands-and-terrain/mine-slot-geometry.md) | Slot and cave placement | You move a mine |
| [deposit-build-button.md](islands-and-terrain/deposit-build-button.md) | `SlotBuildings`, `SlotType` | A deposit offers the wrong building |
| [vegetation-and-props.md](islands-and-terrain/vegetation-and-props.md) | Regrowing grass, prop removal | You change ground cover |
| [wild-animals.md](islands-and-terrain/wild-animals.md) | Herds and their placement | You choose animals |

## Sessions, regions, maps (`sessions-and-world-map/`)

| File | Covers | Read it when |
|---|---|---|
| [session-setup.md](sessions-and-world-map/session-setup.md) | Arrival sides, creative start, late sessions, image sizes | You add a session |
| [regions-and-enums.md](sessions-and-world-map/regions-and-enums.md) | Regions, Meta region, enum collisions | You choose a region |
| [map-templates.md](sessions-and-world-map/map-templates.md) | Island slots, placement, starter islands, sea area | You edit a session map |
| [construction-menu-per-session.md](sessions-and-world-map/construction-menu-per-session.md) | Hiding menu entries | You share a vanilla region |
| [session-based-regions.md](sessions-and-world-map/session-based-regions.md) | The shared menu mod, `enclave.json` | You use that mod |
| [arctic-region-facts.md](sessions-and-world-map/arctic-region-facts.md) | What differs in the Arctic | You base a session on it |
| [world-map-markers-and-routes.md](sessions-and-world-map/world-map-markers-and-routes.md) | Markers, splines, lanes | You add a marker or routes |
| [world-map-meshes.md](sessions-and-world-map/world-map-meshes.md) | Terrain models, Kingsgrove defects | You add or fix world map land |
| [cameras-and-world-map.md](sessions-and-world-map/cameras-and-world-map.md) | Camera sequences, movies, camera limits | You make an intro |
| [minimap-and-map-pictures.md](sessions-and-world-map/minimap-and-map-pictures.md) | Map drawing, owner colour | Map images look wrong |
| [fog-of-war.md](sessions-and-world-map/fog-of-war.md) | Arctic fog, clearing it | You use fog |
| [airship-no-fly-zones.md](sessions-and-world-map/airship-no-fly-zones.md) | Air blockers | You block airships |
| [cliff-islands.md](sessions-and-world-map/cliff-islands.md) | Islands only airships reach | You use Sky Trading Posts |

## Engine behaviour that the files do not explain (`engine-and-exe/`)

| File | Covers | Read it when |
|---|---|---|
| [spawning-objects-by-trigger.md](engine-and-exe/spawning-objects-by-trigger.md) | Spawning, placing and removing objects | A trigger should create something |
| [projectiles-by-trigger.md](engine-and-exe/projectiles-by-trigger.md) | Shots and falling objects | You make something fly or explode |
| [recurring-events-and-notifications.md](engine-and-exe/recurring-events-and-notifications.md) | Seasons, banners, icons | You build a repeating event |
| [incidents-and-fire.md](engine-and-exe/incidents-and-fire.md) | Unlocking, starting and spreading fires | Fires do not start |
| [ocean-drawing-rule.md](engine-and-exe/ocean-drawing-rule.md) | When the game draws the sea | Water disappears |
| [building-height-above-60.md](engine-and-exe/building-height-above-60.md) | Misplaced buildings on high ground | You build above height 60 |
| [rendering-limits-and-caches.md](engine-and-exe/rendering-limits-and-caches.md) | Fixed limits, caches, flicker | Shadows flicker or terrain is blurry |
| [flicker-fix.md](engine-and-exe/flicker-fix.md) | The AnnoDescriptorFix DLL | Someone reports flicker |
| [reading-the-exe.md](engine-and-exe/reading-the-exe.md) | Disassembling, located functions, DLL proxies | Nothing else explains a behaviour |
| [d3d11-camera-and-hooks.md](engine-and-exe/d3d11-camera-and-hooks.md) | Camera buffer, frame structure, hooks | You write a renderer tool |

## Tools and working safely (`tools/`)

| File | Covers | Read it when |
|---|---|---|
| [programs-and-game-data.md](tools/programs-and-game-data.md) | Placeholders, extracted files, programs | You set up a PC |
| [data-lookup-and-mod-folders.md](tools/data-lookup-and-mod-folders.md) | What a field means, how folders load | You look something up |
| [validating-patches.md](tools/validating-patches.md) | Running ModOps without the game | Before every game test |
| [editing-safely.md](tools/editing-safely.md) | Line endings, shell traps, long paths, big pushes | Before you edit by script |
| [savegame-scans.md](tools/savegame-scans.md) | Objects, unlocks and mods in a save | You debug from a save |
| [savegame-format-and-street-ids.md](tools/savegame-format-and-street-ids.md) | `.a7s` format, street IDs, save cache | You read saves or add streets |
| [rda-archives-and-older-anno-assets.md](tools/rda-archives-and-older-anno-assets.md) | Unpacking, Anno 2070 and 2205 data | You use older games' assets |
| [screen-recordings.md](tools/screen-recordings.md) | Frames from a recording | You study a visual fault |
