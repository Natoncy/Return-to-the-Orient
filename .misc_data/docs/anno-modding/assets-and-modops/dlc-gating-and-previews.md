# Optional-DLC content and its previews

When a mod needs a DLC dependency, how content cloned from optional DLCs is unlocked, which triggers do it, and how creative mode mirrors it. The DLC GUIDs and the pattern apply to any mod; the trigger table is the Orient's.

## DLC GUIDs

| GUID | DLC |
|---|---|
| 410042 | The Passage |
| 410071 | Land of Lions |
| 24963 | New World Rising |
| 24962 | Empire of the Skies |
| 410070 | Bright Harvest |
| 24961 | Seeds of Change |
| 410084 | Tourist Season |
| 410085 | High Life |
| 410059 | The Palace (Seat of Power) |
| 410083 | Docklands |

## When `modinfo.json` needs `DLCDependencies`

- Only when gameplay needs content that is locked behind that DLC: goods, buildings, sessions, mechanics. Example: a chain that needs Enbesa's indigo needs Land of Lions.
- Referencing DLC **files** (models, animations, icons, videos, islands, a session template from `data/dlcNN`) never needs one: all DLC files are always installed. dlc03 = The Passage (Arctic), dlc06 = Land of Lions (Enbesa).
- **Cloning vanilla DLC assets copies their locks.** The vanilla Arctic goods carry `RequiredDLCs` 410042 (The Passage) in their `ProductionRegions`; a mod that copied that value into its own goods made a DLC lock itself. Leave such values out unless the gameplay really needs the locked good, building or mechanic.
- Which vanilla goods are locked: see the table in [goods-and-shared-products.md](goods-and-shared-products.md).

## Pattern

- Return to the Orient **requires** Land of Lions and New World Rising. Everything else is optional.
- Orient clones of optional-DLC content get **their own trigger** with a `ConditionIsDLCActive` sub-trigger, never a place in a shared pool. Otherwise players without the DLC would get its buildings.
- A `DLCAssetList` with several entries means **all** of them. Vanilla FlaK trigger 2056 needs Empire of the Skies and Land of Lions.
- Each such trigger needs a **creative twin** in `triggers/assets_creative_mode.xml`.
- Register both in `.misc_data/tools/trigger_reset/gen_reset.js` in the Return to the Orient repo (`creative` list for the twins).

## Triggers in Return to the Orient

Below `data/config/export/main/asset/assets_includes/triggers/`:

| Trigger | Stage | Content | DLC |
|---|---|---|---|
| 1404001680 | 1.3 | FlaK tower 1404004114 (preview 1404001690 at 1.2) | Empire of the Skies |
| 1404001683 | 2.2 | Airship pool 1404001242 | Empire of the Skies |
| 1404001682 | 2.1 | Tractor 1404005010, fuel station 1404005011, fuel chain 1404005008, camel silo 1404003400 (preview 1404001691 at 2.0) | Bright Harvest |
| 1404001681 | 2.0 | Fertiliser module 1404005007 | Seeds of Change |
| 1404004876 | 2.0 | Palm trees 1404004870 | Tourist Season |
| 1404001260 | 2.1 | Biscuits stall pool 1404000773 | High Life |
| 1404001263, 1404004024 | 2.5 | Typewriters stall pool 1404000780 (previews 1404001693, 1404001694 at 2.4) | High Life |
| 1404001692, 1404001695, 1404001697 | 2.2, 2.4, 2.6 | Previews of the ice cream, fans and scooter stalls | New World Rising |

Creative twins: 1404001684 Empire of the Skies, 1404001685 Bright Harvest, 1404001686 Seeds of Change, 1404001687 High Life, 1404001688 The Palace, 1404001689 Docklands, 1404004877 Tourist Season.

The gating was not tested in game when it was added.

## Creative mode

Rule: creative mode asks for the same optional DLC as the regular triggers. For copies of vanilla creative ornaments it asks for the DLC that vanilla's **creative** trigger asks for.

- 1404001687: stall pools Biscuits 1404000773 and Typewriters 1404000780. The main creative trigger 1404000791 used to unlock them without a check.
- 1404001688: pool 1404004505 and group 1404004501. 1404001689: pool 1404004508 and group 1404004220.
- 1404001685 also has pool 1404004507 and group 1404004504. 1404001686 also has pool 1404004506 (Hacienda ornaments) and group 1404004502.
- Pool 1404004500 holds only Beach (New World Rising) and Land of Lions ruins, so it stays in 1404000791.
- Trap for audit scripts: a vanilla *regular* trigger without its own DLC condition (Hacienda 25059) makes the original look DLC-free. Compare with the vanilla *creative* trigger.

## Left ungated on purpose

- **Oil harbours, oil storage and the oil chain**, although vanilla ties them to Bright Harvest. The Elmore mixer needs oil, so oil is core Orient content.
- **Bedouin Camp, Research Outpost and Sultan's Palace**, although they use the Hacienda template (Seeds of Change in vanilla). This is a project decision.

## Preview and unlock conditions that look inconsistent

Before calling a preview/unlock pair a mismatch, check whether the preview condition gates the unlock condition in vanilla.

- Vanilla 136123 ("skyscraper unlocks 1.5") unhides Typewriters at 15 Investor skyscrapers of level 3 (601884). The same trigger unlocks the levels 601886 (Investor 4) and 601890 (Engineer 3).
- Vanilla 136124 ("1.6") then unlocks Typewriters with one 601886 **or** one 601890. So neither route can be reached without the preview.
- "Either one" is written with both sub-triggers in one trigger and `<Condition><SubConditionCompletionOrder>MutuallyExclusive</SubConditionCompletionOrder></Condition>`.
- The mod splits the "or" into two triggers (1404001263 Investors, 1404004024 Engineers). It used to copy vanilla's preview condition. Today its previews 1404001693 / 1404001694 use the **same building condition** as the unlock and fire one stage earlier (1,500 instead of 2,250 Envoys).
