# Assets and GUIDs

ModOps, asset cloning, GUID ranges, shared submods, engine limits and UI wiring for Return to the Orient.

Tags: **[general]** true for any Anno 1800 mod, **[orient]** specific to this mod, **[mixed]** general rules together with Orient data. "Untested" in a guide means not confirmed in game when it was written.

## Read this first

1. **Re-scan all branches before you claim a GUID.** Stay in 1404000000-1404009999. The list goes stale quickly. -> [guid-allocation.md](guid-allocation.md)
2. **A `BaseAssetGUID` clone must come after its base.** Anchor it with `addNextSibling` on the base. Otherwise it is an unbuildable shell with only a name. -> [cloning-assets.md](../anno-modding/assets-and-modops/cloning-assets.md)
3. **Clones inherit silently:** models, quays, work areas, Shepherd workforce. -> [cloning-assets.md](../anno-modding/assets-and-modops/cloning-assets.md)
4. **Every `.xml` in a mod is a patch,** never a replacement file. Read `mod-loader.log` after each test. -> [modops-and-mod-loader.md](../anno-modding/assets-and-modops/modops-and-mod-loader.md)
5. **`ModDependencies` does not order anything.** Anchors on submod assets need `LoadAfterIds`. If the trading company is missing, look there. -> [shared-submods.md](shared-submods.md)
6. **New items are locked by default,** and traders skip locked items without a warning. -> [items-recipes-and-buffs.md](../anno-modding/assets-and-modops/items-recipes-and-buffs.md)
7. **A monument that completes into another template crashes** without `UseReplaceInsteadOfChangeGUID`. -> [buildings-quays-rails-monuments.md](../anno-modding/assets-and-modops/buildings-quays-rails-monuments.md)
8. **`GroundDecalAsset` never spawns a building.** -> [buildings-quays-rails-monuments.md](../anno-modding/assets-and-modops/buildings-quays-rails-monuments.md)
9. **A good in no product list vanishes from the Kontor.** -> [product-lists.md](../anno-modding/assets-and-modops/product-lists.md)
10. **Do not edit third-party submods** bundled in this repo. -> [shared-submods.md](shared-submods.md)

## Files

| File | Tag | Covers | Read it when |
|---|---|---|---|
| [modops-and-mod-loader.md](../anno-modding/assets-and-modops/modops-and-mod-loader.md) | [general] | Patch rules, short-XML files, `.lnk`, `Content` copies, stable list order, menu visibility, log blind spots | You write or debug any ModOp |
| [cloning-assets.md](../anno-modding/assets-and-modops/cloning-assets.md) | [mixed] | Position, inherited model and workforce, finding vanilla models | You clone a vanilla asset |
| [load-order-and-bundled-submods.md](../anno-modding/assets-and-modops/load-order-and-bundled-submods.md) | [general] | Load order, duplicate ModIDs, pools, unbuilt source submods, disabling test submods | You add or update a submod |
| [engine-limits.md](../anno-modding/assets-and-modops/engine-limits.md) | [general] | Ships, sockets, buffs, templates, permits, `UniqueType`, radius overlap, text sources | You wonder whether something is possible at all |
| [buildings-quays-rails-monuments.md](../anno-modding/assets-and-modops/buildings-quays-rails-monuments.md) | [general] | Quay GUIDs, harbour ornaments, ground decals, irrigation connectors, leftover rails, monument stages | You build harbour, rail or monument assets |
| [ui-panels-and-tooltips.md](../anno-modding/assets-and-modops/ui-panels-and-tooltips.md) | [general] | Object panels, slot button labels, balance tooltip, item and residence icons | A panel, label or icon is wrong |
| [items-recipes-and-buffs.md](../anno-modding/assets-and-modops/items-recipes-and-buffs.md) | [general] | Locked items, recipe public services, resident bonuses | An item, recipe building or buff does nothing |
| [river-slots.md](../anno-modding/assets-and-modops/river-slots.md) | [mixed] | Far-bank station, channel bridge, slot pairing, footprint limits | You touch a river-slot building or its islands |
| [ai-settling.md](../anno-modding/assets-and-modops/ai-settling.md) | [mixed] | How the AI picks buildings, AI-only helpers, needs it ignores, diagnosis | AIs do not settle or skip a building |
| [dlc-gating-and-previews.md](../anno-modding/assets-and-modops/dlc-gating-and-previews.md) | [mixed] | DLC GUIDs, DLC triggers, creative twins, preview conditions | You clone content of an optional DLC |
| [product-lists.md](../anno-modding/assets-and-modops/product-lists.md) | [mixed] | Which list a good belongs in, list GUIDs, order | You add a good or a chain |
| [guid-allocation.md](guid-allocation.md) | [orient] | GUID rules, scan commands, allocation table, free gaps | You need a new GUID or want to know what one is |
| [shared-submods.md](shared-submods.md) | [orient] | Bundles, ownership, warehouse-list rule, shared goods, past test submods | You change a submod or share a good |
| [specialist-items.md](specialist-items.md) | [orient] | The six places to register an item | You add a specialist, machine or edict |
| [orient-decisions.md](orient-decisions.md) | [orient] | Enums, quays, monument templates, deposits, coffee house, known dead ends | You change one of these buildings |

Related folders: `../tools-and-checks/` (patch test, audits), `../unlocks-needs-and-quests/` (triggers, menus, needs), `../islands-and-maps/`, `../orient-buildings/`.
