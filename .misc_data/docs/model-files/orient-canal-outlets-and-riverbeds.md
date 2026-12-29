# Noria outlet, canal inlets and riverbeds of this mod

How the Noria and the water consumers connect to canals, and the cutout planes that hide sea water on the Orient islands. The general rules are in [water-cutouts-and-canal-pipes.md](../anno-modding/models/water-cutouts-and-canal-pipes.md).

## Noria outlet

The Noria 1404000212 (`data/graphics/buildings/orient/noria2/s_noria.cfg`) pours into a stone basin on its house wall:

- an Enbesa pump basin under the wall's blind arch;
- a short wooden spout above it that always runs;
- a wooden trough to the canal that shows only when a canal is connected.

Generator: `.misc_data/tools/noria_basin/build.js`. Its README has the measurements. It can be run again and rewrites the outlet blocks of the cfg, 5 rdm files and the connector dummy.

- The basin's UVs are mapped onto the Orient canal atlas, so it follows any change to the canal skin.
- **The connector moved** on 2026-12-10 from (−2.5, 0, −0.5) to (−2.5, 0, 1.5). Canals that joined at the old tile in existing saves lose their connection.
- **The Noria's house is an open passage**, not a closed shell. The wall is 0.18 thick, with its inner face at x −1.52. Never hide geometry inside it: the back of the first basin and its water showed in the archway. Basin, water and spout are now cut at x −1.57 (`WALL_CLIP`). That cut has not been checked in game. The rest looked right in game.
- Not confirmed: `VISIBILITY_TRANSFORM` on the strip with the water shader, the particle scales and the look of the stone basin.

**River Noria:** it keeps the metal DLC10 pipes, because its connector is a fixed point of the river slot. `.misc_data/tools/river_noria/make.js` removes the outlet and adds `dlc10_pipes.cfgpart` back.

## Canal inlets of consumers

The Acid Plant 1404000883, Fire Department 1404000376 and Bath House 1404000149 use the Noria's stone basin and the wooden trough of the vanilla Enbesa fire station. Not tested in game.

Generator: `.misc_data/tools/canal_outlet/build.js` (`node build.js [acid] [fire] [bath]`). Its README has all numbers. It can be run again.

- **Project decisions:** the upright wooden piece stands in the canal as in vanilla, and water shows only when the canal is connected **and** has water.
- The basin always shows. The trough pieces use condition 67108864. Basin water, trough water, stream and foam use 4096.
- The wall position is measured with rays. The fire station's wall is turned by −14.6°.
- **Bath House:** the basin fills the inside corner beside the door, from the corner of the door face round to the recessed wing wall. It has 0.97 size at the hand-set centre (−0.63, 1.97) and is cut by both walls. The wing pillar is only 0.15 thick, with the arcade passage behind it (the arch opens at x about −1.05), so the basin stops at x −0.98 and cuts only 0.07 into the pillar.
- **The Elmore mixer keeps its metal pipes** on purpose. It uses `bath_house/rdm/pipe_b1_lod0.rdm`, so don't delete that file.

## Cutout planes on the islands

68 copies of the vanilla plane 1002784 on 9 islands (l_03, l_05, l_06, m_02, m_04, m_05, s_02, s_03, s_05). Their IDs are `0x80FC0001_000000nn`. m_02 also has one vanilla plane. Nothing in this section was tested in game after the last change, and island changes reach new games only.

- They replaced 63 "river cover" rocks (`rocks_decoration_03/08`, scale 5). Each plane was a square as wide as the rock's longer side (scale 1.254 or 2.629).
- s_02 has an extra plane for the hollow at the riverbed's end (x 118–122.5, z 95.5–100): scale 0.45, ID …0004, kept off the shore 0.5 m away.
- The dip on m_05 at (202,147) is the shore of a real sea cove and was left alone.
- l_06, north-west river (x 143–155, z 238–281, open to the north bay): four planes of scale 1.2539, ID low words 17–20, all in area 8193. The top plane's north edge crosses the mouth at z 275, and 3 rock copies cover it. The main river on l_06 stays as it is.

**Widened on 2026-11-16**, because sea water showed at the riverbed edges. Every height map vertex below 0 was already covered, so the planes were simply too tight.

- All 68 grew by 5 m (scale +0.5, so 1.2539 → 1.7539). The vanilla plane on m_02 was not touched.
- Each side grew 2.5 m, unless the square would come within 1 m of open sea or an uncovered lake. That side stays exactly where it was and the opposite side takes the growth.
- This applies to m_04 west and south, plane …23187 on l_06 west, l_06 north-west top north, l_05, s_02 and the bottom of s_05. The rocks at the river mouths still line up.

**River mouths:** screenshots showed the outer plane's west edge as a straight water line on m_04 (x 71.7) and l_06 (x 163.8).

- m_04: the bed is below 0 along its whole length, so the edge can't move to dry ground. Two copies of the rock `rock_colony02_09` cover the seam.
- l_06: plane …723187 moved by +1.125 m (edge at x 164.89) and got 3 rock copies. The bed rises above 0 only at x ≈ 178, but the water edge should stay at the rocks instead of becoming a 14 m inlet.
