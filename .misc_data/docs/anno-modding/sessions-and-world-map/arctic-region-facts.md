# Vanilla Arctic facts for an Arctic-based session

What differs from the Old World when a session, tier or building is based on region 160001 (Arctic). Read from vanilla
data, not checked in game.

- Region 160001 has `HasHappiness` 0: heat replaces happiness. Needs use SupplyWeight (sum = ResidentMax) and `HeatValue`.
  Explorers and Technicians sum up to 60, of which 32 is need 112708 Heat, covered by a Heater's HeatProvider and not by a
  public service. Mood texts: 116347 / 116014 / 112801 / 116015.
- `RequiresHeat` comes from the templates (`FactoryBuilding7_Arctic`, `FreeAreaBuilding_Arctic`, `FarmBuilding_Arctic`,
  `ResidenceBuilding7_Arctic` ...). Copies of Arctic buildings need heat, copies with Old World templates do not. Charcoal
  Kiln 114705 sets RequiresHeat 0. Heater 114751 burns Coal, not gas.
- The `SessionArctic` template defaults Region to 5000000: always set 160001. Extra Arctic nodes: `Undiscover`,
  `StaticMinimapImage`. The only map frame is `data/dlc03/sessions/maps/colony_03_sp` (size 1920, playable area
  330 400 1830 1900). `Undiscover` and the fog: [fog-of-war.md](fog-of-war.md).
- Hooks that differ from Moderate: marketplace storage list 120059, tier lists 502002 / 502024 / 502010, sort lists
  502051 / 502039 / 502045, population group 112641, fertility anchor 114236, item pool 193770. There is no Arctic workforce
  slider (25000087) and no commuter node (501065).
- Arctic warehouses, depot, pier and lodge have no Template, only `BaseAssetGUID` on Old World assets. The last warehouse
  stops the inherited upgrade with `<NextGUID>0</NextGUID>`. Removing NextGUID from a copy inherits the Old World upgrade.
- Hunting cabins keep a `FactoryInputs` item 1955 (FakeCultivationArea). Keep it when replacing the production.
- The vanilla Arctic Road is 112113.
- Mine slots 116037 with work area 1000253: [mine-slot-geometry.md](../islands-and-terrain/mine-slot-geometry.md). Snow layers of the ground: [ground-materials-and-reskinning.md](../islands-and-terrain/ground-materials-and-reskinning.md).
- Region 160001 has `RequiredSoundBanks`, so a music or voice bank can be added there with a plain `add`.
