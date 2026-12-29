# The .fc feedback file: format, conventions, symptoms

How a building's walking and working people are stored, which rules the engine enforces, and what to check when nobody shows up.

True for any Anno 1800 mod. Building names from the Return to the Orient mod appear only as examples. Where facts came from in-game tests, that is said.

## Where feedback lives

- A building's feedback units are in the `.fc` next to its `.cfg`, with the same base name. Nothing references the `.fc`. The asset only carries
  an empty `<FeedbackController/>`.
- Actors in a `.fc` reference **Inhabitant** (or animal) assets by GUID. `TrafficFeedbackUnit` assets (people and carts walking the
  streets) cannot be used in a `.fc`. See [vanilla-units-and-street-traffic.md](vanilla-units-and-street-traffic.md).
- A `.cf7` next to a `.fc` is a readable copy of it. When you change the `.fc`, mirror the change or regenerate the
  copy with `AnnoFCConverter -r`.

## Bytes: text with binary holes

The file is XML-like text, but `CDATA[...]` blocks hold raw binary: an int32 byte length, then the data. They occur in `GuidVariationList`,
`ValidSequenceIDs` and walk `DummyGroup` blocks.

- Edit byte-safe (Node `latin1`, Python bytes / `latin-1`). A UTF-8 round trip destroys the file.
- `GuidVariationList` = pairs of (int32 Inhabitant GUID, int32 variation). Variation -1 = random.
- `ValidSequenceIDs` = int32 list of building states, for example `CDATA[8 0 1]` = 8 bytes, states 0 and 1.
- Walk `DummyGroup` CDATA is `[-1,-1,-1]`; copy it as is.
- When you parse, skip each `CDATA[` by its length prefix. Binary data can contain `<`, `]`, CR and LF.
- **Parser pitfall:** an actor is an `<i>` child of `<FeedbackConfigs>`. `<BoneLink>` comes first in some files and near the end in others (field
  modules), so splitting on it skips lists. Walk the tags with a stack.

### Line endings and layout

- Vanilla `.fc` files (all 588) use one compact layout with CRLF and a final CRLF.
- `AnnoFCConverter -w` writes the same layout with lone CR line ends. That is the only difference: turning lone CRs into CRLF, while skipping the
  binary CDATA by length, reproduces vanilla files byte for byte.
- A compact CR-only `.fc` showed no units at all in game (bath house). It was changed to CRLF. Whether CR-only was the cause was never confirmed.
- Other CR-only `.fc` files do work in game. Those use the other, tab-indented layout (`\r\t<SplineData />` first), so CR alone is not
  fatal there.
- Practice: write CRLF.

### Validation

`AnnoFCConverter.exe -r x.fc -o x.cf7 -y -e` parses the file and decodes the CDATA. Use it after every edit, on a copy. `annomod fc --decode` decodes as well.

## Dummies

- **Orientation: actors face their dummy's local +x.** On every foreman or walker waypoint, +x points at the next target.
  Checked over 677 vanilla walk pairs: the start dummy's rotated +x (standard q·v·q*) points along the walk (median cosine 0.81), +z does not
  (median -0.02). Single dummies can disagree (`heavy_02` `walking_worker_01_0` faces +z).
- For yaw `a`, local +x is (cos a, 0, -sin a).
- A dummy with `RotationY` a has Orientation w = cos(a/2), y = -sin(a/2) and faces (cos a, sin a) on (x, z).
- **`RotationY` = -yaw mod 2π** on pure-yaw dummies. It is editor metadata, and inconsistent on tilted FireDummies.
- **Mirroring a building across x = 0** needs `q' = mirror(q) ⊗ yaw(180°)`, with `mirror(q) = (w, x, -y, -z)`, not the mirror alone. Fire and bird
  dummies were treated the same way. `RotationY` becomes `(π - RotationY) mod 2π`. For plain yaw dummies: x → -x, yaw → 180° - yaw.
- **Ids:** dummy and group `<Id>`s are unique across the whole DummyRoot (the highest one seen was 76). Give new ones max + 1. Some shipped
  vanilla-derived files have a group and a dummy sharing one Id.
- **Names must be `<group>_0, _1, _2 …` without gaps.** The game looks them up by name. Every unit whose name is missing stands on the first dummy, inside the
  others. 1,858 of 1,860 vanilla groups are numbered like this. Ids may have gaps. Found on the Grand Mosque; the in-game confirmation of the fix was
  still pending when this was written.

### HeightAdaptationMode

| Mode | Effect | Use |
|---|---|---|
| 0 | keeps the dummy's y | water buildings, harbour decks, scaffold decks |
| 1 | adds the dummy's y on top of the terrain height | land buildings, ground spots |

- Mode 0 is relative to the **object's own height**, not to the ground under the figure. A vanilla talk group (mode 0, figures up to 3 units from the middle) placed on a slope therefore has some figures floating
  and others sunk in. For land with a slope use a copy of the `.fc` with mode 1 and y 0 (the `_at` files of the vanilla groups are mode 0 too).
- Mode 1 with a small platform y makes units float: the bazaar's 0.10-0.12 platform heights floated until y was set to 0. Raised spots with mode 1 and
  y ≈ 1 (bath pools, terrace) sit right.
- In-game tests on land buildings (bath house, bazaars) showed mode 0 actors invisible and mode 1 actors visible. This is **not a general rule**: vanilla land
  buildings use mode 0 with y > 0 thousands of times, and the Jugglers Camp (mode 0, stage at y 0.20/0.25) shows its units.
  Part of the bath house problem was a missing `.ifo` (see below). Prefer mode 1 on land, and suspect mode 0 only after the other causes.
- On water, mode 1 snaps to the terrain, which is the sea floor (inferred). Vanilla harbour decks use 0, with 1 only for ground or ship spots at y 0.
  Monument ground workers use 1, World's Fair scaffold workers 0.

## Actors

- One FeedbackConfig = one kind of figure. It makes `ActorCount` figures, or, if `MultiplyActorByDummyCount` names a group, one figure per dummy of that group. ActorCount does not multiply that (vanilla's dance floor: ActorCount 4, 31 dummies). `CreateChance` is a percentage.
- Each figure starts at `DummyName`, or at one dummy each of `StartDummyGroup`.
- **Group actors** (`MultiplyActorByDummyCount` + `StartDummyGroup`, for example worker_hammer, bird_land) multiply by themselves when you add dummies to the
  group.
- **Path walkers** reference dummies by name *and* Id (`DummyName`/`DummyId`, `TargetDummy`/`TargetDummyId`). A second walker needs its own group, a copied config
  with remapped names and Ids, and an `ActorNames` entry at the same index.
- `ActorNames` and `FeedbackConfigs` must keep the same length.
- A replacement unit must have every animation (`<SequenceID>` in its `.cfg`) that the *original* unit had among those the actor plays. Vanilla actors
  already mix in units that lack some of the actor's animations, so requiring the full actor set is too strict.
- Feedback actors cannot use visibility conditions, and there is no "watered" state (the only `RequiresWater` building with a `.fc`, the Enbesa fire
  station, uses state 0 only). For condition-bound people see [people-in-cfg.md](people-in-cfg.md).

### Loop elements

`Loop0` runs once at the start (usually size 0.5 / 0.5 and show), `Loop1` is the working loop.

| Element type | Action |
|---|---|
| 0 | walk to a dummy (WalkSequence, start and target dummy as name + id, the id pair written twice) |
| 1 | play a sequence (MinPlayTime / MaxPlayTime in ms) |
| 2 | wait |
| 3 | branch |
| 6 | show / hide, with fading |
| 9 | size |
| 10 | turn |
| 11, 13 | roam round a dummy |
| 12 | play one of several sequences (`m_SequenceIds` CDATA) |

Sequence IDs in it index the **figure's own** `.cfg`: [vanilla-units-and-street-traffic.md](vanilla-units-and-street-traffic.md).

### Figures standing inside each other

Vanilla multiplies some figures by a foreign, larger group (80 vanilla configs; the Arctic production template puts 3 shovelers on the 1 shoveler dummy). They look alike and move in step, so nobody sees it. With figures that differ it shows. Check for:

| Finding | Meaning | Fix |
|---|---|---|
| SAME | more figures than places: multiplied by a group larger than the start group, or ActorCount above its places | multiply by its own group |
| STACK | figures of two configs start on one dummy (vanilla hides them in a hall; in the open they overlap) | one dummy each |
| CLOSE | two standing places nearer than about 0.2 (cattle 0.3) | move one |
| THROUGH | a walk passes nearer than 0.10 - 0.13 to another figure's place | move the place or a way point |
| AIR | a figure plays a sit sequence (5500 / 5501) with no seat under it, or with its shins in something | put the dummy before a seat: [placing-people.md](placing-people.md) |

- A gap in the dummy names stacks figures too, see "Dummies". So does an inverted FeedbackBlocker: [blockers-and-gates.md](../models/blockers-and-gates.md).
- Not a fault: carriers of several configs stopping at one dummy of a shared route. They are let out one after the other, as in every vanilla warehouse.
- Figures with ShowObject 0 do not count.
- Put these checks into the script that writes the `.fc`, so they do not come back with the next export.

## Building states: the most expensive trap

**`<ValidSequenceIDs>` in `FeedbackDefinition` lists the building states the file supports. In a state that is missing there, the engine drops every actor.**

- Production buildings switch from state 0 (idle) to state 1 (working). A `.fc` with `CDATA[4 0]` (state 0 only) shows its units at first and loses them after
  about 30 seconds, or after the building is moved. Residences and public buildings never leave state 0, so they look fine.
- The proof came from bisecting in game: the vanilla `agriculture_02.fc` (`CDATA[8 0 1]`) dropped onto the Camel Farm model kept its units.
- **Any `.fc` on a production building must list 1.** Listing all of 0-7 is fine: `CDATA[32 0 1 2 3 4 5 6 7]`.

`<FeedbackLoops>` maps state → loop per actor: `<k>state</k><v>loop index</v>`. An actor plays only in the states it lists.

- Vanilla: production buildings use k 1, institutions k 0, monument actors both k 0 and k 1. States up to 4 occur in vanilla factories
  (`mining_01` maps 0-4, `food_colony01_01` uses 4).
- Ornaments have no working state, so k 0 is enough. A finished `MonumentColony` stage needs k 1 too: the Grand Mosque's units showed on the ornament but not on the
  monument while their actors only had k 0.
- The Noria's vanilla twin (`basin_stage_02`) uses k 1 only.
- **The MainObject actor needs a loop for every ValidSequenceID.** Config 0 with `<MainObject>1</MainObject>` is the building itself: which of its own `.cfg` sequences it plays per state. Factories: state 0 -> 1000, state 1 (working) -> 3000. A factory without an `.fc` therefore probably never switches to its work sequence and shows no smoke. After the Kontor's
  ValidSequenceIDs were raised from 0-1 to 0-7 while its main object still mapped only k 0, zooming in made the whole building (model, props, cranes,
  people) vanish and only the quay stayed. Likely cause (inferred): in an unmapped state the building has no loop to show, and feedback only runs at close zoom.
  Fix: map every listed state (k 0-7 → v 0); not yet confirmed in game. No vanilla `.fc` has such a gap.

### Loop patterns

- Vanilla factory actor (Clay Pit): `DefaultState` DummyName = `group_0` + its Id, Visible 0, FadeVisibility 0 in both loops. Loop0: scale (element type 9), idle 1000,
  **show (elementType 6: ShowObject 1, FadingMode 2, TimeOffset 30)**. Loop1 DefaultState SequenceID 1000.
- Such actors exist in state 1 only, so they always enter through Loop0. With more states, a switch restarts Loop1, whose Visible 0 hides the actor
  with no show step to follow (theory).
- Vanilla always-visible pattern (cdlc02 painter): **`IsAlwaysVisibleActor` 1**, `DefaultState` Visible 1 + FadeVisibility 1 in both loops, Loop1
  `ResetToDefaultEveryLoop` 1.
- Multi-state vanilla actors have one `SequenceDefinition` per state (Clay Pit actor 0: k0 → v0, k1 → v1).
- For units that vanished on production buildings, none of these patterns helped on their own (always visible, a show step at the start of Loop1, 8 identical `SequenceDefinitions` with k n → v n).
  `ValidSequenceIDs` did. A file that combines all of them works.

Fishery groups (`fishing_n`, `walk_n`, `fish_n` ...) are explained in [coast-buildings-and-quay.md](../models/coast-buildings-and-quay.md).

## Removing all units from a building

Keep `DummyRoot` and replace everything from `<FeedbackDefinition>` through `</ActorNames>` with the vanilla empty form (as in `world_map_01_2.fc`):

```xml
<FeedbackDefinition><FeedbackConfigs /><ValidSequenceIDs /></FeedbackDefinition><ActorNames><i>[Root Object]</i><hasValue>1</hasValue></ActorNames>
```

## Nobody shows up: checklist

| Symptom | Cause / check |
|---|---|
| Units vanish after ~30 s, or after moving the building | `ValidSequenceIDs` lacks state 1 |
| Units on the ornament but not on the monument | actors only map k 0 |
| Whole building vanishes on zooming in | MainObject actor lacks a loop for a listed state |
| One custom unit type never appears, others do | **its unit `.cfg` has no `.ifo` next to it** (confirmed in game) |
| Same, with home-made sequence IDs (6100+, 6199) | those IDs never showed an actor; use standard vanilla IDs |
| Several units inside each other on one spot | gap in the `<group>_N` dummy names |
| No units on a `CityInstitutionBuilding` (police, fire station, hospital), even with a proven `.fc` | cause unknown; bake the people into the `.cfg`, see [people-in-cfg.md](people-in-cfg.md) |
| No units at all in a new file | CR-only line ends in the compact layout (suspected), HeightAdaptationMode 0 on land |
| Nothing at all | file is 0 bytes (this has happened) |
| Units float | mode 1 plus a platform y, or a prop/mesh with a baked lift |

**How to bisect in game:** add single-dummy marker actors on open ground (mode 1, y 0): one vanilla control unit, then one per suspect variable (unit, variation,
sequence, group size). Force a variation through the variation index in `GuidVariationList`. Cross-test: put the failing unit in a building that works and a working unit on
the failing building's spots. Remove the markers afterwards. This is how the missing `.ifo` and `ValidSequenceIDs` were found after static checks had found nothing.

## Fire dummies

- 1544 `FireDummy` in 187 vanilla `.fc` files: typically 5 to 10 per building, **on** roof and wall surfaces, y up (or x up), extents 0.1 to 0.35, HeightAdaptationMode mostly 0.
- Symptom of getting it wrong: the UI says the building burns but no flames show, because the dummies sit inside the closed mesh.
- Method: sample points on connected upward-facing surfaces at least 0.6 wide (narrower ones are sills), not covered from above, spread by farthest point, 3 to 10 by plot size, extent 0.25 (this fix was not yet confirmed in game).

## Writing a generator

- Top level: DummyRoot (hasValue, Name, Groups of [Name, Groups, Dummies, Id], Dummies, Id) + IdCounter + SplineData + FeedbackDefinition (FeedbackConfigs, ValidSequenceIDs as CDATA) + ActorNames.
- Dummy: Position, Orientation, Extents, RotationY, Id, HeightAdaptationMode.
- Figure config: GuidVariationList (who), FeedbackLoops (state -> index of the SequenceDefinition; factory workers 1 -> 0, people who are always there 0 -> 0), Loop0, Loop1, ActorCount, CreateChance, MultiplyActorByDummyCount.
- Let the generator check that no spot and no walked line crosses a part or a prop.

Read spots and unit/sequence lists from a spec, write `DummyRoot`, one actor per group with the always-visible pattern above, `ValidSequenceIDs` for every state you list, and CRLF. When extending a file that already has
actors, take the union of its `ValidSequenceIDs` and give the MainObject actor every state. Monument construction stages can reuse a trimmed World's Fair `monument_01_01.fc`: one actor block shared by all
stages, only the dummies differ. Finding good spots: [placing-people.md](placing-people.md).
