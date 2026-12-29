# World map terrain meshes

How the world map's terrain models are built, how to add land, defects found in the Kingsgrove terrain and the fixed copies in `shared_misc/shared_mod_worldmap` (Return to the Orient repo), and what to check when world map terrain renders wrongly.

## Terrain models

- `world_map_01.cfg` lists `.rdm` + diffuse texture. The `_1.dds` (BC7) opens with Pillow.
- Vertices are `P4h_N4b_G4b_B4b_T2h`, 24 bytes. A valid new model can be written by patching the pointers and counts of a vanilla file; `rdm4` reads the result. In the Meta block: vertex block at pointer 3, index block at 4, groups (start, index count) at 5; count and element size stand 8 bytes before each block;
  bounding box = 6 floats at Meta + 28; tail pointers at file offset 36 and at tail + 8 / + 44 / + 48. More in [rdm-files.md](../models/rdm-files.md).
- **Half-float positions:** 0.03 units apart beyond x = 32. Build far-off models around a local origin and place them with the cfg `Transformer`.
- `world_south_america.rdm` is mirrored: each island exists twice.
- **Adding islands:** cut single islands with a strip of sea floor out of a vanilla mesh, turn and move them, and keep their UVs so they use the vanilla texture and material. Add them with an `add` ModOp to `/Config/Models` in `world_map_01.cfg.xml`.
  Let the outer edge of the sea-floor strip sink about 1 unit below the water (y = -0.18164) so it fades out.

## Grey patch in the corner

**Symptom:** a flat grey area (about RGB 91/101/110) in the bottom left corner of the screen on the world map, only with the Kingsgrove terrain. It depends on the view and goes away when the camera moves down.

**Not the cause:** missing water in the map corners. Vanilla has planet-water tiles only in the centre and on the 4 sides. Extra corner tiles had no effect and were removed.

**Defects found in the terrain meshes of the Kingsgrove mod** (ModID `KreitaniTaludas_Kingsgrove`):

- All five meshes (`world_north_america`, `02`, `03`, `world_south_america`, `world_south_america_02`) had a placeholder bounding box of −1.94..1.97 in the Meta entry (+28..+51) instead of the mesh's real size. Vanilla meshes have real boxes. The suspected effect is that whole terrains get culled depending on the camera.
- `world_north_america` had 13 stray vertices and `02` had 7, at x ≈ −49 (the rest is at x 15–65). They stretched 36 triangles about 65 units under the Old World at y −1.8.

**Fix:** rewrite the files in place at the same size. Compute the real box from the used vertices and make the stray triangles degenerate. The patch is gone in game. Which of the two fixes did it was not isolated. The bounding box is suspected.

## How the shared mod ships it

- `shared_mod_worldmap` contains the fixed copies under the same paths. It loads after Kingsgrove (`LoadAfterIds`) and relies on the later mod's file winning for the same path.
- `world_map_01.cfg.kingsgrove.include.xml` first removes Kingsgrove's four models by FileName (`remove` with `AllowNoMatch`) and then adds its own, so each model is drawn once. Checked with xmltest and `-p` for Kingsgrove: 21 models.
- Its `modinfo.json` has names and descriptions in 11 languages. It currently says version 1.0.0. Raise it when you change files, because the higher version of a shared mod wins.

## Orientation

On the world map screen, left is +x (west) and down is +z (south); the x axis of an rdm4-bin glTF is the same as in `.fc` files. An earlier note said right is +x. That contradicts the marker positions (New World 16.1, Old World -0.8, Asia -20), the camera limits and a marker checked against a screenshot.
Coordinates and markers: [world-map-markers-and-routes.md](world-map-markers-and-routes.md).
