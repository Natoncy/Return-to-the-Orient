# Mirrored buildings in this mod

Which buildings are mirrored, which of their files are copies, and what was dropped. Method: [mirroring.md](../anno-modding/models/mirroring.md). Not tested in game when written.

## The six mirrored production buildings

Hummus Kitchen, Aniseed Farm, Copper Smelter (animated), Arak Distillery, Palm Leaf Pickers and Incense Workshop. Paths are below `data/graphics/buildings/orient/`.

| Building | Mirrored how |
|---|---|
| Palm Leaf Pickers | in place in `palm_leaves_module_orient` (house, `prop.cfg`, `plus.cfg`) |
| Incense Workshop | in place in `sbm/iaam/orient/004handwerk/schmied` (with `fundament_s200`) |
| Hummus Kitchen | copies `baecker/rdm/*_mirror_lod0.rdm`; ground `s_bakery_hummus_ground_diff_0_0_384_384.png`. `s_bakery.cfg` (Fruit Manufactory) keeps the originals |
| Arak Distillery | copies `goldschmelze/rdm/*_mirror_lod0.rdm`, `s_goldschmelzer_huette_mirror.cfg`, ground `n_gold_ore_smelter_arak_ground_diff_0_0_384_384.png` |
| Aniseed Farm | `agriculture_orient_11/rdm/agriculture_orient_11_lod0.rdm` with a local ground PNG (its mesh is shared with the date grove) |
| Copper Smelter | everything local in `heavy_orient_08`: `rdm/` (all LODs), `anim/` (4 clips), `maps/heavy_08_ground_*`, `electric_lamp_01_mirror.cfg`, `props/`. The Silver Smelter is untouched |

- **In place** only where no other building uses the files; **copies** where they are shared.
- Shared clutter with a `_mirror` copy beside the original: `1404_import/props/goods` (`s_goods_large01/03`, `n_goods_small01/02`, `n_goods_large01`), `1404_import/props/ruins/south` (`s_ruin_wall_1/4`), `sbm/iaam/props/sack/sack01_mirror.cfg`. Vanilla props became `<building>/props/*_mirror.prp`.
- PNG-only grounds stayed PNG-only (see [converter.md](../anno-modding/models/converter.md)).

## Elmore mixer: one half mirrored onto the other

`data/graphics/buildings/orient/heavy_orient_05` is based on vanilla `electricity_01`. The tank side (+x) was mirrored across the railway to replace the generator side (-x). The plane is x = 0, because the rail runs along z through the hall.

- **Meshes:** `rdm/electricity_01_lod0..3.rdm` and `electricity_01_foundation_lod0..3.rdm` are the vanilla meshes cut at x = 0 with the +x half mirrored. The 5 generator bones and the animations still exist, but no vertex uses those bones; all geometry is on the static root.
- **Ground decal:** `maps/electricity_01_ground_{diff,norm,metal,height}_*` are local and mirrored. The diffuse was mirrored from the PNG sources of the Elmore retexture.
- **cfg:** the -x lamp, light, props and smokes were replaced by mirrored +x ones. Removed: the insulator sparks (no transform, baked at x about -1.2), the steam, two blue lights and the sparks track of sequence 3000. Bounds are symmetric: Extent.x 3.082111, MeshExtent.x 2.316444.
- **ifo:** Hitbox1619 centred; -x hitboxes and DamageImpacts replaced by mirrors (Hitbox273192, DamageImpact9356 and 12930); the -x FeedbackBlocker replaced by the mirror of the +x one; UnevenBlocker is the +-2.25 square. `railroad01/02/base`, `transporter_spawn` (still on +x) and `infolayer` are unchanged.
- **fc:** worker_hammer, bird_land, FireDummy and feedback_workFloor got mirrored dummies. A second walker, `walking_worker_02` (own group, copied config), walks the mirrored platform. The foreman (door and stairs path) and the talking pair stood on the generator side and are gone. `feedback_door` is still there although nothing references it.
- The corsair/orient models at x = 10 to 33 and their cloth were not touched.
