# Deposits: which building the build button builds

How the engine picks the building for a deposit's build button, and how to give a session its own deposit. Read from vanilla data and released mods, not from the exe, and not tested in game, except that Return to the Orient's own river slot works this way in game
([lakes-irrigation-river-slots.md](lakes-irrigation-river-slots.md)). Which deposits an island gets: [mine-and-fertility-sets.md](mine-and-fertility-sets.md).

## The button takes the building from the Region asset

- The build button of a deposit builds `Region/SlotBuildings/<SlotType>/Building` of the session's Region asset. Nothing in
  the Slot or the building links the two. A second building with the same SlotType and region never gets the button.
- The Region *template* (`templates.xml`) holds the Old World set: Coal 1010304, Iron 1010305, Clay 100416, Tin 1010307 (the zinc mine),
  Copper 1010308, Cement 1010309, Unused 1010310, GoldOre 1010311. Region asset 5000000 has no SlotBuildings node of its
  own. New World 5000001 (Clay 101267, GoldOre 101311, Bauxite 1308, SAGas 1353, DLC12Ore1 1388, DLC12Ore2 1390) and Arctic 160001 list theirs.
- A slot and the buildings that snap to it share `<Slot><SlotType>` in assets.xml. Only a building with the deposit's SlotType fits it, in construction menu placement too.
- Symptom: a session on region Moderate offers the vanilla Clay Pit with Workers on its clay deposits.

## Giving a session its own deposit

1. Copy the Slot asset (clay deposit 101061) and give the copy a SlotType the region does not use.
2. Give the own building the same SlotType. It no longer fits vanilla deposits, and vanilla mines do not fit the new one.
3. Add `SlotBuildings/<SlotType>` = building to the Region asset with two conditional ModOps: create the node if it is missing,
   else add only the entry (another mod may have made the node).

Never change the vanilla entries of 5000000 or of the template: that changes the Old World.

- SlotType values: None, Random, Coast, WorkAreaMountain, River, DistributionCenter, Coal, Iron, Clay, Tin, Copper, Cement,
  Unused, GoldOre, WorkAreaCave, Oil, Gas, Bauxite, SAGas, DLC12Ore1, DLC12Ore2.
- Free in the Arctic: Bauxite, SAGas, DLC12Ore1 and DLC12Ore2 (region 160001 lists only GoldOre 116029, the template covers Coal to Cement).
- Bauxite, SAGas, DLC12Ore1 and DLC12Ore2 are New World only in vanilla, and no mod on mod.io used them in the Old World
  (scan of 925 downloads). Whether a type named after New World Rising needs that DLC is open.
- Precedents: Kingsgrove adds `GoldOre` to 5000000 with a plain `add` on `/Values/Region`: an own deposit with one blank
  mine that switches recipes. Taludas' Mine Slot Unification zeroes the template's SlotBuildings, removes 5000001's and
  builds mines from the menu.
