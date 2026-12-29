# Orient museum modules and creative exhibits (1404004700-720)

How museum pieces choose their model, the three Orient modules, their creative copies, and the reskin recipe.
Prefixes: `A/` = `data/config/export/main/asset/assets_includes/`, `G/` = `data/graphics/buildings/orient/`. Untested in game.

## How museum pieces get a model

- A `CultureItem`'s `ChangeModule` names the `CultureModule` its museum module turns into when the item is placed.
- Vanilla's generic modules Auditorium 1010481, Wing 1010482 and Plaza 1010483 are shared by 74 vanilla items. Never reskin those.
- Item-specific modules (vanilla example: Fasil Ghebbi 124786) are plain `CultureModule` assets with `PickingAsset` 100454. They are not in the museum's `ConstructionOptions`.
- The `CultureModule` template has a bare `<Locked />`, so an own module is locked until something unlocks it. Put it in the same pool as its item.

## Assets

| Item | Module | Copied from | Creative ornament |
|---|---|---|---|
| Abacus 1404001023 | 1404004700 | 1010481 | 1404004710 (from 17683) |
| Prophet's Stone 1404001022 | 1404004701 | 1010482 | 1404004711 (from 17684) |
| Palm Leaf 1404001024 | 1404004702 | 1010483 | 1404004712 (from 17685) |

- Item set "Desert Treasures" 1404001020.
- Modules: `A/items/museum/assets_museum_modules.xml`. Full copies with own cfg, `TextOverride` = the item, item icon, gold skin list dropped.
- Unlock: pool 1404001025 (stage 2.8 trigger 1404000825 and creative 1404000791), the same pool as the items.
- Creative: `A/buildings/ornaments/assets_orient_creative_museum.xml`, regions Moderate;Colony01;Africa;Mod3. Group **1404004720** (text from 1404001021, no new texts) sits after 16491 "Enbesan Exhibits" in the vanilla
  creative culture menu 17914 and in the Orient creative menu 1404000614.

## Look: `G/museum_orient/`

`museum_orient_01..03.cfg` use the vanilla `cultural_02_module_01..03` meshes with local diffuse, normal and metal maps.

- Stone -> 1404 cream plaster (Lab 72/3/23). Dark plinths and stairs -> sandstone (47/5.5/17). Gold, glass and the three doors kept.
- Red copper roofs and dome -> pale green glaze, **Lab 60/-16/5** (hue 162 degrees), metal 0, gloss 140. Tried before: turquoise 47/-19/-10, paler blue-green 60/-13/-3; 62/-10/-2 reads grey and 60/-17/9 reads sage.
- Lawns -> sand (`HasDetails` 0). Hedge models and bushes removed. Trees -> `tree_jungle_palm_05_02` at 0.5-0.58, potted ones 0.4.
- Local ground cfgs `museum_orient_ground_round` and `museum_orient_ground_corners`; module 03 still uses the vanilla `cultural02_ground_corners_v2.cfg`.

## Traps

- The vanilla cfgs are CRLF. Git Bash `grep $'\r'` reported LF wrongly; check line endings with Node or Python.
- Before previewing newly installed DDS files, clear the preview tool's texture cache.
