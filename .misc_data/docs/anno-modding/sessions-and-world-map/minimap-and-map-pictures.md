# Trade route map pictures and the minimap

How the game draws both, what an island file must hold so they look right, and why an owner's colour can spill onto a neighbour. Read from the program (build of 2024-12-05) and `phoenix_gui.fx`; a simulation with these rules reproduced screenshots.

## Trade route map

- Uses only `_gamedata/<island>/gamemapimage` (`_0.dds`): the island's active rectangle plus a border of 128 px per side, at 2 px per tile in vanilla. Without the border the picture is drawn too large.
- Pictures are laid over the sea in map template order. Alpha is 1 on land and falls by 1 per 64 tiles beside it; the brown coast line sits where alpha is just below 1.
- The hover line lies just outside the island's coast in that island's own picture: whatever comes later in the map template covers it. Put background terrain tiles FIRST in the template, islands after them.

## Minimap

- Always 175 x 175 pixels over the playable area, so one pixel can cover several tiles. It is turned 45 degrees; the compass is in [map-templates.md](map-templates.md).
- **Ground layer:** each pixel reads ONE node of the gameplay height map (`playable origin * 2 + i * nodes // 175`). Height <= 0 is water. Land is coloured between a low and a high colour; the top colour is reached at asset 500204 `TerrainTexture/MaxMountainHeight` (vanilla 40), one value for ALL sessions.
  The brown outline is drawn only where heights fall to <= 0, at least 2 px wide.
- **Owner layer:** a settled island's colour goes on every tile with the "land" bit (gameplay `WorldManager/Water`, 1 = dry land) inside that island's `.a7minfo` ActiveMapRect, no matter whose tile it is. A pixel across the rectangle's edge looks up to 6 tiles past it. Unowned islands never get a colour.

### Own icon for a trader's harbour

1. A `MinimapDot` asset with the icon (vanilla third-party flag: 500494), a second one for the strategic map.
2. The kontor's `TokenAsset` points at the first.
3. MinimapScene 500204: add it to `MinimapDotSortOrder`. Next to 500494 it is drawn at the same level.
4. 25121 `TokenReplacementList/TokenList`: an entry that swaps the first for the second on the strategic map.

The icon is a small white picture with a dark rim (20 px). Checked against the merged assets, not in game.

## Settling one island tints its neighbour

Functions 1408C2E40, 14090C5D0, 1409324E0; the simulation matched a screenshot (92 % of the neighbour tinted, only the strips outside the rectangle not).

- An ownership change (1408C3990) paints ONLY that island: every land pixel inside its ActiveMapRect, without checking whose land it is. An island lying in the rectangle of a neighbour, for example in the notch of a continent, gets that neighbour's colour.
- When the minimap is created (1408C0C30) all islands are painted one after the other, unowned ones with "no colour"; the later one wins in its whole rectangle. So the tint should vanish after a full redraw. Not confirmed in game: whether changing the session causes one, and that the order is the template order.
- It cannot be fixed in the files for the moment of settling. Clearing the neighbour's `Water` bits would open it to ships; a rectangle smaller than the active cells risks stretched terrain meshes ([terrain-height-and-meshes.md](../islands-and-terrain/terrain-height-and-meshes.md)).
- Tighter rectangles (land plus harbour water) help after a redraw: in one simulation, wrong pixels fell from 1636 to 374, and to 346 with a better template order. This needs sea cells to be given to the larger islands. Simulated only.
- So a tinted neighbour is not a wrong image or AreaID.

## Islands set into land (no sea around them)

Nothing separates unowned islands on the minimap; in vanilla the sea does. What worked:

- Outline each island with single height nodes, exactly those the minimap samples, at least 2 tiles off the island's land: set them to 1/128 unit (a light line) or 0 (the brown coast line, two pixels wide). Only the gameplay heights change; CoarseHeightMap, meshes and pages do not. Confirmed in game.
- Clear the "land" bit of surrounding background terrain in every minimap pixel that touches a settleable island's rectangle, and of the island copies' old sea, so the owner colour does not spill.
- Raising MaxMountainHeight to match high terrain makes everything light and affects every session; it was tried and taken back.

## "No land" is sea to the ships

- The game takes the LARGEST connected area without the land bit on the whole map as the ocean and moves ships outside it to its nearest point with about 3 tiles of room (measured in savegames).
- Clearing land bits generously (8 tiles round every rectangle) joined into an area of 295080 tiles while the real sea had 230263: ships appeared inside a mountain.
- Keep the real sea the largest by far, for example with cleared strips along the map's outer edge that connect to it, and check that no other cleared area leaves the playable area. That fix was not seen in game when written; needs a new game.
