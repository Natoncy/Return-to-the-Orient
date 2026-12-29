# Flowing water as a model: rivers, springs, waterfalls

How `model_water.fx` works and how to build one sheet of flowing water on terrain. Not seen in game when written; the format facts are read from the game's files.

## Shader facts (`data/shaders/fx/model_water.fx`, ShaderID 7)

- A pattern moves towards (flow map red, green) * 2 - 1 in uv.
- The flow map is sampled at the plain uv; normal and detail map at uv * `cWaterTexScale`. With a flat uv 0..1 over the whole model the flow map can hold a direction (and, by its length, a speed) per place,
  so the streaks can fan out.
- Flow map blue = strength of the normal map, alpha = refraction.
- The shader's own foam (`cWaterFoam`) shows where the water is shallow and is laid out in world x / z. Below `cWaterDepthFade` the water clears, so banks are soft.
  It reads the ground's depth behind the water and multiplies a patchy foam texture by (1 - depth / `cWaterFoam`) squared: never an even white. `VERTEX_COLOR_FOAM` takes the amount from vertex red instead.
- The diffuse texture does not flow.
- The detail map (`DETAIL_MAP_ENABLED`, `cWaterDetailTex`) flows and repeats like the normal map. Where its alpha is high the shader shows its colour instead of water, lit like a solid surface. A picture of white streaks with gaps is the
  reliable way to make falling water white. No static texture can mask it, so hide the sheet's ends under the ground.
- One run of a pattern lasts 1 / `cFlowSpeed` seconds and moves it by a tenth of the uv's 0..1; two runs are faded into each other. Speed = `cFlowSpeed` x (tiles per 0..1 of v) / 10. For fast water let the uv span far more than the mesh,
  or the runs get so short that they flicker.

## Mesh facts (vanilla `effects/animated/waterfall_01.rdm`)

Position 4 half floats, normal / tangent / bitangent 4 bytes each, uv 2 half floats. Tangent = -dP/du, bitangent = -dP/dv, normal = tangent x bitangent, triangles counter-clockwise seen from the normal's side. Half
floats are exact to 8 mm up to 16 tiles from the origin.

## Recipe

- Cut a bed into the terrain first: along each line of flow the bed is the lowest ground passed so far and loses a minimum per tile, only lowering. Fade it out beyond the banks, switch off fine detail there and paint it as rock.
- Lay one sheet over the bed, deeper where level and shallower where steep; the surface never rises along a line. One more column under the ground at each bank makes the shoreline. Let the sheet dive below the sea at the mouth, so the
  two waters meet in a line.
- Add vanilla rock props in a PROPCONTAINER. Sound: 236674 (small waterfall stream). Vanilla waterfall VisualObject: 100961.
- Place it as a VisualObject in the island file. It becomes part of a session when that is created: new game needed. Changed ground shows in any save. Keep the object's position when you rework the model, and old saves show the new one.
- A sheet standing higher than the ground beside it looks wrong. Check the ground just outside both banks at the highest point of the water.

## The game's own waterfall (particles)

The waterfalls on vanilla islands are VisualObject 100961, whose variations are particle-only configs in `data/graphics/effects/water/`. A model can carry the same particles.

- `waterfall_01.cfg` (the fall, facing local +x; its zero lies about a third up the fall):
  - `waterfall_falling_white_new.rdp` at y 4.2, twice (one per `DAYNIGHT_TRANSFORM` time slice): streaks that fall 7.6 and arc 2 out along +x, 1 wide.
  - `waterfall_falling_white_bottom_new.rdp` at y 3.79 and 5.43, x 0.23: white clouds that fall 5.45 straight down.
  - `waterfall/waterfall_falling_white_bottom.rdp` at y 7.28 has Alpha 0: not visible.
- `waterfall_01_bttm.cfg` (the foot): `waterfall_hit_bottom_new` and `_02` (white water, 1 x 2 at their Scale 0.7) and `waterfall_bottom_vapor` (mist, about 5 long towards +x, 4.8 high, 3.5 wide at its Scale 1.1). `waterfall_03_bttm.cfg` is the white water alone.
- A `.rdp` is a baked animation (text header with `Center` / `Extents`, then frames). An entry's `Scale` therefore shrinks the whole fall, not only the sprites.
- Vanilla scales and tilts PARTICLE entries freely (580 of 777 in a sample of building configs scaled, 63 tilted). It does not scale nested effect FILEs (0 in 4000 building configs). So copy the PARTICLE entries into your own config and work out each one's
  position, rotation and scale as a group: `pos = P + s * q(pos0)`, `rot = q * rot0`, `scale = s * scale0`. Keep the rest of the entry (colours, `DAYNIGHT_TRANSFORM`).
- To lay the fall along a face that is not vertical: lean the group about its local z by the face's angle from vertical, then yaw its +x downstream, and choose the scale so that the clouds (7.1 from the upper cloud's start to the lower one's end) end at
  the foot. The streaks then arc out over the face and end in the pool.
- Section order in a config with all of them: Files, Models, PropContainers, Particles, Decals.
- Not seen in game when written.

Hiding sea water over low land: [water-cutouts-and-canal-pipes.md](water-cutouts-and-canal-pipes.md).
