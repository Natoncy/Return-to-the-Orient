# Incidents: starting fires, spreading, unlocking

Scope: how fire (and explosion, riot, illness) can be started by a trigger or by damage, why it often does not happen, and how it spreads. Addresses are from the exe of 2024-12-05.

## Costliest trap: incidents are locked per island by population
- `GeneralIncidentConfiguration` 2001023, `PerRegionUnlocks/<region>/IncidentUnlocks/<type>/AreaPopulationUnlocks`.
- Fire in `Moderate`: 200 Farmers (15000000) or 1 Scholar (118745) or 1 Tourist (601379); FeatureUnlock 140595. An island inhabited only by a mod's own tiers **never** qualifies.
- Symptoms: no random fires, no fire from damage, burning objects ignite nothing.
- Fix: add your population levels with `Amount` 1. Side effect: vanilla's random fires then happen there as well, so offer a fire station.
- The same rule exists for riot, illness and explosion.
- Adding the unlock alone did not bring fire from projectiles; the shooter's attack type mattered too (see the projectile guide).

## Starting a fire
- `ActionStartIncident` on real buildings burns and spreads (seen in game on residences).
- How it counts: it goes through the filter items one after another, starts, then counts, and stops once the maximum is reached. With N building kinds and maximum M you get up to `M + N - 1` incidents. Buildings that cannot catch it still count.
- Which building burns is the game's order, not the nearest one. A filter can limit it to an island (`ObjectIslands`), not to a radius.
- Options never written by vanilla but known to the action: `DisableSpreading`, `DisableIntensityTick`, `DisableFireDamage`. Vanilla does write `DisableInitialSpreading`.
- A projectile with `ProjectileIncident` applies it to **every** object in its blast radius that the shooter may damage. This is the way to get fire near a point. Vanilla's fire bomb sets `CausedIncident` Fire, `CausedIncidentBuff` 192004 and a `CausedIncidentDuration` in ms.

## Fire from damage
- `FireIncident` 2001025 `BombardmentFireChance`, by hit points left: 10 % below 90 %, 25 % below 50 %, 50 % below 30 %, 75 % below 20 % (0x140CEDF80). It also checks the unlock (0x14089E220).
- A sea-mine blast started no fire in tests, even with five hits and also after the unlock was added. Do not change the vanilla table.

## Spreading
- A burning object does not ignite neighbours. `IncidentInfectable/PerIncidentProximityEffect/Fire/ProximityEffect` (Distance, InfectionChanceDebuff, IntensityThreshold) raises their fire **chance** within Distance. Vanilla: 2 tiles, 2.5 / 5 / 7.5 points.
- An incident rolls every 30 to 40 s whether it spreads (0x140ABD920); then one candidate catches fire (0x140AC03E0). Candidates are the objects its proximity effect was put on (0x140AC2700, 0x140AC1C20; the footprint comes from the `.ifo` BuildBlocker, else the bounding box).
- A building cannot catch an incident (0x14103FB20) if its owner has no `allowIncidents`, it already has one of the same or higher rank, it is a ruin or protected, or its `Infectable/<type>` is 0.
- The debug switch `Incidents.ToggleSpreading()` stops all spreading.
- Entry points: `ActionStartIncident` at run time 0x1415430E0, per object 0x141543540, start routine 0x14089ED20; spreading chance 0x140AC1900 and 0x140AC2B20; sum of the chance debuffs 0x141040600.

## Tried without success
- **Spawned burning objects.** A copy of vanilla 125016 (template `QuestObjectInfectable`, the only spawnable thing found that burns) spawned for `Human0` does burn and gives the fire message, in creative mode too. It never ignited a building, not even with Distance 18 and chance 100. Nothing in the code explains it.
- **Explosion incident on an invisible object.** ExplosionIncident 141655 (`DamageAndFireSpreadDelay` 2800) should set the surroundings alight; vanilla starts it with `ActionStartIncident` `Explosion` + `PlayerIncidentCommunication` `ExplosionDefault`. On a spawned infectable object with `IncidentInfectable/Explosion` nothing was seen. That block also knows `ExplosionCoreRadius` (never written by vanilla) and `DamageExplosionChance/CheckMin/CheckMax`, the chance to explode when damaged. Vanilla buildings: core damage 1000, outer radius 2, outer percentage 25.
- Not tried: a fire source built from a real building template.

## Testing
- Creative mode has no random fires. Test fire in a regular game before drawing conclusions.
