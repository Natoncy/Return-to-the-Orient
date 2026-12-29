# Orient units: GUIDs, sequences, bodies, traffic classes

Which Orient unit GUID to put into a `.fc`, which animations it has, which 1404 body it wears, and the Orient traffic classes. General sequence IDs and vanilla
units: [vanilla-units-and-street-traffic.md](../anno-modding/figures-and-feedback/vanilla-units-and-street-traffic.md).

Asset files: `data/config/export/main/asset/assets_includes/units/`. Traffic balancing: `assets_includes/assets_feedback_balancing_orient.xml`.

## Two kinds of unit asset

| Kind | Template / base | Used by | GUIDs |
|---|---|---|---|
| Building feedback | Inhabitant (`BaseAssetGUID` = vanilla Enbesa inhabitant) | `.fc` actors | 1404002040-073, 076 |
| Street traffic | TrafficFeedbackUnit (`CfgPath`) | FeedbackUnitClasses | 1404002001-039, 2201-2216 |

They share the same `.cfg` files under `data/graphics/units/orient/`. Project block for feedback units: 1404002001-2401. Before taking a new GUID, search all branches:
1404002074/075 are already the nomad and envoy starter objects.

## Building feedback units (`assets_inhabitant_building_feedback.xml`)

| GUID | Unit | Vanilla base |
|---|---|---|
| 2040 / 2041 | Generic Worker M Normal / Muscular | 117766 / 117767 |
| 2042 / 2043 | Generic Worker F Normal / Large | 117768 / 117769 |
| 2044 | Street Feedback Worker | 117770 |
| 2045 / 2046 | Tier 1 Large Female / Normal Female | 117771 / 117773 |
| 2047 / 2048 / 2049 | Tier 1 Normal Male / Muscular Male / Child | 117775 / 117777 / 117779 |
| 2050 / 2051 | Tier 2 Large Female / Normal Female | 117772 / 117774 |
| 2052 / 2053 / 2054 | Tier 2 Normal Male / Muscular Male / Child | 117776 / 117778 / 117780 |
| 2055 | Traveling Vendor | 123781 |
| 2056 | Bath Guest | 117775 |
| 2057 | Bazaar Trader (variation 0 stout, 1 slim) | 117775 |
| 2058-2068 | special workers and performers, see below | 117775 |
| 2070-2073 | barefoot worshippers: **only** in the Grand Mosque prayer hall | 117775/777/776/778 |
| 2076 | washing men, Grand Mosque fountain (1000 = sit, 3000 = wash) | 117775 |

(Short numbers = last four digits of 1404002xxx.) The Tier 1 child's boy variation uses the Tier 2 boy, because no Tier 1 boy exists.

### Special units with their own 1404 clips

Only the listed sequences exist. Do not use these units in talk or walk loops.

| GUID | Unit | Sequences | Used at |
|---|---|---|---|
| 2056 | Bath Guest | 1000 stand, 3000-3002 wash | Bath House |
| 2057 | Bazaar Trader | 1000, 1001-1003 idles | Bazaar, market stalls, warehouses, Kontor, Guild House |
| 2058 | Date Gatherer | 1000 idle, 2000 walk, 3000 work | Date, Olive, Aniseed farms |
| 2059 | Coffee Plantation Worker | 1000 stand, 3000 reap | Pomegranate, Pistachio, Chickpea farms |
| 2060 | Silk Farmer | 1000, 3000 work | Silk Plantation, Rammed Earth Works |
| 2061 | Sugarcane Worker | 3000 work (sickle) | Palm Lumberjack, Tea Brewery |
| 2062 | Carpet Knotter | 3000-3002 work | Carpet Workshop |
| 2063 | Indigo Farmer | 1000, 1001 idle, 3000 work | Kaftan Tailor, Turban Weaver |
| 2064 | Spice Farmer | 3000-3002 work | Spice Mill, Cold Press |
| 2065 | Almond Gatherer | gatherer clips | Almond Plantation |
| 2066 | Rose Grower | silk-farmer clips + basket | Rose Nursery |
| 2067 | Belly Dancer | 1000/3000 dance02, 3001 thank02, 3002 dance01 | Jugglers Camp |
| 2068 | Fire Breather | 1000 bow, 3000 drink, 3001 breath01, 3002 breath02 | Jugglers Camp |

The coffee worker's 1404 "lazy" clips are SLEEP (2100-2102, lying down). They put a worker to sleep in a drying bed and were dropped.

## Region rule and what was swapped

Convention: Orient buildings show Orient people. Every non-creative, non-monument Orient building whose `.fc` showed Old World, New World or Arctic people was remapped to 2040-2055 (63 files, 1,497
unit entries), and the vanilla Enbesa inhabitants 117766-117780 and 123781 later followed (103 entries, 11 files, replaced in place).

Kept on purpose:

- Creative-mode buildings, and the monument construction stages (`s_sultan_mosque_unfinished_00-02`). The lighthouse stages reuse the mosque's actors.
- Pigeons (parrots and cockatoos became pigeons, or seagulls where a 5400 animation was needed), the oil pump's fountain object, the airship platform's suitcase cart, AF Military (Kontor),
  AF Scholar (127011), Enbesa tourists.
- Still vanilla: Old World workers in `lab_orient_01/02` and `agriculture_orient_08`.
- Partial match: `kontor_01-03` actor #6. The Old World worker could run (2001); the Orient M Normal worker cannot.

Two assets were localised for this: Marketstall Blank 1404000355 → `market_stalls/marketstall_blank/` (copy of vanilla `mall_04`), and the silver mine work area 1404001301 →
`mining_orient_01/mining_orient_01_workarea.*` (copy of the shared silver-bars New World slot).

## Orient street traffic

`FeedbackBalancingOrient` 1404000231 (base 2001096) holds the spawn configuration. Its residence and production spawns are in the overwritable balancing 1404001233 (base 142613).

Two leftovers of the base asset were fixed: Old World coaches 142947 (an inherited empty `<Item>`) and Old World `Residence1Persons` 2001014 as an extra Tier 1 class (now 1404002101).

| Class | Content |
|---|---|
| 1404002101 / 2102 | Residence 1 / 2 Persons |
| 1404002103 / 2104 | Residence 1 / 2 Children |
| 1404002105 | Base Harbour Workers |
| 1404002106 | Production: Street and Workforce Transfer |
| 1404002107 | FarmWorker |
| 1404002108 | Residence 2 Special |
| 1404002109 | Stray Animals |
| 1404002301 / 2302 | Residence 1 / 2 Vehicles |
| 1404002303 / 2304 | Factory transporter / fuel transporter |
| 1404002305 / 2306 / 2307 | Harvester / tractor / harbour boats |

- **Stray animals** (goats walking the streets) are traffic feedback, not herds. Vanilla class 118722 "AF | Stray Animals" = goats 118719-118721 + chicken 142551. The Orient uses the standalone
  copy 1404002109 with a camel added (1404002039, weight 300 = the three goats together; chicken 200). Goats were kept deliberately.
  `camel.cfg` = vanilla dromedary plus the goat's extra sequence IDs (2100 run = walk × 1.6; 1010/1060/1061 = idles), because the class allows `Talk;DangerAvoiding;DummyLayDown`.
  Not checked in game when noted. Wild herds are separate (`AutoSpawn_Regions` Mod3).
- Carts and wagons: [orient-camels-and-carts.md](orient-camels-and-carts.md).

## Bodies: converted Anno 1404 units

Method: [converting-1404-units.md](../anno-modding/figures-and-feedback/converting-1404-units.md).

- 37 unit cfgs under `data/graphics/units/orient/inhabitants/**`. In each, only MODEL 0's `<FileName>` and its first `<cModelDiffTex>` were changed at first. Sequences stayed.
- New files: `data/graphics/units/orient/1404/<body>/rdm/<body>_<skeleton>.rdm`, `maps/<body>_diff_0..4.dds` (annotex `-f=diff -l=5`, BC7) and `anim/`.
- The lower 1404 detail (about 100 triangles) is accepted. Monument construction stages stay on their original units (project convention).
- Mapping:

| Orient unit | 1404 body |
|---|---|
| Tier 1 men / women | nomad01, nomad02 / nomad03, nomad04 |
| Tier 2 men / women | envoy01, envoy02 (s_citizen_01/02_c) / envoy03, envoy04 |
| Children | boy, girl |
| Traveling vendor | water salesman |
| Workers | common, sugarcane, indigo, shipyard, goods carrier, pearl fisher |
| Street workers | sack carrier, miner, spice, sugar mill, roaster |
| Female workers | wealthy, perfumer, rose, almond |

- People in vehicle cfgs were swapped too (animal handlers, camel carriages, market carriage, fuel transport, agricultural vehicle and harvester, boats): each got a 1404 body rebound onto its own rig (a boy on
  `t2_small_m_01`); the driving and sitting clips were kept.
- Every converted person's `.cfg` carries `Scale` 1.2 on the body and has an `.ifo` next to it. A new unit needs both. (The emergency-service wrappers of vanilla people have no 1.2.)
- The special workers' tools (sickle, silk basket, indigo bag, spice backpack, coffee baby bag, flare, bottle) are bone-linked static MODELs, see [people-in-cfg.md](../anno-modding/figures-and-feedback/people-in-cfg.md).
- The older reskin textures under `units/orient/inhabitants/*/maps` are no longer used by the bodies.
- Retexturing: `.misc_data/mask_work/README.md`, `.misc_data/tools/texture_mask_painter.html` and `.misc_data/tools/unit_viewer.html` paint region masks and preview unit textures. Serve `.misc_data` over http first
  (`.misc_data/feedback_unit_mask_tool.bat`, port 8765).
