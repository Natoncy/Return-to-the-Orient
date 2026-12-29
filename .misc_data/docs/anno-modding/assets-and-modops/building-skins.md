# Building skins (selectable looks for a vanilla building)

Scope: how vanilla builds a skin such as the pirate trading post and how to add your own. Read from assets.xml; own skins built this way showed up in game.

- A skin is one `Skin` asset per model: template `Skin` with `Standard/IconFilename`, `Skin/SkinName`, `SkinDescription`, `SkinCategoryDescription` (text GUIDs) and `SkinVariations/Item/FileName` = one `.cfg`.
- The building lists it in `Object/Skins/SkinList/Item/SkinAssetGuid`.
- Vanilla's pirate skin is four assets, one per trading post level, all with the same SkinName. Each is listed in the player's post of that level and in its "imperial" twin:

| Level | Pirate skin | Trading posts that list it |
|---|---|---|
| 1 | 41531 | 1010517, 1010540 |
| 2 | 42084 | 100510, 100514 |
| 3 | 42085 | 100511, 100515 |
| 4 | 42086 | 269867, 269879 |

- Unlock: DLC skins use `UplayProductUnlock`; mods' skins use `<Locked><DefaultLockedState>0</DefaultLockedState></Locked>`.
- The skin's model has its own `.ifo` with the **same BuildBlocker and QuayArea** as the level's vanilla model.
- Make all levels: a skin missing at a later level would presumably drop on upgrade (what an upgrade does to a skinned post was not seen in game).
- The skin sits on the vanilla asset, so it is selectable in every session.
- More on `SkinList` and making the model: [own-building-models.md](../models/own-building-models.md).
