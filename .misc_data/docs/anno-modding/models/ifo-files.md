# .ifo files

Dummies and hitboxes in any Anno 1800 mod: rail and canal connectors, mouse selection and the goods cart marker. Blockers, walkable ground and gates are in [blockers-and-gates.md](blockers-and-gates.md).

As in the `.cfg`, never write XML comments into an `.ifo`. Values for the buildings of Return to the Orient are in [orient-model-status.md](https://github.com/Natoncy/Return-to-the-Orient/blob/develop/.misc_data/docs/model-files/orient-model-status.md).

## Rail and canal connectors

A connector `<Dummy>` sits at the **centre of the tile just outside the BuildBlocker**. On the other axis it must be on a **tile centre**, never on a tile boundary.

For a blocker from −a to a, tile centres are −a+0.5 … a−0.5, and the outside tile centre is a+0.5.

| Vanilla building | Footprint | Dummies |
|---|---|---|
| `heavy_10`, `electricity_01` | 5×5, x/z −2.5..2.5 | `railroad01` (0,0,−3), `railroad02` (0,0,3), `railroadbase01` (0,0,0) |
| `harbor_12` | x −3..8, z −3.5..3.5 | `railroad01` (−3.5,0,0). Terminus, so no `railroad02` |
| DLC10 `basin_stage_02` | x −2.5..2.5, z −4..4 | `irrigation_connector` (0,0,4.5) |

### Which connector

- Irrigation **sources** (asset property `IrrigationSource`) use `irrigation_connector`.
- **Consumers** (asset property `Watered`) use `watersupply_connector`, like the vanilla Enbesa fire station `institution_colony02_02`.
- With `irrigation_connector` on two consumers, the connect-only pipe (condition 0x4000000) never appeared in game.
- A source has **at most one** `irrigation_connector` per `.ifo`. This is true of every vanilla file, and the exe reads only one per object. A second one needs a second object that the player places.

### Rail

- `railroadbase01` is the spline anchor. Put it on the rail line. It carries an extra `<Transformer><Flags>8</Flags>…` block **after** `<Extents>`, not right after `<Name>`.
- Letting rail pass through needs no asset change. `<LogisticNode><PathLayers>Railway` is something else: it makes the building's goods travel by train instead of by street.
- **Rail left behind after moving:** a `FactoryBuilding7` got `electricity_01.ifo` with its three rail dummies. When the building was moved in game, a copy of the rail stayed at the old spot. The vanilla oil power plant (`PowerplantBuilding`) doesn't do this. The probable cause is a missing `Blocking/HasBuildingBaseTiles` = 1 in the asset.
- To find a clear lane through a building that was not made for rail, convert its meshes with rdm4-bin ([rdm-files.md](rdm-files.md)) and build a top-down grid of maximum heights from the vertices.

### Canal: asset side

```xml
<Watered>
  <RequiresWater>1</RequiresWater>
  <MissingWaterInfolayer>119857</MissingWaterInfolayer>
</Watered>
```

- Write it last before `</Values>`.
- `Watered` is declared only on the `CityInstitutionBuilding_Africa` template, but it is also accepted on assets of other templates. Return to the Orient uses it on `CityInstitutionBuilding`, `PublicServiceBuilding` and `FactoryBuilding7`.

The visible pipes and troughs are in [water-cutouts-and-canal-pipes.md](water-cutouts-and-canal-pipes.md).

## Click hitboxes

The clickable area of a building is the list of `<IntersectBox>` entries in its `.ifo`.

- `Position` is the box centre and `Extents` are **half** sizes. Boxes are axis-aligned (rotation 0,0,0,1).
- **Symptom:** only the base of a building can be clicked. **Cause:** the box stops too low. **Fix:** stack more boxes.
- Vanilla tall buildings stack several boxes: the church has a body and a 0.5×0.5 tower box, monuments have 5.
- The vanilla `<BoundingBox>` covers the whole model (on the church it equals `MeshBoundingBox`). Grow it when you add boxes higher up, in case picking tests it first. Which one the engine checks is not verified.
- Vanilla boxes are often low (farms about 1 m), so vanilla is not the yardstick.
- Models from the 1404 converter have a generic box, ±2 wide and 1 or 2 m high, whatever the model. Fit the boxes of every converted building.

**How to fit boxes:** take the world-space triangles of the cfg, clip them into height slabs, take x/z min and max per slab, and make one box per height range where the outline steps. `.misc_data/tools/hitbox_fit` in the Return to the Orient repo does this: `scan.js`, then `fitall.js report`, then `fitall.js apply list.txt`. It appends boxes and grows the BoundingBox. Existing boxes stay, so the clickable area never shrinks.

## Goods cart marker

The goods cart appears at the dummy `transporter_spawn`.

- Vanilla (353 buildings) puts it right at the BuildBlocker edge: median 0.2 inside, 90 % within 0.53. A turned dummy mostly points its +x outward.
- The 1404 converter's default is a footprint corner such as (−1.25, −1.25), which is often inside a wall.
- **The engine draws vehicles at half their cfg size.** Cart and camel are 1.35 tiles long and 0.4 wide (2.7 × 0.8 in the cfg). This was measured in an in-game screenshot. The cart is centred on the marker.
- **The cart's heading does not follow the dummy's rotation.** With an identity rotation (+x), a cart stood facing −z. How the engine turns the cart is not known.
- With several BuildBlockers, the footprint is the blocker the marker stands in.

`.misc_data/tools/cart_marker` (same repo) checks this for all goods buildings: `list.js` (from the `S3.xml` of `mod_audit`) → `run.js` (top-down render, clip score, suggestion) → `compose.ps1` (captioned sheets) or `report.js` (`index.html`) → `apply.js --write`. Its README explains the scores. Renders show +x to the right and +z up, as in game.

## Coastal buildings

+x points to the sea and the shoreline is at about x = 0. Axis, quay areas and heights: [coast-buildings-and-quay.md](coast-buildings-and-quay.md).
