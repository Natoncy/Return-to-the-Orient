# Orient camels, ox wagons and the transporter cart

Wiring and placement numbers of the Orient vehicles pulled by a dromedary. Rules behind the numbers: [animals-and-carts.md](../anno-modding/figures-and-feedback/animals-and-carts.md). None of these had been checked in game in their final form when noted.

## Wiring

`data/config/export/main/asset/assets_includes/assets_feedback_balancing_orient.xml` → class → unit → cfg (paths under `data/graphics/vehicle/orient/`).

| Slot | Class | Unit | cfg |
|---|---|---|---|
| FactoryTransporter | 1404002303 | 1404002211 | `economy_market_horse_carriage_02/economy_market_horse_carriage_02.cfg` |
| FuelTransporter | 1404002304 | 1404002208 | `fuel_transport/fuel_transport_01_colony_02.cfg` |
| WarehouseTransporter | vanilla 117748 (Enbesa hand cart) | | |
| Residence 1/2 Vehicles | 1404002301 / 2302 | 1404002206 / 2207 (Transport Wagon 01/02) | `horse_drawn_carriage_colony02_01/horse_drawn_carriage_colony02_01_front.cfg`, same with `_02` |

- Despite their names ("Logistic Transporter Warehouse"), class 2303 and unit 2211 are the *factory* transporter. Vanilla Enbesa uses the same cart model with a donkey.
- Where the cart starts at a building is set with `.misc_data/tools/cart_marker/`.
- The stray camel in city streets is unit 1404002039, see [orient-units.md](orient-units.md).

## Transporter cart

- A local copy of the Enbesa donkey cart with the vanilla dromedary mesh.
- Camel: x 0.645324, y 0.026, scale 2.86. That is the preview placement (x 0.33, y 0.02, scale 2.2 against a ×1 cart) re-expressed for a ×1.3 cart. `ScaleStart` = `ScaleEnd` = 1.3 on cart, cargo and driver.
- Idle anim Scale 0.961538 (fits the 2000 ms idle sequences). Walk Scale 0.75 with EndTime 1200 (2 cycles per 2400 ms sequence).
- Texture `maps/economy_market_horse_carriage_02_diff_0..4.dds` (annotex `-f=diff -l=5` from a PNG). Recoloured in Lab, on cart-UV texels only: teal → sage (L60 a-13 b12; teal everywhere, because its trim line lies outside the UV mask), red/orange paint (hue < 55°, a > 8) → darker green L42, purple pinstripes → dark green.
- Harness: the local `rdm/economy_market_horse_carriage_02_lod0..2.rdm` is warped in place.
  - The shafts swing from their cart joint at local x 0.287 to a tip at x 1.25, 0.24 higher, spread × 1.166, so they meet the strap ends at ±0.19. The crossbar follows the shaft line.
  - The arch harness (16 vertices, x 0.91-0.97) becomes a strap over the back at local x 1.225 (model 0.50, the front of the hump). Each of its 4 profile rings sits about 1 cm outside the walk-cycle envelope: ±0.19 at 0.51, ±0.175 at 0.64, ±0.12 at 0.765, top 0.815.
  - The camel's envelope at model x 0.47-0.54 over all frames: half-width 0.178 at 0.5-0.55, 0.145 at 0.65-0.7, 0.095 at 0.75, top 0.795.
  - All LODs have the same 4 parts, so one bounding-box classification works for all.

## Residence wagons (Transport Wagon 01/02)

- The front cfgs are built from the vanilla dlc06 ones: cattle and bone-linked horns removed, the camel model block copied from the cart.
- Camel at x 0.45, scale 2.86, no rotation. (The ox was rotated -90° about y, scale 3.5/3.7 at x ≈ 0.48.) The hind legs clear the wheels; the shafts end at the front legs as they did on the ox.
- Walk Scale 1.5, EndTime 2400 (one cycle per 2400 ms sequence). The camel is about 25 % slower than the ox was, so its feet slide slightly. Idle Scale 1.009615, EndTime 2100 (4 × in the 8400 ms idle sequence).
- Bounding boxes in `.cfg` and `.ifo` raised to a top of 1.23. The rear trailers are unchanged local reskins.
