# Buildings on ground above 60 units, and replacing game shaders
Why buildings fly or vanish on high ground, the shader patch, and how the game's shader cache reacts to modded shader files.

## Symptom and cause
- On ground at 60 units or higher, every building whose material has `ADJUST_TO_TERRAIN_HEIGHT` is drawn far above its site;
  only some props stay on the site. No vanilla island builds that high.
- Such a model is moved in the vertex shader by *terrain height at the vertex - height of the object*
  (`functions_terrain.fxh` `AdjustToTerrainHeight`). The main model shaders get the object's height packed into 15 bits,
  1/512 units, range -4 to 60 (`model_base.fxh` `GetApproxObjectPosY`).
- The program computes `v = min(max(y + 4, 0), 64) * 512`, then `v << 17`. From y = 60 up, v = 2^15 falls out of the 15 bits:
  the shader is told -4 for EVERY object at 60 or higher. It is an overflow to 0, not a wrap by 64.
- Ghosts (build preview), props, cloth and cut-outs get the height as a float and are right.

## Failed first patch
Unwrapping by the 64-unit step nearest to the terrain is only right at exactly 60: objects were drawn y - 60 too high up to
92 and y - 124 (underground) above. It looked fine on an island at 18 - 24 and was therefore believed to work.
Test building heights on ground of 85 or more, never only on a low island.

## Patch
- Treat a packed value of 0 as "-4 or lower, or 60 or higher" and take the height from the object's own world matrix. The
  game builds it from the same number, so it is exact for models without bones. With bones the first matrix also contains
  the bone's movement: use the terrain height under it. Below 60 nothing changes.
- Offline: 45 vertex shader variants compile with Microsoft's `fxc`, simulated error 0. Not confirmed in game when written.
- Files that need it: `model_pbr.fx`, `model_decal.fx`, `model_glass.fx`, `model_water.fx`, `model_lowpoly.fx` in
  `data/shaders/fx/`. `decal_pbr.fx` and `street.fx` take the terrain height themselves; `cloth.fx`, `ghost.fx`,
  `model_cutout.fx` and the prop shaders get a float; `model_icon.fx` never sees terrain; `model_vertex_anim.fx` has no
  compiled variant.
- The alternative without a patch is to keep all building ground below 60.

## Shipping changed shaders
- The game compiles shaders itself and stores them in `Documents/Anno 1800/shaders/precompiled` as `<h1>_<h2>_<h3>.fxo`:
  h1 = md5 of all include files (`include/*.fxh`, in name order, concatenated), h2 = md5 of the `.fx` file, h3 = the variant.
- Never ship a file under `data/shaders/include`: one changed byte gives every shader a new h1 and the whole game recompiles.
- A changed `.fx` file is compiled variant by variant when first needed (short hitches), then kept. New files whose name holds
  the md5 of your source are the proof that the game loaded your patch.
- Put the patch between `model_base.fxh` (defines the function) and everything that calls it, as a plain rename macro. The
  game's shader compiler drops unused functions and ignores declaration order; plain rename macros are known to work.
  `model_common.fxh` includes `model_base.fxh` and calls the function right after, so write that part of it out in front of
  the patch.
- Another mod that replaces the same files and loads later undoes the patch.
