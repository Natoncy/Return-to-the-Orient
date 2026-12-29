# Monument construction drawings and recipe book art

Formats and generators for the two kinds of drawn UI art. The formats hold for any mod; the generators and paths belong to Return to the Orient.
Both ship as PNG only there ([texture-formats-and-lods.md](texture-formats-and-lods.md)).

## Monument construction window: format

- Images of `Monument/BackgroundImage` are **972x544 RGBA** (vanilla folder `data/ui/2kimages/main/assets16/monument_construction/`, `_0.dds` 706260 bytes).
- `Blueprint` `_00`: faint whitish drawing of the finished monument, the same for all phases.
- Phase k uses `PhasePlanned` `_0k` and `PhaseFinished` `_0k_coloured`. Both show the model that phase **builds** (its UpgradeTarget). Planned = monochrome ink with already-built parts coloured; coloured = watercolour.
- All images of a monument share one scale and position, so they overlay.
- `ProgressbarHeight` is not tied to the drawing height (tower 70/400; 3-phase monuments use 50/65/70).

## Monument generator

`.misc_data/tools/monument_blueprint` (README): `node make.js <lighthouse|grand_mosque> --install` writes PNGs into the mod's `data/ui/2kimages/main/assets16/monument_construction/` (lighthouse in `orient_lighthouse/`). Not seen in game.
- Another monument = a new entry in `MONUMENTS`. It uses the scene loader of `ornament_icons`.
- View: pure elevation. Lighthouse from the arcade side (model -z), Grand Mosque from the long side (azimuth 270, courtyard left). Ink comes from depth, crease, material and texture edges.
- The Grand Mosque drawings replaced photo-style yellow renders under the same file names.
- Rerun after changing a stage model. For the lighthouse `_01` shows stage 2, `_02` stage 3, `_00` and `_03` the finished tower.

## Recipe book: format

- `RecipeImage` and `RecipeListMoodImage` are **420x400**, RGB constant (58,36,29); the drawing is only in the alpha. There is no white: what looks white is transparent.
- Recipe icons are 128x128 painted objects with a thin dark outline.
- If you build DDS: annotex gives a `_0.dds` of the vanilla size (225124); `_1` is 57124 against vanilla's 57332, which is harmless.

### Placing ingredient circles

`RecipeIngredientUIData` holds one Item per FactoryInput, in input order. Measured from in-game screenshots:
- The drawing is displayed at **0.867** of its pixel size.
- The ring centre sits at image top-left + **(PosX - 13, PosY + 40)**, in screen units at 1:1 (not scaled with the image).
- Ring and arrow are one sprite: `recipebook/circle_pointer/recipebook_arrow_01..17`, white and tinted in game, 2-3 variants per direction.
- SouthEast uses #8; its tip is +52/+62 from the ring centre (matched within 3 px). West measured about -82/+17. Other directions are not confirmed.
- So `Pos = tip_img * 0.867 - tipOffset + (13, -40)`.
- A tip that lands inside dark ink makes the arrow invisible.

## Recipe generator

- `.misc_data/tools/recipe_art` (README) draws the coffee house set (6 recipes plus mood emblem) procedurally in a browser canvas: an engraving engine for surfaces of revolution plus objects such as cezve, dallah, finjan, fincan,
  glass, jug, gulabdan, honey pot, dates, cardamom, rose and beans. Renders are seeded and reproducible.
- Start `server.js` (port 8765) and open the page as the README describes. Output: `data/ui/2kimages/main/assets/recipebook/orient_coffee_house/`.
- `ui_preview.js` mocks a recipe page up, with the arrows.
- Other recipe images (`data/graphics/icons/products/*_recipe_mood.png`) are not made by this tool.
