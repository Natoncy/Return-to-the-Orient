# Need balance audit

Compares every need of every population (vanilla and Orient) per 1,000 residents: consumption,
income, and the upkeep, workforce and construction cost of the whole production chain behind it.

```
bash .misc_data/tools/mod_audit/out/chain.sh     # merged assets (vanilla + mod) -> mod_audit/out/xt/S3.xml
bash .misc_data/tools/need_balance/run.sh        # -> need_balance/out/*.txt
```

| File | What it does |
|---|---|
| `dump.js` | one pass over the merged assets: population levels, residences, producers, services -> `out/data.json` |
| `model.js` | chain model (producer choice, upkeep, workforce, costs); optional what-if file |
| `totals.js` | per-tier totals, `node totals.js out/data.json [proposal.json]` |
| `chains.js` | per-need table with the chain, `node chains.js out/data.json [Pops,comma] [proposal.json]` |
| `changes.js` | "current -> new" list for a proposal file, current values read from the data |
| `stalls.js` | Mall-template buildings (market stalls, coffee house) with inputs, upkeep, radius |
| `proposal_A.json`, `proposal_AB.json` | the suggested values of 2026-12-10 (A = values, B = workforce switch) |
| `apply_A.js` | writes package A to the source files: `node apply_A.js <mod root>` is a dry run, `--write` applies |

Package A was applied on 2026-12-10 (54 values in 13 files). Package B was not.

## Formulas (checked against the Anno 1800 wiki, 2026-12-10)

- **Consumption** per resident and minute = `Amount * 60 / ResidentMax` of the population's default residence.
  `Amount` is tons per second for one full default house. Check: 1 fishery (2 t/min) feeds 800 farmers
  and 800 workers; 1 coffee roaster feeds 1,700 engineers or 1,062.5 investors.
- **Income** per resident and minute = `MoneyValue / 100` on the low income setting (x1.125 medium, x1.25 high).
  Check: fish pays +1 per farmer house and +2 per worker house; steam carriages pay +150 per investor house.
- The model reproduces the wiki's "Profitability of Consumer Goods" ratios for the Old World
  (fish 2.0, work clothes 2.79, sausages 1.67 / 2.5, canned food 0.88 / 1.18, cigars 4.05, chocolate 12.5).
- Lifestyle (bonus) needs are listed per 100 houses. Their extra residents neither consume nor pay.

## Limits

- Chains use base productivity: no electricity, items, trade unions or tractors.
- Each product takes one producer: same region as the consumer first, then the lowest GUID.
  Test, AI-only, scenario, hacienda and "Fake" buildings are skipped (`BAD` in `model.js`).
- Imports through the trading company docks (ebony, honey) and module outputs (bee garden) are not costed.
- New Horizons-only content (Oud) is not in the merged assets, because the mod loader conditions cannot be evaluated.
- Public services and market stalls have no per-resident consumption, so they are not in the totals.
