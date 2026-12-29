# Localization of Return to the Orient

Where the mod's texts live, which tools check them, what was fixed, and which gaps are accepted. General rules: `localization-rules.md`.

## Files

- Main texts: `data/config/gui/texts_*.xml` (13 languages). The files are no longer strictly sorted: quest texts were appended at the end. Only `texts_russian.xml` starts with a BOM at the moment; keep each file as it is.
- Many shared submods have their own `data/config/gui/texts_*.xml`. A shared product's name lives there.
- **`.misc_data/needed Localization.md`** lists GUIDs that still need texts, often with German wording only. Translate from there. "(überschreiben)" means rename an existing entry in every language. Remove entries that exist in all 13 files.
- Recipe descriptions go in `texts/assets_recipe_description.xml`, monument texts in `texts/assets_monument_fluff.xml`, quest hints in `texts/assets_quests.xml` (below `data/config/export/main/asset/assets_includes/`).
- **Old Excel round trip:** `.misc_data/old_translator/` (`_Localizations.xlsx`, `__xml_to_xlsx.bat`, `__xlsx_to_xml.bat`). The sheet is only as new as its last export. Exporting a stale sheet overwrites the texts files and drops hand-added entries. Do not run it without a fresh import first.

## Checks

`.misc_data/tools/mod_audit/` (`run.sh` runs all; set the path constants `R` / `VAN` in the scripts first):
- `loca.js` 13-language completeness, same-as-English, token and `<b>` mismatches
- `latin.js` half-English CJK and Russian texts
- `locaneed.js` which assets need a text at all, and lack one
- `textonly.js` references that hit only a texts entry, and orphan entries

The truncation, borrowed-description and name-consistency checks from `localization-rules.md` have no script in the repo.

## Conventions and decisions

- Every asset with a LocaText has a text in all 13 languages; the mod's Portuguese and Brazilian files share hand-written text. RewardPools have none on purpose, except the two decoration pools.
- **Third-party shared mods:** gaps there are reported, not changed: the silver bars package itself has no `texts_taiwanese.xml`, though its four sub-mods do (the Silver Smelter and Silver Ore Mine TextOverrides go blank in Traditional Chinese), the Taludas New World, Enbesa and Arctic trading menus 1500040202/206/210 have no names, and its
  1999005235 (CategoryDescription) and 1999005062 (trade licence FluffText) are undefined. The palm leaf, date, roses, rose water and agarwood submods do have all 13 languages here.
- German loading tips use the formal "Sie/Ihre".
- Market stall names = prefix + vanilla product name (Fans 5395 = electric fans, Steam Carriages 1010225).
- New Horizons' product 1440300 is "Noble Mushrooms", but the German text here is deliberately "Edelschimmel".
- The Copper Smelter 1404005112 once borrowed the Silver Smelter's name 1742200042 by copy mistake. It has its own LocaText now. The Export menu 1404000884 also has its own text.
- Quest texts are translated only after the English and German texts are approved (`quests-and-pilgrimages.md`).
- 1404001325 and 1404001639 are leftover vanilla texts, but hidden (`HasStarterSpeechBubble 0`). Speech bubbles 1404001603 (gift) and 1404001624 (zoo) are in all 13 languages.
- 1404001210 is a false positive of a truncation check ("Thwack!" inside quotes in an older text).
- Seed descriptions 1404001163-1175 (odd GUIDs) once held the neighbouring row's item name in every language except German; fixed.
- Assets that once showed wrong borrowed descriptions and now have their own: camel silo (teff text), museum relics and set, Ramadan and Eid buffs (Enbesa elders), canal water (electricity joke), Grand Mosque 1404004890, lighthouse 1404004885, pilgrimage requirement texts 1404001195-1212 (World's Fair
  canapés, alcohol, carnival). The pilgrimage pools point at the Orient texts.
- Embassy infotips are 1404005160-5164 (vanilla wording 100007 / 134656 / 2359). Their texts follow vanilla.

## Loading-screen hints

`assets_loading_screen.xml` adds 7 hints: 1404001224 noria, 1225 consulate, 1226 Grand Mosque, 1227 market stalls, 1228 hacienda types, 1229 flotation concentrate, 1239 lighthouse beacons. 1404001230-1238 belong to other assets.

- **When a feature in a hint changes** (unlock counts, names, one-per-island rules), update that hint in all 13 languages.
- Hints state facts that were untested in game when written.
- A larger set of 26 more hints (planned GUIDs 1404009300-9325) was written once but is on no branch. Topics, if someone redoes it: story, Bedouin Camp, palace, lighthouse and beacons, rammed earth, trading company, skyscrapers, scholars, coffee recipes, no electricity, oil, silver, flotation, agates,
  pearls, smith and workshop, farm modules, exports, pilgrimages, museum, ornaments, camel carts. Rewrites of 1224-1227 from the same set (consulate gives Sultan's Seals for the mosque and scholar houses, the mosque completes at 6000 Envoys, stalls come in pairs) are also not in the current texts.
- Vanilla's tips for style: `.misc_data/vanilla_loading_tips.md`.
