# Noria water outlet

The Noria (`1404000212`, `data/graphics/buildings/orient/noria2/s_noria.cfg`) hands its water to the canal through a
stone basin on its house wall instead of the two DLC10 metal pipes it had before.

`node build.js` (Node, the extracted vanilla tree on `D:\anno_data\1800`). It is re-runnable: it removes what it added
before, so tune the constants at the top and run it again.

## What it makes

- `rdm/s_noria_basin_lod0.rdm`: the round basin of Enbesa's Water Pump (Meta 113 of `riverslot_waterpump_main_01_lod0`),
  half inside the house wall under the blind arch. Its uvs are re-mapped onto the Orient canal's stone atlas
  (`canal/maps/canal_system_orient_diff/norm`), so it has the canal's coping blocks and courses and follows any change
  to the canal skin. One canal tile is wrapped around each mirrored half; the halves meet in a joint at the front.
- `rdm/s_noria_basin_water_lod0.rdm`: the basin's water disc plus a water strip in the spout (the Noria pool's material).
- `rdm/s_noria_spout_lod0.rdm`: the framed pouring end of the pump's wooden connector trough, sticking out of the wall
  above the basin.
- The house is an open passage, so nothing may reach through its wall: basin, water and spout are cut off at
  x -1.57 (`WALL_CLIP`), inside the wall's thickness. The first version kept the whole basin and its back and water
  showed inside the archway (user, 2026-12-10).
- `rdm/s_noria_canal_pipe_lod0.rdm` + `_water`: the whole connector trough from the basin rim to the canal tile.
  Shown only while a canal is connected (`VISIBILITY_TRANSFORM`, condition 67108864, as in the vanilla pump).
- Particles: `basin_stream`/`basin_foam` (spout into the basin, no condition) and `canal_stream`/`canal_foam` (trough
  into the canal, connected only). They are the two systems the vanilla pump uses where its trough pours into the canal.
  Like every effect of the Noria they stop in its idle sequence (1000, `DisableEffects`).
- `s_noria.ifo`: `irrigation_connector` on the tile in front of the basin (-2.5 / 1.5; it was -2.5 / -0.5).

Every piece is baked into its mesh at its final place with an identity transform, because the Noria's materials use
`ADJUST_TO_TERRAIN_HEIGHT` 1, which drops a MODEL's transform Y. Particles use `AdaptTerrainHeight` 1 (vanilla does
that for chimney smoke on adapted buildings, so their height is kept).

## Numbers

- House wall: outer face a flat plane at x -1.71, z 0.77..2.55 (the arch is only painted). Arch: z 1.11..2.25, top at
  y 0.8. Inner face (the passage): x -1.52 near the floor, leaning in to -1.46 at y 0.55 and -1.38 at y 0.7.
- Basin: centre -1.72 / 1.5, outer radius 0.32..0.37, rim at y 0.23, water at y 0.19.
- Canal pieces: rim outer half width 0.25..0.28, inner 0.18, rim top y 0.078; an end piece closes 0.25..0.29 from the
  tile centre. So the canal's rim starts 0.21 outside the Noria's footprint and the trough ends on the tile centre.
- The pump's trough runs 1.0 from basin centre to connector; here there are 0.78, so it is squeezed along its length (x0.70).
- `waterfall_falling_white_new.rdp` falls 7.3 units and steps 0.3 forward at scale 1; `waterfall_bottom_foam.rdp` has
  its sprites 2.19 units above its origin and spreads 1.3..1.4 sideways.

## River Noria

`../river_noria/make.js` builds the River Noria from this cfg. Its connector is a fixed point of the river slot, in
front of the pool, where there is no wall for a spout. It therefore removes this outlet again and puts the two metal
pipes back (`../river_noria/dlc10_pipes.cfgpart`); its output is unchanged.

`cfglist.js` holds the text-level list editing both scripts share.
