# Orient buildings: people per building

Which spots and units each Orient building's `.fc` uses. Method: [placing-people.md](../anno-modding/figures-and-feedback/placing-people.md).

Unit GUIDs are written as the last four digits of 1404002xxx, see [orient-units.md](orient-units.md). HAM = HeightAdaptationMode.

**Status:** most spots were not checked one by one in game when noted. Units were seen in game on residences, public buildings, warehouses, Guild House, Town Hall, Noria, Kontor, Bath House, Bazaar and Jugglers Camp.

## State of the .fc files

- 88 generated `.fc` files are CRLF, list `ValidSequenceIDs` 0-7, have 8 identical `SequenceDefinitions` per actor, and are always visible (in the Kontor files only the added actors). Project decision: people on production buildings are shown whether or not the building is producing.
- Their generator is not in the repo. Scripts that are:
  - `.misc_data/tools/lighthouse_feedback/`: `.fc` of the three lighthouse construction stages (actor block of the Grand Mosque stages, new dummies snapped to free floor). `hm.js` renders a height map. Best starting point for a new generator.
  - `.misc_data/tools/mosque_interior/install.py`: people in `s_sultan_mosque.fc` and the crowded pilgrimage variant.
- `kontor_01-03.fc`: the MainObject actor must keep k 0-7. With only k 0, zooming in made the whole Kontor vanish except the quay. The fix was not confirmed in game when noted. If it fails, test the `.fc` from commit `229e9fc6`, before the units were added.
- `heavy_orient_03` and `heavy_orient_06`: all units removed on purpose (not checked in game when noted).
- `heavy_orient_02/08.fc` have readable `.cf7` copies; keep them in step.
- `tower_orient_02`: soldiers are MODELs in the `.cfg`, not feedback.
- Police, fire station, hospital: no `.fc`, see [orient-emergency-services.md](orient-emergency-services.md).
- `heavy_orient_05` is a mirrored vanilla `electricity_01`; its dummies were mirrored with the formula in [fc-file-format.md](../anno-modding/figures-and-feedback/fc-file-format.md).

## Residences and public buildings

Paths under `data/graphics/`; `…` = `1404_import/buildings`.

| Building | File | Spots |
|---|---|---|
| Nomad houses, Tier 1 (1404000016) | `…/residence/south/nomad_house/s_nomad_house_01-04.fc`; reskins `buildings/orient/nomad_house_a/s_nomad_house_a_01-04.fc` | height map; reskins use the same spots |
| Envoy houses, Tier 2 (1404000017, levels 1404004300/301) | `…/residence/south/ambassador/s_ambassador_house_01-04.fc`, `_tall`, `_tall2` | height map; tall versions keep the roof spots with y from the taller model and re-pick the ground spots |
| Warehouses (1404000156, 1404001106, 1404001107) | `…/public/south/oriental_market_building/s_oriental_market_building_01-03.fc` | 1404 |
| Kontor (1404000218, 1404001108, 1404001109) | `buildings/orient/kontor/kontor_01-03.fc` | **extended**, not replaced |
| Consulate (1404000204) | `…/native/south/sultan_residence/s_sultan_residence.fc` | 1404 |
| Research Outpost (1404001115) | `…/native/south/orient_harbour/s_orient_harbour.fc` | height map |
| Guild House (1404000203) | `…/native/south/caravanserai/s_caravanserai.fc` | 1404 |
| Town Hall (1404000202) | `…/native/south/academy_of_wisdom/s_academy_of_wisdom.fc` | 1404, corrected |
| Mosque (1404000148) | `…/public/south/mosque/s_mosque.fc` | 1404 |
| Coffee House (1404000291) | `…/factory/south/roast_house/s_roast_house.fc` | 1404 |
| Bazaar (1404000147) | `…/public/south/bazaar/s_bazaar.fc`, `s_bazaar_ambassador.fc` | 1404 |
| Bath House (1404000149) | `buildings/orient/bath_house/s_bath_house.fc` | 1404 |
| Grand Mosque (1404000327) | `…/public/south/sultan_mosque/s_sultan_mosque.fc` | written by `.misc_data/tools/mosque_interior/install.py` |

- **Kontor:** the market building is a FILE at (2.538, 0, -0.281), rotated -90°. Its spots use HAM 0 at deck y 0.04, like the Kontor's own dummies.
- **Research Outpost:** the building was shifted +2 along x, so its 1404 dummies fell on water or inside walls. It uses land, the roof terrace, and decks with HAM 0.
- **Town Hall:** the 1404 `center01` dummy is the middle of the courtyard fountain. The teacher stands just outside the rim at (0.104, -0.5) facing +z. Child spot lookat06 was swapped for lookat02, and every child faces the teacher.
- **Bazaar:** 5 traders (2057) at the "trader" dummies, 11 customers at the "client" dummies (nomads 2047/2046, or envoys 2052/2051 in the ambassador version). HAM 1 with y 0; the 1404 platform heights of 0.10-0.12 made them float. Accepted as final.
- **Bath House:** unit 2056 = 1404 `n_bath_house_guest02/03`. One group per 1404 animation: wash01 ×2 standing, wash02 ×3 and wash03 ×2 seated in the pools, stand01 ×2 on the walkway. HAM 1, raised spots at about y 1.
  The bathers also show without irrigation. That is the accepted state: the water surfaces react (`VISIBILITY` 4096 watered, dry trough 67108864), feedback units cannot, and guests built into the `.cfg` never rendered ([people-in-cfg.md](../anno-modding/figures-and-feedback/people-in-cfg.md)).

## Noria

- **Two buildings:** the player Noria 1404000212 (`buildings/orient/noria2/s_noria.fc`) and the AI-only River Noria 1404004103 (`buildings/orient/noria_river/s_noria_river.fc`).
- 6 Tier 1 nomads at the 1404 noria water dummies on the pool rim, three per side: water09/01/02/03/04/06. water08 sits under the end of the big wheel's axle.
- Loop: vanilla get-water clip 5100 (bucket prop), then stand and chat.
- River Noria: its Noria model sits at (0, -1.1667), rotated +90°, scale 0.8333. The dummies get the same transform.

## Market stalls (`buildings/orient/market_stalls/`)

- Biscuits (`n_market_stand01`), Fans (`n_market_stand02` + `_props`), Pocket Watches (`s_market_stand01`), Typewriters (`s_market_stand02`): trader 2057 at trader01, customer at buy01 (2201).
- Gramophones / Scooter (`market_stand_08` / `market_stand_07`): the model is only a fragment of the 1404 market place, whose dummies spread over 6 × 5 m and do not fit. Steam Carriages (`market_stand_06`): four 1404 stands plus a carriage prop are packed onto each other's buy spots.
  All use picked spots up to 0.25 m outside the blocker: inside |x|, |z| < 0.8 = traders (back to a stall), edge spots = customers turned 180°.
- Ice Cream (`market_stand_05` + `_props`): trader left of the Venetian cart at (-0.75, -0.15) facing +x, 3 customers at the edges.

## Workshops

- **1404 work and entrance dummies:** Confectioner 1404000162, Mosaic Workshop 1404000157, Pearl Necklace Workshop 1404000161 (`buildings/orient/goldsmith/s_goldsmith_ceremonial_sabers`), Perfumery 1404000294, Carpet Workshop 1404000171 (knotter 2062 at work01 + entrance).
  Worker 2040 plays bench work 3003/3004; mosaic adds 3009 (sledgehammer). Entrance: 2041 standing.
- **Lokum Baker** 1404005023 = the confectioner's dummies mirrored.
- **Kaftan Tailor / Turban Weaver** (`final_orient_07/08`, 1404000308/309): indigo farmer 2063. The weaver is an exact mirror (height-map diff 0).
- **Workshops without 1404 dummies** (models under `buildings/orient/sbm/`): 2 workers facing the building + 1 random Tier 1/2 resident chatting.
  - Sledgehammer 3009: `kupferschmelze/s_copper_smelter` (hookahs, chandeliers and astrolabes share the `.cfg`) and `erzschmelze/s_ore_smelter_blue` (Ceremonial Sabers 1404000312).
  - Bench work 3003/3004: `schmied/s_toolmakers_workshop` (Incense), `goldschmelze/s_goldschmelze_arak`, `baecker/s_bakery_hummus`, `toepfer/s_toepfer_pistachios`.
  - The saber smith fills 89 % of its footprint above 0.6 m, so its spots were set by hand: worker 1 at (-0.12, -0.05) on the tiled floor facing the furnace (+x), visitor at (-0.58, -1.09) on the cobbles before the vault door, worker 0 at (-1.15, -1.85).
    Its height map shows invisible geometry about 1.6 m high over the open ground; do not trust clearance checks there.
  - Incense needed its third spot just outside the edge.
- **Copies. If you change one `.fc` of a family, change the others:**
  - Alembic smith 1404005113 (`s_ore_smelter_mirror`) = exact x-mirror of the saber smith.
  - Fruit Manufactory 1404005035 (`s_bakery`) = the Hummus Kitchen with every part at -x (`_mirror` meshes) → mirrored spots.
  - Chickpea 1404005100 and Coffee 1404005124 Roasters use the Pistachio Roaster's `.cfg` apart from textures → byte copies of its `.fc`.

## Farms

Pattern: 2 workers + 1 idle on picked ground spots, workers facing the house.

| Farm | Unit | Spots |
|---|---|---|
| Pomegranate 1404000300 (`coffee_plantation`) | 2059 | picked |
| Chickpea 1404005082 (`agriculture_orient_10`) | 2059 | same as Pomegranate, same orientation (not mirrored) |
| Pistachio 1404005025 (`agriculture_orient_07`) | 2059 | Pomegranate mirrored |
| Date 1404000159 (`date_grove`) | 2058 | picked |
| Olive 1404005076 (`agriculture_orient_09`) | 2058 | same as Date |
| Aniseed 1404005090 (`agriculture_orient_11`) | 2058 | Date mirrored |
| Silk 1404000169 (`silk_plantation`) | 2060 | picked |
| Rammed Earth Works 1404009002, AI twin 1404004107 (`rammed_earth_farm`) | 2060 | Silk mirrored |
| Palm Lumberjack 1404000865 (`buildings/orient/lumberjack`) | 2061 | picked |
| Tea Brewery 1404005020 (`export_orient_01`) | 2061 | sugarcane model mirrored, same as the lumberjack |
| Spice Mill 1404000170 (`n_spice_farm`) | 2064 | picked |
| Cold Press 1404005086 (`export_orient_04`) | 2064 | Spice Mill mirrored |
| Almond 1404000160 (`almond_grove`) | 2065 | picked |
| Rose Nursery 1404000292 (`rose_nursery`) | 2066 | picked |

- **Camel Farm** 1404000303 (`goat_farm`): camels 1000063 at farmanimalspawn01 + 2 picked spots. The 1404 work01 dummy lies inside the stable, so the herder stands on a picked spot facing the camels.
- The field modules keep their own workers.
- **Sand pits** 1404009003 (`rammed_earth_pool_field_01-03`): no stomping clip exists, so workers 2040/2041 swing the sledgehammer 3009 on flat pit floor, 3 per pit, at least 0.9 m apart, y = floor -0.10 / -0.04, HAM 1.

## Ornaments

- **Jugglers Camp** 1404003600 (`…/ornament/south/jugglers_camp/s_jugglers_camp.fc`): follows the 1404 script `jugglercamp.csl`, Orient branch. 2 belly dancers (2067) on the "dancer" dummies, 2 fire breathers (2068) on "fire". The mod's blocker equals the 1404 blocker ± 1.5; dummy y matches the stage (0.20/0.25); HAM 0.
  Loops: dancers = dance ×3 + thank (1404 sequence 5003); fire breathers = drink, breath01, drink, breath02, bow (6000). Flames: [orient-jugglers-camp-fire.md](orient-jugglers-camp-fire.md).
- **Airport ornaments** (`buildings/orient/airship_platform/ornaments`): stools and plates hovered 0.156 m above the ground, because the vanilla models are made for the raised airport deck.
  - The lift was baked into the rdm by an earlier terrain bake, while the props were placed for an unlifted model. Proof: the table tops of the lowered models match the dish heights exactly.
  - Setting the MODEL's `Position.y` had no effect: `ADJUST_TO_TERRAIN_HEIGHT` 1 drops transform Y.
  - Fixed by baking the offset into the 35 lod meshes: `.misc_data/tools/terrain_bake/bake.js --only airship_platform/ornaments --apply` (error at most 0.3 mm). Confirmed in game.

A list of buildings that lacked units is in `.misc_data/orient_buildings_missing_units.xlsx`.
