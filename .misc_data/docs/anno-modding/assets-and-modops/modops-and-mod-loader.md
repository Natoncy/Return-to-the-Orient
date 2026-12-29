# ModOps and the mod loader

How the Anno 1800 mod loader treats a mod's files: XML patches, load-time copies (`Content`), conditions, stable list insertion, speed, `.lnk` files, and what the log does and does not tell you. Which mod loads when: [load-order-and-bundled-submods.md](load-order-and-bundled-submods.md).

Placeholder: `<extracted>` = your own extracted vanilla game data (the folder that contains `data/`). The Return to the Orient repo keeps local vanilla dumps as `.misc_data/_original_assets.xml`, `_original_templates.xml`, `_original_datasets.xml` and `_original_texts_*.xml`. They are git-ignored, so a fresh clone does not have them.

## Every `.xml` is a patch

- The loader treats **every `.xml`** in a mod as a ModOps patch of the game file with the same path. A plain full replacement is rejected and the game silently uses vanilla.
- Example: a full replacement of `data/config/engine/prop_sets/prop_sets.xml` did nothing in game. `mod-loader.log` said `Failed to parse ... (line 4): Start-end tags mismatch` and `Doesn't contain ModOps root node`.
- Always read the logs after a test. Both are in the `log` folder of the game's documents folder (`Documents/Anno 1800/log`):
  - `mod-loader.log`: patch errors, "No matching node", which mods loaded and in which order.
  - `Anno1800_LOGFILE_*.log`: file-open failures and the phase of a session load.

### Replacing a short-XML engine file

Some engine files use short XML (`</>` as closing tag). The loader's parser reads only part of them: on `prop_sets.xml` the patched tree is cut off after the first `GroundType`.

1. Use one ModOp `Type="replace" Path="/<Root>"`.
2. Its content is a standard-XML copy of the whole file. Convert `</>` with a tag stack: push each opening tag, and replace each `</>` with the closing tag of the popped name.
3. The loader writes empty elements as `<X />`. The engine accepts that; vanilla cfgs contain `<Name />` and `<WindRipples />`.
4. Verify by patching the vanilla file with the mod loader's test executable and reading the output file (see [validating-patches.md](../tools/validating-patches.md)).

### Shipping new engine files

- New engine files must avoid the `.xml` extension. Ship for example `x.materialset` plus a one-line `x.xml.lnk` that holds the target path. Return to the Orient and New Horizons do that for material sets, `.material` and `.ambient` files. See `data/config/engine/material_sets/`.
- `.lnk` works for any file type. `name_1.dds.lnk` pointing at `name_0.dds` loads fine (confirmed in game).
- Not verified: using a `.lnk` to override an existing vanilla file. No mod was found that does it.

## `Content`: copy existing nodes at load time

The `Content` attribute copies nodes from the patched document into a ModOp, so no list has to be kept by hand. Official docs: https://jakobharder.github.io/anno-mod-loader/modops/content (also `/modops/control`).

```xml
<ModOp Type="add" GUID="1404004131" Path="/Values/Trigger/TriggerActions/Item/TriggerAction/Values/ActionUnlockAsset/UnlockAssets"
       Content="//Asset[Template='Trigger'][starts-with(Values/Standard/GUID,'1404')]/Values/Trigger/TriggerActions//UnlockAssets/Item">
    <ModOpContent />
</ModOp>
```

(The GUID above belonged to a test trigger that no longer exists. The syntax is the point.)

- The XPath runs on the patched document when the ModOp runs. The body is written **once per selected node** (text nodes or whole elements), with `<ModOpContent/>` replaced by that node. So with several matches all are inserted (157 items in one go in the test).
- Only the **first** `<ModOpContent />` of a body is replaced; more stay in the output as literal nodes. One value in several places needs one ModOp per place.
- A `Content` that selects nothing logs a `[warning]`; `AllowNoMatch` does not silence it. Use `Condition="same path"` or a `<Group Condition="...">` (a false Condition is silent).
- `@GUID/...` at the start is short for `//Values[Standard/GUID='GUID']/...`, so do not write `/Values` after it. It works in `Content` and `Condition`, also for assets added earlier in the same run.
- Positional picks work: `@GUID/List/G[17]/text()`. Joins work when both sides are inside one asset (`[Standard/GUID = ../../Tabs/G]`, `ancestor::X/...`).
- Absolute `//Asset[...]` paths work too. `text()` selections work: `@G/.../text()` with `Type="replace"` is used in a released mod (New Horizons, `contraband_pools_vis`).
- **Copying a whole building at load time** (tested offline): `addNextSibling` with `Content="@SRC/../Template"`, then `add` the children of Standard without GUID, Name and ID, then `add` every other property. `Standard/ID` must not be copied.
- `Content` is absolute only (the loader puts a `/` in front). One XPath ModOp therefore cannot write a matched asset's own GUID into that asset.
- It sees only what earlier-loaded mods already added. Load the copying mod after its sources.
- Measured with loader GU17.1; tested with annomod.exe 2.6.0 (`Type="add"`, several nodes, absolute path): 0 warnings, about 45 ms per ModOp on the 290 MB assets.xml.
- **Not confirmed in game:** the multi-node `add` form. The `replace` + `text()` form is.

Related find: `ActionLockAsset` / `LockAssets` exists as a trigger action and locks an asset again.

## XPath support and `AllowNoMatch`

- `Path` accepts full XPath 1.0: `not()`, `or`, positional `[1]` / `[last()]` after a predicate, `contains()`, `concat()`.
- `AllowNoMatch="1"` works in the game and in the test executables. A path that matches nothing then logs only `[debug] No matching node` instead of a warning.
- `AllowNoMatch` conflicts with `Condition`. Do not put both on one ModOp.
- Use `AllowNoMatch` only for targets that really are optional, such as pool `14443044` from the `Taludas_shared_tradingcompany_allimportpiers` mod. A normal "No matching node" warning is usually a real load-order miss, not noise. The project aims for a clean `mod-loader.log`.

## Conditions that keep a mod independent of others

- Guard shared list entries with a condition, one ModOp per entry: `Condition="!/Values/ProductStorageList/ProductList/Item[Product='GUID']"`.
- Test text content with `contains(., 'Moderate')`, not `contains(text(), ...)`: text another mod added is a separate text node, and the `text()` version adds the value twice.
- A node that may be missing (for example `SlotBuildings` in a Region asset) needs two ModOps: one that creates it when absent, one that adds only the entry when present.

## A fixed list order without `LoadAfterIds`

Use this when several mods add entries to one list and the order of the entries matters, but the load order is undeclared. It is also the fix inside one mod: asset includes are often read alphabetically, so plain `add` ModOps append in file-name order.

Each mod places its entry X with three or four ModOps. Every one is guarded by `List[not(Item/Key='X')]`, so only the first that matches does something:

1. `addNextSibling` on `Item[Key='a' or Key='b' ...][last()]`, listing all entries that must come **before** X.
2. Else `addPrevSibling` on `Item[...later entries...][1]`.
3. Else `addNextSibling` after a vanilla anchor, if the group has one (optional).
4. Else `add` on the list itself.

All of them carry `AllowNoMatch="1"`. The result is the same for any load order and any subset of the mods.

- Live example: `shared_portraits/Natoncy_portrait_1404_26_nomad/data/config/export/main/asset/assets.xml`, which targets the portrait picker in `CreateGameScene` 500769. The full set is 36 one-portrait submods; Return to the Orient bundles eight.
- Test: `.misc_data/tools/portrait_1404/ordertest.js` (Return to the Orient repo) runs random load orders and subsets on a minimal assets.xml.
- Prefer this over `LoadAfterIds` whenever only the order of list entries matters. New `LoadAfterIds` chains reshuffle the undeclared rest of the sort and have broken other mods' anchors before. See [shared-submods.md](https://github.com/Natoncy/Return-to-the-Orient/blob/develop/.misc_data/docs/assets-and-guids/shared-submods.md).

## Speed

| What | Cost |
|---|---|
| A `//Asset[...]` scan of the whole document | about 40 ms each. Copy what you need into a temporary asset first, remove it at the end |
| A `GUID=` lookup | grows with the asset's place in the file: anchor 133179 (78 %) about 15 ms per ModOp, 130248 (12 %) almost nothing |
| One ModOp per flag on 133179, thousands of flags | 22 s; batching all flags into one ModOp fixed it |
| Number of included files | 4303 files took 27 s before the first ModOp ran; 58 files with 100 slots each brought it to 1.4 s |
| Multi-GUID `add` made idempotent with a Path predicate + AllowNoMatch | about 50 ms per asset that no longer matches (43 s for a second copy of a folder) |
| The same with a per-asset `Condition="!/...[contains(., 'X')]"` and a plain Path | evaluated per GUID, next to nothing (0.36 s) |

`annomod` refuses a ModOp that selects more than 5000 targets. Whether the game's loader has the same limit is unknown; split such ModOps.

## File layout that scales

One file per asset with all ModOps dedicated to it, in a folder per kind, each folder with an index file. Consequences:

- Every included file costs load time (see the table), so group mass data into fewer files.
- Keep the longest path below the mod folder under about 150 characters (Windows 260 limit; the old `xmltest3` crashes on longer paths).
- The include order is alphabetical. Anything where order matters (tabs, per-tier lists) goes into one common file or uses the order-independent pattern above. Example: one file per menu tab put the second tier's tab before the first.
- When a build script files its output by the first GUID it finds in a ModOp, put the element that should decide first.

## When a menu category becomes visible

- A construction category (tab or subfolder) is shown as soon as one of its entries is unlocked or unhidden.
- `<IgnoreUnlockStateForCategoryVisibility>1` on a `BuildingList` item exempts that entry.
  - The Envoy residence at the top of the creative menu 1404000614 has it, so the Creative tab stays hidden in regular games.
  - The palace, Bedouin Camp and airship platform folders use it for their modules.
- Consequence: unlocking any creative-only ornament in a regular game makes the Creative tab appear.
- This was read from the data and fits what was seen in game. It was not tested on its own.

## What the checks do not cover

- **Infotips:** misses of infotip ModOps (`data/infotips/`) do **not** appear in `mod-loader.log`, which reports only assets. The patch test executables cannot check them either, unless you have an XML dump of the vanilla infotips `export.bin`.
- **Comments:** strip XML comments before scanning files with a script. Otherwise disabled ModOps count as live.
- **Shell quoting:** Bash heredocs and `node -e` can eat backslashes in regular expressions. Write scripts to a file.
