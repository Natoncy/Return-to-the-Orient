# Particles (.rdp)

For any Anno 1800 mod: the `.rdp` format, how the shader draws it, how to edit a file, and how a `.cfg` attaches it. Tracks, sequences and ready-made vanilla effects: [effects-in-cfg.md](effects-in-cfg.md). Flames and torches: [fire-and-torch-particles.md](fire-and-torch-particles.md).

- An `.rdp` is a baked Houdini export. It stores the position, rotation, scale and colour of every particle for every tick; nothing is simulated in the game. Count and motion cannot be set from the cfg: "half as many particles" is only possible as `Alpha` 0.5.
- assets.xml never names an `.rdp`. A `.cfg` does, and assets or feedback files name the `.cfg`.
- **It renders only through a PARTICLE block in a `.cfg`:** `<Particles><Config><ConfigType>PARTICLE</ConfigType>`. `.prp` props are only mesh and material.
- The smallest particle-only model is vanilla `data/graphics/effects/water/snow.cfg`. More samples are in `<extracted>/data/graphics/effects/particles/`.
- Building cfgs include other `.cfg` files through `<Files><Config><ConfigType>FILE</ConfigType>`.

## Format

- **Not FileDB.** FileDBReader rejects it. It is the engine's short XML (`<Tag>value</>` with CRLF), and list fields are `CDATA[` + int32 LE length + raw bytes + `]`. A file can be parsed and written back byte-identically.
- Code in the Return to the Orient repo: `.misc_data/tools/ornament_icons/rdp.js` reads one frame. `rdp()` in `.misc_data/tools/sand_dust/build.py` writes new files.
- FileDBReader ships a description of the fields, `FileFormats/rdp.xml`.

**Header:** `FrameCount` (loop length, up to 250), `FrameTime` (ms per tick), `Looped`, `ParticleCount`, `SelfOcclusion`, `Lighting`, `DoSort`, `MaxScale`, `Center`, `Extents`, `TexturePath` (an atlas `.psd`, shipped as `_0` to `_4.dds`).

**`Materials/Material`:** ViewAligned, Order, ColorBoost, Refractive, WaveParticle, LineType, Additive and `cropUVWH`. `MovieTexPath` can stand in place of the crop. LineType: 0 quad, 1 marching volume line, 2 static volume line. `Order` is only the material's index in its own file, not a global layer. The crop is written in the order w, x, y, z, with **x = U, y = V, z = width, w = height**. V = 0 is the top of the image.

| Field | Content |
|---|---|
| `P_Starts`, `P_Ends` | u16 per particle. A particle wraps around the loop when end < start |
| `P_Materials` | u8 per particle |
| `T_Positions` | i16 xyz per tick, / 32767 × Extents + Center |
| `T_Rotations` | u8 Euler angles, full turn = 0..255 (0 and 255 are about the same) |
| `T_Scales` | u8 per axis, / 255 × MaxScale |
| `T_Colors` | BGRA, u8 each |
| `T_Occlusion` | 4 bytes per tick, only with SelfOcclusion. `MaxSH` is then present too. Both look obsolete: the exe does not refer to `T_Occlusion` |

- Checked on vanilla files: positions are signed (the tracks of `fire_large_slow_01_vl_loop.rdp` and `water_fountain01.rdp` are clearly smoother read that way), and colours are BGRA (the fire is orange only in that order).
- Ticks are stored particle by particle, in particle order. `TotalTickCount` is the total.
- Animated particle textures are film strips of 256 px frames; frame count = width / 256.
- The first and last tick of a particle should have alpha 0.

## Editing a file

- `annomod.exe rdp --decode` / `--encode` round-trips (its output has full closing tags; rewritten to `</>` it is byte-identical to vanilla). The decoded text shows Looped, FrameCount, ParticleCount, Center, Extents, MaxScale.
- The text header can be edited: `Lighting` 0 and `Additive` 1 make particles glow, `ColorBoost` sets the strength (vanilla: fire 4, lava 9, sparks 22 to 35), and the texture path can be swapped. A water fountain (`particles/water/water_fountain01.rdp`) turned into a lava jet this way loads in game.
- A looped `.rdp` has no pause; a "burst" is the whole effect appearing and going.

## In the `.cfg`

- Only directly under the root `Config` of type MAIN, in `<Particles>`. A `.cfg` included through `<Files>` brings its particles along.
- The PARTICLE entry's fields map to shader flags: `IsEmitterBound`, `SoftParticles`, `DepthBias`, `DarkenAtNight`, `WindImpact`, colour and alpha.
- `TimeScale` stretches time: bigger = slower.
- Transformers seen: ORIENTATION, BONELINK (`ModelID`, `BoneID`), OBJECTLINK, DAMAGE, COLOR (state and condition), VISIBILITY, DAYNIGHT, ANIMATION, DISTANCESCALE.
- Condition bits are set by game code. For production buildings 64 is probably "working" and 32 "idle"; the meaning differs per object type. Inferred, not checked in game.

## Shader behaviour

From the vanilla shaders `data/shaders/fx/particle.fx` and `include/functions_particle.fxh` (the tracks become textures of FrameCount × ParticleCount):

- An unrotated quad lies **flat in the local x-z plane**, with U along +x and V along −z.
- `ViewAligned` 1 turns the same offsets into a billboard that faces the camera.
- Scale is applied per axis, after the rotation.
- `WindImpact` moves particles along the session's wind (`cWindDirection`) by an amount that grows with age². Vanilla values are 0.01–0.5. Formula and use: [weather-and-post-effects.md](weather-and-post-effects.md).
- Unlit, non-additive particles still dim to 35 % at night with `DarkenAtNight`.
- Soft particles fade quads that sit just above the ground.

## Fountain spray

For the vanilla `data/graphics/effects/particles/water/water_fountain01.rdp`. Checked in game on a fountain ornament: the spray leaves the water correctly.

- The droplets start almost invisible, so set the emitter's y to **water surface − 2.2 × Scale** (vanilla fountains use 2.0–2.4).
- The top of the spray is 4.8 × Scale above the emitter. It lands within a radius of 0.8 × Scale.
- The visible body of a fountain is where the jet turns over, not its start. At scale 2.35 half of it lies 9.3 tiles or more above the origin, so recoloured as fire it reads as a ball hanging in the air.
