# Building kits, palace modules and the Enbesan palace kit

Assembling buildings from vanilla kit parts so that they look closed, and vanilla facts for a second palace, palace skins and Enbesan palace-style buildings. Paths are relative to `<extracted>`, the unpacked vanilla data.

## Assembling from a vanilla kit

- Vanilla islands of traders contain building kits (many models of one style without footprints). They can be assembled into real buildings: write a `.cfg` that names the vanilla `.rdm` files with a placement each, and give it an own `.ifo` and ground.
- Before using a piece **render it from every side**. Many are attachments with an open back, or have arched openings in the end walls that the kit closes with a separate door piece.
- Measure the parts before planning. Many are not exactly on the grid: an end may start 0.05 tiles inside its tile, so two open ends set face to face leave a slit through wall and roof. Overlap them by about 0.02.
- **An open end reads as a hole**, even where a neighbour should connect. End every arm with a closed gable part and let pieces meet front to front. Players judge each piece as a building of its own, like the vanilla wings.
- Where buildings or modules attach, the visible outline must reach the edge of the build blocker. Measure the outline at ground level (y > 0.05) before choosing blockers.
- Roofs stand on the floor slab, not on the parapet.
- Before placing something on a building, cast a ray down through its footprint to find the real floor. A turret put on the visible roof height floated above a notch.
- A tower placed inside a gallery shows its shaft through the windows. Cut the mesh below the roof line.
- Raised parts that should follow the ground: [terrain-adaption.md](terrain-adaption.md). Ground per blocker rectangle: [ground-decals.md](../textures-and-icons/ground-decals.md). Closing an open wall end by script: [rdm-files.md](rdm-files.md).

## Vanilla palace (249947)

- Wings are 3 x 3 and run along z, hall 2 wide and centred. The angle opens to -x / +z, the junction to -z / +z / +x, the end connects at +z, and the gate leaves the row z in [-0.5, 0.5] free.
- A skin (`Skin` template plus `Object/Skins/SkinList`) must keep the footprint and the number of variations. The hall has 4.
- The exe (build 2024-11-11) contains the GUID 249947 in about 40 places and the palace ministry 269602 once. A second building of the Palace template may therefore take its departments from the vanilla asset. This was not confirmed.
  - Safe design: give the second palace a full copy of the vanilla Palace property, and add targets for your region to the vanilla effects. Then both readings behave the same.
  - Another way, used by the published New World Seat of Power: no second Palace, but a Monument with a cloned PalaceMinistry and effects merged into the vanilla ones.
- Target pools that already contain Enbesa's buildings: all production (6000018, 193856), harbour production (193400) and loading time (193480).
- Pools for town halls, trade unions, harbourmaster's offices and public services do not. Enbesa's buildings are town hall 117859, trade union 117858, harbourmaster 117860, and services 114518, 114519, 114520.

## Creative-mode palace ornaments

- Vanilla ornaments of template OrnamentalBuildingRuin: 12665 palace, 12673 connecting modules (`InfluencedByNeighbors` + `BuildingBlockPool`, 6 variations), 12689 gate. Copy the whole asset and swap the `.cfg` files.
- They are listed in the groups 12707 (creative menus 10140 Old World and 10166 New World) and 12779 (creative menu 10245, Enbesa).
- Unlock new ornaments with a trigger of their own. A trigger that already fired in a save does not fire again, so never extend an old one.

## Ketema's palace kit

- The palace `dlc06/graphics/quest/quest_ketemasisland/3rd_party_10_interactive_palace_main.cfg` is built from the one-tile kit `dlc06/graphics/buildings/3rd_party/3rd_party_trader_colony02/3rd_party_colony_02_*.cfg`, turned by 5 degrees. The kit and the palace have terrain adaption 0.

| Part | Facts |
|---|---|
| `side_middle` | 1 tile of gallery, 2 wide, open ends, columns at +x, starts 0.05 inside its tile (x -0.45) |
| `side_end` | closed gable at +x, starts at x -0.50 |
| `side_l`, `side_t`, `side_cross` | closed arm ends. `side_l` arms are 2.167 long, off the grid; build junctions from crossed `side_middle` / `side_end` instead |
| `entry_*` | raised gallery on stilts, outer wall at +z; slab at y 2.60, parapet 3.12 |
| `main_corner`, `main_middle` | walls 4.88 high, slab 4.83. Four corners form a tower at +-0.465, not 0.5, or a slit stays in the middle of each side |
| `roof_corner` | hipped roof end, 3 wide |

- After undoing the 5 degree turn: end blocks x -10.71..10.36, z -3.17..1.05; middle block x -8.22..7.68, z -5.71..2.72; centre z -7.30..5.42. Shifted by (0.175, 0.56) it fits a 21 x 13 footprint.
- `side_l` fits a 3 x 3 L-shaped footprint at offset (-0.48, -0.48).
- The model lacks the corner of its front right terrace (an `entry_middle_v05` at about (7.33, 2.76)). An `entry_corner` fills it.
- There is no central tower. The notch in the front of the roof ring holds a fire bowl on a block at y 6.97 and is open down to the terrace roof at y 3.81. A tower must start at about 3.79.
- Matching paving: `dlc06/graphics/buildings/storytelling/fortress/maps/3rd_party_03_paved_ground_02`.
