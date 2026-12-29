# AI players in a mod region

How AI players find, unlock and place buildings in a new region, and what the Orient does so that they settle there. The rules apply to any mod region; the GUIDs 1404... are the Orient's.

Paths are below `data/config/export/main/asset/assets_includes/`.

## How the AI chooses buildings

- **It knows only buildings it can reach through the construction menus.** Entries that are locked and hidden from the player are still visible to it.
- **Core city buildings** (street, paved street, residence, warehouse, oil, market) come from GlobalConfig **2001270** `GUIDRegionReplacements`: groups that map an Old World GUID to one GUID per region. **The first entry of your region in a group wins.**
- If the AI skips a basic building, look at its group in the *patched* 2001270 first, then at the unlock state.
- The AI goes through triggers like a player. A building that is only in a pool the AI never gets stays locked for it. It seems to bypass locks for some core buildings: a warehouse was built while locked.
- `SecondPartyRelevant 0` on a building and `IsConsideredByAI 0` on a need keep the AI away from things it cannot handle. Vanilla does the latter for its Mall and Hacienda needs.
- It irrigates only the Enbesa way: an irrigation source **on a river slot**, and a canal from the slot's connector to the city. With a slot-less source every settle attempt fails in the irrigation plan.

## What the Orient does

### Region replacements

- Set by a positional `merge` on 2001270 in `assets_region.xml`, plus `add`s in building files.
- The market group once held Enbesa's Bazaar 114518 ahead of the Orient's 1404000147. AIs built mosques but no bazaars. The merge now names 1404000147 itself.
- The warehouse group has three Mod3 entries (1404000156, 1106, 1107). The first is Warehouse I, which is right.

### AI base trigger

The market fix alone was not enough: a new game still showed no bazaar. In the save, trigger 1.0 (1404000792, condition: session unlocked) was still pending for all AIs, so the bazaar stayed locked for them. The mosque comes from 1.3, a population condition that does fire for AIs.

Fix: trigger **1404004106** "Intermediate Orient 1.0 - AI base" with `ConditionAlwaysTrue`, like Enbesa's 114331. It unlocks street 1404000845, bridge 846, residence 16, warehouse pool 1110 and bazaar 147. It does **not** unlock pool 1404000790, because that would give the human player the town hall items 925 and 927 early. Untested in game.

### Settle gate and session

- FeatureUnlock 1404005137 (`assets_ai.xml`) opens the region for AIs once the human player has settled an island there. AIs do not need the session unlock itself.
- `assets_session.xml` holds the AI's session goal (target amount 350) and `SecondPartyForceFollowPlayer 0`.

### AI-only buildings

Pattern: a normal building in an unlock pool, plus a production chain that is listed in the Nomad tier and Materials menus but is **in no pool**. The chain stays locked and invisible to players, and the AI still finds it. **Never add these chains to a pool unless players should build them.**

| Building | Chain (locked) | Unlocked by pool | Why |
|---|---|---|---|
| River Noria 1404004103 (clone of Enbesa pump 114544) | 1404004104 | Irrigation 1404000771 | The player's Noria 1404000212 has no slot, so the AI cannot plan with it |
| Rammed Earth Works 1404004107 (clay -> rammed earth, 30 s) | 1404004108 | Rammed earth 1404001299 | The player's works is a hub with Sand Pit modules and a fake product |
| Agate Collector 1404004109 (no slot, no input) | 1404004116 | Mosaic 1404000782 | The AI must keep its river slots for the Noria |

- The player versions have `SecondPartyRelevant 0`. Names come from `TextOverride`.
- The Noria and Agate Collector are no longer in RiverslotFeature 131694. Whether the AI still places the River Noria without that entry is untested. The way back is written in `buildings/production/assets_river_orient_02_river_noria.xml`.
- Do not move the River Noria's footprint or connector, see [river-slots.md](river-slots.md).

### Needs the AI ignores

Envoy needs with `IsConsideredByAI 0`: the eight market stalls, the Coffee House service, the palace service 1404004247, incense 1440306 and turbans 1404000283. Oudh Perfume (New Horizons) stays 1. Untested in game.

### Ornaments and avenues

`assets_ai.xml` has one Mod3 ornament block. The three avenue styles (profiles 47 and 85, 79 and 83, 80 and 84) and the extra piece for 79 are `replace` / `add` ops inside that block. Adding a second Mod3 block per profile once left six profiles with two Mod3 entries. Keep it one block.

## Diagnosing

- `.misc_data/tools/ai_settle_diag` (Return to the Orient repo) builds a test DLL (a `version.dll` proxy) that logs every step of an AI settle attempt, so the rejecting step is visible. It matches one exe build. Never ship it.
- Save files show which objects each AI built, which assets are unlocked per participant and which triggers are still pending. See [savegame-scans.md](../tools/savegame-scans.md).
- Test AI changes in a new game.
- To let AIs in from the start of a test game, replace the condition of 1404005137 with `ConditionAlwaysTrue` in a test submod.
