# Fire, torches and smoke on buildings

Scope: how to show fire, sizes of the vanilla effects, and a torch recipe. Not to be confused with burning buildings (FireDummy in the `.fc`).

## Never model flames

A matt yellow cone looks like a plastic object in game, especially in first person. Use a vanilla particle effect whose origin sits **at the foot of the flames, on the logs or embers**. Embers and glowing stones may be geometry with a night-glow mask.

Typical mistake: the effect's height is copied from another model and the fire hangs a tile above the hearth, or it runs at scale 1 and is far too large.

## Vanilla effects

Measured with `annomod rdp --decode`; paths below `data/graphics/effects/particles/` as named in the vanilla configs.

| Effect | Size at scale 1 | Vanilla use |
|---|---|---|
| `fire_explosion/fire_large_slow_01_vl_loop.rdp` | particle centres x ±0.38, y 0 to 0.66, z ±0.51, particles up to 0.17; the origin is the fire's **foot** | Enbesa's production_colony02_10: ground level, scale 0.5, colour 3, AdaptTerrainHeight 0 |
| `fire_explosion/fire_torch_small_fast_loop.rdp` | a ball about 0.4 across **round** its origin | scale 0.3, colour 2.9 (DLC 03) |
| `fire_explosion/fire_moveable_01.rdp` | particles within x ±0.10, y 0 to 0.18, z ±0.13, up to 0.95 large; origin = foot | Enbesa marketplace torches |
| `smoke_fog_steam/smoke_light_small_01_loop.rdp` | a column 3 high | above torches |

Enbesa's own fireplace prop (`dlc06/graphics/props/decoration/fireplace_01.cfg`) has no fire particle, only smoke and a light.

Scaling the large fire to a hearth: clamp(max(height / 0.5, 2 x radius), 0.2, 0.8).

## A good torch

Copy Enbesa's marketplace torch, the FILE `data/dlc06/graphics/props/lamps/street_lamp_02_01.cfg`, or its three parts:

1. PARTICLE `fire_moveable_01`: scale 0.15, TimeScale 2.8, colour 2.118 / 1.624 / 0.115, alpha 0.48, at the head.
2. PARTICLE `smoke_light_small_01_loop`: scale 0.3, TimeScale 2.8, alpha 1, 0.036 below it.
3. The light `data/dlc06/graphics/props/lights/ambient_fire_01.cfg`.

For other torch sizes: flame scale 0.15 to 0.3, smoke twice that. The Old World counterpart for a light is `data/graphics/props/lights/ambient_fire.cfg`.

Light, flame and smoke are three separate entries: placing a flame gives no light.

## Working smoke

Chimney smoke belongs to the building's work sequence, so it needs an `.fc` whose first config switches the building to sequence 3000 while it works.
