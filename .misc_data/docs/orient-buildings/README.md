# Orient buildings: reference

One guide per major Orient building or building group: GUIDs, files, unlocks, how the model was made, what failed and what is untested.

Conventions in this folder: `A/` = `data/config/export/main/asset/assets_includes/`, `G/` = `data/graphics/buildings/orient/`; each file names its own prefixes. Placeholders: `<extracted>` = extracted vanilla data, `<anno1404>` = extracted Anno 1404 data.
Region Mod3 = Orient. Stage numbers such as 2.4 are the "Intermediate Orient" triggers `A/triggers/assets_intermediate_orient_*.xml`; creative mode is trigger 1404000791.
Common goods: palm planks 1400201040, rammed earth 1404009000, mosaic 1404000256. Workforce: Nomads 1404000012, Envoys 1404000013.
Some scripts named in these guides have hard-coded data, tool or mod paths; adjust them first.

## Read this first

1. **Locked by default.** Every building, module, monument stage, radius product and ship needs an unlock (pool or trigger). A `<Locked/>` radius product or stage fails silently.
2. **Old saves do not re-run fired triggers.** Reuse an already unlocked GUID when you re-add something ([sultans-palace.md](sultans-palace.md)).
3. **`IsHaciendaDependent` only knows UniqueType `Hacienda`** (the Bedouin Camp). Tie other modules with a radius need.
4. **Docks and other modules must be in the folder's `BuildingList`,** not just in `ConstructionOptions` ([trading-company-and-docks.md](trading-company-and-docks.md)).
5. **Clones go after their base asset,** and an override of the model needs an empty `<Mesh/>` too.
6. **No pairs of island-scoped threshold triggers.** They looped forever; use `BuildingUnique` ([lighthouse.md](lighthouse.md)).
7. **On water, `ADJUST_TO_TERRAIN_HEIGHT` 1 hides geometry** ([lighthouse-models.md](lighthouse-models.md)). In the shipyard, the visible floor is the terrain at y 0, not the mesh floor ([shipyard.md](shipyard.md)).
8. **A decal with a name, even whitespace, is invisible in game** ([oriental-embassy.md](oriental-embassy.md)).
9. **Mud bricks 114402 come back with merges.** Search for them afterwards ([rammed-earth.md](rammed-earth.md)).
10. **New art uses no teal** and the Orient has no electricity (project conventions).

UniqueTypes in use: `Hacienda` = Bedouin Camp and Research Outpost; `Mod16` = palace and embassy; `TourismMonument` = lighthouse; `Mod3` = Taludas trading company.

## Files

| File | Covers | Read it when you |
|---|---|---|
| [bedouin-camp.md](bedouin-camp.md) | Nomad hacienda, tent quarters, needs, decrees, dark tents | edit the camp or add a hacienda with own resident needs |
| [sultans-palace.md](sultans-palace.md) | palace, neighbour-shaped quarters, gate, cross, decrees | edit the palace or make residences that change shape in a row |
| [lighthouse.md](lighthouse.md) | monument stages, unlocks, limits, UI, beacon items | edit the lighthouse, any monument, or fleet-wide items |
| [lighthouse-models.md](lighthouse-models.md) | lighthouse meshes, scaffolds, beacon light, workers | touch lighthouse graphics |
| [oriental-embassy.md](oriental-embassy.md) | Old World embassy, need substitution buff, model build | edit the embassy or a BuffFactory |
| [shipyard.md](shipyard.md) | Oriental Shipyard, Dhow, ship unlocks | edit the yard or add an Orient ship |
| [baghlah.md](baghlah.md) | warship asset, 1404 hull conversion, guns, sinking model | convert a ship or fix broadside behaviour |
| [trading-company-and-docks.md](trading-company-and-docks.md) | trading company, docks, Docklands goods, compatibility docks | add a dock or a Docklands trade good |
| [museum-modules.md](museum-modules.md) | museum pieces with own modules, creative exhibits | add a museum item |
| [farm-modules.md](farm-modules.md) | fertilizer, tractor, camel silo, honey module | edit farm modules or make a desert copy of a vanilla building |
| [compost-yard.md](compost-yard.md) | New World compost yard (moldy bread to fertiliser), generated model | edit the yard or cut parts off a vanilla building |
| [walls-and-fences.md](walls-and-fences.md) | neighbour system, fence, city wall, stone walls | make anything that connects to its neighbours |
| [smith-and-workshops.md](smith-and-workshops.md) | Oriental Smith, Workshop, pearl necklaces | edit a multi-recipe building |
| [rammed-earth.md](rammed-earth.md) | rammed earth product, works, sand pits | edit the producer or swap a cost product |
