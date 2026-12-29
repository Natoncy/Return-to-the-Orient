# Restyled buildings: farms, fields, labs, lumberjack, agar orchard

Sources, colour recipes and atlas regions of the restyled farms and field modules.

Folders are under `data/graphics/buildings/orient/`; colours are Lab. All of it is untested in game unless noted. Method: [restyle-method.md](../anno-modding/textures-and-icons/restyle-method.md). Mirroring: [mirroring.md](../anno-modding/models/mirroring.md).

## Overview

| Building | Asset | Folder | Source and state |
|---|---|---|---|
| Olive Plantation | 1404005076 | `agriculture_orient_09` | 1404 `date_grove`; only the diffuse is local |
| Aniseed Farm | 1404005090 | `agriculture_orient_11` | the olive building in brown; own rdm and ground |
| Chickpea Farm | 1404005082 | `agriculture_orient_10` | 1404 `coffee_plantation`; diffuse and ground local, **not mirrored** |
| Pistachio Farm | 1404005025 | `agriculture_orient_07` | `coffee_plantation`, x-mirrored |
| Pomegranate Farm | `assets_agriculture_orient_05_pomegranate_farm.xml` | - | plain `1404_import/buildings/farm/south/coffee_plantation/s_coffee_plantation.cfg` |
| Palm Lumberjack | 1404000865 | `lumberjack` | 1404 sugarcane plantation, not mirrored |
| Agar Orchard | 1404005052 | `agriculture_orient_08` | localized New Horizons bamboo forester |
| Labs | 1404005053, 1404005066 | `lab_orient_01` (blue), `lab_orient_02` (grey) | DLC12 `laboratory.cfg` |

The Chickpea Farm was mirrored for a while. The current cfg points at the unmirrored `s_coffee_plantation_lod0.rdm`, and a height-map check agrees.
The preview renderer draws the chickpea drying beds dark; that is the renderer, not the model.

## Olive Plantation and Aniseed Farm (date grove)

- Olive green applies **only to the raised top block with the vault and its sides**, not the whole flat roof (that version was rejected).
- Selection: up-facing faces above y 0.92, and steep faces with ymin >= 0.80, ymax <= 1.12 at x 0.05-0.9, z 0.15-1.0 (block walls, facade strip above the main roof, vault end wall), all inside the house box (x -0.1..1.25, z -0.2..1.45), minus texels shared with other faces (the hanging date bunches reuse roof texels), grown 2 px into unused texels.
- Extra parts, found one by one:
  - the block's forward gable (normal -x, atlas x 781-900, y 163-221);
  - the top of the full-height facade face right of the door, per texel where interpolated world y > 0.80, minus a sliver under the hump end (z > 0.29 and y < 0.895);
  - the plaster triangle (860,180.5)-(900,164.7)-(900,182.1), which the shared-texel rule had left out;
  - the 7 voussoir stones above the front door (about 811-892 x 117-156), grown 1 px. The jog wall right of the door shares a few of those texels but shows no green.
- Not green (tried and reverted): the hump over the door arch, its right shoulder faces, and the triangle right corner (x 0.05, z 0.25) - block corner (0.21, 0.26) - block base above the arch (0.18, 0.50). Hump vertices: front edge x about 0, arch crest (0.01, 0.90, 0.50), back edge at the block x about 0.17-0.21.
- Colour: L x0.72, a -11.2, b 13.2 (66 % of the first green a -17, b 20, L x0.82).
- The Aniseed Farm uses the same mask in brown (a 12, b 30, L x0.56). **Redo it whenever the olive mask changes**, or the two drift apart. Its ground decal has HasDetails 1.

## Chickpea and Pistachio farms (coffee plantation)

- **Pistachio:** coffee beans -> pistachios (beige shells, green kernels, rosy hulls); pink canopy diamond -> pistachio green #93C572.
- **Chickpea:** same boxes with the icon palette RGB (222,168,94) / (238,190,120) / (202,140,72) (icon median 64/23/51); canopy diamond -> golden yellow (L x1.1+12, a 11, b 46). A first try at a about 20 read orange.
- Both grounds use the `.psd` reference with `_0.._4.dds` and HasDetails 0.

## Field modules

| Field | Asset | Folder | Source and change |
|---|---|---|---|
| Olive | 1404005077 | `olive_fields` (`olive_fields_field_01..05`) | vanilla caoutchouc field `agriculture_colony01_05_field_*`; trees 0.5 lower (mesh is 1.2 tall) |
| Chickpea | 1404005083 | `chickpea_fields` (`_field_01..09`) | vanilla sugar cane field `agriculture_colony01_01_field_*`; cane 0.25 lower |
| Aniseed | 1404005091 | `anise_fields` (`_field_01..07`) | vanilla cotton field `agriculture_colony01_03_field_*`, own plant atlas |
| Pistachio | 1404005026 | `pistachio_fields` (`pistachio_field_field_01..05`) | copy of `pomegranate_fields`, own plant atlas |

- Plants are lowered only through the plant PROPs' Position.y; barrels, bags, wagons and bushes stay. Cane is only 0.52-0.78 tall, so -0.5 buried it completely.
- **Olive field 3 barrel:** the white latex barrel became a local prop `olive_fields/props/barrel_olives_01.prp` with its own 256² crop of the 4k prop atlas (x 128, y 2598; diffuse + normal) and mesh UVs remapped onto the crop. The disc (crop 84,224 r 33) shows the basket fruit of the
  date grove atlas (865,380 r 30). UVs are half floats at vertex offset 20/22, 28 bytes per vertex.
- **Aniseed plants:** 7 plant `.prp` copied (vanilla meshes and normal) onto a local `production_fields_veg_atlas_diff` (2048², 11 MB). The 4 big cotton-boll tiles (255-765 x 120-262) had the bolls cut out (alpha 0) and replaced by small umbels (green rays, tiny white florets, r about 1-1.5 px).
  Prop `cAlphaRef` 0.303, so encode with `--keep-coverage 0.303`. The ground decal's white cotton specks were left.
- **Pistachio plants:** the red fruits in the branch tile (x 1100-1500, y 0-370 of 2048²) are darker yellow. Leaves have an autumn gradient: green crown centre -> orange -> muted red edge (red target a 33 / b 30), radial around (1330,170), r 190. The pomegranate field keeps its own folder.
- `.brp` files are baked occlusion data without paths; copy them as they are.

## Labs

Copies of DLC12 `laboratory.cfg` (plus ifo/fc/bfg). Both diffuse references point at a local `<name>_diff_0..4.dds` (1536x1280). The green wall and fence panels (median 44/-20/15) were recoloured with lightness kept:
blue a -5, b -27 (frames stay ultramarine a 7, b -27); grey a 0, b 1.5. Meshes (lod0-4), props and decal stay vanilla.

## Palm Lumberjack (`lumberjack`)

One material, a single lod0 rdm, textures `s_sugarcane_plantation_*`. Diffuse and normal only:
- The cane bundles against the wall became logs: mesh components 20, 22 (standing) and 23, 24, 25, 26, 28 (lying), welded by position. Texels: hex blobs (x 239-380, y 300-400) for the ends, stalk strips (x 260-620, y 345-451) for the sides.
  The top row of hex blobs (y 302-321) is shared with the roof's UV square; only a parapet corner shows it.
- Sides: grey bark of the 1404 lumberjack hut (`n_lumberjack_hut_diff_0`, x 632-694, y 2-112, not in this repo) tinted to 34/8/15, grain along the log, plus furrows.
- Ends: procedural end grain (70/6/27, rings, pith, crack, bark rim) with a 12 px gutter into unused texels.
- The one roof crate (component 33; top at x 8-43, y 387-411) now holds 5 lying firewood logs, one split.
- Green cloth of the roof dormer door (44-100 x 318-404) and small window panes (460-488 x 52-81, 853-868 x 44-74, 760-776 x 71-101) -> brown: hue about 110 -> 62, L x0.9. Panes fade to olive (hue about 88) at the bottom and their cream frames sit at hue <= 83,
  so the window gate starts at 83 and the door gate at 92.
- **Kept green on purpose:** the two leaf heaps on the lower terrace (components 15, 17; blobs at (770,319), (882,317)) and loose leaves on the roofs. Also still green: the two ground-floor arched doors (about 810-850 x 145-230) and the fence tarps.
- Normal-map sign on this atlas: see [material-maps-and-night-lights.md](../anno-modding/textures-and-icons/material-maps-and-night-lights.md).

## Agar Orchard (`agriculture_orient_08`)

- Source: New Horizons `production/bamboo_forester`. Its main mesh is the vanilla hunting cabin `agriculture_09` (bamboo retexture, roof hidden by diffuse alpha and covered by New Horizons' `wooden_frame`). New Horizons' lumberjack `agriculture_asia_05` is vanilla `agriculture_05` geometry with a recoloured diffuse.
- **Both New Horizons MODELs carry a 90° yaw, the props none.** Compare positions in building space: mesh (x,z) -> building (z,-x).
- Changes: hunting tower and small roofed store cut from all four LODs; the slatted firewood store and log pile of the New Horizons lumberjack added as separate meshes (pile scale 0.6). Bamboo trees, tower props, the bush under the tower and the bamboo stalks inside the old store removed. Hitboxes 72595/66779 in the `.ifo` refitted.
- The hut LODs, store and pile were rebuilt without degenerate or alpha-hidden triangles, because these drew a wrong hover outline. The pile is a single mesh instance with one material. `wooden_frame` was clean.
- Removing the tower also meant removing its watchman from the `.fc` (`stand_0`, config #3 `production_generic_worker_01`), the matching ActorNames entry and the dummy group. FireDummy_2 moved onto the pile.
- The pile clipped the grey walls (a corner along z about -2.25 / x about 1.9; the curved piece bulges 0.33 inward), so it sits at (1.0249, -0.8678) with `basket_pile_v1` at (0.05, -1.67). The pond's swans are at about (-1.4, -1.85) in building space.
- Reskin: whitewashed wall planks in `maps/bamboo_diff` -> the greenish-brown plaster of `nhwoodcutters_diff` (mean RGB 126,115,87). Per wall block: target x luma / block mean, weighted by low saturation, so grain, moss and frames stay. Alpha unchanged. `_0` is DXT5, `_1/_2` BC7, as New Horizons shipped them.
- Props that exist only in New Horizons (bollards, grey walls, utility lanterns, `bamboo.prp`, `wood_log_pile_asia_03`) still reference its paths. That is fine, because the asset only loads with `Condition="#new_horizons_session"`.
