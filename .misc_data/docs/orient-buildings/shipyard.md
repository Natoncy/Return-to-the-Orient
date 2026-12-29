# Oriental Shipyard (1404009700) and the Dhow

Orient shipyard that builds the Dhow and the Baghlah: asset, unlocks, model, reskin, traps. The warship has its own file, [baghlah.md](baghlah.md).
Prefixes: `A/` = `data/config/export/main/asset/assets_includes/`, `G/` = `data/graphics/buildings/orient/`. `<extracted>` = extracted vanilla data.

Status: untested in game unless stated.

## Asset

- `A/buildings/harbor/assets_harbor_orient_08_shipyard.xml`: `BaseAssetGUID` 101277 (New World sailing shipyard), placed after it (a clone must come after its base).
- Region Mod3, quay `GroundDecalAsset` 102460/102459, archetype Mod8 (Nomads), no electricity.
- Cost 10,000 coins, 20 palm planks, 25 rammed earth, 10 mosaic. Upkeep 100 (50 inactive) coins and 100 Nomad workforce, mirroring vanilla's New World tier-1 workforce.
- Target pools 190783 (all shipyards), 192466 (all sailing shipyards), 368.
- `data/config/export/main/asset/templates.xml` also adds it to `CrafterConstruction` as the crafter building for Mod3, with itself as `RequiredUnlock`.
- `AssemblyOptions`: Dhow 1404005167 and Baghlah 1404009702. The Schooner and Gunboat were placeholders and are gone.
- Unverified: that this short list fully replaces the six ships inherited from 101277 -> 1010520 (Schooner, Gunboat, 7080, Frigate, Clipper, Ship of the Line). No vanilla
  clone with a shortened list was found to compare with.
- Menus: harbour tab 1404000618 (after 1404001230) and last in the Harbour 2 folder 1404000615.
- Texts in 13 languages.

## Dhow (1404005167)

- `A/units/assets_ship_orient_cargo_ship.xml`, asset name "Orient Dhow", stats modelled on the Clipper. Its file has every ship pool the Clipper is in:
  effect pools 191454, 191455, 1398, 193982 and the legacy ones 190604, 191457, 193898; AssetPool 700151; counter pool 700065.
- Names: Dhow (EN/ES/PT/BR), Dau (DE/IT/PL), Boutre (FR), and matching terms in the other languages.

## Unlocks

| What | Shown | Unlocked |
|---|---|---|
| shipyard | 2.5 (2250 Envoys) | 2.6 (3250 Envoys) via pool 1404009701 |
| Dhow | game start, and 2.5 | 2.6, by its own GUID in trigger 1404000823 and via the pool |
| Baghlah | game start, and 2.5 | 2.8 (6000 Envoys), by its own GUID; not in the pool |

- **Convention: ships are shown from the start and only their unlock is staged**, as in vanilla. Vanilla trigger 5329 "UnhideAll Ships" is always true and shows every ship greyed out;
  each ship file adds its ship to that trigger's `UnhideAssets`. The 2.5 entries are a fallback for games where 5329 has already fired.
- **Every ship in `AssemblyOptions` needs an unlock.** Ships are `<Locked/>` by default; the Dhow was locked in normal games until it was in the pool.
- Vanilla unlocks ships by their own GUID (Clipper trigger 141005), not through a pool. Whether the pool alone works was not tested, so both exist.
- No new trigger was needed. Saves already past 2.6 get the shipyard only with the next run version of the trigger reset submod `Natoncy_orient_trigger_reset`.

## Model `G/shipyard_orient/`

The main building is the Anno 1404 oriental shipyard, standing on the vanilla New World slipway (`harbor_02`).

- `rdm/shipyard_orient_main_lod0.rdm` = 1404 `s_oriental_shipyard` high LOD (the gr file's `_lod2`). MODEL turned -90 degrees about y, so the 1404 dock side -z becomes +x, the
  sea. Placed on the land plot x -2..2. The 1404 half-built boat (hull, ribs, mast, leaning boards) was cut out; the vanilla ship on the slipway stays. No 1404 footbridge or quay base.
- Its textures `maps/shipyard_orient_main_{diff,norm,metal}`: the converter's PNGs flipped vertically again (the converter flips image and v; green channel unchanged).
  `cDiffuseColor` 0.75, `cAlphaRef` 0.1, one LOD.
- Vanilla meshes `harbor_02_textured`/`_planks` LOD 0-4 were copied to `rdm/shipyard_orient_{textured,planks}_lod*.rdm` with everything in the box x -2.5..1.85, z -2.45..**2.05** cut out. A limit of
  2.45 also cut the +z pier deck and posts (z 2.1-2.8 from x 0).
- Dropped: the boats FILE, 2 street lamps and 25 props on the plot. `.fc` dummies (door, walk, bird, fire) were moved. Hit box `Hitbox_orient_houses` added. A bench was added and
  removed again; its dummy `feedback_sit_0` is used by no actor and harmless.
- Feedback units use Orient inhabitants 2040/2041/2047/2048/2053, checked for matching animations.

### The yard floor is the terrain, not the mesh

**In game the yard floor is the ground decal on terrain at about y 0.** The vanilla meshes have a floor at -0.34 that the terrain covers, so offline renders mislead: things placed at -0.34 were buried
in game. For offline renders skip the meshes matching `1x1_ground_decal|grounddecal`, otherwise they hide the sunken yard.

- 1404 barrels, crate and lid stand under the arch of the land side (opening at x about -1.45, z 1.07..1.70), turned 90 degrees, centred at (-1.26, base 0.032, 1.38). They are components
  1612/2071/2095/2302 of the 1404 mesh.
- A copy of the vanilla rowing boat with trestles (`rdm/shipyard_orient_boat_lod0..4.rdm`, cut from `harbor_02_textured`, centre (3.405, -1.18), bow axis (0.734, -0.679)) stands in the yard: position
  (-3.15, 0.28, -1.446), so the trestle feet (mesh y -0.29) reach 0; rotation y -0.3649 / w 0.9311 turns the bow to +x. The leaning log near the stern was left out.

### Lanterns

- Every `lantern_01` PROP pairs with a light FILE at the same spot. Move or gate both.
- The two on the half-built ship (lanterns (5.22, -0.11) and (8.18, -1.01), `street_lamp_01` FILEs (5.21, -0.13) and (8.17, -1.00)) show only while a ship is being built: the props
  are in `work_state_props` (condition 64), the FILEs have a `VISIBILITY_TRANSFORM` with Conditions 64, which vanilla FILEs support (logistic_01).
- Leave ungated: the `ship_lamp_02` FILEs at x 9.3/9.4 belong to the permanent `lightpost_01` (9.48), and (5.68, 2.0) belongs to the scaffold lantern.

### Mesh rebuild trap

Cutting the two-material planks mesh with the `.misc_data/tools/rdm_compact` method needs unaligned tail pointers shifted as well, otherwise `rdm4-bin` panics.

## Reskin of the vanilla atlas (no teal)

- Red boards -> cream plaster (flat normals, parallax plane 204); "SHIPYARD & CO" lettering strip -> red/cream/ochre 8-point star frieze (y 1262-1326); corrugated salmon tin -> terracotta, metal 0; red
  quay planks -> brown wood; all green/teal -> brown; ground connection gravel -> sand; brick-red swatch of the decal texture -> ochre.
- **The roof sign stays vanilla "SHIPYARD & CO"** (a burgundy star panel was tried and reverted): atlas area 0-740 x 260-444 equals vanilla in diffuse and normal.
- The ruin-state decals (`building_rubble_decal/harbor_burned`) look like dark ground with embers in offline renders; they only appear when the building is ruined.

Renders: `.misc_data/shipyard_orient_1404_main.png`, `.misc_data/shipyard_orient_before_after.png` (the older all-vanilla shape).
