# Projectiles and blasts started by a trigger

Scope: how to make burning rocks, shells or explosions happen without a player or AI ship, with damage and fire on land buildings. Everything marked "confirmed" was seen in game. Credit: the working attacker and target set-up comes from Serp's shared mods (ObjectDummies, Disasters; GitHub `Serpens66/Anno-1800-Mods`).

## Basics
- **No trigger action spawns a projectile.** Projectiles come from an `Attacker`, from item actions (mortar, airship bombs) or from `SpawnImpactObject`.
- `MilitaryFeature` 140999 `CanAttackTable` is keyed by attack type and says who may damage and who may target what. `Seamine` has `CanDamageUntargeted` `Ship;HarbourBuilding;IslandBuilding` and no targeted lists; `HarbourTower` only ships, harbour buildings and mines.
- `BasicAttackType` brings hard-coded target rules (HunterAirship only shoots objects with `Bombarder`).

## A blast without a projectile (confirmed)
1. Spawn an object whose own animation drops it out of the sky (see [effects-in-cfg.md](../effects-and-audio/effects-in-cfg.md)).
2. At the landing, spawn an invisible copy of the quest sea mine 113694 for `General_Enemy` on the same spot.
3. About 200 ms later set its hit points to 0 (`ExplodeOnLethalDamage`).

Buildings take damage and become ruins after several hits. Damage and radii are floats in `Exploder`. Several mines 330 ms apart give several hits. The mine copy has no sound of its own.

## Real projectiles from a trigger (confirmed recipe)
- **Thrower**: Serp's building attacker (`BuildingDummy_WithOwner_Attacker`), `BasicAttackType` `Flak`, owner `General_Enemy`, with a `VehicleItem` in `InitSocketItems` whose `VehicleUpgrade/ActivatePirateFlag` is 1. The flag is what makes it hostile.
- **Target**: his air unit (`ObjectDummyWithOwner_Victim`), `AttackableType` `Airship`, owner `Test_Doedel`, spawned with `ForceContextPosition`, hovering about 2 tiles above the impact.
- **Aiming**: the game aims at the target's `.ifo` dummies `hit_metal_*`. Lay those points on the **ground** around the impact, and the shots land there. (Serp's file has 52 points spread over about 60 tiles, which is why his fireballs fan out.)
- **Projectile**: `ExplodingProjectile`, `ProjectileType` `Arc` (ShotAngle 60, speed 8 look right), with `Exploder` and `ProjectileIncident` Fire (as vanilla's `IgniteProjectile_A` 101562).
- **Damage on land buildings**: add the `Seamine` **property** (`TriggerRadius` 0) to the thrower and give it a `BaseDamage` above 0. The rock's blast then counts as a mine's.
- **Fire**: the incident must be unlocked for the island, see [incidents-and-fire.md](incidents-and-fire.md).
- Which of the last changes (Seamine property, BaseDamage, fire unlock) mattered most was not separated. A patch of the Flak row in `CanAttackTable` was removed afterwards.

Why it works, from the exe: the explosion (0x140D8F700) collects `Attackable` objects in a 2D radius and asks `CanAttack` (0x1413B4E60) for the shooter, for damage and for the incident. For blast damage `GetAttackType` (0x1413B5110) returns Seamine for a shooter with that property, Bombardier for one with `Bombarder`, else its `BasicAttackType`. The shooter must still exist when the shot lands: do not delete it while its rock is in the air. The check also fails for an object with ID flag 0x4000 (at +0x2E) or a protected one (0x140CEFE00). Blast damage may be multiplied by a factor the projectile takes from its shooter (0x140CEEF70, projectile +0x50), hence `BaseDamage` above 0; that is a suspicion, not proven.

### What does not fire
- A building attacker looks only for targets **in the air**. The same building as Seamine with ground targets never fired, even with `IslandBuilding` added to the targeted lists.
- Invisible copies of the pirates' Monster Gun 102450: hostile, aimed at the flagship, never fired. They probably lacked the pirate-flag item.
- Dummies without a Mesh property and without real vanilla cfgs may never load graphics.

### Timing
- With `ShootingTracking` `TurretFixed` the first shot came 0.2 to 1.9 s after the target appeared, different every time, and a turret with two muzzles (`harbor_04_turret`) lobs two rocks. `FullVolleyTime*` settings changed nothing. There is no turret speed setting; `TurnSpeed` exists only in `Walking`.
- `ShootingTracking` `Front` works on a building attacker, with one projectile per thrower.
- Model that fits all measurements (inferred, not seen in the exe): an attacker looks for a target about every 2 s at its own moment of the game clock, and attackers created one after another are about 0.2 s apart. A single delay can never be right twice.
- So: create several throwers per direction (ten used), let them stand ready before the impact, and show the target for a short window (100 ms; 300 ms gave two shots per direction). The count is then usually right but not guaranteed.
- `ReloadTime` is in tenths of a second. Make it longer than the thrower lives for exactly one shot.

### Spread
- With all throwers on one spot, all shots sometimes fly one way. Fix (confirmed): give each thrower its own place and its own target in its own direction, and let the thrower's `AttackRange` end between its own target and the next one. The gap between those distances is about as wide as the thrower's offset from the centre; keep it above about 1.5 tiles.

### Dead end: SpawnImpactObject with a sea mine
A projectile that leaves a mine on landing (vanilla 1048 -> 1889) does not work on land: the routine 0x140D92000 skips impact objects of the attackable type Seamine there. Mines in the water next to the island, once set off, turned almost the whole island into ruins at once, twice. Cause unknown. Do not use.

### Other observations
- Exploders of projectiles only play sequences 2410 (miss, water) and 2411 (miss, land).
- A forced ceasefire on an island blocks all attacks. Island protection (0x140B16530) skips participants with the Pirate property; an `Attackable` flag set by a buff (0x140CEFD50) also protects.
- Explosions and damage work in creative mode.
- Serp's sky attackers have AttackRange 0 and are armed later by an item or quest objective.
