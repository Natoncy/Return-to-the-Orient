# Adding an Orient specialist, machine or edict

The six places where a new Orient item has to be registered. General rules for items and buffs: [items-recipes-and-buffs.md](../anno-modding/assets-and-modops/items-recipes-and-buffs.md).

Paths are below `data/config/export/main/asset/assets_includes/`.

## The six places

1. **Item file:** `items/guildhouse/{agriculture|industrial}/assets_<Name>.xml`, one item per file, listed in that folder's `assets__index.xml`.
   - Use an ASCII file name (S for Ş, i for ı, ' for ’).
   - Harbour office items go into `items/harbour_office/`. Mining items were put into `industrial`. Both are working choices, not a confirmed rule.
2. **Unlock pool:** `asset_pools/assets_asset_pool_orient_<chain>.xml` of **every** chain that contains a target building. An item with several targets goes into several pools (like the Charcoal Crucible Furnace). Without this the item stays locked, and traders skip it silently.
3. **Research pool:** `reward_pools/research/assets_<specialists|machines|edicts>_orient_goods_<rarity>.xml`.
   - There is no Orient pool for *uncommon specialists*. The common file feeds vanilla ProdTalentUncommon 123672, so uncommon specialists go into the common pool.
   - Machines do have an uncommon pool.
4. **Trade pool:** `reward_pools/trade/assets_orient_all_items.xml` (1404000980).
5. **Description:** an `InfoDescription` Text asset at the end of the last ModOp in `texts/assets_item_fluff.xml`.
6. **Texts:** name and description in all 13 `data/config/gui/texts_*.xml` files.

## Conventions and quirks

- GUIDs: item on an even GUID, its description on item + 1 (see 1404009100-147).
- The allocation is spelled `GuildHouse` with a capital H. `Guildhouse` was wrong in imported files; vanilla never uses it as allocation.
- Remove stray `Status` / `ExportCount` lines from imported files.
- Check the gender perk (`PerkMale` / `PerkFemale`) against the name.
- Brazilian Portuguese reuses the Portuguese text, written in Brazilian style ("Seu", "termômetro"), like the mod's other Portuguese texts.
- Icons in `data/graphics/icons/items` ship as PNG only.
- Known leftover: the description of the Spice Supply Decree (1404009115) is still a copy of a grazing-agreement text and does not fit the item.

## Batches

For a batch, write a small generator: one table with folder, kind and pool per item, placeholder numbers n mapped to a GUID base + n, and the six outputs above. The 24 items 1404009100-147 were made that way.
