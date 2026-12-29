# World map markers and ship routes

Coordinates of the world map, session markers and their rotation, and how to write ship routes to and from a new session. Formats were measured on vanilla files and on Return to the Orient, whose routes work in game. Points marked untested were only checked in the files.

Camera limits: [cameras-and-world-map.md](cameras-and-world-map.md). Terrain models: [world-map-meshes.md](world-map-meshes.md).

## Costliest traps

- A session without splines has no ship routes to it. Both directions must be written.
- Writing the way back as the same line reversed puts both ships on one line. Vanilla keeps right.
- A spline name must exist only once across all loaded files.

## Files and coordinates

- `data/graphics/ui/3d_objects/world_map/world_map_01.fc` holds dummies (markers) and splines, `world_map_01.cfg` the terrain models. A mod patches them with `world_map_01.fc.xml` and `world_map_01.cfg.xml`, often through an include. Read the vanilla `.fc` with `AnnoFCConverter -r file.fc -o out.cf7`.
- **x higher = further west (left on screen), lower = east. z lower = further north.** Water plane y = -0.18164 (vanilla spline points -0.181641).
- Marker positions:

| Session | x | z |
|---|---|---|
| Old World | -0.8 | -0.3 |
| New World | 16.1 | 10.5 |
| Arctic | 14.2 | -17.1 |
| Enbesa | -8.2 | 14.5 |
| Return to the Orient | -17.8 | 12.2 |
| New Horizon (Asia) | -19.976 | -2.404 |
| Kingsgrove | 21.2 | -5.7 |
| Another session mod | -22.1 | 5.4 |
| Another session mod | -14.7 | -14.5 |
| Another session mod | +33.4 | 1.5 (far west) |

- **Finding coordinates:** render a top-down map with a grid from the world map's rdm models and dds textures and mark the spot there. That is far more precise than an in-game screenshot.

## Markers

- A marker is a dummy named `<session GUID>_0` in a group of the same name, under `/DummyRoot/Groups`. Session and expedition slot have one each. (Another source also names plain `<session GUID>` for the group.)
- Vanilla markers without any spline (24762, 24804, 1975, 5884) are decoration.
- **Rotation:** the game uses the dummy's `<Orientation>` quaternion, a standard rotation about +y by a: w = cos(a/2), y = sin(a/2). `<RotationY>` is -a in vanilla files; keep both in step.
- In `clickable_moderate_02` (`world_map_kontor_moderate_2.rdm`, 10 meshes, quay = mesh 8) the main pier points along model +x, the town is at -x. Compass bearing of the main pier: a = -135 degrees -> south-east, -90 -> south, 180 -> east (checked against a screenshot).
- Further markers can come from other installed mods, including the mod.io folder. The mod loader's log (`Documents/Anno 1800/log/mod-loader.log`) lists what is loaded. The camera's west and east limits may be set by another mod, so a marker far out can be off screen.

## Spline format

- Entries of `/SplineData`, key and `Name` = `<from GUID>_<to GUID>` (session GUIDs), one per direction.
- Vanilla: 85 keys, all starting at a session, few `ControlPoints`, dense `ApproximationPoints` (about 0.12 to 0.27 apart), `SegmentLength` 0.25, a binary `ApproximationMapping`.
- Exact way: `ApproximationPoints` = the clamped uniform cubic B-spline of `ControlPoints`, resampled at equal arc length. `round(length / 0.78)` segments reproduce one mod's file to 1e-5.
- A simpler shape that works in game (Return to the Orient): `ControlPoints` = `ApproximationPoints`, an empty `<ApproximationMapping />`, numeric `Id`s of your own, both directions, for the session **and** the expedition slot.
- Splines start and end 0.3 to 1.3 units from the marker dummy, not on it; let them end just at the piers. Routes to one marker can share a junction control point before the last leg. When a marker moves, redo the ends of all its splines.
- Some mods' splines run backwards. When reading them, count only ends within 2.5 units of the marker.
- Travel times and arrival sides are not here but in the session assets' `TransferData`: [session-setup.md](session-setup.md).
- Routes to sessions of other mods contain those mods' GUIDs as spline names. That is harmless when the mod is absent.

## Two lanes per route

- Vanilla pairs lie 0.4 to 0.6 apart, always right-hand traffic (each lane right of its own heading). Return to the Orient: 0.6 to 1.0, right-hand.
- Recipe: keep one middle line per route and write each direction 0.22 to its right. Shrink a lane by the room it has on its own side (coast clearance about 0.2). On a river both lanes become one; let them merge over about 1.5 units.
- To check a pair, compare `a_b` with `b_a` by point-to-polyline distance.

## Making routes automatically

1. Render the world map top-down from its meshes and mark land where the mesh is higher than -0.18164.
2. Path-find over water with a cost that rises near the coast (used: 8 cells per unit, extra cost below 0.75 units from the shore, up to 6 times).
3. Smooth to a few control points, draw a centripetal Catmull-Rom curve, resample every 0.25 units, then write the two lanes.
4. Start about 0.9 units from the own marker, end where existing routes to that destination end (within 2.5 units of its marker).
5. A marker that stands inland, for example at the head of a river: end the search at the coast and copy the land part of the other mod's own spline, heights included. Otherwise the ship cuts straight over land. Fallback: nearest shore plus one straight last leg.
6. If the tool scans installed mods for markers and routes, drop your own splines first. Otherwise your routes feed back into the search and drift.

`xmltest3` patches `.fc` files as well: `xmltest3.exe -v -o <out> <vanilla world_map_01.fc> <patch .fc.xml>` (not together with `-s`).

## Sharing world map changes between mods

One shared submod with one include file per session mod (`world_map_01.cfg.<name>.include.xml`) and a main file that holds only `<Include>` lines avoids conflicts between bundles. That is better than each mod overriding the same vanilla `.rdm`.
