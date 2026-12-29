# UI panels, buttons, tooltips and icons

Which parts of the UI can be changed from assets or infotips, and which are hardcoded. True for any Anno 1800 mod. `<extracted>` = your extracted vanilla game data.

## Object-menu panels are picked by `GUIType` only

- Panel layouts are binary files in `<extracted>/data/ui/studio/generated/<uuid>` (8,446 files, magic "PHXWI"). They are not encrypted. `tr -c '[:print:]' '\n' < file` shows element names, bound text GUIDs and a German preview of each text.
- Header texts and slot layout are baked into these files. They cannot be changed per building, and no asset field overrides them.
- To find the assets that use a panel, search `<GUIType>X</GUIType>` in templates.xml and assets.xml.

| GUIType | Panel | Notes |
|---|---|---|
| Guildhouse | PC `dacb5c28-...`, console `00e9fa2c-...` | Templates Guildhouse, HarborOffice, Headquarter. Fixed header, text **23229** "Harbourmaster and TownHall description" ("Equip items to boost nearby buildings"). Slots fill from the left. The only way to change the header is to change 23229 for every building with this panel |
| Module | `16f44f0d-...`, `65252bfa-...` | CultureModule (museum, zoo, music pavilion exhibit): one socket, item name, attractiveness line, no fixed header |
| Dockland | | DocklandMain |

Building templates with an `ItemContainer` in vanilla: Guildhouse, HarborOffice, Headquarter, CultureModule, DocklandMain, the two PostBox building templates and ItemStorage. The rest are ships and collectables.

## Buttons on a resource slot

The labels are hardcoded to one asset GUID. `Anno1800.exe` compares the slot's **asset GUID with 101061** (vanilla clay slot), not `Slot/SlotType` and not `Building/MoveRequiredGodlike`:

| Button | Slot 101061 | Any other slot | Code |
|---|---|---|---|
| Build | 12657 "Build Clay Pit" | 100357 "Build Mine" | `mov edx,100357; mov eax,12657; cmp r14d,101061; cmove edx,eax` |
| Move | 127629 "Move clay pit" | 127630 "Move oil well" | `cmp [rbx+8],101061; setne dl; add edx,127629` |

- A clone of 101061 can never show the clay wording. Use 101061 itself and add your region to its `AssociatedRegions`. You then live with its Old World vegetation.
- Oil is not affected: vanilla oil slots are not 101061 either, so a clone shows the same labels as 101062.

Whether a button appears **is** data:

- **Build button:** only if `Region/SlotBuildings` maps the slot's `SlotType` to a building. The `Region` template defaults cover Coal, Iron, Clay, Tin, Copper, Cement and GoldOre. Colony01 adds Bauxite, SAGas and DLC12Ore. Arctic lists only GoldOre. No vanilla region maps Oil or Gas, because pumps are modules of their plant. Adding `Oil` to a mod region creates a stray "Build Mine" on every oil field.
- **Move button:** needs `Building/Movable` (the `Slot` template defaults it to 0) and `MoveRequiredGodlike`. Deposits that must not move simply omit both, as arctic gold 116038 and moderate gold 1010507 do.

### Finding such hardcodes

Search the exe for the 4-byte little-endian constants of the candidate asset and text GUIDs, and look for hits within a few bytes of each other. That cluster is the `cmp` / `cmove` pair. The `ID` strings of texts in assets.xml (`BuildClayPit`, `GodlikeMoveClaypit`) are not looked up by the exe; the strings do not occur in it.

## Money balance tooltip: one hardcoded row per population

- The top-bar Balance tooltip is infotip **25000057** (vanilla JSON: `<extracted>/data/infotips/25000057.json`). Each population level has its own hardcoded row. A new population needs a patched-in row.
- The vanilla row condition is `[Money PopulationIncome(<population>)]`, not `[Economy PopulationCount(...)]`. A patch anchored on the PopulationCount condition matched nothing, and the rows never appeared.
- Working anchor, also used by New Horizons: `//InfoTipData[Guid='25000057']/InfoElement[Icon/IconGUID='114330']` (Elders row; Visitors follows). Live example: `data/infotips/infotips_income.xml`. Untested in game after the fix.
- Infotip misses do **not** show up in `mod-loader.log`, and an offline patch test needs an XML dump of the vanilla infotips to check them.

## "Equipped in" icon of an item tooltip

- **Symptom:** an empty dark square instead of the icon for a mod allocation.
- **Cause:** infotip `<extracted>/data/infotips/500933.json` reads the icon through `[AssetData([ItemAssetData([RefGuid]) AllocationTextGUID]) Icon]`. That is the `IconFilename` of the **Text asset** named in 6000017 `ItemConfig/AllocationText/<ModN>/Text`. `AllocationIcons` in 6000017 feeds other UI only. A text that exists only in `texts_*.xml` has no icon.
- **Fix:** add a real asset with `<Template>Text</Template>`, the GUID of that text line and an `IconFilename`. Vanilla Pavilion 114323 does the same.
- Vanilla 3D item icons have a 1 px near-black contour (22,18,18) and a faint glow. Match it for new item icons.

## Residence icons: menu button and tooltip

- All vanilla residences have the generic `IconFilename` `3dicons/icon_resident.png` (house in a navy frame).
- The **build-menu button** shows `Constructable/ConstructionMenuIcon`, the portrait of the population level.
- The vanilla **tooltip** shows that portrait on a tier-coloured frame (Obrero orange, Artista cyan). This frame is not in any data file: the portrait textures have no backdrop, the profile colours are the same for all tiers, and neither the exe nor the UI layouts name such a path. Presumably the UI draws it for vanilla levels only.
- Workaround for a mod population: bake the portrait on a coloured frame into one icon and set it as the residence's `IconFilename`. The guess is that a non-default `IconFilename` shows in the tooltip while the menu keeps `ConstructionMenuIcon`. **Untested in game.**
