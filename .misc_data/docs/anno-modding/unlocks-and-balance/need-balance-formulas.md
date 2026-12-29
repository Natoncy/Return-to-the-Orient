# Need balance: formulas and vanilla yardsticks

How to compute consumption, income and happiness of needs in Anno 1800, and vanilla numbers to compare a new tier with. True for any mod.

## Formulas

Verified against the Anno wiki ("Profitability of Consumer Goods") and the public Anno 1800 calculator's source:

- **Consumption** per resident and minute = `Amount * 60 / ResidentMax` of the population's **default** residence. `Amount` is tons per second for one full default house. Check: 1 fishery feeds 800 farmers *and* 800 workers; 1 coffee roaster feeds
  1,700 engineers or 1,062.5 investors.
- **Income** per resident and minute = `MoneyValue / 100` at low income (x1.125 medium, x1.25 high). Check: fish +1 per farmer house, +2 per worker house; steam carriages +150 per investor house.
- Bigger residences of the same population (skyscraper levels, hacienda quarters and similar) consume in proportion to their residents.
- Inherited needs keep the same consumption per resident, so `Amount` doubles when the house size doubles.

**Trap:** `Amount * 6` per resident is only right for houses of 10. It overstates consumption, upkeep and workforce by ResidentMax/10 (Investors x5, Scholars x12, a 20-resident house x2) and understates every income/upkeep ratio by the same
factor. Comparisons inside one tier survive, across tiers they do not.

**SupplyWeights:** vanilla base needs always sum to ResidentMax, hacienda quarters too. Skyscraper levels do not (51-60 weights for 75-175 residents), so the engine must scale them. Which need "loses" when the sum is higher than ResidentMax is untested.

## Vanilla yardsticks

Per 1,000 residents, own goods chains, base productivity. Money as income / upkeep:

| Tier | Income / upkeep | Ratio | Workforce |
|---|---|---|---|
| Farmers | 820 / 258 | 3.2 | 240 |
| Jornaleros | | 7.2 | 154 |
| Shepherds | | 2.2 | 368 |
| Explorers | | 2.2 | 362 |
| Workers | 1,920 / 767 | 2.5 | 534 |
| Obreros | 2,050 / 2,373 | 0.86 | 860 |
| Elders | 2,080 / 2,332 | 0.89 | 1,127 |
| Technicians | 4,800 / 3,601 | 1.33 | 1,210 |
| Artisans | | 2.65 | |
| Engineers | | 2.16 | |
| Investors | 17,400 / 7,079 | 2.46 | 1,374 |
| Artistas | | 2.18 | |
| Scholars | upkeep 5,910 | | 1,541 |

- Tier 2 needs 0.6-1.1 lower-tier houses per own house for workforce. Its final workshops run 30-60 s cycles on its own workforce (own share about 36 %).
- **Happiness from luxuries sums to about 20 per tier** (Artistas 24, New Horizons Magnates 27, Arctic 60 heat). Inherited luxuries are halved one tier up.
- Skyscraper levels have upkeep (Engineers 600-1,200, Investors 1,900-5,900).
- Malls: 400 gold + 240 workforce, 3 goods per 120 s, radius 44/45.

## Setting up a new export need

- About 25 % of the tier's luxury happiness (4-7). MoneyValue about that of the tier's best late luxury.
- Vanilla gold per served resident, used to derive upkeep for an export factory: Shepherds 0.1, Obreros 0.15, Artistas 0.25, Elders 0.33, Artisans 0.7, Technicians 1.0, Engineers 1.4, Investors 1.9 (NH Magnates taken as Investors). Inactive upkeep = 50 %.
  These were combined with residents served = `10 * out / (cycle * Amount)`, which is the `Amount * 6` shortcut. Use the real ResidentMax for new work.

A script that computes all this from merged assets is `.misc_data/tools/need_balance/` in the Return to the Orient repo (see [orient-need-balance.md](https://github.com/Natoncy/Return-to-the-Orient/blob/develop/.misc_data/docs/unlocks-needs-and-quests/orient-need-balance.md)).
