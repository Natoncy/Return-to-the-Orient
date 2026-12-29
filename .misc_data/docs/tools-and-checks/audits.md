# Audits and validation

How to check assets, GUIDs, texts, file paths and unused files, and which results are known to be harmless.

## Mod audit

```bash
bash .misc_data/tools/mod_audit/run.sh
```

Run it from Git Bash. It takes about a minute and writes to `.misc_data/tools/mod_audit/out/` (gitignored). Change the paths in `chain.sh` first, see [setup.md](setup.md).

| Step | Report | What it checks |
|---|---|---|
| `chain.sh` | `out/xt/S1..S3.xml`, `stage1..3.log` | Applies all patches in game order and prints every warning |
| `guidcheck.js` | `guidcheck.txt` | Duplicate GUIDs in S3, and numbers in GUID-holding tags of new or changed assets that nothing defines. The tag set is learned from vanilla (at least 97 % of the values resolve) |
| `srccheck.js`, `cond.js` | `srccheck.txt`, `cond.txt` | The same on the source XML, including ModOps that only apply with New Horizons, with the `Condition` of each place |
| `textonly.js` | `textonly.txt` | References that only hit a text LineId, and orphan LineIds |
| `loca.js`, `latin.js` | `loca.txt`, `latin.txt` | All 13 languages present, same as English, `[token]` and `<b>` mismatches, half-English Chinese, Japanese, Korean or Russian |
| `costaudit.js` | `costs.txt` | Construction costs against Orient materials and unlock stage |
| `guidextra.js` | `guidextra.txt` | Definitions with the GUID anywhere in `<Standard>`, GUID ranges (1404xxxxxx Natoncy, 1400201xxx Intetsch), hits on vanilla GUIDs, `GUID=` and path targets of ModOps including conditional ones, `AssetData()` and 1404 numbers in texts, infotips and lua, and the `GuidVariationList` of `.fc` files |
| `locaneed.js` | `locaneed.txt` | Our assets that need a text because vanilla localizes their template, a tag shown in the UI references them, or a text says `AssetData(g) Text`. Texts are merged over every submod. TextOverride assets are skipped and their targets checked |

The `.fc` `GuidVariationList` is binary: a uint32 byte length, then int32 pairs of GUID and variation.

**When the set of submods changes**, update the lists in `chain.sh` from `<documents>/log/mod-loader.log`.

Two checks were done once by hand and are not in the repo:

- References in `.cfg`, `.fc` and `.bfg` files that resolve to no mod or vanilla file. False positives: Blender `<Name>` strings ending in `.001`, the converter's `default_height.png` with `HEIGHT_MAP_ENABLED` 0, and props of the agar orchard that only exist with New Horizons.
- `locaneed` widened to the Satanoy and fridhmyr submods, with every template that vanilla localizes at all. It adds 31 reward pools (vanilla rate 3 %) and shows TextOverride targets of third-party submods as missing.

### Known harmless results

Do not "fix" these:

- **Loader warning for pool 14443044** from `Taludas_shared_importdock_ebony` (third-party). In the game, White and Cold's own `Taludas_shared_importdock_silk` logs the same one.
- Third-party pool lists that name buildings of other mods (Pools and Definitions, Matchers, 193866 all depots).
- TransferData of the Orient session for other mods' sessions 2111001, 2121001 and 133700000, and `[@guid]` conditions for such sessions.
- New Horizons entries: pool 1404005098 (mold), and GUIDs 1440xxx, 1441xxx, 1445xxx, 155040xx and 15100xxx. They can only be verified with New Horizons installed. NH 1440300 and 1440306 deliberately have no text.
- 31 `IsMainfactory_Fake` factories and 2 `InfoTip Support` factories without a text. They are never shown.
- 9 monument reward pools 1404000753-761 with an empty LocaText. The vanilla World's Fair pools 7164-7175 are the same, only the InfoDescription is shown.
- Portrait submods whose path predicates name 1404004600-633. These are slots of portrait submods outside this repo, with `AllowNoMatch`.
- Text-only LineIds of Taludas and the silver bars submod.
- `assets_orient_alembics_chain.xml` with 1404005119. Its include is commented out.
- `loca.txt` lists 1999005384, 1999005385, 1999005406, 1999005414, 1999005648, 1957006102 and 1742200042 as missing in English for the main mod. They are deliberate partial fills: the main mod only adds the languages the third-party submods lack.
- References copied from Taludas' trading company, even if they resolve to nothing, such as `CategoryDescription` 1999005235.
- Unreferenced infotip and monument texts (1404005144, 1404005151, 1404005152, 1404001017-1019, `data/infotips/infotips_lighthouse.xml`). They are parked work. Ask before you remove such texts.
- Oud chain 1404005050 in menus 620 and 884 and the unconditional pool 1404005051. This was done on purpose.
- `infotips_fake_rammed_earth.xml` does not hide "Opens the overview of this production chain". The line was seen in the game.
- The palm wood and rugs submods had 11 languages, without Portuguese and Brazilian.

### Text conventions

- **Place names stay in their English form in all 13 languages:** Wadi Al Zahir, Souk el-Shamir, Awlad Salmahi. The same goes for P. parasiticum.
- Names of people in item titles, such as Şehrazat Hanım, stay as they are.

### Mistakes the audit has found before

- An item nested in two `<ModOp>` elements. The inner ModOp became a literal element in `assets.xml`, and the item was probably missing in the game.
- An `InfoDescription` pointing at a leftover GUID (20).
- A missing `</InfoElement>` in an infotip file, which is a parse error.
- The path typo `ItemFilterScene` instead of `ItemFiltersScene` (asset 485, RegionFilter).
- New Horizons products patched without a condition. Put them in `<Group Condition="#new_horizons_products">`.
- A `.cfg` pointing at a mod-local prop that does not exist, while the vanilla file sits under `data/dlc11/...`.

## Validating single patches

How the offline validator works: [validating-patches.md](../anno-modding/tools/validating-patches.md). `chain.sh` uses `xmltest.exe` if it finds it, otherwise `annomod.exe`. The Orient build menu is asset 25000035 (RegionMenu/Mod3) in the patched output.

### Reproducing the game's order

1. **S1:** trade licence, trading company, honey and ebony import docks, then the main mod.
2. **S2:** all other submods in `mod-loader.log` order, then `Natoncy_orient_after_other_mods`.
3. **S3:** `shared_general_modules_kurila`.

This gives the same warnings as the game's log. The order changes with the installed mods. If you leave out a submod, `after_other_mods` patches to its products appear as extra warnings.

### Comparing with the last commit

1. Export HEAD into a temporary folder: `git archive HEAD data/config/export <changed submod> modinfo.json | tar -x`.
2. Point a copy of `chain.sh` at it. Pass the folder by its 8.3 short path if it is long. Above 260 characters the validator logs "Failed to open". Short path in PowerShell: `(New-Object -ComObject Scripting.FileSystemObject).GetFolder($p).ShortPath`.
3. Compare the two `S3.xml` files, or the warning lines. Do not compare only the number of warnings.

`git archive` with `:(glob)**/*.xml` silently drops the `[Shared] ...` folders, because brackets are a glob class. A baseline made that way is meaningless.

## XML path check

```bash
bash .misc_data/tools/xml_path_check/run.sh
```

It reads every XML in the main mod and the submods, and resolves each `data/...` value and `<Include File>` against the enabled mods, `.lnk` files, `<base>_0.dds` for images, and the vanilla file list. A path part starting with `-` counts as disabled. It also works out which XML files the game loads and prints the `Condition` of the ModOp. The report is `.misc_data/xml_path_check_report.txt`.

Harmless:

- `test_data/graphics/wwise_icons/soundbank.png`. Vanilla uses it 48 times.
- `data/sound/**.xml` is skipped, because it is Wwise metadata.
- `data/graphics/ui/icons/...` (`icon_special_shroom`, `icon_session_asia`) behind `#new_horizons_session`. Presumably New Horizons' own files.

Typical real hits come after moving icons: references left on the old folder, or a doubled `data\data/...`.

## Unused files scan

```bash
bash .misc_data/tools/unused_files/run.sh
```

It writes `.misc_data/unused_files_report.md` and `.misc_data/unused_files.txt`. The header text (date, commit, "20,719 files", "4.3 GB") is fixed in `report.js`, so a new run prints old values there.

How it decides that a file is used:

- **Starting points:** XML that patches a vanilla path (including `x.fc.xml` for `x.fc` and `export.bin.xml` for `export.bin`), `.lnk` files, and files that override a vanilla path.
- **Companions:** `.cfg` pulls in `.ifo`, `.fc` and `.bfg`. `.prp` pulls in `.brp` and `.ifo`, because vanilla props have `.ifo` files too. `lod0` pulls in all LODs, a texture its `_N.dds` files, and an `.a7m` its island folder. A `.bnk` counts as used if its number appears in the XML.
- XML comments are removed first. Otherwise a commented-out `<Include>` counts as used.
- An `.a7m` also scans its decoded XML in `.misc_data/`, because the props placed on an island are not visible in the compressed file.

Before you delete anything it lists:

- **Keep the Wwise metadata** (`data/sound/generatedsoundbanks/**` as `.json`, `.txt` and `.xml`), even though the game never reads it.
- Keep the alembics chain XML, `infotips_lighthouse.xml`, and the camera sequence sources `data/sessions/maps/orient/gamedata_patch.xml` and `autokeyframes_*.include.xml`. They are ModOps for the gamedata inside the `.a7t` and are never loaded directly.
- Keep `Icon_date2.png` in `[Product] Shared_Date_Satanoy`, although nothing references it.
- Unreferenced GUIDs are mostly fine: members of text groups, random islands and fertility sets chosen by region, and VisualObjects placed by an island file.

An earlier cleanup of 3,698 files, together with changes to the texture files, brought the release from 4.42 GB to 2.81 GB. About half of the unused files were in `1404_import` folders replaced by copies under `buildings/orient/`.
