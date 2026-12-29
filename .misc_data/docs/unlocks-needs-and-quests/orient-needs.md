# The Orient's needs

How the Nomad, Envoy, Bedouin, palace and Scholar needs and the export goods are set up, and what to change together. General mechanics and design rules: `needs-rules-and-mechanics.md`.
The readable list with all chains and counts is `.misc_data/needs.md`.

Files below `data/config/export/main/asset/assets_includes/`: `population_levels/assets_nomads.xml`, `assets_envoys.xml`, `assets_scholars.xml`, and `assets_needs.xml` (Orient goods for other regions).
Needs that involve New Horizons or other mods are in `Natoncy_orient_after_other_mods/data/config/export/main/asset/assets.xml`.

All of this is untested in game unless stated otherwise.

## Envoys

Extra conventions:
- At most 12 basic needs, the 4 inherited from the Nomads included. Envoys keep all Nomad needs.
- Oud is always the last luxury need (New Horizons only).
- Chains get more complex. Spread product types, goods and services, basic and happiness, and shared raw materials (no two foods back to back).
- Market stalls come in pairs, never at the first stage, all before the skyscraper goods, in the order Pocket Watches + Biscuits, Ice Cream + Gramophones, Typewriters + Fans, Steam Carriages + Scooter.
- In the list the Orient luxury needs come first, the market stalls last.

Stages: 1 / 300 / 600 / 1000 / 1500 / 2250 / 3250 / 4500 / 6000 Envoys (triggers 2.0 to 2.8). Own needs alternate with market-stall stages. A need is full at the next stage.

- **Basic (12):** 4 Nomad needs, Consulate 1, Sabers 600, Kaftans 1500, Marzipan 3250; floor 1 (house 1404004300): Rose Water, Candied Dates; floor 2 (1404004301): Chandeliers, Lokum.
  The four floor goods have SupplyWeight 1 and unlock by built skyscrapers.
- **Luxury:** camels and rugs (inherited), Pearl Necklaces 1, Spice Powder 600, Hookahs 1500, Bath House 3250, Oud 6000 (full at 8000, NH ModOp), stalls at 300 / 1000 / 2250 / 4500.
- **Extra stall conditions:** Pocket Watches 1000 Engineers; Ice Cream 1800 Artistas; Gramophones 3000 Investors; Fans 4000 Artistas; Steam Carriages 5000 Investors; Scooter 6000 Artistas. Biscuits and Typewriters depend on High Life skyscrapers, which an
  AGU cannot check, so they have no AGU and rely on the locked product. If players without High Life see them, that assumption is wrong.
- The regular Envoy residences are listed as 3 `RequiredBuildings` (1404000017, 1404004300, 1404004301) on the needs the palace replaces. Vanilla never uses more than 1.
- **Palace Envoys** (1404004212, the palace's residence module): palace radius 1404004247 for the Bazaar, Incense for Sabers, Turbans for Kaftans, Coffee House for the Bath House. The Consulate is shared.
- Hummus, astrolabes (except as Lifestyle), roasted chickpeas, spiced tea and arak are not Envoy needs.

`.misc_data/todo.txt` has a backlog idea to reorder the Envoy needs. Check it before a larger change.

## Bedouin Tent (1404008101)

Replaces four Nomad needs: camp radius 1404008102 for the Bazaar, hummus for dates, spiced tea for pomegranate juice, roasted chickpeas for rugs. The goods unlock at 300 / 1000 / 300 Envoys.

## Lifestyle needs

- Nomads use the Jornaleros' values slot by slot. Spice Powder 1500301148 takes the Felt slot: 600 Envoys, Amount 0.0002, 1 resident / 14 gold.
- Envoys use the Obreros' values. Astrolabes 1404005131 take the Typewriter slot: 4000 Scholars, Amount 0.0005, 5 / 35. The 118745 count includes Old World Scholars, so the locked product must hide the need until stage 3.4.
- Popup groups: Spice Powder is in 2289 Food and Drink, Astrolabes in 4275 Research (end of the Nomad and Envoy files).
- The Envoys' Lifestyle needs have no ResearchValue (it was once copied from the Scholars). The market-stall needs do carry ResearchValue 4 or 8.
- **No mail in the Orient**, by decision. Mail and reports are for vanilla residences only.
- The other goods keep their Old World and Enbesa AGUs, which are always met once the region is open.

## Scholars

Orient Scholars (residence 1404001113) share population level **118745** with vanilla, so a replaced need has two halves:

1. `population_levels/assets_scholars.xml` adds the Orient good next to the vanilla one with `RequiredBuildings` 1404001113, copying vanilla's amounts and thresholds.
2. `Natoncy_orient_after_other_mods` adds `RequiredBuildings` 114445 (vanilla residence) to every 118745 input that is **not** on its `Product!=` list. The list holds the Orient replacements plus the needs both residences share.

For a new replacement: add its product to that list, take the vanilla need it replaces off it, and mirror it in the items file (below).

| Vanilla | Orient |
|---|---|
| University 1010353 | Research Outpost 1404001116 |
| Canned food 1010217 | Hummus |
| Tailored suits 114430 | Kaftans |
| Electricity 1010354 | Spiced tea |
| Telephones 114431 | Astrolabes |
| Radio Tower 114425 | Coffee House |
| Rum 1010257 | Arak |
| Bowler hats 120037 | Turbans |
| Hibiscus tea 114390 | Pomegranate juice |
| Clay pipes 114414 | Hookahs |
| Gramophones 1010248 | Chandeliers (+ 3000 Investors) |

- Shared, not replaced: seafood stew, leather boots, tapestries (= rugs 114404, the same product), and the Lifestyle goods saltpetre, film reel, fans, scooter.
- Pearl necklaces are no Scholar need; Envoys get them at 1. The Research Outpost's decree 5 discounts rugs instead.
- The Scholar triggers 3.0-3.5 unlock the export and Bedouin goods directly, so Scholars do not depend on other worlds' population. Every stage needs 3250 Envoys.
- **Items:** Scholar-only vanilla items (Kaldi, Dean, Telephone installer, Landline Repeater and others) target 114445 directly; Actor and Bernays use pool 190041. Before the fix only pool 190762 had the Orient residence, so those items did nothing for it.
  `items/assets_vanilla_scholar_items.xml` adds the Orient residence as target and copies each effect on a replaced good to the Orient good with the same values. Pool 190041 is handled in the residence file. The after_other_mods submod does the same by wildcard for
  other mods' items and pools that target 114445.

## Export goods (needs of other populations)

Values are in `orient-need-balance.md`.

- An export need unlocks at the good's **own Orient unlock** + the consumer's count. The AGU holds the Envoy count of that Orient stage: skyscraper stages 6000, Scholar stages 3250.
- The Orient pool is the only production unlock. Exception: Incense also has triggers 1404004022 / 4023 (1500 / 2250 Envoys + 4000 Artistas) besides its unlock with the palace at 3.0 / 3.1.
- **When a good's Orient stage moves, change its AGU** in `assets_needs.xml` (oud: after_other_mods) with it.
- Candied dates, lokum, arak, astrolabes and Magnates oud rely on the locked product to hide the need until the 15 houses or the Scholars exist.
- The region unlock (1500 Obreros, 1000 Elders) already covers the Obrero and Elder counts of 1000. Whether the Obrero number should be 1800 was once questioned; the file has 1500.
- Spiced tea, candied dates and incense need DLC inputs (herbs, New World tree-planter goods). Without the DLC the need shows but cannot be met. The mod itself requires Land of Lions and New World Rising.
