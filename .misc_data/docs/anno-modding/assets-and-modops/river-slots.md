# River-slot buildings: station, bridge and connector

How an Enbesa-style river-slot building gets its far-bank station and the channel bridge, and what must not be moved. The mechanics apply to any mod; the GUIDs 1404... are the Orient's. Island-file side: [lakes-irrigation-river-slots.md](../islands-and-terrain/lakes-irrigation-river-slots.md).

## What draws what

River-slot buildings use the templates IrrigationPropagationSource (Water Pump 114544) or SlotFactoryBuilding7 (Clay Harvester 117743).

- `<Slot><WorkArea>` names a **WorkAreaRiverBuilding** asset: pump 120271, clay harvester 120274.
- When the building goes onto a slot, that asset replaces the island's work-area object on the far bank (vanilla 117742, Orient 1404003913).
- Its `Object/Variations` cfg is the **station**.
- Its `WorkAreaPath/AreaPathConfig` cfg is tiled from the slot's `slot_main` dummy to the station's `slot_station` dummy. That is the **wooden channel bridge**.
- Changing the main building's cfg changes neither. A `BaseAssetGUID` clone inherits the work area silently.
- Both banks can start canals: the pump station's `.ifo` has its own `irrigation_connector` at 0/0/-1.

## Slot and work area are paired by an ObjectGroup

- The pairing is in the island gamedata, `ObjectGroupCollection`, duplicated in both area documents. Every river slot shares a group with its work-area object.
- **Symptom of a stale group:** a building on that slot gets no station and no bridge.
- This happened on `colony02_s_02` (ocean-side slot at 121.5 / 92.5) after the objects had been re-added with new IDs while the group kept the old ones. Fixed, untested in game. The other 30 slots matched vanilla.
- Re-run a group and geometry check after every island edit.

## The path is baked into the island files

- Each work-area object has a 2-point `BezierPath` in gamedata.xml, from `slot_station` to the slot's `slot_main`. On every Orient slot that is slot-local 0.86 / 0.48 / -3.04. The stations sit straight across at local x 1.0, z -7 to -10.
- A `slot_main` dummy in the **building's** `.ifo` is ignored (tested).
- Changing the route means editing the gamedata paths, which all buildings on that slot share.
- To connect a building that sits elsewhere, add a static end piece to its own cfg, from the end of the path into its wall. The River Noria does that.
- Channel mesh: 2 m segments along x, trough 20 cm wide, floor at the path line, rim +0.13, A-frame legs (+-0.45) at each segment centre, 2.45 m long.

### No channel at all

Use an empty node `<AreaPathConfig />`. It clears the template's default test path, as vanilla clay pit work area 100418 does. Write such a work area as a full template copy, not as a `BaseAssetGUID` clone, or it inherits the base's channel. This variant was dropped before it had its own game test.

## Geometry limits

- Local frame: the river is at -z, land at +z. Slot footprint x -2.5..2.5, z -3.5..0.5.
- All vanilla river-slot buildings (pump, clay harvester, paper mill) use exactly the slot's 5x4 BuildBlocker. The tiles beside and behind the Orient slots are river bed in `RiverGrid`, so do not widen the footprint. Scale the model to fit.
- `RiverGrid`: packed bits, index z*n + x, least significant bit first. The `Water` grid is a **land** mask.
- **Never move the footprint or the connector of a river-slot irrigation source.** The AI's canal goal is a fixed point of the slot (the pump's connector 0/0/1). Moving the River Noria two tiles inland left the AI's canal unconnected and froze the game in the farm search.

## Panel and build list

- The vanilla RiverSlot panel (slot 117741) lists `RiverslotFeature` 131694 `/Values/RiverSlotFeature/RiverslotBuildings` **with no region filter**. A building added there shows up on Enbesa slots too (seen in game).
- The Orient has its own slot 1404003905 with `GUIType Generic`. Its build button takes the building from `Region/SlotBuildings` (River -> 1404003903). The islands place only this slot (31 of them).
- Vanilla river maps exist only where the island has the pairs. A pump-style building cannot work on islands without river slots.

## In Return to the Orient

| GUID | What |
|---|---|
| 1404003903 / 3904 | Agate Collector (clone of 117743) and its work area with its own channel cfg |
| 1404003905 / 3913 | Orient river slot and slot work area |
| 1404004103 / 4105 | River Noria (clone of 114544, AI only) and its work area: a clone of 120271 with an Orient station and the inherited channel. Untested in game |

Files: `buildings/production/assets_river_orient_01_agate_collector.xml` and `assets_river_orient_02_river_noria.xml` below `data/config/export/main/asset/assets_includes/`; model scripts in `.misc_data/tools/river_noria` (`make.js`, `station.js`).
