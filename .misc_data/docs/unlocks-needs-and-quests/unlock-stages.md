# Unlock stages of the Orient

Which trigger fires when, how the stages map to vanilla, and why monuments, ornaments and plants sit where they do.

`.misc_data/unlocks.md` lists the full content of each stage, but it is a snapshot of 2026-10-29. The triggers in
`triggers/assets_intermediate_orient_*.xml` are the truth. Known to be out of date there: the preview rules (it says entries in
subfolders are never previewed), the Palace preview at 3.0, "Mud Bricks" (now Rammed Earth), Incense (now also at 3.1), and the
content that moved into per-DLC triggers. Paths are relative to `data/config/export/main/asset/assets_includes/`.

## The ladder

Populations: Nomads 1404000010, Envoys 1404000011, Scholars 118745 (shared with vanilla).

| Stage | Trigger | Condition | Main unlocks |
|---|---|---|---|
| 1.0 | 1404000792 | session 1404000000 unlocked | Kontor I, palm lumber, desert road, Bazaar, Nomad house, Warehouse I |
| 1.1 | 1404000814 | 50 Nomads | irrigation, dates, Trade Union |
| 1.2 | 1404000815 | 100 Nomads | harbour menu 1, Quay, Depot, Harbour Office, camels |
| 1.3 | 1404000816 | 200 Nomads | pomegranate juice, rammed earth, Fire Department, harbour defences 1, Repair Crane |
| 1.4 | 1404000817 | 300 Nomads | Mosque, rugs, Envoy house, Police, ornament tab and first ornaments |
| 2.0 | 1404000818 | 1 Envoy | fast street, mosaic, Consulate, Warehouse/Kontor II, spice powder, Bedouin Camp, pearl necklaces, Town Hall |
| 2.1 | 1404000819 | 300 Envoys | harbour menu 2, piers, sabers (with silver and trading company), export tab, flotation, oil, Pocket Watches stall, hummus, roasted chickpeas, harbour defences 2 |
| 2.2 | 1404001016 | 600 Envoys | Hospital, fence; own trigger 1404007020: lighthouse foundations |
| 2.3 | 1404000820 | 1000 Envoys | Gramophones stall, spiced tea, lighthouse tower |
| 2.4 | 1404000821 | 1500 Envoys | hookahs, kaftans, Armor Pierce tower, Monster Gun, Warehouse/Kontor III, lighthouse lantern room + finished stage + beacons |
| 2.5 | 1404000822 | 2250 Envoys | Grand Mosque foundations, elmore module, city wall set |
| 2.6 | 1404000823 | 3250 Envoys | marzipan, Bath House, mosque prayer hall, shipyard and Dhow |
| 2.7 | 1404000824 | 4500 Envoys | mosque towers |
| 2.8 | 1404000825 | 6000 Envoys | finished Grand Mosque, museum, Research Outpost, Envoy level 2 house 1404004300, Baghlah |
| Sky 1.1 | 1404004027 | 1 level 2 house built | rose water |
| Sky 1.2 | 1404004028 | 15 level 2 houses | candied dates, level 3 house 1404004301 |
| Sky 2.1 | 1404004029 | 1 level 3 house | chandeliers |
| Sky 2.2 | 1404004030 | 15 level 3 houses | lokum |
| 3.0 | 1404001156 | 1 Scholar + 3250 Envoys | Scholar residence, Research Outpost, arak, obelisk |
| 3.1 | 1404001157 | 300 Scholars + 3250 Envoys | turbans, incense, Sultan's Palace |
| 3.2 | 1404001158 | 1000 Scholars + 3250 Envoys | large fountain, Scholar tab copies (juice, tea) |
| 3.3 | 1404001159 | 2000 Scholars + 3250 Envoys | Scholar tab: seafood stew, rugs; place 4 |
| 3.4 | 1404001160 | 4000 Scholars + 3250 Envoys | astrolabes, hookahs copy |
| 3.5 | 1404001161 | 7000 Scholars + 3250 Envoys | Coffee House, chandeliers |

Side triggers (extra condition besides the Envoy or Nomad count):

| Content | Preview | Unlock | Extra condition |
|---|---|---|---|
| FlaK | 1404001690 (1.2) | 1404001680 (1.3) | Empire of the Skies |
| Palm Trees copy | none | 1404004876 (2.0) | Tourist Season |
| Fertilizer module | none | 1404001681 (2.0) | Seeds of Change |
| Tractor, fuel station, fuel chain, silo | 1404001691 (2.0) | 1404001682 (2.1) | Bright Harvest |
| Airship platform | none | 1404001683 (2.2) | Empire of the Skies |
| Biscuits stall | none | 1404001260 (2.1) | High Life + 15 Investor skyscrapers level 2 (601883) |
| Ice Cream stall | 1404001692 (2.2) | 1404001270 (2.3) | 1800 Artistas + DLC |
| Typewriters stall | 1404001693, 1404001694 (2.4) | 1404001263, 1404004024 (2.5) | High Life + 1x 601886 (Investor level 4) or 1x 601890 (Engineer level 3) |
| Fans stall | 1404001695 (2.4) | 1404001264 (2.5) | 4000 Artistas + DLC |
| Incense | 1404004022 (2.4) | 1404004023 (2.5) | 4000 Artistas |
| Steam Carriages stall | 1404001696 (2.6) | 1404001267 (2.7) | 5000 Investors |
| Scooter stall | 1404001697 (2.6) | 1404001268 (2.7) | 6000 Artistas + DLC |
| Oud (New Horizons) | 1404004031 (4500 Envoys) | 1404004032 (6000 Envoys) | New Horizons |
| Noble Mushrooms lab (NH) | 1404005072 (1000 Magnates) | 1404005073 (2000 Magnates) | no Orient condition |

Notes:
- 2.4 to 2.8 used to be 1400 / 1900 / 2400 / 3000 / 3600 Envoys; the Scholar stages needed 3600. Older texts may still say so.
- Scholar stages need only 3250 Envoys, so they can fire at 2.6, before 2.7, 2.8 and the skyscraper stages. Research Outpost and
  chandeliers therefore have two real routes.
- Production sometimes unlocks earlier than its need on purpose. Sabers: pool at 300 Envoys, need at 600, because the pool carries
  silver, trading company and export dock. Spice Powder: pool at 1, need at 600, because the 300-Envoy export goods use it.
- Bedouin Tent goods (hummus, roasted chickpeas, spiced tea) unlock directly at 2.1 / 2.3. They used to depend on population in other regions.
- The Armor Pierce tower 1404004113 is not in the defence pool 1404004121. Trigger 2.4 and the creative trigger unlock it directly.
- The Astrolabes pool also contains the manufacturer base 1404000321. The Lokum and Coffee House pools contain the Rose Water pool 1404000786.
- **Changing a threshold** also means changing: the matching population quest (`quests-and-pilgrimages.md`), needs with the same count,
  the export needs' Envoy count, `gen_reset.js` if a trigger is added, loading hints, and `.misc_data/needs.md`.

## Where the thresholds come from

- Nomads 50/100/200/300 = Jornaleros. Envoys 1/300/600/1000/1500 = Obreros. The later Envoy steps are 2250 / 3250 / 4500 / 6000.
- The Envoy level 2 house copies High Life: shown one stage early, floor goods at 1 and 15 built houses of that level.
- **Convention:** buildings that are not production chains, needs or public services unlock at the same stage as their New World
  counterpart. `.misc_data/unlocks.md` ("Vanilla order") has the comparison table. Still open, because there is no one-to-one
  counterpart: oil at 2.1 (New World 2.2, counted as production here) and the Desert Treasures museum set at 2.8 (New World 2.4).

## Monuments and haciendas

They follow vanilla's pattern (`vanilla-unlocks-and-menus.md`): one monument stage per population step, each shown one step earlier.

- Bedouin Camp 2.0. Research Outpost 2.8 or 3.0.
- Lighthouse: foundations 1404004800 at 2.2 (trigger 1404007020), tower 1404007000 at 2.3, lantern room 1404007001 + finished
  1404007002 + beacon pool 1404007046 at 2.4.
- Grand Mosque 1404000323-327: 2.5 to 2.8, each next stage shown one step early.
- Sultan's Palace 3.1, without a preview (`build-menus.md`).
- The lantern room and the mosque towers 1404000325 consume Hookahs 1404000250, not Chandeliers 1404000241. Chandeliers come only with
  Sky 2.1 or 3.5 and blocked both monuments. The stage 3 lighthouse text may still mention a "great chandelier" (flavour only).

## Ornaments

Convention: spread ornaments over the stages, one to four per stage, instead of unlocking all at once. Walls come before the fence,
vegetation at 1 Envoy, small ruins with the Nomads.

| Stage | Ornaments |
|---|---|
| 1.4 | tent, silo, storage tower, small ruins, small wall |
| 2.0 | large wall, wall junction (it only joins small and large walls), Oriental Palm, the plant copies |
| 2.1 | small canopy, place 1 |
| 2.2 | fence; airship ornaments |
| 2.3 | large canopy, large ruins, watchtower |
| 2.4 | statue, place 2 |
| 2.5 | city wall, gate, wall tower |
| 2.6 | jugglers' camp, harbour tower, place 3 |
| 2.7 | prayer ground, small fountain |
| 3.0 / 3.2 / 3.3 | obelisk / large fountain / place 4 |

## Vanilla plants cannot be gated by Orient triggers

- Palm Trees 133886 and the park palms, bush and grass are unlocked by the New World at 300 Jornaleros (pools 134882, 130195), always
  before the Orient opens. Categories are visible from the start, so the originals were placeable from Orient 1.0.
- The Park group therefore lists full copies: Palm Trees 1404004870 (Tree template), palm 1404004871, small palm 1404004872, bush
  1404004873, grass 1404004874 (`buildings/ornaments/assets_orient_park_plants.xml`). Only GUID, name, a TextOverride to the original and Mod3 differ.
- Palm Trees is Tourist Season content (DLC 410084), so its copy has its own DLC-gated triggers 1404004876 and 1404004877.
- The copy was greyed out with an empty build warning until the Orient FirTrees slot in `assets_region.xml` named 1404004870 (untested in game after the
  fix). The Lumberjack slot still plants vanilla 133886. Why: `vanilla-unlocks-and-menus.md`.
- The originals keep their Mod3 in `assets_associated_regions.xml`, so plants already placed in old saves are unaffected.

## Checking unlocks

When validating a full copy of the repo with the mod loader's test tool, use a short target path: long temp paths exceed Windows' MAX_PATH.

A checker that proved useful, if you want to rebuild it: load the merged assets, simulate every mod trigger for a given game state (population counts,
houses built), expand pools, and for each need test that its whole Orient production chain is unlocked. Run it in normal and creative mode. It flags
candied dates, lokum, arak, astrolabes and Magnates oud, because those needs rely on the locked product to stay hidden (`orient-needs.md`).
