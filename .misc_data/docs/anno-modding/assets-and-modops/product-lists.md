# Product lists

Which list a good belongs in, with the lists of Return to the Orient as the worked example, and why a good that is in no list disappears from the Kontor. The vanilla rules apply to every mod region; GUIDs 1404... are the Orient's.

## The trap

The Orient lists are `add`ed into every vanilla region's meta lists, and the Kontor filter reads lists only. **A good in no list is missing from every Kontor tab.** That was the cause of "Elmore Mixture is not in the Kontor".

## Where the lists are

Below `data/config/export/main/asset/assets_includes/`:

| GUID | List | File |
|---|---|---|
| 1404000034 | Kontor filter "by good type" | `product_filters/assets_filter_by_good_type_kontor_orient.xml` |
| 1404000036 | All goods **without oil** (first Kontor tab) | `product_lists/meta_lists/assets_all_goods_unlock_orient_sort_without_oil.xml` |
| 1404000153 | All goods with oil | `product_lists/meta_lists/assets_all_goods_unlock_orient_sort.xml` |
| 1404000038 | Consumer goods | `product_lists/meta_lists/assets_all_consumer_goods_orient_sort.xml` |
| 1404000037 | Construction materials | `product_lists/assets_construction_materials_orient_sort.xml` |
| 1404000040 | Raw materials | `product_lists/meta_lists/assets_all_raw_materials_orient_sort.xml` |
| 1404000033 | Agricultural goods | `product_lists/meta_lists/assets_all_agricultural_goods_orient_sort.xml` |
| 1404000042 | Intermediate goods | `product_lists/meta_lists/assets_all_intermediate_goods_orient_sort.xml` |
| 1404000029 / 35 | Nomad / Envoy unlock goods | `product_lists/assets_nomad_unlock_goods.xml`, `assets_envoy_unlock_goods.xml` |
| 1404000032 / 39 | Nomad / Envoy consumer goods | `product_lists/assets_nomad_consumer_goods.xml`, `assets_envoy_consumer_goods.xml` |
| 1404000030 / 44 | Nomad / Envoy workforce goods | `product_lists/assets_nomad_workforce_goods.xml`, `assets_envoy_workforce_goods.xml` |
| 1404000028 / 41 / 43 | Orient agricultural / raw / intermediate goods | `product_lists/assets_agricultural_goods_orient.xml`, `assets_raw_materials_orient.xml`, `assets_intermediate_goods_orient.xml` |
| 1404000031 | Marketplace storage | `product_storage_lists/assets_standard_marketplace_orient_storage_list.xml` |
| 1404000205 | Consulate storage (Sultan's Seals) | `product_storage_lists/assets_consulate_orient_storage_list.xml` |

The additions to vanilla lists are in `product_lists/assets__index.xml`. The warehouse list 120055 is a separate topic, see [shared-submods.md](https://github.com/Natoncy/Return-to-the-Orient/blob/develop/.misc_data/docs/assets-and-guids/shared-submods.md).

## The lists a new tier needs

Warehouse, trade route and statistics filters are fed by ProductLists that are nested into "all goods" meta lists. For a
new tier make a consumer, an unlock and a workforce list, and add them to every list that contains the vanilla counterpart
(501995 consumer, 502017 unlock), plus the keyword filter 501962. Construction materials go into 501957.

## Vanilla rules

Checked against the patched assets:

- `XxxConsumerGoods`: product needs only. Leave out bonus needs (`IsBonusNeed`) and public services (market, mosque, market stalls).
- `XxxUnlockGoods`: every product made **or consumed** by buildings unlocked at that tier, imported inputs included. In the Orient, `1.x` triggers fire on Nomad population, `2.x` and `3.x` on Envoy population.
- `XxxWorkforceGoods`: outputs of the buildings that use that workforce.
- Oil 1010566 and fuel 270042 stay out of every list except `EngineerUnlockGoods` (502020) and `StrategicGoods`. That keeps them out of the "without oil" Kontor list. The Orient list with oil, 1404000153, already gets them through 502020.
- Vanilla lists follow the unlock order (see 502022 Jornaleros, 502023 Obreros).

## Orient conventions

**Unlock lists** go chain by chain in stage order (1.x, 2.0-2.8, skyscraper 1.1-2.2, then 3.x), inputs before outputs.

- They contain the goods of each chain tree, the pool goods, and the goods that market stalls and the fertiliser module consume.
- Not counted: monument construction inputs and trading-company export docks.
- A good is never repeated in a later tier's list.
- 3.x goods go into the `add` to ScholarUnlockGoods 502134, not into the Envoy list.

**Consumer lists** hold only product needs of that population, ordered by the stage at which the need shows.

- Bedouin Tent needs (Hummus, Roasted Chickpeas, Spiced Tea) are Nomad needs.
- The Orient Scholars' replacement needs go into the `add` to ScholarConsumerGoods 502133.
- Incense stays in the Envoy list as its only consumer home. No Artista need for it was found in the patched file.
- Export needs of other regions are added to vanilla 501997, 501998, 501999, 502001, 502003, 502073 and 502074. The Magnates' Oudh is not added, because it depends on New Horizons.

**Workforce lists** hold outputs of Mod3 buildings by their maintenance workforce. Import docks are not included.

- Most Orient production uses Nomads (1404000012).
- These use Envoy workforce (1404000013) on purpose: tea brewery, lokum, candied dates, incense, infestation cellar, Oudh distillery, hummus, the honey module, and the last construction stage of the lighthouse and the Grand Mosque. They were once switched to Nomads by mistake and restored. Do not "harmonise" them.
- `EnvoyWorkforceGoods` lists Sultan's Seals and the outputs of these buildings.

**Category lists** (raw, agricultural, intermediate) hold goods made in Mod3 only. Vanilla imports reach the tabs through the vanilla region lists.

- Raw materials currently: Clay 1010201, Agates 1404003900, Pearls 1010256, Silver Ore 1957006101. No vanilla mine is in Mod3.
- The Sulfur Pit and the dry-house are Africa only, the agar orchard is Mod2 and the labs are Colony01. Their goods count as imports.

**Marketplace storage 1404000031:** every good that Orient residents consume, lifestyle needs included, like vanilla 120057 / 120058.

**Consulate storage 1404000205:** Sultan's Seals, like the Arctic post office's 4269. It was referenced long before it was defined, so check that a referenced list exists.

**Build menus:** tier menus are sorted by stage. Exception by choice: the Bedouin Camp folder (stage 2.0) stands last in the Nomad tab and is not in the Envoy tab. By-type menus keep their groups and are sorted by stage inside each group. An entry in a submenu counts from the stage that unlocks the submenu.

This ordering was applied in October 2026 and not tested in game as a whole.

## Adding a chain

1. Put its products into the tier's Unlock list at their stage position.
2. Put the outputs into the workforce list that matches the building's `Maintenance`.
3. Put each product into **one** category list.
4. If residents consume it: consumer list and marketplace storage.
5. Add the good to 120055 (shared goods: in the main mod only).
6. Check with a script on the fully patched assets that every product of the chain is in list 1404000036.
