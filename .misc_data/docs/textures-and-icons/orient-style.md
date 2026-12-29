# Orient style conventions and palette

The project's colour and style rules with their reasons, and measured reference colours (Lab unless stated). Method: [restyle-method.md](../anno-modding/textures-and-icons/restyle-method.md).

## Project conventions

1. **No teal or turquoise in new or reworked art.** This applies from the Oriental Embassy onward. Reason: teal had become the overused default accent of the Orient. Use cobalt, terracotta, gold, cream or warm green
   (hue about 115, not bluish). Greenish copper patina counts as teal. Existing buildings keep their teal; do not recolour them unasked. This overrides every teal frieze described in the building guides.
2. **Small visual fixes keep the look.** For a seam or misaligned texture on an otherwise good model, find the exact cause and change only that (UV tweak, same textures, same proportions).
   Reason: the city wall seams were once "fixed" by replacing 4 overlapping copies with one stretched block and resampled textures (4 arches instead of 3). It looked worse and was reverted for a small UV change.
   The real cause was per-copy alpha masks and copy offsets. Compare before/after renders from the same view. If a tweak is not enough, agree on it before restructuring.
3. **Less Enbesan, more 1404 Orient** for buildings taken from Enbesa or the New World:

| Part | Target |
|---|---|
| Walls | 1404 cream plaster, smooth, no brick relief. Older restyles add an 8-pointed-star tile frieze (teal and cream; use other colours for new work) |
| Thatch or tin-look roofs | wooden planks like the Nomad houses; striped canvas was tried and rejected |
| Corrugated tin | kept, unless it looks snowy (white tin on the oil plant became planks) |
| Tanks and vessels | hammered copper, not clay |
| Trees | palm `tree_jungle_palm_05_02`, sized to the old tree's height |
| Dry bushes (`bushes_dry/*`) | removed |
| Ground | no painted grass and no 3D grass, see [ground-decals.md](../anno-modding/textures-and-icons/ground-decals.md) |

## Reference colours

| What | Value |
|---|---|
| 1404 cream plaster | L 67-76, a 0-5, b 24-27 (Enbesa plaster was 57 / 3.5 / 16) |
| Smooth mud plaster (scholar residences) | 72 / 4.5 / 23, gloss 14 |
| Harbour teal tile (existing buildings only) | RGB 42,73,68 |
| Mosque slate-blue tile | RGB 79,98,105 |
| Plank roof | slope mean RGB about (141,101,61). The Nomad source is (170,124,76), judged too bright; use L x0.83 and a/b x0.88. Gloss 16 |
| Hammered copper | 50 / 21 / 30, metal 225, gloss 120 |
| Terrain sand (`beach_06`) | 64 / 4 / 18 |

- Plank source: the clean board field of `1404_import/buildings/residence/south/nomad_house/maps/s_nomad_house_03_diff` (x 85-233, y 361-492, a flat roof at about 160 px per world unit).
  Scale it to the target density, tile gap to gap with per-tile vertical offsets, and remove its baked vertical light gradient. Give the eave uneven plank ends (alpha) and the ridge horizontal boards.
  Build normals from the new wood's luminance.
- **The game keeps the hue but roughly halves the chroma.** Match a given hex colour in the texture and expect it duller in game.
- Ground-level surfaces read much lighter in game than walls; aim darker.

