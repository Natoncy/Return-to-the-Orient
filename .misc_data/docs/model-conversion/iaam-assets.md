# IAAM / SBM models in this mod

Which buildings use files from the community asset pack, what was promoted into the mod and where, and the fixes made on each building.

IAAM/SBM is a 1404-format asset pack: building sets `gvdb/orient`, `iaam/okzident`, `iaam/orient`, with German folder names. The raw meshes are `.GR2`. All were converted with the converter ([converter.md](../anno-modding/models/converter.md)).

## History in short

- 308 cfgs (395 after missing children were added) were converted into `data/graphics/sbm_import`. That folder was deleted on 2026-10-12. It is still in git history: `git checkout 1c9eb949 -- data/graphics/sbm_import` brings back 6122 files (about 1.7 GB). Nothing in the mod points into it; two asset files still name it in comments.
- Before that, 72 cfgs were copied with their dependencies to `data/graphics/buildings/orient/sbm/<same path>`. **Those files are in use** (table below).
- Test ornaments (1404003800-877, categories 1404003898/899) and the "IAAM Test" debug ornament 1404004219 were removed. These GUIDs were free again after that; search the repo before reusing one.
- A build-menu category shows **at most 56 buildings**, so a large test set needs several categories. An ornament has no practical limit on variations, and variations may have different footprints.

## Buildings that use `buildings/orient/sbm`

Paths are below `data/graphics/buildings/orient/sbm/`. Moving or deleting these breaks shipped buildings.

| Building | cfg |
|---|---|
| Incense Workshop | `iaam/orient/004handwerk/schmied/s_toolmakers_workshop.cfg` |
| Infestation Cellar | `iaam/orient/001offenliche_gebaude/zimmermann/zimmermann.cfg` |
| Distillery | `iaam/orient/001offenliche_gebaude/herrenhaus/herrenhaus.cfg` |
| Hummus Kitchen | `iaam/orient/004handwerk/baecker/s_bakery_hummus.cfg` |
| Fruit Manufactory | `iaam/orient/004handwerk/baecker/s_bakery.cfg` |
| Arak Distillery | `gvdb/orient/goldschmelze/s_goldschmelze_arak.cfg` |
| Roasteries | `iaam/orient/004handwerk/toepfer/s_toepfer_{pistachios,chickpeas,coffee}.cfg` |
| Manufacturer base, Chandeliers, Hookahs, Astrolabes | `iaam/orient/004handwerk/kupferschmelze/s_copper_smelter.cfg` |
| Smith base | `iaam/orient/004handwerk/erzschmelze/s_ore_smelter.cfg` |
| Ceremonial Sabers | `iaam/orient/004handwerk/erzschmelze/s_ore_smelter_blue.cfg` |
| Alembics | `iaam/orient/004handwerk/erzschmelze/s_ore_smelter_mirror.cfg` |
| Oriental Storage Tower 1404004248 (2 variations) | `iaam/orient/001offenliche_gebaude/speicher/speicherturm_var02.cfg` and `.../o_speicherstadt/speicherturm/speicherturm.cfg` |
| Harbour Tower 1404004801 | `iaam/orient/005kustengebaude/hafenturm/hafenturm.cfg` |

`export_orient_04.cfg` (not IAAM) is only used by the Cold Press.

## Promoting a model out of `sbm`

1. Move files that only this cfg uses; copy files that other `sbm` cfgs still need.
2. Re-point every path in the cfg and its children to `data/graphics/buildings/orient/<name>/...`.
3. Set diffuse 0.75 and `cAlphaRef` 0.1, and clean hidden geometry ([hidden-geometry.md](../anno-modding/models/hidden-geometry.md)).
4. Check for missing references. Nine texture references were already dead in the source (night-glow masks, `default_diff`, `default_height.png`).

**Name the model by picture, not by number.** "Variation 12" was once taken for the wrong building and the potter was moved instead of the forester. Variations are counted from 1 in conversation; the XML index starts at 0. Confirm with a render or screenshot first.

Misleading names in the pack: [iaam-pack-notes.md](../anno-modding/models/iaam-pack-notes.md).

## Sultan's Palace

Files: `data/graphics/buildings/orient/sultanspalace/`. Asset file: `data/config/export/main/asset/assets_includes/buildings/ornaments/assets_sultanspalace.xml`.

| Part | cfg | GUIDs now |
|---|---|---|
| Palace (main building) | `haupthaus.cfg` | 1404004211, creative 1404004240 |
| Wing | `wohnflugel/wohnflugel.cfg` | 1404004212 (residence, variation 1), creative 4241 |
| Bridge | `bogengang/bogengang.cfg` | 1404004212 (variation 2), creative 4242 |
| Gate | `torhaus/torhaus.cfg` | 1404004214, creative 4243 |
| Cross | `eckturm/eckturm.cfg` | 1404004215 and 1404004212 (variation 3), creative 4244 |
| Corner | `eckflugel/eckflugel.cfg` | 1404004212 (variation 4), creative 4245 |

Menu group: 1404004216.

- **Gate:** two floating windows at y 0.84 beyond the passage ends were removed; the 4 on the walls stay. Its 3x3 ground uses `torhaus/maps/palace_gate_ground_nopassage_0.dds`, transparent along the middle passage so a road shows through. It has the right-hand blocker and arch flags the source lacked; the middle passage is free.
- **`s_window_s800` children** are masked caravanserai copies that show one window each.
- **Main building:** a PROPCONTAINER "planter palms" (vanilla `tree_jungle_palm_05_02`, y 0.2) fills the 3 pots at (+-1.6, -2.6) and (0, 2.6), because converted palm children render only the pot.
- **Corner roof:** two masked ambassador-house copies (along z and along x, scale 1.4) crossed in the corner. Each was clipped at the corner diagonal through (-0.019, 0.014) and keeps its own arm, which gives a mitred groin: `eckflugel/rdm/s_ambassador_house03_roof_a.rdm` and `_b.rdm`.
- **Main building hitbox:** was 0 to 6.56 m and caught clicks far above the roof. Now to 3.75 m. Heights: terraces 1.75, wings about 3.0, main roofline 3.25 to 3.75, dome 4 to 4.75, minaret to 8.2. The bounding boxes were left alone, because small bounds had made parts vanish.
- **Pitfall:** re-running a copy script over a promoted building silently undid a hand-made blocker split in `torhaus.ifo`. Never overwrite an existing `.cfg` or `.ifo` when copying again.

## Lighthouse

- Files: `data/graphics/buildings/orient/lighthouse/iaam/orient/005kustengebaude/leuchtturm/stufe01..04/`. It is now the monument 1404004800 (`assets_lighthouse.xml`) with a creative version.
- Stages 1 to 4 were reskinned; the foundation was not. Each stage carries its own `lighthouse_diff_512` copy with its own build-stage alpha mask; stage 1 is fully transparent.
- Icon: `data/graphics/icons/ornaments/lighthouse.png`. As an ornament it used the vanilla Docklands lighthouse description 132437.
- Platform and walkway were split per material ([multi-material-meshes.md](../anno-modding/models/multi-material-meshes.md)).

## Harbour Tower

- `HarborOrnament` template like vanilla 132503, file `assets_harbour_tower.xml`.
- Description text 5190, icon by `.misc_data/tools/ornament_icons`. Listed after the lighthouse in the ornament menus, unlocked in creative mode and tiers 2.1/2.2.
- After its FILE children were removed the stone ring still showed once, although the file on disk was clean. The game had been running since before the edit; a cached cfg is likely but not confirmed.

## Palm leaf module

- Asset 1404005045, model `data/graphics/buildings/orient/palm_leaves_module_orient/iaam/orient/003farmen_plantagen/forsthaus/sued_forst.cfg` (the southern forester's house: cube house, red awning on two poles, crates, logs, stone mounds).
- **Palm leaf props:** a PROPCONTAINER "palm leaves" with palm-frond sheets at scale 0.40 to 0.46: a drying row along -z and piles in two corners. The repo uses mirrored copies in `palm_leaves_module_orient/props/`. The vanilla originals are `props/decoration/palm_leaf_sheet_01/02.prp` (sheet_02 is 2.1 x 1.5 m at scale 1; New World farms use about 0.5). `tree_dead_palm_leaf_heap` also exists.
- **Ground outside the build area:** `forsthaus/prop.cfg` carries a second copy of the 3x3 ground decal and is placed at (-0.5, 0.1), turned about 169 degrees, so it reached 0.76 past the edge. It now uses `maps/s_almond_grove_field_ground_cut.png`: alpha faded by a rounded-box distance plus noise (amplitude 0.13, fade 0.22, margin 0.03, corner radius 0.4). Visible texels now reach 1.425. Untested in game.

## Fountain 02

`data/graphics/buildings/orient/fountain02/`, from `zierobjekte01/kleiner_stadtbrunnen`.

- The untextured `n_small_pool_cutout` (a 1404 terrain cut-out) had become an opaque plane above the water; it was dropped.
- The painted-water plane and the 1404 water surface both showed outside the rim. The basin has **no floor**: the inner wall (r 0.383) runs down to y 0.161, rim top 0.253. The plane was removed and the water put at y 0.23 inside the rim lip (outer apothem 0.424), max r 0.41, cfg Scale 1.771687, terrain adaption off.
- Reskin: sandstone, tan rim bricks with one teal course, grass painted out. That atlas region is upside down on the wall, so the "top course" of the texture is the bottom one in the model.

## Smaller promotions

| Result | Notes |
|---|---|
| orientPlace02-04 (`place_02..04`) | from `oplatz01-03` |
| Prayer ground 1404004203 (`gebetsplatz`) | decal only, 4x2 because the texture is 512x256 (the source's 5x3 stretched it). Ruin walls removed. `HasDetails` off, otherwise grass sprouts on the olive mosaic. Has its own dds, flat hitbox |
| Nomad residence 1404000016 variations 5-8 (`nomad_house_a/s_nomad_house_a_01..04`) | from `hauser/haus_a`, an IAAM recolour. Meshes are byte-identical to the 1404 nomad houses with the same UV layout, so the cfgs are the shipped `1404_import` ones with diff/norm/metal swapped; night-glow masks copied along |
| Tent variation (`tent04`) | from `goldwaescher/huette`, only the tent |
| Obelisk (`obelisk`) | fence removed, 1x1. The mesh has a 9 m slab sunk 4.6 m underground; the visible base is 0.94 m |
| Silo 1404004218 (`silo`) | the camel farm's granary and hay, centred on 1x1 |
| Tent variation (`tent05`) | two tents from the military camp's static cloth mesh `s_small_military_camp_clfake` (components A = 0/3/6, B = 1/4/5) and their poles in `_lod0` (A 17/18, B 0/13/40/7/8/39). A centre (-0.94, 0.16) rotY -71, B (0.51, -0.13) rotY -31, the pair re-centred, 3x3. Ground = the camp's sand patch with the well hole painted out |

Untested in game when written unless stated.

## Fire department cistern

`data/graphics/buildings/orient/emergency_station/s_emergency_station.cfg` (asset 1404000376), MODEL `n_fire_station_cistern_lod0`.

- It is the visible part of IAAM's `feuer_zimmermann_lagune`: wooden platform and domed cistern, 142 of the 1404 fire station's 599 triangles. Trimmed by alpha visibility plus a box, then compacted. The water inside the closed dome was left out. Diffuse tint 0.75.
- The station's walls stand at **15 degrees** in the cfg frame. The cistern has yaw 164.96 (q y 0.991399, w 0.130872), parallel to them.
- Position (-0.039, 0, 1.3): the cistern's inner notch corner sits on the building's outer parapet corner. Snapping used the parapet vertex (0.728, 1.824, 1.866) and the cistern vertex (0.675, 0.727, 2.364) before the move. The pipe box stands on the platform deck.
- The ifo has its own hitbox for it.

## Still broken or open

- IAAM sugar cane and spice farm: the prop mesh overwrote the house, see "Two meshes with the same file name" in [converter.md](../anno-modding/models/converter.md).
- Vegetation cfgs (palms, trees, grass, reeds, cactus, rapeseed, spice plants) exist but are empty.
