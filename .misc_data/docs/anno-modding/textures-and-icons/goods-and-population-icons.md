# Goods, item, population and workforce icons

Which file format works, how vanilla icons look in numbers, and how generated or rendered pictures are brought to that look. Rendering icons from models: [icon-rendering.md](icon-rendering.md).

## File format

- Ship a goods icon as **one 128 px RGBA PNG**; the mod loader converts it. Other large mods' shared goods do the same.
- Goods icons shipped as annotex DDS (`icon_<key>_0..3.dds`) showed in the build menu and in tooltips, but were **blank in the warehouse list and in ship cargo slots**, even with a header byte-identical to vanilla's. (The PNG version was adopted as the fix.) In another mod the same symptom was blamed on the incomplete header annotex writes, and patched there. Which is right is unresolved, see [texture-formats-and-lods.md](texture-formats-and-lods.md).
- Vanilla's own icons: `IconFilename` in assets.xml -> `<extracted>/<path>_0.dds` (`<extracted>` = your extracted vanilla data); PIL opens them.

## What vanilla icons look like

Measured over 225 vanilla goods and 267 item icons at 128 px, against photo-like generated ones:

| | Vanilla | Generated |
|---|---|---|
| Outline | near black, about (0.09, 0.08, 0.08); outermost solid pixel at 0.37 of the inner brightness, fading outwards with alpha 0.37 / 0.10 / 0.04 | none |
| Flat areas, median luminance gradient | 0.035 | 0.060 |
| Strong edges, 90th / 99th percentile | 0.16 / 0.32 | 0.17 / 0.32 |
| Shadows, 5th percentile | 0.20 | 0.12 |
| Highlights, 95th percentile | 0.86 | 0.79 |
| Mean saturation | 0.44 | 0.57 |
| Red : blue | 1.5 | 1.9 |
| Share of the tile filled | 0.97 | 0.92 |

They are digital paintings: flat strokes, sharp edges, lifted slightly blue shadows, drawn inner lines, a dark outline with a soft halo.

## Public service icons are crests

Vanilla shows a public service (marketplace, pub, church, school) not as an object but as a copper crest with a coloured field and a flat silver-blue emblem. A goods-style picture looks wrong among them.

- Old World crest: ribbon with MDCCC. Enbesa crest: two scrolls and a zigzag, used by `icon_bazaar` (brown), `icon_music_plaza` (teal) and `icon_monastery` (magenta), all in `<extracted>/data/ui/2kimages/main/3dicons`.
- Emblem: cream light left of the middle, pale blue, cyan rim on the right, engraved lines in steel blue about (66, 104, 148), a dark line around it in a darkened field colour.
- To get the empty crest, compare icons with the same crest: they differ only in field and emblem, so `colour 1 - colour 2 = k * (field 1 - field 2)` gives the share k of the field per pixel, soft edges included. The middle of Enbesa's lower edge is hidden in two of the three; let the emblem stand on it, like the drum.

## "Hand painted" filter for generated masters

Works with numpy and PIL only, on a 512 px master:

1. Scale the object to about 0.925 of the tile; the outline comes on top.
2. Generalised **Kuwahara filter** (each pixel takes the mean of the calmest neighbouring sector) in two passes, radii 4.0 and 2.2: fibres and grain become strokes, edges stay sharp. Keep 20 % of the unfiltered picture.
3. Lift the shadows (a little more in blue), gamma about 0.84, slightly less red.
4. Darken the dark side of edges, draw lines along strong inner edges (strength 0.28), a lighter rim inside the outline.
5. Outline of about 1 px with a halo, then scale to 128 px. Keep steam soft.

A stronger setting (radii 5 to 6.5, line strength 0.55) wiped out the patterns that tell goods apart (a rope's braid, a mat's weave) and was rejected. On portraits of people the filter costs facial detail.

- **Judge any style on a sheet mixed with real vanilla icons**, not on a before / after pair alone.
- Look at the picture for loose floating pieces before you use it.
- Generators often return an opaque background. Ask for a transparent one and a square format, or remove the background colour that is connected to the border, so light areas inside the object survive.

## Population icons

Cut the head icon from the 256 px portrait picker tile, so icon, tile and talking portrait show the same person: crop, rounded bust bottom, light grade, dark outline ([portraits-general.md](portraits-general.md)).

Vanilla residents' heads: head top at about 4 px, head about 60 px wide, chin at about 70 px, shoulders cut by a rounded bottom (widest about 92 px at y 92 to 100, ending at about 126), 1.5 px dark outline (about 28/24/24). A dark-skinned character needs a gamma lift (0.75) to read at that size.

## Workforce icons, 2d and 2.5d

- 2d (menu tab): flat glyph in cream, 255/227/158.
- 2.5d (the workforce product): the same glyph extruded obliquely. Front face moved about (+7, +2) px from the 2d position, depth about (-15, -6) px behind it, front cream to gold, upper sides gold, left sides dark orange-brown. Measured on the vanilla pairs, so the 2.5d can be rendered from the 2d.
