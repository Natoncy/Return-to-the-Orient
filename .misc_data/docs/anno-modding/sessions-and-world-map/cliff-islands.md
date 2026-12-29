# Cliff islands and Sky Trading Posts

How to make islands that can only be settled by airship, also outside the Arctic. The recipe follows vanilla data. The Old World version was built but not yet confirmed in game.

## What makes an island a cliff island

- Only the session's map template: `RandomIslandConfig/value/Type/id` = 5 in the `.a7tinfo` ([map-templates.md](map-templates.md)). There is no marker in the `.a7m` or `.a7minfo`.
- Ships cannot settle a cliff island. The tooltip says wrong island type.

## Assets needed per region

| Piece | Where | Vanilla |
|---|---|---|
| Ghost of the post | Region asset, `CliffDistributionCenterGhost` | Arctic (160001) 114775; the New World region (5000001) names 2632 |
| Cliff sibling of the trading posts | `DistributionCenter/KontorUpgrades/Cliff` on every main and imperial trading post | Arctic only: 112726, upgrades 116003 and 116004 |
| Unlock | trigger | Arctic: with 1 Technician |

- The New World has a ghost, but no trading post there names a cliff sibling.
- For another region, add your own three posts and ghost, and set `Cliff` on that region's trading posts. The models of `dlc11/graphics/buildings/special/airship_landing_platform/` fit the Old World style.

## Fertilities and mines

- Mine and fertility sets filter by `AllowedIslandType`. Add `CliffIsland` to the sets of your region, or cliff islands get nothing. Values and rules: [mine-and-fertility-sets.md](../islands-and-terrain/mine-and-fertility-sets.md).
- Alternative for fixed islands: explicit `FertilityGuids` with `RandomizeFertilities` 0.

## Room for the post

Reserve a flat building site: 10 x 15 tiles for the dlc11 model, 12 x 16 for the Arctic one (both equal the `.ifo` BuildBlocker). Islands too small for that should be type 2 (Decoration).

Blocking airships: [airship-no-fly-zones.md](airship-no-fly-zones.md).
