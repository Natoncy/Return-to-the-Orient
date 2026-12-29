# Localization: file format, rules and checks

How to add and check texts for an Anno 1800 mod with many languages: formats, naming patterns, typical mistakes. GUID examples come from Return to the Orient; its own state is in [orient-localization.md](https://github.com/Natoncy/Return-to-the-Orient/blob/develop/.misc_data/docs/unlocks-needs-and-quests/orient-localization.md).

## Which assets need a text

- **Skip assets with `<Text><TextOverride>`.** They borrow a vanilla or other text on purpose. Do not remove the override to make a new entry work.
  Exception: when the override is clearly a copy mistake that names a *different* building, raise it with the team instead of changing it silently.
- Reward pools usually have no texts in vanilla either. Fake helper buildings (`IsMainFactory` fakes) need none.
- Localize only the languages asked for.
- An asset can need a text without having a LocaText, when it is shown in the UI, named by `[AssetData(GUID) Text]`, or referenced as InfoDescription, FluffText or RecipeDescriptionText.
- A referenced text GUID may have no Text asset yet. Create it.
- **LocaText English in cloned assets is often copy-paste** ("Ramadan", "Producing Dung"). Replace it with the real English, and do not translate from it blindly.
- New assets often copy wrong references too: InfoDescription or RecipeDescriptionText still point at the older product's text while the new fluff text is unused. Check where they point.

## texts_*.xml format

- `data/config/gui/texts_<language>.xml`, a ModOp `Type="add" Path="/TextExport/Texts"`, 13 files: english, german, french, italian, spanish, polish, russian, japanese, korean, chinese, taiwanese, portuguese, brazilian.
- Each entry is `<Text><GUID>…</GUID><!-- Template | AssetText | English --><Text>…</Text></Text>`. AssetText is the asset's LocaText English, or its Name if there is none. All languages repeat the English comment.
- Keep line endings (CRLF), a BOM if the file has one, and no newline at the end. The order is mostly by GUID: insert after the nearest lower GUID.
- **Vanilla has no Portuguese.** The vanilla Brazilian and Portuguese files are stale English, so never reuse them. Write Portuguese by hand; both files can share one text.
- Many third-party shared mods ship no Portuguese or Brazilian file, some also no Taiwanese one. A TextOverride onto such a mod's text goes blank in that language.

## Naming patterns

- **Fertilities** follow vanilla's crop pattern in every language: "Date Fertility", German "Dattel-Fruchtbarkeit", French "Fertilité (dattes)", Japanese "…の生産力", Korean "… 토착 자원", Chinese "…生产力".
- **Multifactory** names are "Building: Product": "Chemical Plant: Lemonade", German "Chemiefabrik: Limonade".
- "Date" is a fruit here. Machine translation gives the calendar sense (Fechas, 日付, 날짜), a Japanese place name (伊達), or 枣子 in Chinese, where date palm is meant.
- Generic quest lines have official vanilla wording. Reuse it: 17677 gift hint, 3437 pick up cargo, 17672 move ship, 17697 patrols, 21467 smuggling, 21733 disembark, 13008 collect gift.
- A product's `ExpeditionAttribute/FluffText` is a separate one-line expedition text (vanilla beef: "Keeps the muscles pumping."), not the InfoDescription.

## Borrowed descriptions

- **Template defaults bite.** An asset without its own InfoDescription inherits one through BaseAssetGUID or from the template. The `MonumentColony` template defaults to 100027 (World's Fair), so every monument stage needs its own InfoDescription.
- To find them: resolve each asset's InfoDescription and FluffText as own value, then BaseAssetGUID chain, then template default, and list those that end on a vanilla text together with the number of vanilla assets using it. One or two users means a building-specific
  text that does not fit. Generic function texts (towers, piers, warehouses, oil harbour) can stay.

## Checks worth running

| Check | Finds |
|---|---|
| asset list against every texts file | missing entries per language |
| same text as English | untranslated rows |
| Latin words (4-5+ letters) in Russian and CJK files | half-English machine translations, which the previous check misses |
| sentence count against English (count CJK 。 too) | translations cut off after the first sentence |
| `[...]` tokens and `<b>` tags against English | dropped tokens, unclosed tags |
| chain and recipe names against product names | inconsistent goods names |
| orphan GUIDs in texts files | texts of deleted assets (no gap) |

After editing, validate every texts file with the mod loader's test tool against the vanilla texts file of that language. A clean file gives 0 warnings.

## Loading-screen tips

- Tips are Text GUIDs in the LoadingScene asset 501477, `LoadingTips/Item[1]/Texts`. Item[1] is the base-game group; Items 2-9 are DLC groups with an UnlockRequirement.
- Add with a ModOp `add` on `Values/LoadingScene/LoadingTips/Item[1]/Texts`: `<Item><Text>GUID</Text><RelevantGameMode>Regular</RelevantGameMode></Item>`, and define the Text assets.
