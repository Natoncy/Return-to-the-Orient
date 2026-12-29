# Restyled buildings: workshops, bakeries, roasteries, weavers

Which model each workshop uses now, and the colour recipes for product variants.

Folders are under `data/graphics/buildings/orient/`; IAAM and GVDB models live in `sbm/iaam/...` and `sbm/gvdb/...`. Colours are Lab. The recolours are untested in game unless noted.
Method: [restyle-method.md](../anno-modding/textures-and-icons/restyle-method.md). Mirroring: [mirroring.md](../anno-modding/models/mirroring.md).

## Which building uses which cfg (checked against the asset files)

Asset files are under `assets_includes/buildings/production/`.

| Building | Asset | cfg |
|---|---|---|
| Oriental manufacturer: base, chandeliers, hookahs, astrolabes (1404005130) | `manufacturer/assets_manufacturer_orient_00`, `_02`, `_03`, `_06` | `sbm/iaam/orient/004handwerk/kupferschmelze/s_copper_smelter.cfg` |
| Pearl necklaces | `manufacturer/assets_manufacturer_orient_04` | `goldsmith/s_goldsmith_ceremonial_sabers.cfg` |
| Oriental Smith base | 1404008000 | `sbm/iaam/orient/004handwerk/erzschmelze/s_ore_smelter.cfg` |
| Oriental Smith, ceremonial sabers | 1404000312 | same folder, `s_ore_smelter_blue.cfg` |
| Oriental Smith, alembics | 1404005113 | same folder, `s_ore_smelter_mirror.cfg` |
| Roasters: pistachio / chickpea / coffee | 1404005027 / 1404005100 / 1404005124 | `sbm/iaam/orient/004handwerk/toepfer/s_toepfer_{pistachios,chickpeas,coffee}.cfg` |
| Hummus Kitchen | 1404005084 | `sbm/iaam/orient/004handwerk/baecker/s_bakery_hummus.cfg` |
| Fruit Manufactury | 1404005035 | `sbm/iaam/orient/004handwerk/baecker/s_bakery.cfg` |
| Cold Press | `export/assets_export_orient_10_cold_press.xml` | `export_orient_04/export_orient_04.cfg` |
| Arak Distillery | 1404005121 | `sbm/gvdb/orient/goldschmelze/s_goldschmelze_arak.cfg` |
| Tea Brewery | 1404005020 | `export_orient_01/export_orient_01.cfg` |
| Lokum Baker | 1404005023 | `export_orient_02/export_orient_02.cfg` |
| Turban Weaver | 1404000309 | `final_orient_08/final_orient_08.cfg` |
| Kaftan Tailor | 1404000308 | `final_orient_07/final_orient_07.cfg` |

Removed as unused in commit `a3ab10c3` (still in git history): the other goldsmith variants (among them base, alembics, hookahs, astrolabes), `export_orient_03` and `roastery_orient_02`. Only the sabers variant is left.

## Goldsmith product variants (recipe, mostly history)

Every variant shared rdm, normal, metal and mask; only the diffuse differed: cloth colour (domes, awnings, stripes, crate lids, table) plus the product icon on the 4 crate lids and the table.
Some variant diffuses are still in `.misc_data/data/graphics/buildings/orient/goldsmith/maps`.

- **Atlas (1024x512):** big dome disc (908,378) r 126 (sampling disc (900,370) r 86), small pavilion dome (724,410) r 58 (sampling disc (720,405) r 40), goods tiles (628-812, 122-172) and (38-135, 138-185).
  Lids: one sloped quad each, x 628-669 (+48k), y 128-169. Table top 48-139 x 155-181.
- Dome panels were masked by pale teal with the gold kept; striped awnings were blended by "teal amount" so white stripes stay white.
- Colours: hookahs green, pearl necklaces blue, chandeliers golden yellow, sabers and base unchanged.
- **Clean cloth mask:** project each texel onto the colour differences between variants (pearl - hookah, pearl - chandelier). They share the atlas, so gold trim and wood stay exact.
- **Alembics, pale copper:** z = (L-41.2)/11.3 of the pearl blue; new L = 64+12z, chroma 39-3z, hue 60°+3z (darker = redder). A first try at hue 52 / C 35 read salmon-pink.
  Icons (`icon_alembic.png`) are 27 px per lid and 3 x 23 px on the table, stamped upright. Old pearl rings were filled from neighbours.
- **Astrolabes, royal purple:** first L 40, hue 328, C 42; in game it read pink (measured hue 324, C 22). Final: #6B3FA0 = 36.4/39.3/-45.7, reached with L 37, hue 311, C 60 (max 70), constant hue; cloth median 36.1/38.1/-45.7.
- The dark grey ring at the dome base is the same in every variant.
- Astrolabe texts: the recipe fluff text is 1404005135, the recipe itself 1404005134. They once shared a GUID, which made a duplicate asset.

## Oriental Smith variants (`erzschmelze`)

- **Mirror (alembics):** x -> -x copies beside the original: `rdm/*_mirror_lod0.rdm` (smelter, anvil, ambassador house03), `n_ore_smelter_mirror_ground_diff_0_0_384_384.png` (PNG only), and the asymmetric child
  `sbm/iaam/orient/001offenliche_gebaude/sultanspalast/s_window_s800_mirror.cfg` with `rdm/s_caravanserai_mirror_lod0.rdm`. The rendered top view equals the flipped original (0 % difference).
- **Blue roof (sabers):** the vault is the only live geometry of `s_ambassador_house03_lod0.rdm` (34 of 445 triangles; 411 are degenerate leftovers).
  - Vault plaster = x 25-198, y 236-405 of the 1024x512 diffuse. Left cream: light rims (x 4-24, 200-220), end-cap disc (691-791 x 262-354), cornice strip (y 464-487).
  - Colour history: L 45 / C 46 / hue 280 (about #356AB6) -> 60 % saturation (C 27.6, about #566A98) -> final **#4c74ad**: L 47.5, C 34.77, hue 275.3, lightness detail kept (vault median #4b74ae). Texture `s_ambassador_house03_blue_diff`.
  - Expect the game to show it roughly half as saturated.

## Arak Distillery (`goldschmelze`)

- Copy of the GVDB gold smelter with `n_gold_ore_smelter_diff` swapped to `maps/n_gold_ore_smelter_arak_diff`: the molten fire became light milky blue like `icon_arak.png`. It now uses mirrored meshes (`*_mirror_lod0.rdm`, hut sub-cfg `s_goldschmelzer_huette_mirror.cfg`).
- Fire = one flat quad on the cauldron top (y 0.59). In the 1024x512 atlas: disc at (292.59, 384.25), fire r <= 24, stone rim from r 25 (chroma about 12).
- Recolour: weight = smoothstep(chroma 18-32) inside r 26.5; L' = 71+0.52(L-75), hue 258°, chroma 15+0.2(71-L'). The icon liquid is about 64/-1/-6; chroma was raised so it still reads blue on the 0.75-tinted model.
- The small glowing pit on the step (285-297 x 436-446) stays orange on purpose.

## Roasteries (`toepfer`)

- Potter model with a coloured cap on the dome top: the 16 apex triangles of `s_toepfer_lod0`, apex (0.815, 1.259, -0.539) down to the ring at y 1.07, r 0.33 (dome base r 0.565). In the atlas these are the narrow tips of 3 gore strips, x 115-207, y 170-265 of 1024x512.
- Full-chroma targets: coffee brown 38/13/24, pistachio blue 50/0/-36, chickpea green 56/-30/30. Lightness detail kept at 0.8 so the ribs show.
- **Installed saturation is 30 %** of that (100 % and 60 % were too strong), L unchanged: 38/3.9/7.2, 50/0/-10.8, 56/-9/9.
- Earlier roaster models (1404 `roast_house`, in the removed folders): scattered beans recoloured per 3 px cell with the bean darkness kept x1.3, because a seeded recolour washed sparse beans out. Pistachios tan/olive, chickpeas spiced orange (the icon is orange-red).
  The copper dome became Persian turquoise glaze (about 46/-19/-10, gloss 140) with gold bands, triangles and spire kept; for chickpeas terracotta (a 30, b 32) was replaced by light green (a -30, b 30, L +16).
  Dome texels came from lod0 faces at y > 1.15 near (0.7, 0.5); gold = saturated yellow after an opening; the drum strips at x >= 560 were excluded because they showed as a cyan rim.
  Ground beans: use bean-only detection (Y < about 25 or red-brown, darker than the local mean, dense) in the 4 heap boxes, or every ground crack gets coloured too. The mirrored ground decal is x-flipped against the 1404 source.

## Hummus Kitchen (`baecker`)

- Fruit Manufactury's bakery model with `prop_diff` swapped to `maps/s_bakery_hummus_prop_diff`; mirrored meshes (`*_mirror_lod0.rdm`) and its own ground exist now.
- Dome mosaic in `prop_diff`: circle centre (607.9,122.9), disc r 20.3, field r 21.5-66.3. Full-chroma colours: centre pale red 58/40/26, petals yellow 73/6/62 with a dark outline (26/14/20, 2.4 px), background blue 45/4/-40.
  Installed at 30 % saturation: 58/12/7.8, 73/1.8/18.6, outline 26/4.2/6, background 45/1.2/-12.
- The petals are drawn geometrically: 8 axes at -1.5/43/89/139/181.5/228.5/272/313°, half width 12.1 px, tapering after 44, tip at 67. Where petals overlap near the disc, the line between them is outline too.
  A colour key gave ragged petals, because dark outlines read as background.

## Tea Brewery, Lokum Baker, Cold Press (mirrored 1404 buildings)

- **Tea Brewery** `export_orient_01` (1404 sugarcane *plantation*, not the sugar mill, which was rejected): cane bundles, stalks, sheaves and loose leaves -> dark tea green (hue about 98°, V x0.72). Tarps and doors kept.
- **Lokum Baker** `export_orient_02` (1404 confectioner): crate and shelf goods -> lokum cubes (rose, sugar-white, pistachio, lemon). Green/white awning and green curtains (windows, doorway, side cloth) -> blue; the greenish floor tiles stay.
  Top dome panels -> weathered slate blue-grey like a 1404 mosque dome, with cream ribs, rim and bead ring kept (atlas circle (830,120) r 91).
- **`export_orient_04`** (1404 spice farm; made for the Fruit Manufactury, now used by the Cold Press): red spice heap, chilies and decal spice rim -> dates (30/14/22); yellow-green heaps -> dried apricots (60/26/56); terracotta roof (sloped faces, x < 130, y 175-420) -> yellow glaze.

## Turban Weaver and Kaftan Tailor (1404 indigo farm)

- Both use the 1404 indigo farm's normal, metal and mask. The weaver `final_orient_08` has its own diffuse and ground (HasDetails 0) and is x-mirrored with a local rdm, `.ifo` and ground. The tailor `final_orient_07` has only a local diffuse, uses the 1404 rdm and ground, is not mirrored and keeps HasDetails 1.
  The original `s_indigo_farm.cfg` no longer exists in the mod.
- **Weaver colour (existing blue-green):** every texel with b < about 3 (slate dome and cap ring, sail, window awnings, wall stripes, plaid cloths, dye vats and troughs, wall stains) -> hue 205°, chroma min(18, 0.56 L). Lightness and half of the deviation from the slate mean are kept.
  First values 24 / 0.75 were too saturated.
  - The indigo blossom disc (621,207) r 40, also used for the crate contents, stays purple.
  - Pale rusty spots on the dome turned pink against teal. Inside the dome box they follow when at least 20-45 % of a 9 px window is fully blue; gold trim (b > 25) never qualifies. The striped wall corner (x < 530, y < 160) is excluded from that box.
- **Weaver ground:** blue-violet pigment specks (B - max(R,G), ramp -14..2, L > about 10) -> same hue, also 25 % less saturated; pink blossom stains stay. A local-mean test failed: grey cobbles against yellow mortar read as blue.
- **White container contents, both buildings** (basin water, long trough, box right of the house, two small troughs by the sail, round pots, round tubs): L 90 +- 0.3 x variation, clamped 80-97, a 0, b 1.
  Atlas boxes (x, y): basin 864-933, 72-182; trough 776-962, 446-492; box 846-911, 188-243; small 860-924, 387-410; pots 520-551, 333-365; tub 768-835, 236-302 (inner disc (802.5,266.5) r 30).
  Frames are excluded by b > about 16. No texel is shared with other faces.
