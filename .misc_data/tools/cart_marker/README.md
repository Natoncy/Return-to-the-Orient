# cart_marker

Checks where the goods cart appears at each building (`transporter_spawn` dummy in the `.ifo`) and renders a top-down
view of the building with its props, the cart at the current marker and at a suggested better one.
Plain Node.js plus PowerShell for the captions. Needs the extracted vanilla tree on `D:\anno_data\1800`, `C:\tools\`
(rdm4-bin, texconv) and `../ornament_icons/scene.js`.

## Use

1. `node list.js ../mod_audit/out/xt/S3.xml` writes `buildings.json`: every asset with FactoryBase inputs or outputs
   (BaseAssetGUID chain resolved) plus warehouses and Kontors, if its cfg and ifo ship with this repo (main mod or a
   shared submod). One entry per cfg. NPC harbours (`Third_party*`) are left out. Only needed when buildings change.
2. `node run.js [--only a,b]` writes `out/<id>.png` and `out/report.json`. A partial run updates its rows in the report.
3. `powershell -File compose.ps1 -Status move -Name 1_move` builds captioned sheets in `out/sheets/`
   (`-Status ok,move,none,stuck,minor`, `-Cols`, `-Rows`, `-CellW`, `-Party own|third|all`).
4. `node report.js` writes `out/index.html` with every building and prints a tab-separated table.

`out/` is git-ignored.

## What it measures

- The cart is the Orient factory transporter (`economy_market_horse_carriage_02`: cart and cargo at ×1.3, camel at
  ×2.86, no driver), drawn at half that size like the engine does: 1.35 long and 0.4 wide, centred on the marker.
  The half size was measured in an in-game screenshot (2026-12-19). Until then the tool used the full cfg size, so the
  42 markers applied that day were chosen for a cart twice as big.
- **Heading:** out of the building through the nearest footprint edge. A turned dummy keeps the edge its +x faces
  (vanilla turns the dummy's +x outward). How the engine turns the cart at the marker is not known, this is an assumption.
- **clip:** share of the cart's top-down outline where the model or a prop is lower than the cart is tall there
  (geometry from 0.2 up, alpha-tested). **kerb:** share standing on something 0.06 to 0.2 high (kerbs, carpets, steps).
  **roof:** share hidden under something higher than the cart.
- A marker deep inside the footprint also counts the straight way out to the edge.
- Models behind a `VISIBILITY_TRANSFORM` condition (burnt ruin ground) are skipped. Feedback units are not loaded.

## Suggestion

Vanilla puts the marker right at the footprint edge: over 353 vanilla buildings the median is 0.2 inside, 90 % are
within 0.53. So candidates sit on every footprint edge, every quarter tile, 0 / 0.25 / 0.5 inside, heading outward.
Cost = clip×100 + roof×30 + kerb×20 + small terms for the distance from the old marker, for not being 0.25 inside and
for not being on a tile centre.

- Coastal buildings (TerrainType Coast/Water, Harbor, TradeCompany and ItemSocket templates) only use the −x edge,
  because +x is the sea. Mines and river slots keep their current edge.
- Variations and monument stages (same folder, footprint and marker) get one common spot. A member the common spot
  does not help falls back to its own best one.
- `ok`: clip ≤ 4 %, roof ≤ 35 %. `move`: the best candidate clips at least 2 points and 40 % less. `minor` / `stuck`:
  it clips (up to / over 10 %) and no edge spot is clearly better, usually because the footprint is smaller than the
  cart (2×2 market stalls). `none`: the `.ifo` has no `transporter_spawn`.
- `overrides.json` (optional): `{ "<id>": { "p": [x, z], "h": [nx, nz] } }` forces a spot, `{ "<id>": { "keep": "reason" } }`
  accepts the current one.

The report gives the suggested `.ifo` position (`xf`, `zf`) and a rotation that points the dummy's +x outward.
The pictures show +x to the right and +z up, which is the in-game handedness.
