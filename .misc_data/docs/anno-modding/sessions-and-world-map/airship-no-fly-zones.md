# No-fly zones for airships

What blocks airships, why one big blocker does not work, and how to build and lift a zone.

## Two mechanisms

1. **Object**: an `<AirBlocker>` polygon (4 Positions, `xf` / `zf`) in the building's `.ifo`. It may reach past the BuildBlocker; the asset then needs
   `Blocking/AdditionalBlockRectSize` = tiles of overhang (how much larger the redrawn rectangle is when the object
   appears or goes; vanilla never uses more than 3). This one is not in the asset XML except for that number: search the
   `.ifo` files.
   Vanilla examples: Hot-Air Balloon ornament 136241 (3 x 3 plot, 9 x 9 blocked; not listed for the Arctic region), the Palace main
   building (inside its plot), investor skyscraper `residence_tier05_04_01_master.ifo`. Copy the balloon; placed by hand it works.
2. **Island terrain**: `GameSessionManager/WorldManager/AirBlockerGrid` in an island's `gamedata.data`, one bit per tile. Set on
   8 vanilla islands. Static: no trigger action edits it. Grid format: [island-files.md](../islands-and-terrain/island-files.md). Use objects for a temporary (quest) zone.

## A blocker only counts in its own 128-tile square

- The path planner is painted rectangle by rectangle, and for each one the game asks for the objects standing in exactly that rectangle. When a
  session is created the rectangles are the squares of a 128-tile grid. A polygon that reaches further has no effect there.
- One balloon with an overhang of 719 tiles therefore did nothing (tested: airships flew anywhere; 4.9 % of the zone was
  effectively covered).

## Building a large zone

- Place a grid of blockers, one per 64 x 64 cell (64 divides 128), each blocking exactly its own cell, overhang 62.
- One asset (one GUID): variation 0 a visible mark (e.g. the balloon), the others with vanilla's empty model on a one-tile
  plot, one variation per position in the cell. Place them in the island files without rotation, so the `.ifo`'s x / z are the map's.
- By the game's rule this covers 100 %. Not confirmed in game when written.
- Lift it: `ActionDeleteObjects` with `ObjectFilter/ObjectGUID` = the asset's GUID and `ObjectSession` = the session removes all at once. Not confirmed in
  game when written.
- Saves do not store the blocking (rebuilt from the objects), but the objects come from the island files when the session is
  created: a new game is needed.

After an "it works" from a tester, check which build they had played: a false confirmation delayed this finding.
