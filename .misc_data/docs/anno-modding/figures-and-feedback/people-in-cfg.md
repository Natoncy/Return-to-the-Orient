# People and effects built into a building .cfg

The alternative to `.fc` feedback: animated people as FILE wrappers or skinned MODELs, plus tools and particles linked to a bone.

## When to use it

- The building's `.fc` does not play (seen on three `CityInstitutionBuilding`s).
- The people must obey a `VISIBILITY_TRANSFORM` condition, which feedback actors cannot.
- They must never vanish. Example: the Orient's Fire Tower (`tower_orient_02`) has no feedback actors; its soldiers are skinned MODELs in the building `.cfg`.

## Pattern A: baked FILE wrapper (confirmed in game)

Used in Return to the Orient for police, fire station and hospital (`data/graphics/units/orient/emergency/<unit>_<seq>_<seq>_<seq>.cfg`, each with a copied `.ifo`).

1. Copy the unit's `.cfg` and `.ifo`.
2. Add a looped `SEQUENCE 0` that chains the unit's own sequences in time (the file name lists them).
3. Set `ADJUST_TO_TERRAIN_HEIGHT` 0.
4. Place it as a FILE in the building `.cfg`. FILE yaw = the yaw you would give a feedback dummy, because units face +x in model space.
   Scale: about 0.48-0.5, like feedback units.
5. **The parent needs its own model sequence:** `<Sequences>` with a `SEQUENCE 0` (no tracks) in the `.cfg`, and a `<Sequence>` with Id 0 in the `.ifo`.

Why step 5: a FILE child plays the parent's current sequence id. Vehicle cfgs have their own SEQUENCE 0, unit cfgs do not. Before the parent had a sequence, even the police
carriage was invisible.

- Every vanilla institution has such a sequence: `.ifo` `<Sequence>` Id 0 for Enbesa and colony01, 1000/3000 for the Old World. Buildings converted from
  Anno 1404 have none.
- Place the `.cfg` block at the end before `</Config>` and remove the converter's empty `<Sequences>` at the top. Place the `.ifo` block before `<BuildBlocker>`.

```xml
<Sequence>
    <Id>0</Id>
    <Duration>1000</Duration>
    <Looped>1</Looped>
    <Speed>1</Speed>
</Sequence>
```

## Pattern B: skinned MODEL

From the vanilla strongman, seesaw and tower: a skinned MODEL (vertex format with I4b, `NumBonesPerVertex` 1, `ShaderID` 8) with one ANIMATION, plus a looped `SEQUENCE 0`
track `Type 0, ModelID n, AnimationID 0`.

- `<Sequences>` must come **after** `<Models>` (vanilla order: after Particles, before Collisions). 1404 and sbm converter cfgs carry an empty `<Sequences>` near the top. Do not fill
  that one. Suspected reason: tracks parsed before the models do not bind, and an un-animated skinned mesh renders invisible.
- Vanilla cfgs give `<MaterialLODInfos>` to all models or to none. `harbor_04`'s skinned soldiers use `[0][][][][]`.
- **It is not guaranteed to work.** Seven bath guests built into `s_bath_house.cfg` this way never rendered. Neither moving `<Sequences>` nor adding
  `MaterialLODInfos` helped; static poses were prepared but not tested. The cause is unknown; the building went back to normal feedback units.
- For a retry, the guest transform was `ORIENTATION_TRANSFORM` (feedback spot, yaw quaternion, scale) + `VISIBILITY_TRANSFORM` 4096 (= watered; AnimationTime 2, Mode 1) +
  `ADJUST_TO_TERRAIN_HEIGHT` 0 (keeps the model's y), looped sequences 0/1000/3000 with one track per guest.
- Condition 4096 = watered (vanilla fire-station pattern), 67108864 = dry.
- Inserting blocks by script can add bare LFs to a CRLF file; renormalise afterwards.

## Tools held by a unit: bone-linked static MODELs

Vanilla does this for Santa's list: `BONELINK_TRANSFORM` BoneID + `ORIENTATION_TRANSFORM` offset, vertex format `P4h_N4b_G4b_B4b_T2h`, `NumBonesPerVertex` 0. Make the mesh
two-sided.

- Offset = s × the tool's bind in the 1404 holder-bone frame (s = the body rebind scale, see [converting-1404-units.md](converting-1404-units.md)).
- Links used: sickle → R Hand (its bind sits at Dummy02), silk basket → L Hand (Dummy01), indigo bag, spice backpack and coffee baby bag → Spine1, fire breather's flare → L Hand,
  bottle → R Hand.
- The tools' own 1404 clip tracks could not be read (the exporter matches the tool bone names to nothing, compressed gr2). A rigid hold is an assumption.
- The tools were untested in game when noted.

## Bone-linked particles

Vanilla bone-links particles in 101 places (factories). In a unit `.cfg`: a PARTICLE with `BONELINK_TRANSFORM` (ModelID, BoneID) + `ORIENTATION_TRANSFORM`, switched on by a
Type 1 track (ParticleID, start/end ms) in each sequence that needs it.

Worked example with all numbers: [orient-jugglers-camp-fire.md](https://github.com/Natoncy/Return-to-the-Orient/blob/develop/.misc_data/docs/feedback-units-and-audio/orient-jugglers-camp-fire.md). Lessons from it:

- Vanilla particle files are baked recordings. A particle `Scale` in the `.cfg` did not shrink how far the particles fly.
- An `.rdp` header's Center/Extents give the effect's size. Read it before you place a vanilla particle.
- In game, sequences played faster or were cut shorter than their clip length, so late effects in a clip may never show.
- To evaluate a bone at time t from an rdm4 glb, read `JOINTS_0` as u8; a float-only accessor reader returns nonsense.
