# Orient mine slots and the silver mine's work area

What was moved on which island, and how the silver mine's quarry model is built. The rules behind it are in [mine-slot-geometry.md](../anno-modding/islands-and-terrain/mine-slot-geometry.md).

Positions are in tiles (x, z, or x / y / z). "f9" means ObjectFolderID 9 on that island.

`AI/` = `data/config/export/main/asset/assets_includes/`.

- **Project convention: "move a mine", also "move it back", means away from the mountain** (mine local -x), 1 tile unless stated otherwise. Move toward the mountain only when that direction is named explicitly. Reason: "back" was once
  read as "toward the hill" and the move had to be reversed.
- The Orient silver mine 1404001300 has the footprint of the vanilla cement mine (mining_06). Its work area 1404001301 (WorkAreaCave) uses the clay-pit mesh. The deposit is 1404001281. There are 83 mine slots on the 12 S/M/L islands.

## Work done on the slots

The final positions are in the current island files. Unless noted, not tested in game after the change.

1. **2026-11-20 refit of all 83 slots.** Before, the hill was about 1 m too close (foot 4.5) and the caves sat at x 3.7 *on* the slope (up to +1.75 m), so building and work area looked wrong. 67 slots moved 1-3 whole tiles
   (away from the hill, some sideways) and all caves were re-placed by the rule. Result: foot 5-6, cave height offset -0.24..+0.26, quarry overlaps with neighbours at most 4 tiles (was 21).
   l_03 f11 has two small dead stumps in its footprint; construction deletes them.
2. **2026-11-22, round 1:** 32 slots still showed the building overlapping the work area. Their mines moved 1 tile away from the hill, caves stayed, so those caves sit at local x 5.75-6.75, beyond the vanilla range on purpose.
3. **Round 2:** at 10 slots the cutout cut into the mountain, so their caves also moved 1 tile out (spacing back to 4.75-5.75): l_01 f7/f10/f14/f16, l_05 f6/f10, m_02 f11, m_04 f6, m_05 f9, s_02 f6.
4. **Round 3:** mine and cave moved 1 tile out on 20 slots: l_01 f9/f14/f16, l_03 f4/f5/f8/f9/f12, l_06 f12, m_02 f8, m_04 f4/f5/f6/f8/f10, m_05 f4/f5/f8/f9, s_05 f6. l_01 f14/f16, m_04 f6 and m_05 f9 (and the mine of l_03 f9)
   are then 2 tiles out from the refit. Foot 5.75-8; the back block has 5 fewer non-buildable tiles.
5. **Round 4:** the mines of l_01 f9/f14/f16 went back 1 tile toward the hill, caves stayed (cave at local x 3.75 for f9 and 4.25 for f14/f16, closer than vanilla). Superseded by the l_01 moves below.
6. **Single slots, 2026-11-23:**

| Slot | Change | Result |
|---|---|---|
| m_09 f7 | mine and cave first 1 tile toward the hill (hill above the pit 0.62 -> 1.13 m, too deep), then reversed to 1 tile out from where they were | mine 94.5 / 1.0703 / 154.5, cave 99.75 / 1.29 / 154.51; foot 6.25; hill above the pit 0.26 m (max 1.70); back block 5 of 25 tiles non-buildable |
| s_02 f6 | mine and cave 1 tile left | mine z 90.5, cave z 90.6929 |
| l_05 f12 | mine and cave 1 tile away | mine z 213.5, cave z 219.25; hill above the pit 0.76 -> 0.34 m |
| m_02 f9 | mine and cave 1 tile away (local x points to -z there) | mine z 203.5, cave z 197.75; 0.77 -> 0.32 m |
| m_02 f11 | only the cave, 1 tile **into** the hill (explicit choice, undoes round 2 there) | cave 182.25, Y 1.1603, spacing 5.75; 0.23 -> 0.42 m |

7. **l_01, slots next to player buildings (2026-11-23):** a Date Plantation 1404000159 stood next to f9/f14/f16, so their mines moved 2 tiles away with the caves kept. Spacing is now 5.75 (f9) and 6.25 (f14/f16), foot 7-8.5.
   A Camel Farm 1404000303 stood next to f11: mine moved 1 tile away (x 212.5) and the cave turned 45 degrees clockwise (Direction 0.7013 -> 6.1991), so the pit points within 5 degrees of the mine axis instead of 40 off; Y stays 0.5078.

## Props removed from the pits

Cause and method: "Floating rocks in the pit" in [mine-slot-geometry.md](../anno-modding/islands-and-terrain/mine-slot-geometry.md).

**Done:** 2026-11-22, 87 rd3d instances and 14 gamedata objects removed (70 pebbles, 19 `rock_colony02`, 12 bushes, 1 stump) on 33 of 50 marked slots across all 12 islands. In the next test 18 slots were fine. Later moves exposed more:
4 rd3d pebbles at s_02 f6, then 13 props in the 20 pits of round 3 (rd3d: 6 pebbles, 1 rock, 1 stump; 3 pebbles 117669 at s_05 f6; two dry bushes 117647 and a palm 101747 at l_06 f12, the palm because it stood in the pit centre).

- 17 marked slots had nothing in the pit, so they were broken for another reason (the slots still marked in the next test were then moved off the hill): l_01 f7/f10/f16, l_03 f6/f7, l_06 f8/f11, m_02 f5/f6/f10/f11, m_04 f6, m_05 f8/f9, m_09 f8/f9, s_01 f7.
- Same issue but unmarked, left alone: l_06 f7, m_05 f4, s_01 f6, s_03 f6 (pebbles or a small rock). l_06 f12 was on this list (`rock_colony02_09` with 2.65 m2 visible, a palm, 2 dry bushes); its bushes and palm went in round 3.

## The silver mine's work-area model

Files: `data/graphics/buildings/orient/mining_orient_01/mining_orient_01_workarea.cfg/.ifo`, asset in `AI/buildings/production/assets_mining_orient_01_silver_ore_mine.xml`.

- Model = vanilla clay work area `mining_03_slot_01` (asset 100418). The earlier model was the New World silver one, `mining_colony01_silver_slot_01`.
- **Work area did not show in game** while asset 1404001301 was based on 1010549 (gold: WorkAreaMountain + rail `AreaPathConfig`). It is now based on **1010547** (cement: WorkAreaCave, empty `AreaPathConfig`), which is how vanilla pairs
  pit work areas with the mining_06 building. It shows in game since then.
- Mining blockers are only props and decals. The mountain is island terrain.
- **Recolour to silver-grey rock:** only `mining_orient_01_workarea_diff` and `_ground_diff` are own textures (`_0`-`_4`, BC7); meshes, metal and normal maps stay vanilla paths. Method in Lab, warm texels only (gate on b 1..9):
  `L' = 41 + (L-37)*1.25 + 0.55*max(0, L-40)`, a and b x0.06, b -2.5. The UVs of `structures` and `wood_wall_*` are left out so the wood stays; the blue-grey stone patches are kept.
- **Grey rock ring around the pit** came from the props: Old World `rocks_decoration_*` blend the moderate texture `m_mountain_01` into their diffuse. Fix: local copies in `mining_orient_01/props/` with `colony02_mountain_01` (repeat 6, like Enbesa rocks),
  and `rock_moderate_11` -> vanilla `rock_colony02_moderate_11.prp` (same mesh). Untested in game. The inside of the pit (the atlas) is meant to stay as it is; a warm re-tint was reverted.
- **Floating scaffold and fences:** a terrain-bake pass had set `structures` and `wood_wall_*` to `ADJUST_TO_TERRAIN_HEIGHT` 1, so the hill lifted them. The cfg was rebuilt from vanilla with only the rock mesh at 1, and work-area cfgs are excluded in
  `.misc_data/tools/terrain_bake`. Untested in game; the back parts may clip into the slope instead.
- The 11 workers are `production_generic_worker_colony_02_02` (same animations as the vanilla `production_generic_worker_02`).
- The mine building's harbour mesh `n_corsair_harbour_lod0` was once lowered to `Position.y` -0.1 to close a gap of about 0.08 under its walls (its foundation reaches -2.25). The cfg now has 0 there; `.misc_data/tools/terrain_bake` moves such offsets into the mesh, so it may be baked in (not checked).
- Reading these cfgs: in the work-area cfg a MODEL's `<FileName>` comes **after** its transform and materials, so read the transform above it. In `mining_orient_01.cfg` it is the other way round (FileName first). Check the order before you match a transform to a mesh.
- Untested: whether the pit, made for a flat clay slot, fits the GoldOre blocker `mining_blocker_colony01_01` used by the deposit.
