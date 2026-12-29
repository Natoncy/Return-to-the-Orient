# Oriental Smith, Oriental Workshop and pearl necklaces

The 2026-10-22 split of the old multi-recipe workshop into three buildings: recipes, models, unlocks. Untested in game when written.
Prefixes: `A/` = `data/config/export/main/asset/assets_includes/`, `H/` = `data/graphics/buildings/orient/sbm/iaam/orient/004handwerk/`.
All building files are in `A/buildings/production/manufacturer/`.

| Building | Assets | Recipe list | Model now |
|---|---|---|---|
| Oriental Smith | base 1404008000 (`assets_smith_orient_00_base.xml`) | 1404008001 (`A/recipe_lists/assets_orient_smith.xml`) | `H/erzschmelze/s_ore_smelter.cfg` |
| - sabers | 1404000312, recipe 1404000314 | same | `s_ore_smelter_blue.cfg` |
| - alembics | 1404005113, recipe 1404005117 | same | `s_ore_smelter_mirror.cfg` |
| Oriental Workshop | base 1404000321; chandeliers 1404000315, hookahs 1404000316, astrolabes 1404005130 | 1404000313 | `H/kupferschmelze/s_copper_smelter.cfg` for all |
| Pearl Necklace Workshop | 1404000161, plain `FactoryBuilding7` | none | `data/graphics/buildings/orient/goldsmith/s_goldsmith_ceremonial_sabers.cfg` |

- Sabers and alembics keep their old file names (`assets_manufacturer_orient_01_...`, `_05_...`) although they belong to the Smith. Their skin name is 1404008000.
- At the split both Smith recipes shared the plain model. The blue and mirrored versions came later.
- Unlock: the Smith base is shown at 2.0 and unlocked by the sabers pool 1404000765 (where it replaced 1404000321) and the arak pool 1404005114. The workshop base unlocks with the chandeliers pool 1404000766.
- To turn a multifactory recipe into a regular factory: change the template (also the `TemplateName` inside `Cost`), drop `RecipeBuilding`, `GUIType`, `InfoDescription` 132783 and `BuildingCategoryName` 132773 (the vanilla "Multifactory" texts), and set the skin name to the
  building itself. The old pearl recipe 1404000319 is deleted (file, include, pool entry); its text entries were left behind unused.
- A new multifactory base must add **itself** to the item targets (6000018, 193856, 368) and to `BoostableFactories` in 25000087. The workshop base once added a non-existent 1404000317 there; the current file adds 1404000321.
- The goldsmith product cfgs other than the sabers one were unused after the split and are no longer in the repo.
