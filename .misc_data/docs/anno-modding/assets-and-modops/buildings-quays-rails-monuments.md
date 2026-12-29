# Buildings: quays, ground decals, rails, monuments

Asset fields that decide what lies under a building and how a monument completes. True for any Anno 1800 mod; the Orient's own choices are in [orient-decisions.md](https://github.com/Natoncy/Return-to-the-Orient/blob/develop/.misc_data/docs/assets-and-guids/orient-decisions.md).

## Which quay a harbour building lays

The quay is set on the **asset**, not in the cfg:

- `Values/Blocking/GroundDecalAsset` (visible) and `GroundDecalInvisible`.
- Both point at Street assets with `IsGroundDecal` and `IsHarbour`, for example 102460 "Quay System Colony01 Base".
- `BaseAssetGUID` clones inherit the pair silently. Clones of Enbesa towers carry 117730 / 117731.

| Region | Base pair (visible / invisible) | "Full corners" pair |
|---|---|---|
| Old World | 100446 / 101008 | 601492 / 601493 |
| New World (colony01) | 102460 / 102459 | 132528 / 132529 (Docklands, trading company) |
| Arctic | 114826 / 113478 | - |
| Africa | 117730 / 117731 | 22441 / 22472 |

- The Region asset has its own `QuayGroundDecal` / `QuayInvisibleGroundDecal`.
- `OverwriteGroundDecalWithRegionQuay 1` makes a building use the region's pair instead. It is set on the 7 Docklands main modules and on quest lighthouses.
- 100691 "invisible quay (dummyblocker)" is used by the New World barge and bridges. That is normal vanilla.
- Ground-connection decals inside cfgs (such as `harbor05_colony01_ground_connection`) are **not** the quay. The Enbesa copy in dlc06 is byte-identical to the colony01 one.

**Audit:** in the fully patched assets, resolve the effective `GroundDecalAsset` pair of every asset buildable in your region. Field fences and bridge plates use the same field, so look only at quay assets. Check the members of menu groups as well: a foreign Docklands group brings its region's quay with it.

### An ornament that can stand in the harbour

1. Template `HarborOrnament`. It brings `TerrainType Water_Including_Coast`, `BlockWater 1`, `HasBuildingBaseTiles 1` and the Old World quay 601492 / 601493. Set your region's pair.
2. Copy the remaining values from vanilla 132503 (Docklands lighthouse): `Attackable/AttackableType HarbourBuilding`, `Maintenance`, `PlazzaSize 0`.
3. Cost index 0 needs an explicit `Ingredient 1010017`, because the template's `Cost` is empty.
4. Use `<Locked/>` without the `DLCDependency 410083` of the original.
5. In the `.ifo`, add a `QuayArea` with the polygon of the BuildBlocker.
6. In the cfg, set `ADJUST_TO_TERRAIN_HEIGHT 0` and `AdaptTerrainHeight 0`, as vanilla harbour cfgs do.

## `GroundDecalAsset` never spawns a building

`Blocking/GroundDecalAsset` only lays **Street** decal tiles, such as quay 102460 or fence plate 101058. The schema says `NeededProperty Street`. Pointing it at a building asset loads without error and creates **nothing**.

- Evidence: a save with such a building held no object with the companion's GUID, and the companion's cfg never appeared in the game log. Every loaded cfg first logs a failed open of its `.bfg`, so an absent line means the model was never loaded. Three separate attempts failed the same way.
- Do not use it for companion objects, second connectors or invisible service buildings.

### Why one building has only one irrigation connector

- `Anno1800.exe` looks up `irrigation_connector` by name and takes **one** dummy (call sites 0x1407A82A7, 0x14104D65B, 0x141A4A138 -> 0x140C1C8C0 / 0x140CAC880; addresses are for the exe version of September 2026).
- The only extra connector it reads comes from the object's group partner (0x14026D860), which is the slot / work-area group.
- The Enbesa Water Pump 114544 seems to have two connectors, but on two objects. The pump snaps to river slot 117741. The game builds the station 120271, with its own `.ifo` connector at (0,0,-1), on the paired map object 117742 across the river.
- A freely placed building has no such partner. A second connector needs a second object placed by the player: a ModuleOwner module or a separate building. Or use a river slot, see [river-slots.md](river-slots.md).

## Rails left behind after demolishing or moving

- **Cause:** the building has rail dummies (`railroad01/02`, `railroadbase01`) but its asset lacks `<Blocking><HasBuildingBaseTiles>1</HasBuildingBaseTiles></Blocking>`.
- Every vanilla rail building sets it: oil refinery 101331 and its New World clone, oil power plant 100780, coal harbour 100781, all oil harbour tiers including the Enbesa ones, and the Enbesa fuel station 119028.
- Clones of these inherit the flag. Assets written from scratch do not.
- **Fix:** add the flag. Do not remove the dummies. Untested in game when written.

Background for anyone digging deeper:

- Such a building lays ordinary rail street tiles under itself. In the save the tile holds the plain rail InternalID (3 in the Old World, 5 = Africa rails 119035), and the three railway graph nodes have `IsPersistent=1`. There is no ownership mark.
- `RailsUnderBuilding` 1010584 is **not** used under rail buildings. Adding a region to it changed nothing.
- The flag is a bool at Blocking + 0x35. The exe reads the rail dummies in the Blocking component (property id 0x112).
- The exe hardcodes vanilla rails 1010136 in its building-rail and bridge code (rail bridge = 101384). New Horizons puts its region on 1010136 instead of using the Africa rails. That is the next lead if the flag does not fix a case.

## Monuments: stages and the completed building

### Completing into another template crashes without a flag

- **Symptom:** completing the last stage crashes the game. Placing the finished building directly works.
- **Cause:** the engine changes the GUID in place. That crashes when the target's template adds properties the stage does not have (ItemContainer, Warehouse, StorageBase, Distribution). No vanilla in-place upgrade adds those.
- **Fix A, preferred:** use **one template for all stages**, a Monument-family template plus the extra property. Only the last stage switches `GUIType`. Vanilla does this with the airship hangar (`Monument_with_Shipyard` on all stages).
- **Fix B:** `<UseReplaceInsteadOfChangeGUID>1</UseReplaceInsteadOfChangeGUID>` directly after `UpgradeTarget` in the stage's `Monument` block. Every vanilla monument that completes into a different template has it: Iron Tower 132766 -> TowerRestaurant, High Life 135709 -> residence 406, basin 24828, dam 6005 -> PowerplantBuilding, ruins -> QuestObject. New Horizons' Stupa does the same. Use it only when the final building must have a different template, and expect the finished building to be missing from the phase count.
- Same-template steps (Monument -> Monument) need no flag.
- A property block that is not in the template of the completed stage can crash as well. A `PublicService` block on a completed MonumentColony stage did.

### Phase count

- **Every stage needs `ProgressbarHeight` in its `Monument` block, the completed one too** (vanilla: 50 / 65 / 70 / 150). With the default 0 the monument UI leaves the phase out ("Phase x/3" instead of 4). That is the likely cause of a missing last phase.

Checklist: look up the template of every `UpgradeTarget` and compare it with the template of the stage that names it.
