# GUID allocation of Return to the Orient

Which GUID blocks this mod uses, which are free, and how to claim a new one without a collision.

> **This list goes stale.** It is a snapshot of 2026-12-29 (develop working tree plus every local and remote branch). Several people and several Claude sessions allocate GUIDs at the same time. **Always re-scan all branches yourself right before you claim a block.** The scan is below.

Short form: `4103` means `1404004103` (add 1404000000).

## Rules

1. Every new GUID of this mod is **>= 1404000000 and < 1404010000**. From 1404010000 on the ranges belong to the sister addons, and the sand dust feature once clashed there.
2. `.misc_data/GUIDs Intetsch.txt` is Intetsch's hand-kept list for 1404000845-887 and 1404005000+. Read it before touching those ranges, and leave the 5000 block to him.
3. Do not take "highest GUID on master + 1". Unmerged branches grow in the same direction. Take a block well away from everybody else's growth.
4. Re-scan immediately before writing the files, not at the start of the work. The lighthouse once took 4228 as "next free" and collided with other work minutes later. It moved to 4800.
5. After writing, run a duplicate check on the fully patched assets (`.misc_data/tools/mod_audit/`).

## How to scan

```bash
# every ref, committed files
for b in $(git for-each-ref --format='%(refname:short)' refs/heads refs/remotes); do
  git grep -hoE "14040[0-9]{5}" "$b" -- '*.xml' '*.txt'
done | sort -u > used.txt
# plus the working tree, including untracked files
grep -rhoE "14040[0-9]{5}" --include=*.xml --include=*.txt . | sort -u >> used.txt
```

- **A GUID has 10 digits.** `14040096[0-9]{2}` is right. A pattern with only 9 digits silently finds nothing.
- Restrict `git grep` and history searches to `*.xml`, or they take minutes on this repo's binaries.
- Scan the **repo root**, not only `data/`. Portraits, shared products and the Beta Compatibility mod in `.misc_data/` define GUIDs too.
- Strip XML comments before counting duplicates. A definition inside a comment looks like a double to grep.
- Also scan the other installed `[Addon] ...` mods and the mod.io folder. `.misc_data/tools/sand_dust/check_guids.py` does this for one feature and can be adapted (its paths are machine-specific).
- `.misc_data/tools/mod_audit/out/` can contain GUIDs from experiments that never reached git.

## Ranges of the sister addons (never use)

Seen in December 2026:

| Range | Addon |
|---|---|
| 1404010000-1404012999 | reserved for another mod |
| 1404020000-1404022999 | reserved for another mod |

## Free gaps on 2026-12-29

Gaps of 20 or more with no use on any branch or in the working tree. Some were used by deleted content, see "Freed GUIDs" below.

`1698-2000, 2077-2100, 2110-2200, 2217-2300, 2308-2499, 2589-2750, 2839-3199, 3216-3299, 3336-3399, 3401-3499, 3501-3599, 3602-3899, 3914-4009, 4033-4102, 4122-4199, 4270-4299, 4302-4399, 4401-4499, 4575-4599, 4634-4699, 4721-4799, 4802-4849, 4936-4999, 5300-5999, 6001-6049, 6051-6070, 6072-6999, 7047-7099, 7124-7199, 7324-7499, 7524-7699, 7724-7999, 8002-8099, 8144-8199, 8373-8899, 8920-8999, 9006-9099, 9148-9199, 9245-9399, 9403-9499, 9521-9599, 9612-9699, 9703-9799, 9869-9899, 9910-9999`

Not really free although they look empty:

| Block | Reserved for |
|---|---|
| 2500-2999 | Sand dust: pool 2500, patches 2501-2749, their triggers at patch + 250 (2751-2999) |
| 5244-5999 | Intetsch |
| 6000-6999 | Trigger-reset run triggers, one per mod version: 6000 + 100 x major + 10 x minor + patch (0.5.0 = 6050, 0.7.1 = 6071). 6000 is the reset body |
| 7100-7899 | Lighthouse item sets, 200 per block, filled by a generator |
| 8200-8399 | Fortress island on branch `native_trader` |

## Allocation table

Paths are below `data/config/export/main/asset/assets_includes/` unless they start with another repo folder.

### 0000-1697: core content

| Range | Content |
|---|---|
| 0-5, 590-591 | Session |
| 6 | Region |
| 7-9, 177, 293, 301, 378, 1146-1150 | Fertilities and fertility sets |
| 10-13 | Population levels Nomads 10 and Envoys 11, their workforce products 12 and 13 |
| 14-15, 614-620, 884, 1114, 1138, 1142-1143 | Construction menus (614 = creative) |
| 16-19 | Residences Nomad 16 and Envoy 17, profiles 18-19 |
| 22, 852 | Target pools "all residences" |
| 28-45, 153, 205 | Product lists, Kontor filter, storage lists (see [product-lists.md](../anno-modding/assets-and-modops/product-lists.md)) |
| 47-146, 1002 | Happiness texts, default city names |
| 147-176 | City services, production buildings and chains, warehouse 156 |
| 154-155 | Portraits Nomad and Envoy (defined in `shared_portraits/`) |
| 186-198, 598-600, 973, 1026-1031 | Islands |
| 199-234 | Fields, town hall, noria 212, Kontor 218-219, harbour |
| 235-285, 602-611 | Natoncy shared products (camels, sabers, chandeliers, hookahs, kaftans, mosaic, pearl necklaces, pomegranate juice, turbans) |
| 286-346 | Public services, chains, workshops, Grand Mosque stages 323-325 and 327, pilgrimage events 328-346 |
| 355-376 | Market stalls and their services |
| 384-583 | Voices and texts |
| 584-597 | Ornaments, fields, recipe texts |
| 622-761 | Pilgrimage texts and reward pools |
| 763-790 | Asset pools, one per chain or service |
| 791-792, 814-825, 1016 | Creative trigger 791, progression triggers 1.0 (792) to 2.8, 2.2 is 1016 |
| 797-808, 828-844 | Story quest line, quest texts, expedition 844 |
| 845-887 | Intetsch: street 845 and bridge 846, festivals, music, pearl diver, oil chain 867-875, Elmore chain 876-887 |
| 888-977 | Specialists and items with their fluff |
| 978-1000 | Trade and research reward pools (980 = all Orient items) |
| 1001, 1045-1104 | Session trigger, expedition events |
| 1106-1112 | Warehouses 1106-1107, Kontors 1108-1109, warehouse pools 1110-1112 |
| 1113-1136 | Scholar residence 1113, Research Outpost 1115-1116, decrees |
| 1137, 1152-1161 | Market stall pool, incident unlocks, scholar triggers 3.0-3.5 (1156-1161) |
| 1162-1191 | Specialists |
| 1192-1223 | Pilgrimage reward texts and pools |
| 1224-1229, 1239 | Loading screen |
| 1230-1259 | Harbour, airship platform, ornaments |
| 1260-1270 | DLC progression triggers |
| 1271 | Grand Mosque public-service object |
| 1272-1676 | Resident quests. In between: silver slot 1281-1282, clay pit 1285, mine sets 1294-1297, rammed earth pool 1299, silver mine 1300-1301, silver smelter 1302, player logos 1310-1313, oil slot 1315 |
| 1680-1697 | Optional-DLC triggers (see [dlc-gating-and-previews.md](../anno-modding/assets-and-modops/dlc-gating-and-previews.md)) |

History of the quest block: develop and the former `quests` branch once used the same 17 GUIDs in 1281-1315. Develop kept them. The quest side was renumbered to 1647-1663 in sorted order (1281 -> 1647 ... 1315 -> 1663), its texts moved after 1644 and two quest files were renamed. 1664 is the Tariq Bey walker, 1665-1667 are speech-buff clones, 1668-1676 texts and audio texts. 1535, 1484, 1485, 1487, 1488, 1498, 1499, 1501 and 1502 were deleted and are free.

847 (festival name) and 851 (research pool) looked doubled to grep at the time, because a street and a ramadan trigger with the same numbers sat inside XML comments. Each is defined once.

### 2000-3999: units, dust, buildings

| Range | Content |
|---|---|
| 2001-2039 | Orient feedback units, workers, camel (`units/`) |
| 2040-2068 | Building feedback inhabitants (`units/assets_inhabitant_building_feedback.xml`) |
| 2070-2073, 2076 | Barefoot worshippers of the Grand Mosque, men washing at its fountain |
| 2074-2075 | Nomad and Envoy quest givers (`quests/assets_starter_objects.xml`) |
| 2101-2109 | Unit classes (2109 = stray animals) |
| 2201-2216, 2301-2307 | Vehicles and vehicle classes |
| 2500-2588, 2751-2838 | Sand dust (block reserved to 2999) |
| 3200-3211 | Orient trading company, menu 3204, licence list 3205, docks 3206-3211 |
| 3212-3214 | Silver ore import dock (Beta Compatibility mod in `.misc_data/`) |
| 3215 | Mouldy bread export dock for the New World trading company |
| 3300-3335 | Coffee house: list 3300, texts 3301 and 3310-3315, recipes 3302-3307, buildings 3320-3325, buffs 3330-3335 |
| 3400 | Camel farm silo module |
| 3500 | Bath house chain |
| 3600-3601 | Jugglers' camp and its text |
| 3900-3902 | Agates product, text, placeholder factory (`shared_products/Natoncy_sharedproduct_agates`) |
| 3903-3906 | Agate Collector, its work area 3904, Orient river slot 3905, text 3906 |
| 3909-3911 | Agate import dock and its two triggers (Beta Compatibility mod) |
| 3912-3913 | River slot infolayer 3912, slot work area 3913 |

### 4000-4999: triggers, AI, ornaments, monuments

| Range | Content |
|---|---|
| 4022-4024 | Triggers for incense and typewriters |
| 4027-4032 | Envoy skyscraper unlocks 4027-4030, Envoy oud triggers 4031-4032 (New Horizons) |
| 4103-4109, 4116 | AI helpers: River Noria 4103, chain 4104, work area 4105, AI base trigger 4106, AI Rammed Earth Works 4107 (chain 4108), AI Agate Collector 4109 (chain 4116) |
| 4110-4115, 4120-4121 | Harbour defence towers and their pools |
| 4200-4210 | Ornaments: places 4200-4202, prayer ground 4203, obelisk 4204, fence 4205, fountain 4206, city wall, gate, tower and watchtower 4207-4210 |
| 4211-4212, 4214-4216 | Sultan's Palace parts, palace menu 4216 |
| 4218 | Silo ornament |
| 4220-4227 | Creative Docklands group 4220, creative field ornaments 4221-4227 |
| 4229-4231 | Orient canal and crossings |
| 4240-4248 | Creative palace copies and group 4240-4246, palace public service 4247, storage tower 4248 |
| 4249 | Mosaic Fountain ornament, creative trigger only (`.misc_data/tools/mosaic_fountain`) |
| 4250-4269 | Sultan's Palace decrees, four GUIDs each |
| 4300-4301 | Envoy residence levels 2 and 3 |
| 4400 | Creative Grand Mosque |
| 4500-4508, 4510-4574 | Creative ornament pools and groups, "Oriental Ornaments" copies of the vanilla creative ornaments |
| 4600-4633 | 1404 player portraits. Only 4601, 4602, 4603, 4606, 4625 and 4628 are defined in this repo; the others belong to portrait submods outside it |
| 4700-4702, 4710-4712, 4720 | Museum modules, creative exhibits, their group |
| 4800-4801 | Lighthouse stage 0, harbour tower |
| 4850-4852 | Small wall, large wall, wall junction |
| 4860-4863, 4866 | Ornament menu groups (4866 = Countryside) |
| 4870-4874, 4876-4877 | Orient copies of the park plants, Palm Trees DLC triggers |
| 4878-4882 | Scholar-tab chain copies |
| 4884-4895 | Texts and buffs: flotation concentrate 4884, lighthouse construction 4885, camel silo 4886, museum relics 4887-4888, Ramadan 4889, mosque 4890, Eid 4891, canal water 4892, "correct decoration" reward pool 4893, riverbed sand 4894, storage tower 4895 |
| 4900-4902, 4910-4915, 4920-4925, 4930-4935 | Olive, chickpea and aniseed fertilities and seed items (three items, then their three texts) |

### 5000-5999: Intetsch

5000-5243 in use: Elmore modules, honey, tea, lokum, pistachio, incense, oud, mushrooms, olive and hummus, aniseed, alembics, arak, roasteries, coffee, astrolabes, infotip texts, fast street 5165-5166, Orient Dhow 5167, ship voices 5168-5225, session movie and triggers 5227-5236, influence buffs 5237-5240. Details up to 5224 are in `.misc_data/GUIDs Intetsch.txt`. 5233 and 5235 are used only on branch `mp_music_fix`.

5250-5256 in use: compost yard (building, chain, pool, unhide, unlock and creative trigger, description). The story branch uses more of 5240-5299.

### 6000-9999

| Range | Content |
|---|---|
| 6000, 6071 | Trigger reset body, run trigger for 0.7.1 |
| 7000-7004, 7010-7013 | Lighthouse stages 7000-7002, creative copy 7003, item set marker 7004, texts |
| 7020-7026 | One-per-island lighthouse triggers, creative unlock 7026 |
| 7040-7046 | Beacon helpers (7041 = allocation text) |
| 7100-7123, 7200-7223, 7300-7323, 7500-7523, 7700-7723 | Beacon item sets, buffs, on and off triggers (`.misc_data/tools/lighthouse_beacons/gen_beacons.js`). 7230-7253 and 7260-7283 are referenced by `buildings/monument/assets_lighthouse_beacons.xml` as well |
| 8000-8001 | Oriental Smith base building and recipe list |
| 8100-8113, 8120-8123, 8130-8133, 8140-8143 | Bedouin Camp 8100-8102, ornamental camp 8107, menus 8108-8109, decrees (the rest) |
| 8200-8372 | Fortress island, only on branch `native_trader` |
| 8900-8919 | Kahina's Orient island skin (`buildings/assets_kahina_orient.xml`; 8910-8919 = neighbours) |
| 9000-9003, 9005 | Rammed earth: product and text 9000-9001 (shared submod), works 9002, sand pit 9003, fake product 9005 |
| 9100-9147 | 24 specialists: item on the even GUID, its text on item + 1 |
| 9200-9201, 9210-9213, 9220-9221, 9230-9233, 9240-9244 | Story quests, questbook texts, hints |
| 9400-9402 | Oriental Embassy, its buff and text |
| 9500-9520 | Fertility sets 9500-9516, starter mine sets 9517-9520 |
| 9600-9611 | Intro: voice sound bank 9600, audio 9601-9604, 9605-9608 (referenced in `assets_session.xml`), 9610-9611 |
| 9700-9702 | Oriental Shipyard, its pool, Baghlah warship |
| 9800-9868 | 69 Orient ship names, listed in the region's `ShipNames` instead of vanilla 23590. They are the Orient ship names of Anno 1404 without one duplicate |
| 9900-9909 | Fake main factories of the shared goods |

## Freed GUIDs that old saves or test builds may still hold

No branch uses these now except where noted, but prefer other numbers if you can:

| GUID | Was |
|---|---|
| 3001 | Noria second pipe (never spawned anything) |
| 3100 | Particle version of the blowing sand |
| 3700-3719 | Portrait test quests; `.misc_data/tools/portrait_body/testquests.js` regenerates them in this block |
| 3800-3877, 3898-3899 | Test ornaments and test menus |
| 4130-4136, 4140 | Test unlock triggers |
| 4150-4151 | Orient mirage effect triggers, before that a test logo |
| 4160-4161, 4170 | Test shipyard, test expedition trigger |
| 4219 | "IAAM Test" debug ornament |
| 4228 | Oil-slot radius dummy |
| 4232-4234 | Once picked for an enum-free "once per island" helper, never used |
| 4864, 4865 | Harbour and Development ornament groups |
| 4875 | A palm-tree trigger |
| 7800-7830 | Earlier lighthouse beacon lit and dark states |
| 9600-9601 | Transient "Orient Stone Street" and "Orient Stone Bridge", never committed. **The numbers are now used** for the intro voice |

The remote v0.7.0 branch additionally uses 4010-4021, 4025-4026, 4213, 4217, 4865, 6050 and 9004.

## Known benign duplicates

Full scans in October 2026 found no doubled asset of this mod and no reused vanilla GUID. These repeats are expected:

- `shared_Matchers` (Serp) is also nested inside `shared_ObjectDummies_serp`: same ModID, identical file, assets 1500004900-913.
- 19 Taludas trade-licence texts (19990053xx, 1999005414, 1999005428, 1999005648) repeat with identical wording in the nested `Taludas_sharedproduct_tradelicense` copy.
- 28 vanilla text overrides are on purpose (rug quest texts, hacienda UI, silver deposit name).

Copy mistakes such scans have caught, worth checking after cloning:

- One description text used by several assets.
- A pool or menu naming a GUID that does not exist. The boost pools of the base workshop 321 once named 317.
- A list that still names a removed good or a commented-out building.
