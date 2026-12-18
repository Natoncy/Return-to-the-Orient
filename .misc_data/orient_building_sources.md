# Orient buildings and where their models come from

Generated 2026-12-18 from the Mod3 (Orient) assets in `data/config/export/main/asset/assets_includes` (291 assets).
How each source was found:
- The meshes and textures of every asset's cfg were traced back to their source.
- Mirrored or recoloured copies were matched by identical rdm size.
- Project notes filled the gaps.

Columns:
- **Source** is the original building.
- **How** describes what the mod did with it:
  - *conversion* = 1404 model converted as is,
  - *reskin* = new textures,
  - *mirror* = mirrored model,
  - *copy* = unchanged copy with Orient settings,
  - *kitbash* = assembled from parts.

**IAAM / SBM** are Anno 1404 mod asset packs (1404-format models from community mods). They live under
`buildings/orient/sbm`, `…/lighthouse/iaam`, `…/citywall/iaam` and similar folders.

## Residences and city

| Building | GUID | Source | Game | How |
|---|---|---|---|---|
| Nomad residence (tier 1) | — | Nomad house (`residence/south/nomad_house`) | 1404 | conversion |
| Envoy residence (tier 2) | — | Envoy house (`residence/south/ambassador`) | 1404 | conversion |
| Envoy residence levels 2/3 | — | Envoy house + added storeys (`s_ambassador_house01_tall/_tall2`) | 1404 | conversion, extended |
| Scholar residence (Orient) | 1404001113 | Scholar residence `residence_tier06_01/02` | 1800 | reskin (cream plaster) |
| Bedouin tent residence | — | Tent (`residence/south/tent01`) | 1404 | conversion |
| Bedouin Camp (hacienda) | — | Small oriental military camp | 1404 | conversion |
| Sultan's Palace (hacienda) + wings, gate, corner tower, bridge | 1404004211–4217 | Ambassador house 03 + caravanserai + ruin pillars (IAAM) | 1404 (IAAM) | kitbash |
| Kontor I–III (+ imperial) | 1404000218, 1108, 1109, 0862–0864 | Oriental market building (`public/south/oriental_market_building`) on the 1800 kontor ground | 1404 | conversion |
| Kontor ghost | 1404000219 | own deck mesh | mod | own |
| Warehouse I–III | — | Oriental market building | 1404 | conversion |
| Town Hall | — | Academy of Wisdom (`native/south/academy_of_wisdom`) | 1404 | conversion |
| Guild House | — | Caravanserai (`native/south/caravanserai`) | 1404 | conversion |
| Consulate | — | Sultan's residence (`native/south/sultan_residence`) | 1404 | conversion |
| Research Outpost | — | Orient harbour (`native/south/orient_harbour`) | 1404 | conversion (shifted) |
| Police | — | Oriental fort (`military/south/oriental_fort`) | 1404 | conversion |
| Fire Department | 1404000376 | `s_emergency_station` (not in the 1404 data; own model in 1404 style) | mod | own |
| Hospital | — | Assassins' fortress (`native/south/assassins_fortress`) | 1404 | conversion |

## Public services and monuments

| Building | Source | Game | How |
|---|---|---|---|
| Bazaar (market) | Bazaar (`public/south/bazaar`) | 1404 | conversion |
| Mosque | Mosque (`public/south/mosque`) | 1404 | conversion |
| Bath House | Bath house (`public/south/bath_house`) + Noria-style outlet basin | 1404 | conversion |
| Coffee House (+ 6 coffee variants) | Roast house (`factory/south/roast_house`) | 1404 | conversion |
| Grand Mosque (stages 0–3) | Sultan's mosque (`public/south/sultan_mosque`); stages = its construction states with goods props | 1404 | conversion |
| Oriental Lighthouse (stages 0–3) | Lighthouse (`iaam/orient/005kustengebaude/leuchtturm`) + footbridge parts | 1404 (IAAM) | conversion |

## Market stalls (Mall template)

| Stall | Source | Game |
|---|---|---|
| Blank stall | Vanilla mall props (small fountain, city prop system) | 1800 |
| Pocket Watches | South market stand 01 | 1404 |
| Typewriters | South market stand 02 | 1404 |
| Gramophones, Scooter | North market place 01 | 1404 |
| Biscuits | North market stand 01 | 1404 |
| Fans | North market stand 02 | 1404 |
| Steam Carriages | North market stands 01/02 (props) | 1404 |
| Ice Cream | Venetian market stand | 1404 (IAAM) |

## Farms and modules

| Building | Source | Game | How |
|---|---|---|---|
| Date Plantation | Date grove | 1404 | conversion |
| Almond Plantation | Almond grove | 1404 | conversion |
| Silk Plantation | Silk plantation | 1404 | conversion |
| Rose Nursery | Rose nursery | 1404 | conversion |
| Pomegranate Farm | Coffee plantation | 1404 | conversion |
| Palm Lumberjack | Sugarcane plantation | 1404 | reskin (logs) |
| Pistachio Farm | Coffee plantation | 1404 | mirror + reskin |
| Chickpea Farm | Coffee plantation | 1404 | mirror + reskin (yellow) |
| Olive Plantation | Date grove | 1404 | reskin (green roof) |
| Aniseed Farm | Date grove | 1404 | copy |
| Rammed Earth Works (+ AI twin) | Silk plantation | 1404 | copy |
| Rammed earth sand pit (module) | own pool mesh | mod | own |
| Camel Farm | Goat farm | 1404 | conversion |
| Palm leaves module | South forester (`iaam/orient/003farmen_plantagen/forsthaus`) | 1404 (IAAM) | conversion |
| Honey module | vanilla props (Enbesa beehives, palms, barrels) | 1800 | kitbash |
| Fertilizer module | Silo (Grain) | 1800 | reskin |
| Camel farm feed silo | Enbesa silo (`agriculture_silo_colony02_01`) | 1800 | reskin |
| Tractor module | Tractor module 03 | 1800 | reskin |
| Fields (date, almond, silk, rose, pomegranate, pistachio, olive, chickpea, aniseed, camel) | own field layouts from 1800 plant/decal props | mod | own |

## Production

| Building | Source | Game | How |
|---|---|---|---|
| Mosaic Workshop | Mosaic workshop | 1404 | conversion |
| Confectioner's Workshop | Confectioner | 1404 | conversion |
| Spice Mill | Spice farm (north) | 1404 | conversion |
| Carpet Workshop | Carpet workshop | 1404 | conversion |
| Perfumery | Perfumery | 1404 | conversion |
| Kaftan Tailor | Indigo farm | 1404 | reskin (white troughs) |
| Turban Weaver | Indigo farm | 1404 | mirror + reskin (blue-green) |
| Pearl Necklace Workshop | Goldsmith | 1404 | conversion |
| Tea Brewery | Sugarcane plantation | 1404 | mirror + reskin |
| Lokum Baker | Confectioner | 1404 | mirror + reskin |
| Cold Press | Spice farm (north) | 1404 | copy/reskin |
| Fruit Manufactory | Bakery (`iaam/orient/004handwerk/baecker`) | 1404 (IAAM) | conversion |
| Hummus Kitchen | Bakery (IAAM), dome variant | 1404 (IAAM) | conversion |
| Incense Workshop | Toolmaker's workshop (`iaam/.../schmied`) | 1404 (IAAM) | conversion |
| Infestation Cellar | Carpenter (`iaam/.../zimmermann`, fire-station body) | 1404 (IAAM) | conversion |
| Oudh Distillery | Manor house (`iaam/.../herrenhaus`) | 1404 (IAAM) | conversion |
| Arak Distillery | Gold smelter + pearl fisher's hut (SBM `gvdb/orient/goldschmelze`) | 1404 (SBM) | kitbash, mirrored |
| Manufacturer base, Chandeliers, Hookahs, Astrolabes | Copper smelter (`iaam/.../kupferschmelze`) | 1404 (IAAM) | conversion, recolours |
| Smith base, Ceremonial Sabers, Alembics | Ore smelter + caravanserai parts (`iaam/.../erzschmelze`) | 1404 (IAAM) | kitbash, recolours |
| Pistachio / Chickpea / Coffee Roaster | Potter (`iaam/.../toepfer`), dome variants | 1404 (IAAM) | conversion |
| River Noria | Noria (`public/south/noria`) | 1404 | conversion |
| Pearl Diver | New World pearl farm (`coastal_colony01_01`) | 1800 | copy/reskin |
| Clay Pit | Clay Pit (`factory_11`) | 1800 | reskin |
| Silver Ore Mine | Cement mine (`mining_06`) | 1800 | reskin |
| Agate Collector (+ AI twin) | Enbesa Clay Harvester (river slot) | 1800 | reskin |
| Oil Heavy Industry | New World oil refinery (`heavy_colony01_01`) | 1800 | reskin |
| Oil Pump | Oil drill module (`heavy_10_module_drill`) | 1800 | reskin |
| Silver Smelter | Steelworks / silver smelter (`heavy_02`) | 1800 | reskin |
| Copper Smelter | Steelworks (`heavy_02`) | 1800 | recolour |
| Acid Plant | Hacienda fertilizer machine (Ammonia factory) | 1800 | reskin |
| Elmore Mixer | Oil power plant (`electricity_01`) | 1800 | makeover (tank side mirrored) |
| Elmore module | own tank meshes | mod | own |
| Fuel Station | Fuel station | 1800 | reskin |

## Harbour and military

| Building | Source | Game | How |
|---|---|---|---|
| Harbour Office | Oriental shipyard + sugar mill parts | 1404 | kitbash |
| Depot | Orient harbour building (props) on a vanilla ground plane | 1404 | conversion |
| Pier / Advanced Pier | Enbesa pier (`harbor_colony03_08`) | 1800 | copy |
| Repair Crane | Africa repair crane (`harbor_07_colony02`) | 1800 | copy |
| Oil Harbour I–IV | Africa oil harbour (`harbor_14_colony_02`) | 1800 | copy (own mesh copies) |
| Oil Storage | Africa oil storage (`harbor_15_colony_02`) | 1800 | copy |
| Puckle Gun / FlaK tower | Africa harbour tower (`harbor_04`, flak platform) | 1800 | reskin |
| Cannon / Fire / Armor Pierce tower | Africa harbour tower (`harbor_05`) | 1800 | reskin |
| Monster Gun tower | `harbor_06` | 1800 | reskin |
| Oriental Shipyard | 1404 oriental shipyard (main building) + New World shipyard reskin | 1404 + 1800 | kitbash |
| Trading company main building / warehouse | Drakkam trading company models + vanilla props | 3rd-party | copy |
| Import docks (Ebony, Honey) | Africa repair crane + harbour crane | 1800 | kitbash |
| Export docks (6) | Drakkam trading company packaging dock (`tc_packaging_straight`) | 3rd-party | copy |
| Airship platform, commuter station, item transfer module | New World (colony01) airship platform + modules | 1800 | copy |
| Airport ornaments (benches, café, tables, clock, gate, sign, flagpole) | New World DLC11 airport ornaments | 1800 | copy |

## Streets, slots, others

| Building | Source | Game |
|---|---|---|
| Simple Street / Fast Street | vanilla dirt road 1000178 / fast street 119029 (Orient skins) | 1800 |
| Dirt / Stone street bridge | Africa dirt bridge / stone bridge | 1800 |
| Oil field slot, silver deposit, river slot + work area | vanilla slots / Orient mining blockers | 1800 / mod |

## Ornaments

**From Anno 1404:**
- Palm (decoration objects), Fountain 01, Statue 01, Jugglers' Camp, Tent 01/02.
- Silo (north crop farm), Storage Tower (north mill), Watchtower (corsair harbour building 03).
- Creative-mode copies of the Grand Mosque and the Bedouin Camp.
- Ruins (small dome, large wall), Fountain 02 (well + pool) and the Obelisk are IAAM/SBM parts.

**From the IAAM pack:**
- City Wall, City Gate and Wall Tower (`iaam/orient/007militar/mauer`).
- Harbour Tower (`005kustengebaude/hafenturm`).
- Creative Lighthouse.

**Own models in 1404 style:**
- Fence 01, Stone Wall (+ large, junction).
- Street canopies (small, large).
- Places 01–04 and the Prayer Ground (`gebetsplatz` decal from SBM).
- The Sultan's Palace creative pieces.

**Copies of vanilla 1800 ornaments** (Orient region, same models), about 70 in all:
- Bright Harvest, Hacienda, Beach, Docklands, Palace and Park creative ornaments.
- Museum ornaments (abacus, prophet stone, palm leaf) on the vanilla museum module bases.
