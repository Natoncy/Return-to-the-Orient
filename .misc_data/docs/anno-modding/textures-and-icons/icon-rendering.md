# Icon formats and rendering like vanilla

Camera, light and framing of Anno 1800 ornament, building and ship icons and monument emblems, measured against vanilla. Useful for any mod. Goods, item, population and workforce icons are in [goods-and-population-icons.md](goods-and-population-icons.md).

The renderer lives in the Return to the Orient repo, `.misc_data/tools/ornament_icons` (README; Node, no packages). It hardcodes the locations of the extracted game data, rdm4-bin, texconv and annotex; adjust them.
`<extracted>` = your extracted vanilla data tree. File types to ship: [texture-formats-and-lods.md](texture-formats-and-lods.md).

## Ornament build-menu icons (128 px)

Fitted by rendering vanilla Enbesa ornament cfgs (`<extracted>/data/dlc06/graphics/buildings/ornamental`) and comparing with their icons (`<extracted>/data/ui/2kimages/main/3dicons/ornaments/africa`):
- Orthographic, elevation 38.5°, azimuth 225° **with x negated**: rdm4-bin's glTF is mirrored against the game.
- Sun azimuth 285°, elevation 45° in that mirrored space, so shadows fall screen-left. Warm sun, bluish sky, sky occlusion.
- Framing: a 1-tile footprint diamond is about 123 px; visible width 120, bottom row 124, shrunk when tall. 1 px dark outline (about 22,19,24) plus about 3 px soft halo.
- A second fit, against vanilla's Old Town wall icon with another renderer, gave **azimuth -130, pitch 40** (outline overlap 0.94 at -128 to -130 / 40 to 42). For a dragged wall show one straight section, not a corner with towers. Turn the object, not the camera, if a pole or fence stands in front.
- Tone: per-channel LUT from vanilla quantiles (about x2.7 with lifted shadows, red clips near input 100). Bright paving goes flat yellow, so scale own decals to the sand's mean brightness first.
- Cut fragments below y -0.01: the terrain hides them in game (an obelisk mesh went 4.6 units underground).
- Desert ground: `africa_ornaments_1x1_ground_sand_01_diff`, 9-sliced over the `.ifo` BuildBlocker + 0.05.
- Particles: one `.rdp` frame drawn as soft discs works for a fountain. Use a cool tint, because the warm LUT caps blue near 220 and turns spray cream. Keep the alpha up, or the outline halo shows through the spray.
- **Vanilla facing:** fronts point bottom-left, walls run bottom-left to top-right, T branches and corner arms point bottom-right.
  Unturned, model -z = bottom-left, +z = top-right, +x = bottom-right, -x = top-left. In the tool, `rotY` > 0 turns clockwise seen from above.
- Measure arms and protrusions from the geometry (reach and height per half axis), not from pixels.

## Variation icons

`<Building><VariationIcons><Item><IconFilename>` gives one build-picker icon per `Object/Variations` entry, in the same order. Vanilla puts it after AssociatedRegions, and the Standard IconFilename is usually item 0.
Vanilla has none on fields, random trees/forests and creative monument stages.

## Ship icons (256 px)

- Vanilla: BC7, transparent background, ~2 px near-black outline, filling about 7..246. They are painted: the rigs are taller than the models.
- The bow points bottom-left toward the viewer and the hull rises to the right by about 15-25°. Azimuth 320 / elevation 28 matches the vanilla schooner icon.
- Skip sinking parts (destroyed hull, debris, floating-board PROPCONTAINERs).
- Flags are dye masks and render black: colour them (vanilla blue pennant on trade ships, red on warships).
- 1404 textures are brighter than vanilla, so they need an exposure below 1. A bluish sky light turns sail shadows mauve; use a warm one.

## Monument emblems

Vanilla monuments (stadium, World's Fair, Eiffel Tower, skyline tower) use one flat gold emblem for **every stage**: laurel wreath, coloured disc, scroll pedestal and a bright gold object, often poking above the wreath.
The Hacienda (24768) and its radius need (25546) use the same style (`icon_hacienda_main`).
