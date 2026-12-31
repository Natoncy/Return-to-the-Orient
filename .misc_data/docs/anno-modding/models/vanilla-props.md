# Vanilla props: what they look like and how to use them

Useful vanilla prop, vehicle, lamp, flag and tree files for buildings, what some of them really look like, and the scale they need. The market-stall tables are examples from Return to the Orient.

## What some props really look like

- `wool_crate_01` = crate of white rolls (good as paper), `cloth_bundle_03` = white strapped cube (`_01` yellow, `_02` blue), `cloth_cargo_group_01` = large strapped bales, `sailing_cloth_roll*` read as logs, `wool_pack_*` are tiny, `furniture/table_03` is laid with plates, `cemetery_wooden_cross_01` carries a plate that looks like a black sign (`cross_02` is a plain cross).
- `storage/wooden_box_empty_01` has no visible floor in game (its floor faces down and the game culls back faces); use `wooden_box` or `ammo_crate_01`.
- `storage/huge_beer_barrel_01` shines white all over at night, see "Props that glow" in [material-maps-and-night-lights.md](../textures-and-icons/material-maps-and-night-lights.md).
- Rock props use `cPropDiffuseTex`, others `cModelDiffTex`. A preview tool has to read both.

## Lamps

A lamp in vanilla is **two things at one place**: a FILE with only the light (`data/graphics/props/lights/street_lamp_01.cfg`) and a prop with only the post (`data/graphics/props/lamps/lightpost_01.prp`). `data/graphics/props/lights/lantern_01.cfg` is also light only. If you place one without the other you get a dark post or a glow from nowhere. Ranges of the light files: [material-maps-and-night-lights.md](../textures-and-icons/material-maps-and-night-lights.md).

## Emergency-service flags

Every Old World, New World and Enbesa emergency building includes these as FILE entries:

| File (below `data/graphics/props/flags/`) | What |
|---|---|
| `flag_firestation.cfg` / `flag_police.cfg` / `flag_hospital.cfg` | pole 1.68 high with a hanging banner 0.44 wide: red FIRESTATION, blue POLICE, green MED, each with an emblem. On the ground, scale 1, AdaptTerrainHeight 1, one to three per building at the plot's corners by the entrance |
| `animated_flags/flag_anim_horizontal_var02.cfg` / `var03` / `var06` | animated pennants: red-white (fire), blue-white (police), green-white (hospital; the Old World hospital uses `white_01`). Scale 0.5 to 0.6, on roofs at y about 3 |

Colours read off the texture (sRGB): blue 40/70/130, green 30/95/75, red 120/35/30.

The lettering is one-sided in effect: it reads mirrored from behind. Check from outside the plot and turn the `flag_*` files by 180 degrees if needed; the pennants have no text.

## Swapping trees

To swap trees, change only the PROP file names and scale the new tree to the old one's height. Base-game palms: `data/graphics/props/terrain_props/vegetation/trees/jungle/tree_jungle_palm_*`; DLC 08 has coconut palms (`palm_tree_coconut_01..03`), which would add a second DLC's files. Making own plants: [plants-and-farm-fields.md](plants-and-farm-fields.md).

## Market stalls

Folder: `data/graphics/buildings/orient/market_stalls`. The props sit in the `*_props.cfg` files and mostly reference vanilla files directly.

| Ware | Stall | Vanilla file |
|---|---|---|
| Scooters | `market_stand_07` | FILE `data/dlc12/graphics/vehicle/scooter/scooter_unit_01/02/03.cfg` |
| Steam carriages | `market_stand_06` | FILE `data/graphics/vehicle/steam_carriage_01/steam_carriage_static_01.cfg` |
| Fans | `n_market_stand02` | MODEL `data/dlc12/graphics/buildings/production/ventilator_factory/rdm/ventilator_lod0.rdm` with that factory's material (a pedestal fan, 0.39 tall, disk faces +-x). The stall now also uses a local variant, `n_market_stand02/rdm/ventilator_b1_lod0.rdm` |
| Ice cream | `market_stand_05` | PROPs `data/dlc08/graphics/props/food/*_icecreame.prp` (4 cm hand cones; the spelling is vanilla's) and `data/dlc09/graphics/props/storage/metal_barrel_blue_open_01.prp` as tubs |

**No vanilla mesh exists** for pocket watches, phonographs, typewriters or biscuits. Their workshops and multifactories only use generic crates. These stalls need custom models or generic goods.

## Scale and placement

- 1 unit is about 4 m.
- Vanilla places scooters and steam carriages at `<Scale>0.5</Scale>` (scooter factory, heavy_08). At scale 1 they are twice the size of a stall.
- To find free floor and counter heights, convert the stall's rdm files to glTF with `rdm4-bin` and rasterize them top-down. That glTF keeps Anno's axes (no x flip, checked against MeshCenter).
- Placements still need a look in game.
- After moving props in Blender, compare the whole cfg with the old one: [blender-export-checks.md](blender-export-checks.md).
