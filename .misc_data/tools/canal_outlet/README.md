# Canal inlets of the Watered consumers

The Acid Plant (`1404000883`, `heavy_orient_04`), the Fire Department (`1404000376`, `emergency_station`) and the Bath
House (`1404000149`, `bath_house`) take water from a canal through their `watersupply_connector`. Their two DLC10
metal pipes (`bath_house/rdm/pipe_b1_lod0.rdm`, still used by the Elmore mixer) are replaced by:

- the stone basin of the Noria's outlet (`../noria_basin`), skinned with the Orient canal's stones, on the wall;
- the water feed of the vanilla Enbesa fire station (`institution_colony02_02`): two pieces of the pump's wooden
  trough, one standing upright in the canal against its end wall and one from its top over the basin, a stream
  pouring into the basin and foam where it lands.

`node build.js` (or `node build.js acid fire bath`). Re-runnable: it removes the pipes and its own blocks, then adds
four MODEL blocks at the end of `<Models>` and two PARTICLE blocks at the end of `<Particles>`. Every other block of the
cfg keeps its bytes. Needs the extracted vanilla tree on `D:\anno_data\1800`.

## Conditions (as in the vanilla Enbesa fire station)

| piece | file / name | shows |
|---|---|---|
| basin | `rdm/outlet_basin_lod0.rdm` | always (a dry basin) |
| both wooden trough pieces | `rdm/outlet_trough_lod0.rdm` | canal connected, `VISIBILITY_TRANSFORM` 67108864 |
| basin water | `rdm/outlet_basin_water_lod0.rdm` | the building gets water, 4096 |
| trough water | `rdm/outlet_trough_water_lod0.rdm` | 4096 |
| stream, foam | `canal_outlet_stream`, `canal_outlet_foam` | 4096 |

4096 is what vanilla uses for its fire station's water plane, stream and foam. So a canal that is connected but has no
water shows the trough and an empty basin.

## Placement is measured

Rays into the building find the wall (lateral offsets ±half, heights 0.3/0.5/0.7, ignoring the old pipes and this
outlet). The basin centre sits 0.01 in front of it, turned to the wall's normal, and is cut off 0.14 inside the wall.
The trough is built in the vanilla fire station's frame around the connector:

- upright piece at 0.2 from the connector towards the building, from 0.31 below ground (the canal bed) up to the
  horizontal piece's top;
- horizontal piece from 0.17 (inside the upright piece) to its pouring end, with the vanilla 2.2 degree slope towards the
  basin and its bottom 0.006 above the basin rim (0.229). That is about 0.13 higher than in vanilla, whose basin is lower;
- pouring end 0.15 from the basin centre towards the canal (scaled with the basin), moved out until the trough's corners
  are 0.03 in front of the wall;
- trough line on the connector axis, moved sideways towards the basin centre by at most 0.1 (vanilla: 0.11);
- stream and foam: vanilla rotation and scale (0.103), foam 0.2 behind the stream on the basin water.

| building | connector | wall | basin | trough |
|---|---|---|---|---|
| acid plant | -0.5 / 2 (+z) | flat, z 1.356, turned 3.4 deg | full size | pouring end 0.48 out, length x0.53 |
| fire department | -0.5 / 3.5 (+z) | flat, z 2.507, turned -14.6 deg (the building is turned) | full size | 0.83 out, x1.13 |
| bath house | -0.5 / 3 (+z) | inside corner of the dome hall's 45 deg side face and the recessed wing wall, beside the door | 0.97, centre -0.63 / 1.97 by hand (user sketch), facing the corner's bisector | 0.10 beside the connector, 0.83 out, x1.12 |

Bath house corner: the basin rim runs from the front (door) face's corner (-0.40, 2.246) round to the wing wall's first
pillar. That pillar is only 0.15 thick with the arcade passage behind it, and its arch opens at about x -1.05, so the
basin ends at x -0.98 and cuts only 0.07 into it (`basin.clips`); the side face still gets the usual 0.14.

The script stops if a wall is not flat (bend > 0.03, lean > 0.05), or if the stream or foam would miss the basin.

## Other buildings with a connector

- Elmore mixer (`heavy_orient_05`): keeps the metal pipes (user, 2026-12-10).
- River Noria (`noria_river` + `station`): `irrigation_connector`, keeps the DLC10 pipes (see `../river_noria`).
- Noria (`noria2`): a water source, with its own outlet (`../noria_basin`).
