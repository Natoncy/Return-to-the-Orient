# Flowing water as a model: rivers, springs, waterfalls

How `model_water.fx` works and how to build one sheet of flowing water on terrain. Not seen in game when written; the format facts are read from the game's files.

## Shader facts (`data/shaders/fx/model_water.fx`, ShaderID 7)

- A pattern moves towards (flow map red, green) * 2 - 1 in uv.
- The flow map is sampled at the plain uv; normal and detail map at uv * `cWaterTexScale`. With a flat uv 0..1 over the whole model the flow map can hold a direction (and, by its length, a speed) per place,
  so the streaks can fan out.
- Flow map blue = strength of the normal map, alpha = refraction.
- The shader's own foam (`cWaterFoam`) shows where the water is shallow and is laid out in world x / z. Below `cWaterDepthFade` the water clears, so banks are soft.
- The diffuse texture does not flow.

## Mesh facts (vanilla `effects/animated/waterfall_01.rdm`)

Position 4 half floats, normal / tangent / bitangent 4 bytes each, uv 2 half floats. Tangent = -dP/du, bitangent = -dP/dv, normal = tangent x bitangent, triangles counter-clockwise seen from the normal's side. Half
floats are exact to 8 mm up to 16 tiles from the origin.

## Recipe

- Cut a bed into the terrain first: along each line of flow the bed is the lowest ground passed so far and loses a minimum per tile, only lowering. Fade it out beyond the banks, switch off fine detail there and paint it as rock.
- Lay one sheet over the bed, deeper where level and shallower where steep; the surface never rises along a line. One more column under the ground at each bank makes the shoreline. Let the sheet dive below the sea at the mouth, so the
  two waters meet in a line.
- Add vanilla rock props in a PROPCONTAINER and vanilla spray (`effects/water/waterfall_03_bttm.cfg`) as nested FILEs. Sound: 236674 (small waterfall stream). Vanilla waterfall VisualObject: 100961.
- Place it as a VisualObject in the island file. It becomes part of a session when that is created: new game needed. Changed ground shows in any save.

Hiding sea water over low land: [water-cutouts-and-canal-pipes.md](water-cutouts-and-canal-pipes.md).
