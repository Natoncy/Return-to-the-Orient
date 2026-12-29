# Walkable building interiors

Engine facts and method for giving a building an inside that feedback units and the first-person player can enter. Example with full tool: [mosque-interior.md](https://github.com/Natoncy/Return-to-the-Orient/blob/develop/.misc_data/docs/model-conversion/mosque-interior.md).

## Method

- Add the interior as a **second MODEL** beside the untouched outer mesh. Bake its light in Blender into one atlas per building.
- 1404 shells have no faces towards the inside and may have slits, so an interior needs its own lining.
- It must not poke through the outer model. Check with ray casts: points of the interior outside the shell, rays from outside that hit it, rays from inside that reach the sky.
- When baking headless, delete the default cube of a fresh Blender scene; it once shadowed the whole bake.
- Keep small props no more detailed than the units.
- New unit clips can be written in Python: two-bone IK on the 1800 biped, exported as glb and converted with `rdm4-bin`. All four normal male bodies share one skeleton with identical binds. Swap the clip in through a copy of the unit cfg (e.g. sequences 1000 and 3000).

## Engine facts

- `FeedbackBlocker` polygons mark where units and the first-person player may walk, so an interior needs them: [blockers-and-gates.md](blockers-and-gates.md).
- **Low sun leaks through walls and flickers.** The far shadow cascades have a depth bias of 1 to 2 tiles, dithered between cascades (`functions_shadow.fxh`), so thicker walls do not help.
  - Fix: a material with `SELF_SHADOWING` + `HEIGHT_MAP` + `PARALLAX` and a constant BC6H height map of 16 gets no direct sun at all, up to about 45 units from the camera. Lamps, ambient and glow still work.
  - It works for any interior. The maths are at the top of `.misc_data/tools/mosque_interior/rdmio.py` (Return to the Orient repo). The in-game test was pending when written.
- The game compiles missing shader variants itself (into `shaders/precompiled` in its documents folder). The shader sources are readable in `<extracted>/data/shaders/{fx,include}`.
- Overlapping surfaces flicker (arch frames that shared a wall strip did). Search for them with a script; `overlap.py` of the same tool does.
- Feedback dummies need gapless names (`grandmosque_prayer_0, _1, _2 ...`), otherwise units stack on the first dummy ([fc-file-format.md](../figures-and-feedback/fc-file-format.md)).
- A crowded version for events is a second building variation, chosen by the event with `MonumentVariations` / `VariationIndex` (index into the building's `<Variations>`; used by vanilla's stadium 6121 and the World's Fair). `RandomIdleVariations` lists variations that may show without an event. Vanilla event crowds go up to 450 dummies per `.fc` and 121 per group.
