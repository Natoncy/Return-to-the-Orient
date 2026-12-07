# Orient street skins

Desert-coloured copies of the two Enbesa street atlases, so Orient roads stop looking olive/green.

| Street | Asset | Vanilla source | Mod cfg |
|---|---|---|---|
| Desert Road | `1404000845` | `data/dlc06/graphics/effects/street/africa_street_01` | `data/graphics/buildings/orient/street/desert_road/desert_road.cfg` |
| Fast street (stone) | `1404005165` | `data/dlc06/graphics/effects/street/africa_street_02` | `data/graphics/buildings/orient/street/stone_street/stone_street.cfg` |

## Use

`node build.js "<mod root>" [vanilla root, default D:/anno_data/1800]` (Node, `C:\tools\texconv.exe`; reuses `../canal_orient/png.js` and `lab.js`).
It rewrites `maps/<name>_diff_0.._4.dds` and copies the vanilla `.cfg`/`.ifo`/`.bfg`, changing only the diffuse path.
Normal, height and metal maps stay vanilla (referenced from dlc06).

## What changes (Lab/LCh, parameters in `STREETS`)

- The yellow-green hue band (vanilla sits at hue 75–105°, a* ≈ 1–3) is pulled toward sand (hue 69/72; Orient sand beach_06 is Lab 64/4/18).
- Lightness +9 (road) / +6 (stone), chroma +4.
- Desert road: the saturated olive fringe (dry grass, C > 16) becomes a light sand drift.
- Stone street: moss in the joints (C > 9) becomes pale, low-chroma drifted sand; cobbles and kerbs read as sandstone.
- Alpha untouched. `_k.dds` are box halvings of `_0`, encoded `-sepalpha -f BC7_UNORM -m 0`.

`preview_desert_road.png`, `preview_stone_street.png`: vanilla (left) vs Orient (right), over Orient sand.
The colour moves live in `recolour.js`; `../canal_orient/build.js` reuses them for the noria crossing road decals (`preview_crossings.png`: desert road crossing on top, fast street crossing below). The wooden desert road bridge keeps its vanilla textures.

## Fast street bridge (`bridge.js`)

`node bridge.js "<mod root>" [vanilla root] [--preview]` (also needs `C:\tools\FileDBReader`).
Bridge `1404005166` uses `data/graphics/buildings/orient/street/stone_bridge/stone_bridge.cfg`, a copy of the Enbesa
stone bridge `data/dlc06/graphics/buildings/special/bridge/africa_bridge_stone_01` with a Middle-Eastern diffuse
(`maps/orient_bridge_01_diff_0.._4.dds`). Normal, height and metal stay vanilla; the repainted panels are flat there.

- Grey-brown brick and grey trim → warm sandstone (tone curve, fixed warm tint). Wood is kept.
- Roadway: the stone street's desert recolour, gutters clamped to the warm side.
- Arcade front: cream plaster spandrels with a red 8-pointed star rosette and a red frame line (placed from the
  plaster mask: largest inscribed circle / distance to the edge); arch stones striped red/cream (ablaq), the stripes
  follow the joints read from the ring's lightness profile.
- Wall behind the arches: the zigzag paint and timber sticks go; star-and-cross tile lattice in ochre/brick red
  with cream lines, laid out in world space (period 0.15). The rounded base stones become sandstone.
- No teal anywhere (palette constants at the top of the script).

The bridge geometry lives in the `.bfg` (FileDB; 20-byte vertices = float3 position, uint16 uv, 4 spare; it holds
several segment variants on top of each other, so the preview shows stripes where they overlap). The `.bfg` also names
the textures (UTF-16) and embeds a 32 px DXT5 thumbnail of the diffuse (`DiffAlphaData`). Both are patched in place:
the new diffuse path has exactly the length of the vanilla one (hence `orient_bridge_01_diff`), so every other byte
stays vanilla. A FileDBReader round trip is not byte-identical (tag ids get renumbered) and is not used for writing.

`preview_stone_bridge.png`: vanilla (left) vs Orient (right).
