# Orient icons: tools, per-icon choices, emblems

How to add or redo an icon in this mod, and which turns and options were chosen. General rules: [icon-rendering.md](../anno-modding/textures-and-icons/icon-rendering.md).

Ship the PNG only. `render_all.js --install` still builds `_0.._3.dds` with annotex: delete them afterwards.

## Ornaments

Tool: `.misc_data/tools/ornament_icons` (README). Icons: `data/graphics/icons/ornaments/<name>.png`.

**Add one:** set the ornament's `IconFilename` to that path and run `node render_all.js --only <name> --install`.
- `PICK` chooses the variation shown (lighthouse 3 = finished stage, ruin_large 1, else 0), `OPTS` the turn per icon.
- It only scans `assets_includes/buildings/ornaments`, so monument icons are never re-rendered.
- A full re-run slightly changes the approved city gate, city wall, tower and lighthouse icons, because they predate the underground clip. Prefer `--only`.
- Converter grounds `*_0_0_W_H.png` are skipped. The `place_01` paving also exists only as PNG and may not show in game (unverified).
- Fountain: particles on, particleSize 0.45, cool particleTint.
- Icons made before this renderer were mirrored and unlit.

**Chosen turns (`rotY`):** statue 90, tent -90 (var02 inherits), tent_var03 180, tent_var04 0 (must be explicit, or it inherits), tent_var05 90, prayer_ground -90, both street canopies -90, `sultanspalace_palace` 90 (entrance bottom-right), `stonewall_junction_corner_b` unturned.
Mod walls are modelled along x, so they get +-90. Gates stay in their wall line, so the arch faces bottom-right (open to change).

**Variation icons**
- Name extra icons `<icon>_varNN.png` (NN from 01). A plain `_02` would clash with `place_02.png`, the menu icon of another ornament. The item for the `PICK` variation reuses the menu icon.
- `render_all.js` picks the entries up automatically; `_varNN` icons inherit the menu icon's `OPTS`. A menu icon may point at a variation icon (small ruin -> `ruin_small_var15`, a tent and the countryside category 1404004866 -> `tent_var02`): these keep their own variation's cfg.
- Present on: tent, small and large street canopy, small and large ruin, fountain, creative lighthouse, storage tower. Walls and fences have their own lists.
- **`orientPlace01` has none on purpose:** its 16 pavings look nearly alike, so it keeps one icon and a random variation. Do not add them again.
- Also none, as in vanilla: creative fields 1404004221-227, creative Grand Mosque 1404004400, copies of vanilla creative objects.
- Untested in game.

## Ships

`ornament_icons/render_ships.js --install` (options per ship in `SHIPS`), PNG only, `data/graphics/icons/ships/`: Oriental Trading Ship 1404005167 (`icon_ship_orient_cargo.png`) and the Baghlah warship 1404009702. Not checked in game.
- Angle: azimuth 325 / elevation 26 was accepted; 345 (nearly side-on) was wrong.
- Trading ship: stretchY 1.7 above deck 1.3, exposure 0.38, saturation 1.45, warm sky [1.02, 0.97, 0.88].

## Population

`.misc_data/tools/population_icons/popicons.py` writes `icon_resident_nomad.png`, `icon_resident_envoy.png` and `icon_residence_envoy.png` (green frame rebuilt from vanilla) to `data/graphics/icons/residents/`.
**Rerun it when a portrait tile changes.** Tune the crop per tier in `TILES`; `--out DIR` writes drafts. The workforce icons are separate. Not confirmed in game.

## Monument emblems

Shared code (frame, disc repaint, pedestal patch, gold palette, bevel): `.misc_data/tools/monument_icon/emblem.js`. One script per emblem: `lighthouse.js`, `bedouin_camp.js`, `palace.js`.

| Emblem (`data/graphics/icons/public_services/`) | Design | Used by |
|---|---|---|
| `icon_monument.png` | crescent on green | Grand Mosque |
| `icon_monument_lighthouse.png` | navy night sea, gold Pharos tower with beams | stages 1404004800, 1404007000, 1404007001, finished 1404007002, creative 1404007003 |
| `icon_orient_bedouin_camp_emblem.png` | crimson disc with dunes, three-pole tent with pennant inside the wreath | camp 1404008100, radius product 1404008102 |
| `icon_orient_sultanspalace_emblem.png` | royal purple disc, palace with onion dome | Sultan's Palace |

- The crescent damages the middle of the mosque pedestal, so x 30-98 is patched from the vanilla stadium emblem (`icon_stadium`): scale 0.885, offset +1.25/-2.25 px.
- The creative lighthouse's VariationIcons keep the 3D renders `ornaments/lighthouse*.png`.
- **Open:** `icon_monument.png` and `icon_bath_house.png` have no DDS; whether PNG-only emblems show in game was once doubted (see the open point in [texture-formats-and-lods.md](../anno-modding/textures-and-icons/texture-formats-and-lods.md)).
