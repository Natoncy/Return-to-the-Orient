# Vanilla units, sequence IDs and street traffic

Units and animations you can use in `.fc` files, how to swap the people of a region, and how street people, animals and carts are wired. True for any Anno 1800 mod.

## Two kinds of unit asset

- **Inhabitant** (and animal) assets: what `.fc` actors reference.
- **TrafficFeedbackUnit** (`CfgPath`): people, animals and carts that walk the streets, collected in `FeedbackUnitClass` assets. They cannot be used in a `.fc`.

A mod that wants its own people in both places needs both asset kinds; they can share the same `.cfg`. For Inhabitants, clone the vanilla one (`BaseAssetGUID`) and point its Variations at your cfgs.

## Vanilla units for .fc actors

The vanilla feedback scale is 0.5 everywhere.

Enbesa people: workers 117766-117769, street worker 117770, Tier 1 117771/773/775/777/779, Tier 2 117772/774/776/778/780 (large female, normal female, normal male, muscular male, child), traveling vendor 123781.
Others: dromedary 1000063 (scale 0.5), pigeon 1000142, African dog 118199, AF Police 123780, Prisoner 131607, AF Firefighter 123778, AF Doctor 130818, AF Military 123779, AF Scholar 127011, chicken 1000042.

Figures of a vanilla prison island: 101141 (prisoner, `data/graphics/campaign/units/prisoner_m_01/prisoner_normal_m_01.cfg`, a full resident animation set), 101142 / 1000183 (police officer), 1000162 (mounted police), 101590 (foreman).

The prisoner's stoop is only in three animation files of his own (`prisoner_m_01/anim`: stand01, idle03, walk01). For a man who stands and walks normally copy his `.cfg` and `.ifo`, point sequences 1000 / 1002 / 2000 at a resident's stand, idle and `m_resident_normal_walk_01` (Scale 0.5, EndTime 640 keeps his speed), and set the new Duration in the `.ifo`. The rest of his sequences are the residents' already. (Checked in Blender, not in game.)

Ways of carrying differ by region: Enbesa's women carry pots on the head (`stuff_carried`), many box carriers carry a crate on a bent back (sequences 2004 / 1002), Old World tier 1 women hold a basket in front (2001117, 2001118, 141089), Enbesa's travelling vendor (123970, class 123971) holds a tray in front and has only stand / walk / offer.

## Sequence IDs

| IDs | Animation |
|---|---|
| 1000, 1001-1003 | stand, idles |
| 1010 / 1011 | talk |
| 1020 / 1021 | 1021 = prayer (1404 homage clip) |
| 1040 | look at |
| 1061 / 5500, 5501 | lying / sitting (Tier 2 normal male has 1061). Sitting needs a seat in the model: [placing-people.md](placing-people.md) |
| 2000, 2100 | walk, run |
| 2201 | buy |
| 3003 / 3004 | bench work, no prop |
| 3000 / 3001 | hammer |
| 3002 / 3005 | workers: shovel / broom |
| 3009 | sledgehammer |
| prisoner 5200, 1010 / 1011 | pray, talk |
| prisoner 1000, 1002, 2000 | stand, idle, walk: bent over, arms behind the back (see below) |
| 5100 / 5102 | bucket: get water / empty water (bucket prop) |
| firefighter 3002 / 3005 / 3003, 3004 | pumping / repair / work |
| doctor 1001 | reads a paper |

Children use 1000/1001/1030. No bathing or stomping animation exists in vanilla. Newly invented sequence IDs (6100+) never showed an actor in game; map custom clips onto standard
IDs.

## Giving a region its own people

A building cloned from another region keeps that region's people, because its `.fc` lists them by GUID.

1. List every `GuidVariationList` (format in [fc-file-format.md](fc-file-format.md)) and the sequences each actor plays.
2. Accept a replacement when its `.cfg` has every animation the *original* unit had among them.
3. Rewrite the GUIDs in place (same length, so nothing else moves). Update `.cf7` copies too.
4. Compare with `git show HEAD:<file>`: only GUID bytes may differ.
5. Keep special figures (firefighter, physician, foreman, animals) if a swap makes no sense.
6. Watch for animals and objects that are actors too: parrots and cockatoos (use pigeons, or seagulls where a 5400 animation is needed), fountain objects, suitcase carts.

If a building still points at a vanilla `.cfg`, copy `.cfg`, `.ifo` and `.fc` into the mod first.

For bodies of your own under the vanilla animations and tools, see [own-figures.md](own-figures.md).

## Street traffic wiring

- A region's `FeedbackSessionDescription` asset (vanilla: `FeedbackBalancingModerate` 2001096 and its regional siblings) lists spawn classes for harbours, fields, transporters and residences. Residence and production spawns are in separate overwritable
  balancing assets (vanilla default 142613).
- Carts: `LogisticConfig/TransporterClasses` → FeedbackUnitClass → TrafficFeedbackUnit `CfgPath`.
- **Inherited list trap:** in a `BaseAssetGUID` clone, an empty `<Item>` with a `VectorElement` `InheritedIndex` keeps the base element. That is how foreign coaches or people keep driving through a new region. Resolve the inherited items before you assume a list is clean.
- **Stray animals** in the streets are traffic feedback, not herds. Vanilla class 118722 "AF | Stray Animals" = goats 118719-118721 + chicken 142551. Wild herds are separate (`AutoSpawn_Regions`).
- A class's `AllowedReactions` (for example `Talk;DangerAvoiding;DummyLayDown`) need matching sequences in the unit `.cfg`. A dromedary added to the strays needed 2100 (run) and 1010/1060/1061.
- Animals in front of carts: [animals-and-carts.md](animals-and-carts.md).

## Adding your own street walkers

- Walkers come from FeedbackSessionDescriptionOverwritable / `Inhabitants`: per SpawnBuildings (a **FeedbackBuildingGroup**) a list of SpawnClasses with `AutoSpawnsPerBuilding`.
- The Region asset's `FeedbackDescription` picks the description. Region Moderate 5000000 has none, so FeedbackBalancingModerate 2001096 applies -> its OverwritablePart is Default_NoOverwrite **142613** or Mercier **142616**.
- **Trap:** 142616 derives from 142613 (BaseAssetGUID) and lists the inherited entries it keeps by `InheritedIndex` (0-8, 11, 12, 15, 16; entries with only a VectorElement mean "keep unchanged"). What it does not list is dropped, so a new entry must be added to **both** assets.
- **Trap:** copies of vanilla residences are in no residence group (2001013 and others list GUIDs), so they spawn no walkers until you add them to a group.
- Needed per kind of walker: a TrafficFeedbackUnit per model, a FeedbackUnitClass per group (reactions and flags), a FeedbackBuildingGroup with your buildings, one Inhabitants entry in each of the two descriptions.
- Vanilla numbers: Farmers 2 per residence (class Residence1Persons 2001014), Old World tier 1 also 0.5 children, 1.5 animals per residence, 2 street workers and 1 box carrier per production building. A night watch class to copy for guards: 142735 (Greet; DangerAvoiding).
- Field workers: `FeedbackDescription/FarmFieldConfig/FarmFieldBuildings` (Building -> PersonSpawners/UnitClass). Woodcutters: `WoodcutterConfig/WoodcutterBuildings`.
- A mounted figure or one with only a handful of sequences is a poor traffic unit: no vanilla traffic unit uses `mounted_police.cfg`, which has 6 sequences.
