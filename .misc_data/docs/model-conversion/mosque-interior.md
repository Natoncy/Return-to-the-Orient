# The Grand Mosque's walkable interior

The prayer hall inside the finished Grand Mosque: files, rules and furnishing. General method and engine facts: [building-interiors.md](../anno-modding/models/building-interiors.md).

The tool is `.misc_data/tools/mosque_interior`. Its README has the build steps, checks and settings; read it before changing anything. Model: `data/graphics/1404_import/buildings/public/south/sultan_mosque/s_sultan_mosque.cfg` (monument 1404000327, creative ornament 1404004400).

## How it is built

- The hall is a **second MODEL** (`rdm/s_sultan_mosque_hall_lod0.rdm`) beside the untouched outer mesh. Basin and basin water are separate meshes.
- Method: own mesh written by Python, light baked in Blender, one baked atlas per building. For another interior reuse `model.py`, `bake.py` and `install.py`.
- It was tested in game and works; low sun leaking through the walls was found in that test and fixed afterwards (fix not yet confirmed).
- Bake headless with `headless.py`. The default cube of a fresh Blender scene once shadowed the whole bake.

## Project conventions

- **An interior must not poke through the outer model.** `poking()`, `outside()` and `holes()` in `bake.py` check this.
- **Small props are no more detailed than the units.** Shoes are 6-point wedges like the units' feet.
- **Worshippers stand on the centre of a rug panel** (`RUG` in `install.py`). The front man is the exception: he stands on the mihrab axis (x 0), where there is no panel.
- **No normal-map relief on the qibla wall.** The 1404 "white marble" photo has inlaid curves that look like dents.
- **Barefoot units only inside the Grand Mosque.** The courtyard keeps shoes. Unit `nomad02` is barefoot everywhere, and that stays.
- The interior is an addition to the monument and does not change its outside look.

## Furnishing

- Basin with water, candle flames (particles as in the Enbesa `street_lamp_02`), book stands (4 per side), chandeliers.
- The dikka is one closed platform at half its first height (floor 0.96). The kursi stands in front of it beside the large pier (x 0.90, z 1.5 to 1.8). The wheel chandelier above the dikka hangs 0.4 higher than the others (y 1.9).
- Two-row shoe racks stand inside, behind the balustrades left and right of the entrance, as part of the hall mesh.

## Units

- Barefoot worshippers: units 1404002070-073, `.fc` group `grandmosque_hall`, built by `barefoot.py` into `data/graphics/units/orient/1404/bare/`. The courtyard's lone imam was removed.

### Benches at the courtyard fountain (untested in game when written)

- Six sandstone benches with two gold taps each stand on the fountain's step; 4 of 12 seats are taken. Seated people only reach the rim, so they wash at taps, not in the basin.
- The units are asset 1404002076. Their cfg copies replace sequences 1000 and 3000 (the same pattern as the bath house guests, which works). They keep their shoes.
- The clip `data/graphics/units/orient/1404/wash/anim/wash_seated.rdm` was written in Python (`washclip.py`: two-bone IK on the 1800 biped, glb to rdm with `rdm4-bin`). **This is a reusable way to make new unit clips.** All four normal male bodies share one skeleton with identical binds.

### Pilgrimage crowd (untested in game when written)

- `s_sultan_mosque_pilgrimage.{cfg,ifo,fc}` has 170 people. `install.py` writes it; do not edit it by hand.
- It is variation 1 of 1404000327. The three pilgrimages (`monument_events/assets_pilgrimage_small/medium/large.xml`) select it:

```xml
<MonumentVariations>
    <Item>
        <VariationIndex>1</VariationIndex>
    </Item>
</MonumentVariations>
```

- The index points into the building's `<Variations>`, as in vanilla's stadium 6121 and the World's Fair. `RandomIdleVariations` lists variations that may show without an event; keep it empty here.
- Vanilla event crowds go up to 450 dummies per `.fc` and 121 per group.
