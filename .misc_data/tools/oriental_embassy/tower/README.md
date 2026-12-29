# Embassy tower

Own tall model for the Oriental Embassy 1404009400. No 1404 or vanilla geometry. Footprint 6x4, street at game -z (Blender -y),
17.3 units high, one 2048 atlas that tiles along u. Untested in game.

## Rebuild

1. `python3 paint.py <layer dir>` paints the atlas layers (needs Pillow). Layout: `regions.py`.
2. `python3 build_textures.py <layer dir> <texconv>` writes `maps/oriental_embassy_tower_*.dds` and the ground diffuse (half a minute).
3. `python3 export_mesh.py` writes `rdm/oriental_embassy_tower_lod0..3.rdm` from `model.py` (plain Python).
4. `blender -b --factory-startup --python render.py -- <layer dir> <out.png> <view> [samples] [scale %] [lod]` renders a preview. Views: main, front, back,
   portal, crown, night, top, slope (on a hillside). **With a lod it draws the shipped `.rdm` and DDS files**, culls back faces and prints a check of winding, tangents and flag bytes.

The `.cfg` and `.ifo` are edited by hand. When the outline changes, fit the hit boxes, `BoundingBox` and `MeshBoundingBox` too.
`source/` holds the ground diffuse of the old embassy, the paving that `build_textures.py` puts the shadow on.

## Design

It stands in the Old World, so Ottoman-European historicism for a cold climate: sandstone and brick, slate roofs, dormers, chimneys,
glazed windows, turret clocks, clipped yews. No palms, no open terraces.

Roof colours in the Old World are taken: engineers blue, investors green, New Horizons magnates grey. So all domes are gilded, with cobalt only as an accent.

Heights measured from the vanilla LOD0 meshes (floors stacked by their `nextFloor` dummies, small roof props not counted): engineer skyscrapers
level 1 to 3 = 4.6 to 9.2, investor skyscrapers level 1 to 5 = 5.4 to 13.9, monument (`monument_05_04`) 23.8 with its spire. LOD0 triangles: level 5 has 26,000 to
37,000, the monument 53,000. Skip `mining_blocker` and `bbox_helper` meshes when measuring: they are invisible helpers at y 8 and 15.9.

## Traps

- The Linux texconv spoils PNG input (linear colour, multiplied by alpha). `build_textures.py` hands it uncompressed DDS files instead.
- Everything visible at LOD n comes from `model.build(n)`. Change a part there, not in one level only.
- Vertices are 16 bit indexed: at most 65,535 per level (LOD0 has 52,205).
