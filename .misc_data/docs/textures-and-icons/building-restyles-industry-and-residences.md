# Restyled buildings: heavy industry, harbour, scholar residences

What was changed on each vanilla-derived building, with atlas regions and values, so a later tweak starts from facts.

All folders are under `data/graphics/buildings/orient/`. Atlas boxes are (x0,y0)-(x1,y1) in pixels of the `_0` texture; colours are Lab unless stated.
Method: [restyle-method.md](../anno-modding/textures-and-icons/restyle-method.md). Palette and rules: [orient-style.md](orient-style.md). Teal parts below are existing work; new work uses no teal.
Nothing here is confirmed in game unless it says so.

## Oil harbour: `harbor_orient_04`

Goal: less African, more Middle Eastern, walls only. `maps/harbor_14_diff`:
- Plaster from grey-pink tan to 1404 sand-cream.
- The zigzag/diamond kilim band became a teal and cream 8-pointed-star tile frieze between cream mouldings. The red-orange base became a sandstone plinth. Rust scribbles above the band were faded.
- The frieze is only painted in the diffuse; the normal map has no relief there and needed no change.
- Thatch roof, doors, windows, wood and metal are unchanged.
- `_1`-`_4` are vanilla's lower levels with only the changed pixels replaced by box halvings of the edit.

## Harbour defence towers: `harbor_defense_orient` (`tower_orient_01`, `_02`, `_flak`)

- Recoloured only on texels the tower mesh uses as walls, plus coping tops in the wall strip (UVs rasterised by face normal).
- Enbesa tan plaster (L 45-80, b about 16) -> cream: L 71+(L-60)*0.75, a 3, b 25.5.
- Charcoal courses (low chroma) -> warm sandstone: L 48+(L-20)*0.8, a 6, b 20.
- Wood (dark, mid chroma) and copper (chroma > 30) kept. The red pennant became deep green (a -> -1.5a).

## Oriental Lighthouse (IAAM model): `lighthouse`

Light red accents; alpha untouched.
- Salmon stone -> cream (72 / 2 / 25). Trim -> light red (about 57 / 36 / 20).
- The trim weight is a **blurred** (radius 4) score, (hue-46)/7 + (L-54)/9: redder and darker means trim. Per-pixel scoring turned single dark bricks coral and the whole tower read as pink.
- Pale greenish panels -> light cream; reddish floors -> warm grey.
- Kept: gold (hue 72-110 at chroma >= 24, or hue 64-72 at chroma >= 30), blue windows, dark lines.

## Fuel station: `heavy_orient_07`

Copy of the Enbesa fuel station. Its walls, ground and roof were judged very good, so it is a good reference.
- Walls: red paint -> cream with a two-class mapping: paint -> cream, worn grey base -> darker sand (dirt stays darker than paint).
- White band -> cream stone course; red triangle row -> star frieze with gloss 150 (glazed). The old band was also glossy in the normal alpha, so gloss was repainted.
- Windows use pixel masks that exclude old band paint, because lintels are wider than the frames. The red-painted door is protected whole.
- Roof: thatch -> dark nomad planks, source scaled 2.5x (about 400 px/unit). Plank ends at the eave are uneven (alpha). The ridge roll has horizontal boards shaded by the per-row median of the original,
  so the old ropes do not show through. Gloss 16 (the nomad planks have 0).
- Corrugated tin kept. Palm `tree_jungle_palm_05_02` replaces the tree; dry bushes removed. Painted and 3D grass removed ([orient-ground-decals.md](orient-ground-decals.md)).

## Silver smelter: `heavy_orient_02`

- Local maps: `heavy_02_silver_smelter_diff` (was dlc10) and `heavy_02_diff`, `_normal`, `_metal` (were eoy21). Both diffuse variants share one layout and got identical edits. Tiling textures stay vanilla.
- Non-metal walls -> cream / sand / adobe, each mapped from its own class median.
- Clay tile roof (layout y < 350) -> dark nomad planks, scaled 2.8x because the roof is about 450 px/unit. Corrugated sheets kept.
- Metal parts were found as connected components of the metal map and identified in a false-colour render:

| Component | Part | Became |
|---|---|---|
| #0 | tall chimney + kiln chimneys | sand clay, metal 0, gloss 40 |
| #331 | kiln cones **and kettle domes** (shared UVs) | same |
| #449 | base rings | same |
| #427, #432, #82 | chimney top rings | same |
| #200 | round tower | plaster |
| #494 | "STEELWORKS" plaque | vertical star-tile panel |

- Star frieze under the long facade cornice (96,1735)-(1004,1774). KEEP CLEAR, WARNING/DANGER and three posters were patch-filled; normal and metal use the same patch map.
- **Roof:** the hall's gable roof was cut out of the local `heavy_02_01_lod0.rdm` (98 vanilla triangles, x -3.14..-1.62). The replacement is the 1404 orient harbour: `s_orient_harbour_001` = barrel vault, `s_orient_harbour`
  and `_003` = arched crenellation and end pieces. They sit at the origin with transforms baked into the rdm. A preview that skips `s_orient_harbour*` shows the hall without a roof.
- History: a corsair tower and house (scale 0.45, at (3.07, 0, -1.57) and (2.11, 0, -1.57)) first stood in the only free corner of the plot (x 1.45..3.5, z -2..-1.15), then harbour complex pieces were parked outside the plot for placement in Blender. That setup is gone.
- Kettles are MODEL[3] and [4]. Animations, particles and lights refer to ModelID 3/4: **append new models after them**.
- The tiling material references `data/eoy21/graphics/effects/default_model_mask.png`, which is missing in the extracted data. This predates the restyle and was left alone.

## Copper smelter: `heavy_orient_08` (asset 1404005112)

- Started as a byte copy of the silver smelter cfg with 15 texture lines changed. It now also has its own meshes, animations and mirrored props. The ground decal textures are referenced from `heavy_orient_02/maps/heavy_02_ground_*`.
- Local maps: `heavy_08_diff`, `heavy_08_smelter_diff` (one layout), `heavy_08_metal`, `heavy_08_normal`, and `heavy_08_vault_diff/_metal/_norm` (copy of the 1404 `orient_harbour` atlas, used only by the vault).
- Copper parts, picked as mesh components (union-find on vertices): all small kettles (ladles), kiln cones (heavy_02_02 components 66/131), chimney bands (77/92/107/124/145/139/153), pipes (1405-1590 x 350-682) and the hall vault (38 triangles).
- The big tilting kettles stay steel, byte-identical to the silver smelter (they were copper in the first version). Also kept: lantern tops, kettle frames, railings, conveyor. Texels shared with other parts were left alone.
- Copper goes only where the **vanilla** eoy21 metal map is metallic (smoothstep 60-160), so the molten glow stays. Luminance detail comes from the vanilla diffuse.
- Colour reference: the pale copper dome of the former alembic workshop, median 63/18/32, darker = redder, lighter = peach. The heavy_02 texels take colour x 0.75 (linear), because that 1404 material has `cDiffuseColor` 0.75; the vault (also 0.75)
  takes it as is.
- Matched by rendered pixel medians: heavy L target 71, a x0.85, b x1.0; vault L 62, a x0.7, b x0.85. Rendered: dome 48.6/11.4/23.6, cone 47.7/10.2/23.2, vault 50.7/11.4/23.1.
- Matte like the dome (the 1404 maps have metal 0, gloss 0) with a slight sheen: metal 40, gloss 70. The first version used vanilla brewery copper `food_02` (61/28/33, metal 250, gloss 143) and was judged too red.

## Acid plant, oil tanks, Ore Drum Module

`heavy_orient_04` (sand ground), `heavy_orient_06` (cobblestone) and `heavy_orient_03`: see [orient-ground-decals.md](orient-ground-decals.md).

## Elmore mixer: `heavy_orient_05` (vanilla oil power plant `electricity_01`)

- Local: `electricity_01_{diff,norm,metal}` and the ground maps, plus mirrored meshes. The night-glow mask stayed vanilla.
- The building was later mirrored across the rail, so the tank side replaced the generator side. The generators and orange insulators went away with that.
- Atlas 1536², about 200-225 px/unit:

| Region | Became |
|---|---|
| copper vault roof (0,0)-(890,192) | dark nomad planks, scale 225/160, metal 0, gloss 16 |
| non-metal brick | cream plaster, L contrast 0.8; grey concrete -> sandstone |
| chimneys (40,1160)-(250,1536), rooftop box (1004,318)-(1172,482), (1108,1050)-(1184,1536) | sand clay, metal 0, gloss 40 |
| tanks (56,290)-(696,628), (718,388)-(976,626) | hammered copper 50/21/30, metal 225, gloss 120 (clay was tried and rejected) |
| teal copper trims | harbour-teal glazed tile, metal 0, gloss 150 |
| white brick courses (y 824-847, 1361-1384), "POWER PLANT" sign (915,1224)-(1086,1259), bolt emblem (945,1013)-(1080,1049) | star frieze |
| posters (their own quads) | tiled plain plaster; PatchMatch pulled in wood shutters |

- Kept: transformers, wooden gate, windows. Ground: grey -> sand, rails (x 596-686) untouched, HasDetails already 0.

## Oil heavy industry: `heavy_orient_01` (vanilla New World refinery `heavy_colony01_01`)

- `heavy_colony01_01_{diff,norm,metal}` are local, but only `heavy_orient_01.cfg` uses them. **The oil wells stay vanilla by decision:** `heavy_orient_01_field.cfg` (derrick base `heavy_10_module` and top hut share the atlas) keeps the vanilla textures.
- Red paint -> cream plaster; grey/white trims -> sandstone. Red doors (378,1275)-(433,1416) and (882,1275)-(934,1416) -> plain wood. Eave fascias (y 1236-1274) -> star frieze.
- All vessels -> hammered copper: open tank (860,720)-(1112,1062), horizontal stills (1100,560)-(1536,1000), caps (744,256)-(894,404).
- White corrugated tin roof (190,0)-(580,252) -> dark nomad planks (266 px/unit, scale 266/160, boards along v, gloss 16, metal 0), because white tin looked snowy.
- Kept: steel pipes, oil surface. The UVs tile past 0..1.

## Scholar residences: `scholar_residences`

Copies of the vanilla dlc06 `residence_tier06_*` estates (red-brick Victorian) with vanilla meshes. The atlases `residence_tier06_scholar_01/02/03` serve tiers 01+02, 03+04 and 05+06.

**What went wrong before:** an earlier hand-made reskin pasted flat mustard plaster (about 72/7/37) over the brick, left brick edges and black speckles around ornaments, and had normals of 0,0,0,0 under every repainted area (bent normals, zero gloss).
The restyle started again from the vanilla diffuse and normal.

**Current look:** smooth sandstone mud walls like the Nomad and Envoy houses, no brick relief.
- Texels classified wall or roof by lod0 faces (|ny| > 0.35 = roof). Brick mask: red hue on wall faces only, plus a brick-density pass for dark bricks and mortar.
  The arched wooden door in atlas 3 has the brick hue and is protected by the hand box (192, 282, 288, 462).
- The mask closes in 4 passes; passes after the first only take reddish (a > 2-5) or sooty (L < 38) pixels. Pale neutral trim is protected.
- Plaster is procedural: blurred-noise mottling, target 72/4.5/23. Shading comes only from a masked r 9 x3 blur of vanilla luminance, at 0.7 + 0.3*g. Normals flat with a faint undulation (x170), gloss 14.
- Neutral grey stone and trims on walls were warmed by about +15 b; bluish glass excluded. Quoins and the rusticated ground floor stay sandstone. Slate roofs unchanged.
- The metal alpha was flattened under the same mask (plane at the 75th percentile, about 129-138). Without it the game still showed brick rows.
- **Keep the gravel ground (instead of grass) and the palms.** A glazed-tile roof was considered and not done.

**First attempt, for reference:** quilted 1404 stucco (seamless 512² tile from window-free `n_spice_farm` wall fields, shadowed patches rejected, magnified 1.5x, target 70/4/21, grime 0.55 + 0.45*g, normal relief x3, gloss 20). It still showed horizontal
brick stripes: the grime low-pass (radius 6) did not kill the ~7 px row period, and soot and brick fragments were not closed.

The PNGs in `.misc_data/data/graphics/buildings/orient/scholar_residences` are the older hand-made version, not the current look.
