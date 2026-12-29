# Balance of the Orient's needs

Current values, what was changed and why, and the balance tool. Formulas and vanilla yardsticks: `need-balance-formulas.md`.

## Package A (applied 2026-12-10, untested in game)

54 values in 13 files:
- **Cycle times:** Smith base + sabers, Workshop base + chandeliers + hookahs, pearl workshop, confectioner, perfumery 120 to 60 s; kaftan tailor 90 to 60; carpet workshop 90 to 30; silver ore mine 90 to 60. Confectioner 1404000162 cost 120,000 to 12,000 gold.
- **Nomads:** rugs 25 money / happiness 12, camels happiness 8; tent chickpeas happiness 12; tent hummus and spiced tea 25 money at half the Amount.
- **Envoy MoneyValue:** sabers and incense 45, kaftans and turbans 35, marzipan 30, rose water 35, candied dates 25, chandeliers 50, lokum 100, pearls 30, hookahs 40, rugs 25, consulate / bath house / coffee house 10, Oud 40 (not modelled). Before, every need paid 12.
- **Inherited Amounts** at 2x the Nomad value: dates 0.000625, camels 0.0006, rugs 0.0004.
- **Envoy happiness:** camels 4, rugs 6, pearls / spice / hookahs / bath house (palace: coffee house) 2 each, Oud 2, each stall 1. Before, every Envoy luxury had 8.

Per 1,000 residents:

| | Before | After A |
|---|---|---|
| Envoys income / upkeep | 0.25-0.27 (1,380-1,860 vs 5,075-7,348) | 1.00 (2,850-4,950 income) |
| Envoys workforce need | 2,734-3,597, 93 % Nomads (about 5 Nomad houses per Envoy house) | 1,677-2,350 (about 3) |
| Envoys happiness | 48 from goods + 64 from 8 stalls | 18 + 8 stalls |
| Nomads (house) ratio | 0.88 (rugs: 654 upkeep for 120 income) | 1.64, happiness 20 |
| Bedouin tents ratio | 0.22 | 0.55, happiness 20 |

**Package B, not applied** (`proposal_AB.json`; the decision was A only): Smith and Workshop (all recipes) and pearl workshop on Envoy workforce, consulate workforce 1,000 to 100.
Dropped from an earlier list: arak distillery speed, export need cuts, spice powder money, consulate upkeep cut.

## Bedouin quarters against Nomad houses (changed 2026-12-29, untested in game)

Goal: difficult chains in exchange for more inhabitants, workforce and income on less land. Only the entries limited to the
quarters 1404008101 changed, so exports, Scholars and Nomad houses are untouched. Values: `../orient-buildings/bedouin-camp.md`.

Per 1,000 residents with all needs met:

| | Nomad house | Quarters before | Quarters now |
|---|---|---|---|
| Residents per 3x3 building | 10 | 20 | 30 |
| Housing + Orient farm and factory tiles | 900 + 890 | 450 + 403 | 300 + 310 |
| Income / upkeep (net) | 730 / 446 (+284) | 980 / 1,769 (-789) | 1,490 / 989 (+501) |
| Nomads left after staffing the chains | 736 | 697 | 754 |
| Envoy workforce | 0 | 214 | 107 |

- The Hummus Kitchen's 900 upkeep is set by the export to Artisans. Do not lower it for the quarters; use their own Amount and MoneyValue.
- Vanilla's Hacienda quarters hold 20 (Jornaleros) and 30 (Obreros) on 4x4, against 10 and 20 in the 3x3 houses.
- Tiles count building footprints and field modules, without roads, services, slot and coastal buildings, or land in other regions.

## Things to know

- **The consulate 1404000204 is a post box that produces Sultan's Seals** (`PostBoxBuildingWithPublicService`, like the Arctic post office: 400 gold, 45 workforce). Its storage list is 1404000205. Its 1,000 Envoy workforce is not a typo, but until an island
  has 1,000 Envoys per consulate, every Envoy-workforce building there runs short.
- Oriental Smith (base 1404008000: sabers, alembics) and Oriental Workshop (base 1404000321: chandeliers, hookahs, astrolabes) are Multifactories. Change the base and all recipes together.
- Silver: 4.4 mines per 1,000 Envoys at the old 90 s cycle. Islands have 0-5 deposits (mine sets).
- Orient Scholars cost about the same as vanilla Scholars (5,431 vs 5,910 upkeep, 1,544 vs 1,541 workforce).
- Market stalls: 1 good per 120 s (0.5 t/min), 10 gold + 10 Nomads, radius 44/45, 12 money.
- SupplyWeight sums against ResidentMax: Nomad house 11/10, Envoy house 23/20, Bedouin quarters 30/30.
- The silk plantation's numbers are fixed by the comparison with New Horizons (`chains-and-building-costs.md`).

## Export goods

Current values (`assets_needs.xml`; oud in after_other_mods):

| Good | Consumer | Consumer count | Envoys (AGU) | Amount | Happiness | Money |
|---|---|---|---|---|---|---|
| Roasted chickpeas 1400201065 | Shepherds 114329 | 400 | 300 | 0.0003 | 6 | 25 |
| Hummus 1404005087 | Artisans 15000002 | 1500 | 300 | 0.000133 | 4 | 65 |
| Spiced tea 1400201044 | Elders 114330 | 1000 | 1000 | 0.0002 | 3 | 35 |
| Incense 1440306 | Artistas 5403 | 4000 | 2250 | 0.00003 | 6 | 90 |
| Astrolabes 1404005131 | Engineers 15000003 | 3000 | 3250 | 0.00013 | 4 | 100 |
| Arak 1404005120 | Technicians 112643 | 750 | 3250 | 0.0003 | 6 heat | 80 |
| Candied dates 1400201056 | Obreros 15000006 | 1000 | 6000 | 0.00015 | 3 | 40 |
| Lokum 1400201053 | Investors 15000004 | 4500 | 6000 | 0.000142 | 5 | 250 |
| Oud 1404005059 | Magnates 15100100 (NH) | 4000 | 6000 | 0.00004 | 5 | 450 |

- Income/upkeep ratios sit inside vanilla's spread: hummus 2.3, astrolabes 1.8, lokum 5.7, candied dates 4.3, arak 0.71, spiced tea 1.5, incense 11.8.
- **`.misc_data/excel/needs balancing.xlsx` is the reference for export needs** (column C = seconds per ton, plus Amount). When sheet and files disagree, change the files. It covers only export needs; package A touched none of its values. `Consumption.xlsx` is an outdated draft.
- When rates or counts change there, check the triggers too; that was once forgotten.
- First target: an export building (90 s, 0.667 t/min) serves about 5x what a vanilla late-luxury factory of that tier serves, which gave Amounts of 0.00002-0.00004. The sheet later replaced most of them.
- Build cost by Envoy unlock tier (planks / bricks / mosaics): 300: 7.5k gold + 14/10/8; 600-1000: 15k + 16/12/14; 1400-1900: 30k + 20/15/22; oud: 45k + 22/16/30.
- Upkeep comes from residents served times vanilla gold per served resident (`need-balance-formulas.md`). Workforce was left alone.
- Recipe siblings (roastery, manufacturer) share their build cost. Only upkeep differs per recipe.
- Rates from the sheet: astrolabes 90 s for 2 (45 s/t), incense 120 s for 2 (60 s/t).

## Tool: need_balance

`.misc_data/tools/need_balance/` compares every need of every population per 1,000 residents: consumption, income, upkeep, workforce and build cost of the whole chain. Its README explains each script.

```
bash .misc_data/tools/mod_audit/run.sh        # makes the merged assets (vanilla + mod)
bash .misc_data/tools/need_balance/run.sh     # reports in need_balance/out/ (gitignored)
```

- Several mod_audit scripts have the repo path and the extracted vanilla data as constants at the top (`R`, `VAN`). Set them to your own first.
- `model.js` accepts a what-if JSON (`proposal_A.json`, `proposal_AB.json` are examples).
- `apply_A.js <mod root>` is a dry run by default; `--write` applies. It checks every old value first and keeps CRLF. Package A is already in.
- Limits: base productivity only, one producer per product, dock imports and module outputs not costed, New Horizons content missing, services and stalls not in the totals.
