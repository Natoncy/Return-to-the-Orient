# Orient intro and shared world map mod

The Orient's intro movie and camera sequences, and `shared_mod_worldmap`. General rules: [cameras-and-world-map.md](../anno-modding/sessions-and-world-map/cameras-and-world-map.md).

`AI/` = `data/config/export/main/asset/assets_includes/`.

## Camera sequences

- `data/sessions/maps/orient/gamedata_patch.xml` defines sequence **52 "Intro"** (Length 1622, camera 6) and **53 "MidIntro"** (Length 5400, camera 7). It includes the keyframes from `autokeyframes_kahina.include.xml` and `autokeyframes_islands.include.xml`. Both sequences are baked into `orient_wadi_al_zahir.a7t`.
- No asset, trigger or script plays them at the moment. A CameraSequence asset with a scripted Lua intro and music existed for a day and was never committed.

## Intro movie

`Video` asset **1404005227** `Movie_Orient_Intro` in `AI/assets_session.xml`, file `data/ui/video/expedition/intro.bk2` (Bink 2, 1920x1200, 60 fps, 1902 frames).

| Trigger | File | Does |
|---|---|---|
| 1404001001 | `AI/triggers/assets_enter_session.xml` | regular single-player game: plays the movie, names Kahina's island |
| 1404005234 | same | "Multiplayer": not creative; only names the island. The movie does not play in multiplayer |
| 1404005232 | same | creative: names the island and runs the actions of the movie-end trigger at once |
| 1404005229 | `AI/triggers/assets_cutscene_end.xml` | after `MovieFinished`, not in multiplayer: title notification, delayed music 1404000854, unlock 1404000859, discover Kahina's island |

- **Convention: the movie plays only in regular games, not in creative mode.** `MovieFinished` never fires there, so 1404005232 repeats the actions (without the movie and the title). **Keep the two action lists in step.** The creative branch was untested in game when written.
- Voice lines start at 190 / 8500 / 13200 / 22500 ms (the third was moved from 12766 because the English second line lasts 4.61 s). Chain: AudioText 1404009605-608 -> Audio 1404009601-604 -> bank 1404009600. They are Al Zahir's Anno 1404 lines 8100050, 8100051, 8101401 and 206473.
- Portrait **1404009610**: a full Portrait asset in the main mod, because the shared portrait submods load after it. It has its own `data/graphics/portraits/1404/al_zahir_intro/al_zahir_intro.cfg/.ifo`; meshes, animations and textures are the shared `al_zahir` files. MODEL transforms and bounds are shifted x +1.6 (right) and y -1.2 (down).
- Its name is an own Text, **1404009611**, "Governor Al-Zahir the 12th" (13 languages).
- Subtitles and portrait were confirmed visible in game.

## Shared world map mod

- `shared_misc/shared_mod_worldmap` (ModID `natoncy_shared_mod_worldmap`, loads after New Horizon's session mod and Kingsgrove). This repo holds the master copy.
- Identical copies ship in three other mods, each as `shared_misc/shared_mod_worldmap/` under that mod's own SharedGroup `shared_misc/modinfo.json`, which its main modinfo lists in `ModDependencies`.
  **Copy every change to all three and raise the Version**, since the highest version wins.
- Limits: center -5.5 / -1.5, pan 17.5 / 15.5. Reason for own limits: New Horizon's did not reach the eastern sessions, went too far west and showed the edge of the arctic terrain in the north. The New World at x 16.1 now lies 4 outside the west limit, and the far western session at x +33.4 is outside too. Not tested in game when written.
- To tune, change only Center and Pan. **The start position stays untouched by convention.**
- **Convention: the shared mod holds only the camera limits and the terrain** (`world_map_01.cfg.[name].include.xml`, `rdm/`, `maps/`). **Ship routes belong to each session mod**, in its own `data/graphics/ui/3d_objects/world_map/world_map_01.fc.xml` after the marker dummies.
- Route splines when this was set up: Orient 88, three other session mods 26, 118 and 112. Two of those generate theirs with their own build scripts. The full builds were not re-run after the routes moved out of the
  shared mod; only the generated splines were compared with the file.
- The Orient's file has 4 splines to and from session 1863521100 of another mod in its last ModOp, Ids 22050043/44: a clamped cubic B-spline of the ControlPoints, resampled into round(length / 0.78) equal segments, y -0.181640. Untested in game.
