# Terrain height, pages, meshes and the active map

What the game draws as ground, where heights are stored, how much detail it needs to look sharp, and the rules for land larger than one island. Read before writing height data of any kind. `<extracted>` = the unpacked vanilla game data.

## Costliest traps

- Terrain height lives in five places. Change all of them, or the ground sits up to 1 m off what buildings stand on.
- Drawn ground is a sum of two sources. Editing one without keeping `page - coarse` leaves the ground off the build grid.
- The active map rectangle must be the exact bounding box of the active map grid, and no terrain mesh may reach outside it. Otherwise edge textures smear over the sea, but only at some camera distances.
- Height pages without fine detail look like smooth domes and "pixelated" mountains, even when the coarse heights are right.
- `.ctt` pages are a pyramid. Mirroring each level separately with `s -> w - s` is wrong and only shows as bad shadows on slopes ([mirroring-stretching-carving.md](mirroring-stretching-carving.md)).
- `.tmc` normals and tangents are stored as (z, y, x), not (x, y, z).
- `<extracted>/shaders` is ground truth for anything the renderer does. Read the shader before correlating data.

## Where terrain height is stored

| Place | Type and unit |
|---|---|
| rd3d `Terrain/CoarseHeightMap` | int16, 1/256 m, `2S+1` vertices per row (2 samples per tile) |
| rd3d `Terrain/Levels/*/MinYArray`, `MaxYArray` | int16 floor / ceil in metres of every terrain node on every level |
| gamedata `TerrainManager/HeightMap` | int16, 1/128 m |
| `.tmc` mesh vertices | uint16, `32768 + h * 256` |
| `.ctt` height pages | uint16, `32768 + h * 256` |

Props and placed objects carry their own absolute y and must be moved with the ground. Nothing may reach 128 m (int16 limit of the coarse map).

## The height rule

```
lo = rd3d Terrain/CoarseHeightMap, read bilinearly
hi = clamp(page - lo, -1 m, +1 m)                       (8 bits, computed when a page loads)
drawn height = lo + hi
```

- `lo` is also the build surface: build grid, buildings, objects and terrain shadows use it alone.
- `.tmc` vertex heights are not what is drawn: the y is overwritten in the domain shader. Keep them consistent anyway. The far LOD does use the `.tmc` normals; the close view is lit from the `.ctt` pages.
- Sources: `dsTerrain` in `shaders/include/terrain.fxh`, `csFinalHeightMapCompaction` in `shaders/fx/terrain_compress.fx`, `TERRAIN_COMPACTED_HEIGHT_MAP_RANGE` in `shaders/include/functions_terrain.fxh`.

| Coarse edited, pages ... | What you see in game |
|---|---|
| not touched, edit under 1 m | old ground; buildings float or sink by the edit |
| not touched, edit over 1 m | ground follows but is exactly 1 m off, however large the edit |
| patched slightly wrong | a few cm to dm off on slopes, worse when zoomed out |

Explanations that were tried and are wrong: "the `.tmc` mesh is what renders"; "pages count double, write half the change"; "the half-unit rounding of the gamedata height matters" (under 4 mm).

## Height pages (`.ctt`, folder `normalmaps/`)

Despite the folder name they are height pages.

- File: `"_CTT"`, uint32 inflated size, zlib of a FileDB v1 document: `Downsampled` 66 x 66 (uint16) plus quantised delta levels of 528, 264 and 132 texels.
- Quantisation bits 6 / 7 / 8, scale factors 2048 / 1024 / 512: one step is one height unit on every level, so the ranges are +-32, +-64 and +-128 units.
- A page is 512 texels plus 8 border texels per side, vertex based. Finished texel `t` lies at `origin + (t - 8) * texelSize`.
- **Decoding**, coarse to fine, taken from the game's shaders: `L[n] = bicubic_upsample(L[n+1]) + dequantise(Deltas[n])`, Catmull-Rom, sampled at `x * 0.5 - 0.25`, mirror-once at the edges;
  `dequantise(q) = (q - 2^(bits-1)) * 65535 / (Scale * 2^(bits-1))`.
- Texel `s` of pyramid level `k` sits at fine coordinate `2^k * s + (2^k - 1) / 2`, so the base grid is offset by 3.5 fine texels. Treating it as `8i - 8` gives errors that grow with every LOD level.
- Vanilla ships levels 0 and 1 (32 and 16 texels per tile). Close-up terrain normals come from them.
- The page grid is sparse on every level. Flat land and open water have no fine pages and are drawn from `lo` alone. That is not a missing file.
- Some Arctic islands ship zero-byte `.ctt` files. Handle them. New Horizon's Asia islands ship no height pages at all.

### Changing pages

- To move existing ground, change the base and each delta level so that `page - lo` stays the same. Synthesis is linear, so this works without decoding. Shortfall where a level runs out of range can be fed back into the base over a few passes.
  Always start from the shipped pages plus the total change, so repeated saves do not drift.
- As the delta use the **bilinear reading of the changes made to the coarse samples**, not your analytic shape; the shape leaves mismatches.
- Encoding from scratch clips on steep coarse pages; prefer moving the existing levels. Re-encoding completely with least-squares coarse levels plus error feedback kept 99.9 % of texels within 6 mm.
- "Clean" pages (base = new heights, every delta at its midpoint) reproduce the coarse field to 1-4 cm on level 0 and remove all old fine detail.

## Fine detail and tessellation

The game tessellates by the page deltas, not by slope (`csComputeGranularityMap` in `terrain_compress.fx`): the maximum over all mips of `|dequantised delta| * 2^-mip`, times 8192, to the power 1.5, then multiplied by the projected edge length factor.

| Granularity | p50 | p90 | share >= 1 |
|---|---|---|---|
| Vanilla Arctic island `colony03_a01_01` | 0.12 | 0.82 | 9 % |
| Converted terrain without fine detail | - | 0.30 | - |
| Same terrain with a 32 texel/tile detail layer | 0.04 | 0.82 | 9 % |

- Too little detail in the pages = too little tessellation = visibly "pixelated" geometry. Pages written as an upsample of 8-per-tile data give smooth dome mountains, or a faceted look with square shadow patches where the ground is rough.
- With nothing on top the game draws straight lines between nodes, and every half tile gets its own flat light. For smooth generated ground fill the pages with a smooth (Catmull-Rom) curve through the nodes.
- For ground copied from vanilla or another game always write the fine levels. Blurring the ground instead looked too smooth.
- Recipe: keep a separate detail layer `level0 - bilinear(8 per tile)` as int8 (1/400 m per step is enough for vanilla patches, 1/200 m for steeper sources) and add it when levels 0 and 1 are written. Carry it along when copying terrain patches.
- Vanilla smooth ground has about 4 mm of noise, which is why its median is higher.

## Active map

- One bit per 8 x 8 tiles. Stored twice and must agree: `.a7minfo` `ActiveMapGrid` + `ActiveMapRect`, and rd3d `Terrain/ActiveMap`. Bit order: [island-files.md](island-files.md).
- `ActiveMapRect` = bounding box of `ActiveMapGrid`. True on every vanilla island checked.
- The vanilla mask is larger than the land, because harbours need the water margin (for example 1335 active blocks against 611 with land on `colony02_l_06`). Every block with land must be inside.
- Active cells are the cells that carry a mesh: rd3d `HasMeshArray` equals the active map on every level, and at every mesh level the triangles cover exactly the active cells.

### Symptom: ground "stretched to infinity" depending on the camera

- Cause: terrain mesh nodes written as full regular grids. On coarse levels (7-10) they reached up to 448 tiles past the island. Vanilla meshes never leave `ActiveMapRect` on any level.
- Past the island the shader takes the session height, but the island's material map is clamped to its edge (`terrain_baking.fx`), so the edge texture smears over the sea and over neighbouring islands. Only far-zoom LODs show it.
- Fix: clamp every mesh node's vertices to the rectangle. Making the rectangle equal the bounding box of the active map is needed too, but did not cure it alone.

## `.tmc` meshes

- 32 x 32 nodes per chunk; node size is `2^level`. Levels below `MinMeshLevel` (2 on all islands inspected) hold no geometry.
- Vertex, 16 bytes: x, height, z as uint16 (x and z absolute, in 1/32 units, truncated), U as uint16, normal bytes + V low byte, tangent bytes + V high byte.
- Normal and tangent bytes are world **(z, y, x)** (127.5 = 0), verified against triangle normals. Tangent = `normalize(cross((0,0,1), normal))`, in vanilla always about -x.
  The wrong order shows only when zoomed out, as dark shadow blotches.
- U / V = exact position inside the node's vertex bounding box.
- Each node is a surface patch plus a skirt: the border ring repeated 41 units (0.16 m) lower.
- `GroundObjects` = baked grass: absolute float x, z on 1-unit corners, plus a rotation byte.
- `UsedMaterialBits`: see [ground-materials-and-reskinning.md](ground-materials-and-reskinning.md).
- Vanilla uses adaptive tessellation. A uniform grid also works and has no cracks, but is 2 to 8 times as large at levels 2 and 3 on large islands; see the next section.
- Use full mesh density (a vertex per height sample) where the camera gets close; half density broke narrow scarps into blobs. A 512-tile island: 106 MB of meshes at full, 40 MB at half, 20 MB at a quarter density.

### Keep the chunks light, or the ground is blurry up close

Read in the code (build 2024-11-11), sizes measured; that light chunks cure the blur of a heavy island is not confirmed in game.

- A ground node is split into its four children only if their chunks are loaded. Until then the parent is drawn, shape and texture: ground like smeared paint and flattened cliffs with straight edges, while trees and rocks stay sharp.
- At most 3 chunks load at a time, level after level. The game keeps 80 MiB of chunks for all islands of all loaded sessions and drops the least recently used ones, except those whose nodes cover 128 tiles or more.
- So the size of one chunk and the sum of what one view needs both count. Crown Falls has 1.3 MB per chunk at level 2, 2.8 at level 3, 4.1 at level 4; `moderate_l_01` has 0.6, 0.6 and 1.4.
- Vanilla's meshes miss the coarse height map by this much (largest miss per node, 75 % of the nodes): 0.2 to 0.3 m at levels 2 and 3, 0.4 to 0.6 at 4 and 5, 0.7 at 6. A grid per node with the fewest cells (2, 4, 8, ...) that keeps to these values halves the size of a uniform one.
- Decoration islands far from the playable area need only a quarter of the density.

## Several islands as one land

### Limits

| Limit | Value |
|---|---|
| Island size | at most 768 tiles; larger land = several equal square island files edge to edge. Only one file is one settleable island |
| Islands on a map | at most 127, decoration included |
| Placement | on the 8-tile grid; an island off the grid is not drawn |
| Island size, resized | a vanilla template island can be rewritten at any size that is a multiple of 64 |
| Height | nothing may reach 128. Keep peaks <= 127 or squeeze them smoothly under a ceiling |
| Buildings | ground of 60 and more breaks building heights, see [building-height-above-60.md](../engine-and-exe/building-height-above-60.md) |
| Session size | sessions with map sizes from 1920 to 3072 loaded |

### One ground per cell

- **Terrains cannot be stacked.** The game has one ground height per place and takes it, per 8 x 8-tile cell, from the island that is active there. Where two island squares overlap, one of them loses its ground, although both terrains may be drawn.
  Laying a snow plain or mountain under raised islands failed twice in game.
- So neighbouring terrains must be a mosaic: cut the background out where an island's cells are active, and give both the SAME heights, node for node, along the border. (For a grid of split maps this was only compared in files; a visible join was never reported.)
- Pages have 8 border texels per side and normals look half a tile around: hand the exporter the neighbour's ground at a seam, and use the same smoothing curve on both sides.
- Let an island keep its vanilla active cells and carry the surrounding ground over its old outer sea. Ground runs from the island's shore to the surrounding height within a short skirt (6-24 tiles, longer where the heights differ more).
  Do not start the skirt on the old sea floor: it leaves a moat. Wide flat discs round the islands look wrong.
- Where the old sea becomes ground, remove what stood in it (ice floes, icebergs, coast splines, sea spawn areas, quest objects), otherwise it floats. Set its AreaIDs to 1, or it becomes buildable.
- Leave some distance (16 tiles were used) between the active cells of two islands so that terrain stays between them.
- Heights and mirroring are baked into the island files; the map template has no per-placement height. Another height or mirror = another full copy of the island (600-800 MB for a continent).
- Outside island meshes the session draws nothing as ground. The open sea floor was at -10 m (int16 / 256) in a session made this way.
- Vanilla places continents (Manola `colony01_c_01`, the Arctic continent `colony03_a03_01`) once, flush in a map corner, as one quarter. The game is taken to mirror it beyond the border, which makes it look four times as large. Only the placed quarter is stored. Continents may leave the playable area.
- Terrain must run on far beyond the playable area or the player sees where it ends: 208-312 tiles were not enough, 512 was used next.
- Minimap, trade map and ship paths need extra care on such maps: [minimap-and-map-pictures.md](../sessions-and-world-map/minimap-and-map-pictures.md). Oceans with little open water: [ocean-drawing-rule.md](../engine-and-exe/ocean-drawing-rule.md).

## Heightmap images

Encoding that worked for full-detail exports of all 301 shipped islands: 16-bit grey, `metres = (pixel - 32768) / 256`, 32 px per tile, size `tiles * 32 + 1`, so pixel `16 * j` is coarse sample `j`. Row 0 is the high-z edge, which matches the game's `mapimage.png`; the stored grids start at low z.
Use the finest page level present at each point.
