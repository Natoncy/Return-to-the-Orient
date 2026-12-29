# Why ocean disappears when the camera moves
The rule by which the game leaves out ocean squares, and the only cure that worked. Relevant for maps with little or narrow open water.

## Symptom
Narrow or small ocean vanishes at some camera positions: all water on one side of a straight line gone, the line jumping by
16 tiles as the camera moves, back in the frame the camera's own position reaches open sea. What shows instead is the bare
ground: the island's sea floor texture (Arctic `p_underwater_01`: turquoise) or, in cells no island owns, the game's own grey
sea floor.

## The rule (read from the program, reproduces a screen recording exactly)
- The ocean is a tree of squares. The top square is centred on the camera's OWN position (not on what it looks at), snapped
  down to the smallest square's size, and as large as twice the view distance. A square is split in four while it covers
  enough of the screen.
- Before a square is used or split, nine points of it are tested: corners, edge middles, centre (the far edge counts as
  size - 1). A point passes if it lies outside the map or in a marked block of the "water table". No point passes: the
  square and everything in it is not drawn.
- The water table is built whenever islands load, with levels of 8, 16, 32, 64 tiles (128 exists, unused). An 8 x 8 block is
  marked when one of its height samples (every tile corner and tile centre, both edges included) is at or below 0.025; a
  larger block when one of its four smaller ones is.
- A sample's height is that of the first island in map order whose 8 x 8 cell is active there: its rd3d
  `Terrain/CoarseHeightMap` (two nodes per tile, interpolated). Where no island has the cell: -12, so water.
- Level used: squares of 8 and 16 test blocks of 8, 32 tests 16, 64 tests 32, everything from 128 up tests blocks of 64.

So squares up to 128 always find their water. Squares of 256 and more are tested at points 128 or more apart against
64-tile blocks and miss thin water. Vanilla maps always have open sea under one of those points. On a map that was almost
all land with a sea arm two blocks wide, 904 of 4096 camera positions lost water.

## What does not matter (all tried or read in the code)
Water maps (WaterInfos / WaterFlow), the gameplay `Water` grid, node bounds, active cells, the island order, the size of the
playable area. Nothing invisible can cure it: the heights the table reads are the heights the ground is drawn from (terrain
shader: CoarseHeightMap + page detail of at most 1 m).

## The cure: probes (confirmed in game)
- Every square of 256, 512 and 1024 that holds water must have at least one marked block under one of its nine points,
  wherever the camera stands. (2048 and more always reaches outside the map or into the open sea; on maps larger than 2048 tiles test 2048 as well.)
- Compute the smallest set of land blocks that achieves this (a set cover; 32 blocks on that map, 30 of them outside the
  playable area). In each, pick the lowest tile and write 0 into the ONE CoarseHeightMap node at that tile's centre.
- That tile's ground funnels down to sea level; nothing around it moves. Leave gameplay heights, meshes and height pages
  untouched. In game nobody noticed the funnels (ground there was 2.9 to 55.8 high, median 14).
- Check offline: rebuild the table from the written island files, run the nine-point test for every camera position on the
  16-tile grid, count positions that lose water: must be 0. Repeat after any change to coast, sea or tile layout.
