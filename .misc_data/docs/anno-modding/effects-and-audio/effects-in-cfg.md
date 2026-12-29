# Effects in the .cfg: boxes, tracks, animated and spawned objects

Scope: what decides whether an effect or animated object is drawn, how sequences and particles behave, and vanilla effects worth reusing. Spawning them by trigger: [spawning-objects-by-trigger.md](../engine-and-exe/spawning-objects-by-trigger.md). The `.rdp` format: [particles-rdp.md](particles-rdp.md).

## Costliest traps
- Every newly created object plays the game's construction dust, scaled by `MeshRadius`. A tall model covers the whole island in dust.
- An object is drawn only while its **Mesh box** is in view.
- All track elements of one particle or model in a sequence belong into **one** `Track`.
- A particle's `TimeScale` stretches time: bigger = slower. Lengthen its track by the same factor (vanilla's lingering dust: TimeScale 3.4 with a 3.4 times longer track).

## Boxes: dust and culling
- On creation the game plays `data/graphics/effects/feedback/construct_dust.cfg` (or `_rect.cfg`), hard-coded. Size = the MAIN config's `<MeshRadius>`; `MeshExtent.x` / `.z` only decide round or long (factor 1.3).
- Culling uses the box `MeshCenter` +- `MeshExtent`.
- `MeshRadius` is read from the file when present, otherwise the length of `MeshExtent` is used.
- So for spawned effects: Mesh box as big as everything the object shows (a smoke column, the full path of a falling rock), and `MeshRadius` written out as about 0.15. That this cures the culling was derived from the code and not confirmed in game.
- Invisible helper objects also need the tiny radius, or nine of them make a cloud (seen in game, fixed that way).
- Symptom "a smoke ring spreads over the island long before the impact" = this dust, not the effect.
- `MeshRadius` does not cure effects that vanish when zoomed out very far or seen from a low angle: 9.5 instead of 0.15 changed nothing. Cause unknown.

## Sequences and tracks
- `TrackElement` `Type 0` = model animation (ModelID, AnimationID), `Type 1` = particle (ParticleID, StartTime, EndTime), `Type 2` = idle span.
- A particle no track names is always on. Pattern for timed puffs: vanilla `factory_11.cfg`, one looped sequence whose Track 7 holds eight windows of its steam, while the chimney smoke has no track.
- With one track per element for the same particle, only one of three jets showed and it was on all the time.
- The `.ifo` sequence duration must match, and the Type 2 track spans the cycle.
- `ActionStartObjectSequence` exists, but only particles follow it. **No trigger action changes a placed object's material**: make one object per look and spawn / delete them.

## Animated model as an effect (for example a falling rock)
- Material: `VertexFormat P4h_N4b_G4b_B4b_T2h_I4b` + `NumBonesPerVertex 1`; `<Animations>` in the MODEL config; sequence element `Type 0`.
- `rdm4-bin -g P4h_N4b_G4b_B4b_T2h_I4b -s -a --no_transform` writes model and animation from glTF and round-trips.
- Method: convert a vanilla boulder to glTF, hang all vertices on one joint, animate that joint, convert back. Divide the heights by the cfg scale, because the cfg scales model and movement.
- Before the animation starts, the model is shown in its rest pose for up to about 0.5 s. Symptom: a small flash at the landing spot. Fix (confirmed in game): put the model far above in the MODEL transformer and lower the animation keys by the same amount.

## Transformers
- `BONELINK_TRANSFORM` (ModelID, SkeletonID, BoneID) ties a particle to an animated bone. Vanilla uses it for steam on moving machine parts (`factory_04.cfg`). It includes the model's own transformer. Confirmed in game.
- Others that exist in vanilla: `ORIENTATION_TRANSFORM`, `ANIMATION_TRANSFORM`, `OBJECTLINK_TRANSFORM`, `DAYNIGHT_TRANSFORM`, `BILLBOARD`.
- The offset in a particle's transformer is in the object's units, not scaled by the particle's scale.

## Terrain adaptation
- It is a **material** flag: `<TerrainAdaption>` `ADJUST_TO_TERRAIN_HEIGHT` 1, not a model or object setting. The game adds the terrain height to every vertex.
- Example: a flat ring of raised earth as an impact dent, with a skirt below the ground so no gap shows. Vanilla also has ready crater decals: `effects/decals/damage_decals/crater/crater_01*` (decal + steam).

## Drawing order of transparent effects
- Working model, not verified: the game draws transparent effects whole, furthest first. A tall smoke column has its box middle high up, so from above it counts as nearer than a fire at its foot and covers it.
- Attempted fix: a copy of the smoke `.rdp` whose box centre and origin lie far below while every particle stays in place. Result was not reported.
- `EarlyPass` and `UseVeryHighDepthBias` are never 1 in vanilla cfgs.

## Glow
- The glow mask of a model material is the **blue** channel of its normal map (measured on the aluminium smelter; more in [material-maps-and-night-lights.md](../textures-and-icons/material-maps-and-night-lights.md)), used with `GLOW_ENABLED` and `cEmissiveColor`. `cTexScrollSpeed` lets the texture drift (a conveyor belt has 0.43; 0.008 looks like slow lava).
- A flickering orange light: `data/graphics/props/lights/ambient_fire.cfg`.

## Vanilla effects worth reusing
Paths below `data/graphics/effects/`.

| File | Use |
|---|---|
| `particles/fire_explosion/hits_fragment/hit_distortion_base.rdp` | flat ring of bent air, a shockwave; 2865 ms at TimeScale 1; the biggest shell uses scale 15, TimeScale 0.7 |
| `particles/fire_explosion/hits_fragment/hit_fire_ring.rdp` | ring of fire with it; about 0.14 to 0.17 of the ring's scale |
| `particles/fire_explosion/ships/flamethrower_projectile_01.rdp` | fire trail |
| `particles/fire_explosion/fire_city_inc_01_loop.rdp`, `particles/smoke_fog_steam/smoke_city_fire_01_loop.rdp` | burning house and its smoke |
| `particles/smoke_fog_steam/smoke_sparks_dark_dense_large_loop.rdp` | dark smoke with sparks, scales up well (used at 70) |
| `particles/fire_explosion/fire_lava_large_01.rdp` | lava (a tinted water strip) |
| `particles/misc/explosion_rocks_large.rdp`, `military/explosions/dust_explosion_stone.cfg` | flying stones |
| `military/explosions/explosion_01_land.cfg` | ball of fire on land |
| `feedback/collapse_smoke.cfg` | dust of a collapsing building |

- Only 4 of the 6 particle files named in `dust_explosion_stone.cfg` / `explosion_01_land.cfg` exist (`explo_dust_*.rdp` are missing from the game). The big flat ring is `explosion_a7_01_dense_02.rdp`.
- Other ring effects (sonar) are in a DLC folder. One-shot `very_large_area_landr_miss_*` effects are wide and low, not jets.

## Sounds from a spawned object
- A spawned `VisualObject` plays its `SoundEmitter/ActiveSounds`. Heard in game. There is no volume setting: spawn it twice or name two sounds to make it louder. Templates without a SoundEmitter (sea mine) are silent.
- One-shots: 235844 Big Bertha impact, 235848 big single shot impact, 235845 Big Bertha launch, 235849 big single shot launch, 235855 mortar, 200977 rocket, 200973 ignite, 235847 big multi, 201781 firework, 239774 dynamite fishing.

## Working method
- When a timing report does not fit the data, look at a recording frame by frame (ffmpeg contact sheets with drawn time stamps) before adding a delay. One "impact is 0.45 s late" was the construction dust 2.4 s before the landing.
- The game log (`Documents/Anno 1800/log/Anno1800_LOGFILE_*.log`) lists failed `.bfg` lookups, so it shows which cfgs were loaded. Read it after a test: a cfg that never appears was never created, or its object has no `Mesh` property.
