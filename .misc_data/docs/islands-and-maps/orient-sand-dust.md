# Orient sand dust

The drifting dust patches of the Orient islands and the attempts before them. Engine background: [weather-and-post-effects.md](../anno-modding/effects-and-audio/weather-and-post-effects.md) and [vegetation-and-props.md](../anno-modding/islands-and-terrain/vegetation-and-props.md).

## Sand dust patches (current solution)

66 dust patches on the 12 S/M/L islands, built with `.misc_data/tools/sand_dust`. **Its README has the steps, knobs and GUID ranges; read it first.** This section adds the background.

| Item | Where |
|---|---|
| Effects (`.cfg/.ifo/.rdp`, one per patch) | `data/graphics/effects/orient/sand_dust/` |
| Building pool 1404002500, patches 1404002501-749 | `AI/buildings/assets_sand_dust_orient.xml` |
| Triggers (patch GUID + 250) | `AI/triggers/assets_sand_dust_triggers.xml` |
| Patches per island | l_01/l_03/l_05 8 each, l_06 9, each M island 5, s_01/s_03/s_05 3 each, s_02 4 |

`AI/` = `data/config/export/main/asset/assets_includes/`.

**Project conventions:** no dust in cities, only over empty desert, and it returns when the buildings are gone. No dust over the sea. None on the decoration islands and Madame Kahina's island. It blows with the ship wind, like the mast flags. Few, large patches to keep the trigger count low
(it went from 109 to 66; k-means clusters instead of a grid).

**Hiding near buildings**

- Each patch is checked by a repeating trigger about once a minute (58-62 s, spread so they do not all run at once): `ConditionTimer` with `SubConditionCompletionOrder MutuallyExclusive`, two SubTriggers (building near / not near) with their own TriggerActions (visibility 0 / 1), main action `ActionResetTrigger`.
  **Hiding and coming back both work in game.**
- The first version (AlwaysTrue + SubTrigger `ConditionObjectPosition`, reset trigger negated) also worked but checked permanently.
- Setting the same visibility again does nothing (0x140C13F10 compares the flags first).
- The pool lists the buildings that hide the dust. **New buildings must be added:** rerun `buildings.py` and `place.py`.
- An early version used GUIDs from 1404010000 up, which are reserved for another mod, and nothing hid. `check_guids.py` scans all installed mods.

**Moved by the ship wind** (seen in game)

- The puffs stand still in the `.rdp`; `WindImpact` in the `.cfg` moves them in `particle.fx`:

  ```
  offset = t^2 * lifeSeconds * 0.2 * strength * cWindDirection * WindImpact
  ```

  t = relative age, world space, no clamp in the exe. In the shader the factor is 0.0002 per ms; the per-frame value is `FrameTime * TimeScale * WindImpact * min(strength, 2)`. |direction x strength| is assumed to be 1.3 (1.1-1.45).
- A streak is a group of round puffs released from one spot one after another, so the wind pulls them into a line in any direction. Because of the t^2 the first third of a puff's life is hidden.
- This is also right on rotated islands, unlike the first versions with a baked direction.
- The direction is unknown when building, so a puff flies above everything up to 2.4 higher within about 20 tiles. Higher hills hide the dust at their foot (limited to a small share per streak). Streaks near the coast fade out earlier (`SHORE`, checked for 16 directions).

**Look:** 10 wide puffs per cloud, quads of 18-26 tiles, smaller near the sea, scattered start points (stacked puffs look like stains), alpha 0.26-0.42, bent-noise texture. This look was not confirmed in game. Colours in the `.rdp` are multiplied in **linear** space.

**Exceptions per island** in `common.py`: `NO_DUST` (l_03 mountain crater) and `VALLEY` (m_02 dry riverbed, looser flatness rule).

**Rebuilding:** changed patch counts shift the GUIDs of all later islands, so run `layout.py`, then `place.py` for all 12, then pack all 12. A pure look change that keeps the spot positions needs no island repack.

## Do not bring back

- **Heat mirage and Arctic snowdrift:** both were tried in the Orient and rejected (the mirage as unwanted, the snowdrift because white dust is invisible on bright sand). No trigger or script of them is in the tree.
- **The blowing-sand vegetation** below was replaced by the patches.

## Blowing sand as vegetation (not in the mod now)

Three attempts before the current dust patches. None is in the current tree: no `prop_sets.xml`, no `blowing_sand` props, no `Sand` ground type in `enbesa_orient.materialset`.

1. **Particle `.cfg` on `Prop` objects** (GUID 1404003100, 8,865 objects in the islands): nothing visible in game, reverted.
2. **Grass-type vegetation on `GroundType` Sand**, plain replacement `prop_sets.xml`: nothing visible, because the mod loader rejected the file.
3. The same with a root-replace ModOp (checked with xmltest); never confirmed in game.

How version 3 was built, in case it is picked up again:

- `enbesa_orient.materialset`: the 15 plain sand materials (beach_06/10 with empty type) got `GroundType` Sand.
- `prop_sets.xml` = full vanilla copy with Sand entries in `DLC10_Scenario02`: `blowing_sand_01.prp` (cloud), `_02` (streaks) and `empty.prp` as filler, so the density holds whichever way the engine reads `Probability`.
  Densities: Small 5+4 %, Medium 2+2, Large 8+6; raised for testing to Small 10+8, Medium 4+3, Large 16+12, colour boost 6, terrain tint 0.3.
- Props of Type Grass: a domed sheet 4.5x3.2 whose middle floats at 0.6, with alpha-tested sand grains (ref 0.4, coverage-preserving mips), `FARM_FIELD_WIND` with colour boost 5 and 50 % terrain tint.
- No island file is involved, so it should also appear in existing saves.
- The motion is wind gusts, not a scrolling flow, since no prop shader can scroll.
- Open points: visible on sand, hidden under buildings and regrowing, look of the gusts, density, `empty.prp` in a prop set, performance. After a test, first search `mod-loader.log` and the newest `Anno1800_LOGFILE_*.log` for `blowing_sand`, `prop_sets` and `Failed`.

## Vegetation setup of the Orient islands

- The Orient islands point to `data/config/engine/material_sets/enbesa_orient.xml`; the one-line link file `enbesa_orient.xml.lnk` redirects it to `enbesa_orient.materialset`.
- The Orient's `VegetationPropSetName` (in `gamedata.xml`) is `DLC10_Scenario02`, except on d_05 and d_07, which have none.
