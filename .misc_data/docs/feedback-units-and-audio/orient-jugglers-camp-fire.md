# Jugglers Camp: the fire breather's flames

Timings, transforms and failed attempts for the bone-linked fireball particles of one unit. General technique: [people-in-cfg.md](../anno-modding/figures-and-feedback/people-in-cfg.md).

The fire breather of the Jugglers Camp (1404003600, unit 1404002068): `data/graphics/units/orient/1404/fire_breather/fire_breather_breather.cfg`, with `fx/fire_burst.rdp`.

**Final state:** four mouth fireballs and nothing else (no torch flame, no jets).

| ParticleID | Sequence | Time (ms) |
|---|---|---|
| 0 | 3001 breath01 | 1000-1800 |
| 1-3 | 3002 breath02 | 1300-2100, 2200-3000, 2900-3700 |

- Transform: Head bone 9, position (0.056, 0, 0.117), rotation (0.6645, 0, -0.2418, 0.7071), scale 1, `TimeScale` 2. The head frame has +z = face and +x = up; the rotation maps the puff
  column's +y to the face direction tilted 20° up.
- `fire_burst.rdp` is the vanilla `explosion_small_dense_01.rdp`: 12 puffs standing in a +y column, no flight. Its flipbook (explosion_02_anim, MovieFPS 0 = spread over
  each puff's life) turns into black smoke after about 40 % of the life. So the solid puffs (material 0/1) have alpha 255 for ticks 1-6 and fade to 0 by tick 11. The additive
  glow puffs (material 2) are unchanged. Baked in: column base → 0, positions × 0.5 (0.31 m), MaxScale × 0.3.
- Timing comes from the distance torch tip ↔ mouth over the clip: the burst belongs to the moment the torch leaves the mouth (breath01 1400 ms; breath02 1300/2200/2900). It
  matched recorded video within 0.1 s. breath01 at 1400 ms was cut off, because in game that sequence hands over after about 1.9 s, so it was moved to 1000-1800 ms (this
  last shift is untested; the three breath02 fireballs are confirmed good).
- In game, sequences play faster or are cut shorter than their clip length (drink about 2.2 s, breath01 about 1.9 s). Reason unknown, maybe game speed. In video each fireball appears 0.4-0.5
  s after the torch leaves the mouth.
- A fifth fireball on the bow (1250-2050 ms) was removed: it fired while he was bent over.

What failed, so nobody repeats it:

- `flamethrower_shot_01.rdp` as a jet from the mouth: a jet along +x, about 3.2 m long, 3.4 s, not looped; each of its 328 particles starts at the mouth and flies 1.8-3.2 units.
  The `.cfg` particle Scale does not shrink the flight. It read as large, broken, wildly moving streaks. Settings tried: `TimeScale` 2.3/4.8, scale 0.19/0.15.
- The same file trimmed to a "spit plume" (flights cut at x 0.6 and faded over the last 3 ticks, Center/Extents/MaxScale × 0.4 baked in) was also rejected.
- `riot_torch.rdp` as the torch flame: it is a baked recording of a *walking* rioter (particles at z ≈ 9), so the flame floats about 0.5 m off the stick and trails smoke. Removed.
- The 1404 fire `.efc` effects (torch + 4 bursts) are fixed unit-space effects at hip height and were not converted.
- Numbers for a retry: hand torch = BoneID 23 (L Hand), 85 % along the flare stick at (0.082, -0.133, 0.006), +y turned onto the stick axis, scale 0.7, one track over the whole clip per
  sequence. Jets = Head bone at the mouth (0.039, 0, 0.07), breath01 1351-2800 ms, breath02 1128-1828 / 1924-2624 / 2700-3400 ms (the 1404 effect tracks). With the clip's head
  turn the jets point at yaw +38/+1/-42° (1404: +35/0/-44°), 9-30° up.
- To evaluate a bone at time t from an rdm4 glb, read `JOINTS_0` as u8; a float-only accessor reader returns nonsense.
- An `.rdp` header's Center/Extents give the effect's size. Read it before you place a vanilla particle.
- To compare with a game recording without ffmpeg on Windows, WinRT's `MediaComposition.GetThumbnailAsync` extracts single frames (add the clip through reflection on `ICollection`).
