# Spawning, placing and removing objects by trigger

Scope: what `ActionSpawnObjects` and its neighbours can do, chance and random places, and how triggers behave in savegames. Seasons, banners and icons: [recurring-events-and-notifications.md](recurring-events-and-notifications.md). Projectiles: [projectiles-by-trigger.md](projectiles-by-trigger.md).

## ActionSpawnObjects
`SpawnGUID`, `Amount`, `Owner` (for example `Neutral`, `General_Enemy`, `Human0` = first human player), plus the siblings:
- `SpawnArea`: `SpawnContext` = `Object`, `ForceContextPosition`, `Area`, `PlayerKontor` or `ClientObject`; `ContextGUID` may be a marker, any placed object, or a building type such as a residence; `DistanceToContext`, `MinObjectDistance`, `MaxObjectDistance`, `SpreadObjects`, `SpawnAreaType`, `ContextMarkerName`.
- `SessionFilter/Sessions/Item/Session`.

| Goal | How | Status |
|---|---|---|
| Exactly on a placed object | `ForceContextPosition` + `ContextGUID` | works in game |
| On a named place of another object | `SpawnContext Object` + `ContextMarkerName` = a dummy name in that object's `.ifo` (vanilla: `quest_spawn_0`) | works in game |
| Random within a radius | `SpawnContext Object` + `DistanceToContext` | used by vanilla; there is no "at least this far from the context" |
| Several in fixed directions | a hub object whose `.ifo` names the places, then one invisible object per place, then the real objects forced onto those | works in game |

- An object with a `Building` property only lands on free ground; in a dense town it ends up at the edge. With `ForceContextPosition` it stays where told.
- With `SpawnContext Object` dummies refuse to spawn on the same spot as a building (observation from Serp's mods).
- Height: a spawned object seems to be put on the **ground**, not at the height of its context object (a glowing disc spawned 3.5 above a crater floor never showed; not proven). Way out: raise a narrow column of terrain to just below the wanted height and put the context object on it. Then both readings give the same height.
- The matching removal is `ActionDeleteObjects` with an `ObjectFilter`. It removes **every** object of that GUID.
- `ActionSetObjectHitpoints` with 0 sets off an object that explodes on lethal damage.
- Appearance per state (calm, smoking, burning): one `VisualObject` per look, spawned on a permanently placed invisible anchor and deleted again. Confirmed for smoke and light.

`ObjectFilter` knows GUID, session, islands (`ObjectIslands/Item/Island` = Island asset), participant, label, quest area and `MaxObjectCount`. It has **no distance filter**: "all buildings near this point" cannot be said.

## Chance and random places
- `ActionExecuteActionByChance` has success and failure branches and can be nested. Vanilla only ever gives the chance as a variable; a plain `FloatValue` in percent was written by the mod this comes from, and its result was not separately confirmed.
- To pick one of n places with equal chance, nest: 1/n for the first, else 1/(n-1) for the second, and so on.
- "Twice as likely at the edge" is ambiguous. A ring further out is far bigger, so decide first whether a chance is meant **per place or per area**. With equal shares per ring, a tile in the outermost ring was hit 800 times less often than one in the innermost. Share of a ring = chance per tile x area of the ring.
- Draw the result: a map with sample points and a graph of chance by distance catches such errors before a game test.
- Not known: whether objects can be spawned far from the hub's island, at sea or on mountains, and at which height at sea.

## Overlapping sequences
- Because delete works per GUID, two runs of the same sequence take each other's objects away. Either never let them overlap, or give each lane its own copies of every spawned asset.
- Guard: a flag unlocked at the start of a run and locked a second before the next may begin; the trigger has a negated sub-condition on it.
- Lanes: to go faster than one sequence allows, add triggers with copied assets, own flags, and an offset start.

## Triggers in savegames
- A savegame keeps every trigger as it was when first registered. After changing one, ship a one-shot trigger with a **new GUID per revision** that unregisters and registers the changed triggers again.
- Auto triggers with a `ResetTrigger` that have fired can be registered again when a savegame is loaded, so copies pile up. Seen in game: a repeating trigger ran three times in parallel (6.9 and 4.6 s apart) in a savegame that had been saved while it was active. Use the busy flag above.
- A one-shot "reset everything" start trigger also ran again after loading and threw a running cycle back to its start. Guard it with a "is running" flag set by every phase.
- Triggers that are built anew by another trigger's register action (auto registration off) use the current files at the next phase change; they need no revision.
- Do not spawn into a session from game-start triggers when the session is only created later.
- `ConditionPlayerCounter` with the default counter `ObjectBuilt` and a building as Context: `LessThan 1` = "the player has none", `AtLeast 1` = "has one". Not checked in game: whether the count falls when the building is torn down.

## Properties that a template lacks
An asset may carry a property its template does not have, and it works (confirmed with `Mesh`, `Seamine` and `Selection` on a building dummy). Useful for debugging: `<Mesh />` plus `Selection/Selectable` 1 and a name make an invisible helper visible and clickable.
