# Orient trader islands

Madame Kahina's Orient skin and Karim's island. General rules for re-pointing and scaling placed scenery: "Restyling placed scenery" in [island-files.md](../anno-modding/islands-and-terrain/island-files.md).

`AI/` = `data/config/export/main/asset/assets_includes/`. `<extracted>` = extracted vanilla game data.

**Style convention: no teal in new art.** The Kahina skin is older than this rule and keeps its teal roofs.

## Madame Kahina: `moderate_3rdparty08_01`

Goal: a Middle Eastern look **without touching the Old World Kahina island**, which uses the same vanilla `3rd_party_08_*` objects. Tool, palette tables and pictures: `.misc_data/tools/kahina_orient/` (README).
`node .misc_data/tools/kahina_orient/build.js "<mod root>" "<extracted>"` rebuilds `data/graphics/buildings/orient/kahina`. Not tested in game when written.

- Assets 1404008900-919 in `AI/buildings/assets_kahina_orient.xml`; 204 placed objects on the island use them:
  - 900-909: the main buildings (hall, front_02/03, main_small, tower, tower_small, hall_01/02, bridge, hall_endpiece), 105 objects
  - 910-919: the neighbours (platform, islet gates, chimney, quay system 2, fountain, statue, pavilion, crane, crate tower, water wheel), 99 objects
- The Orient kontor 1404000974 points straight to `kahina_kontor.cfg`. The island asset is 1404000973.
- In an existing save the placed objects keep their vanilla GUIDs; only the kontor changes there. Expected, not verified.
- Trade ships come from `Trader/Progression/<stage>/TradeFleet` in the profile (1404000975, `AI/assets_profile_kahina_orient.xml`); an empty list means the trader sends none. Dhows (1404005167) per stage, EarlyGame to EndGame: 1, 2, 2, 3, 3, 3. `ShipTrader` is not needed for it (vanilla Old Nate has a fleet without it). Not tested in game.
- The buildings use tileable shader-8 materials (white_painted_bricks, concrete_brown, roof_slate_shingles, roof_golden, window_panes, baked_elements, marble_tiles) plus the hall atlas `3rd_party_08_02`. So the reskin is new maps + cfg copies; meshes stay vanilla paths.
- Choices: grey plaster -> cream, brown concrete -> sandstone, slate and hall vaults -> teal-green glazed tile with more gloss, red granite -> dark sandstone, glass grid -> dark wood lattice. The gold domes stay. The geometry is still baroque.
- Still vanilla: awnings and cloth (their colours fit a bazaar), pergolas, wooden decks, piers and stairs, and 73 `lightpost_02` props (no Orient lamp exists).

## Karim's island: `colony02_storyisland_01` (Kidusi Anitoni)

An Orient copy of the monastery island in the east corner, harbour of the third-party trader Karim (ParticipantID **GGJ_OldNate** = 122 from the Seasons of Silver scenario; its vanilla profile 137935 is removed in `assets_profile_karim_orient.xml`, so that scenario is not playable with the mod). A first version loaded in game; the later round (mirrored island, market, foundation, lighthouse, minimap icon) is **not tested in game yet.**
Tool, rebuild steps and the list of swaps: `.misc_data/tools/kidusi_orient/README.md`.

- Map element 2400/288, `Rotation90` 3, label `karim_orient_island`. The island files are mirrored (x -> S - x) as the last build step; the rotation belongs to that. Map changes only show in a new game.
- Trader emblem: a balance scale (player logo 1404008208, `CompanyIcon` of the profile). Minimap icon: the crescent and star of the session (MinimapDot 1404008220/8221). Both drawn by `.misc_data/tools/player_logos/`.
- GUIDs (prefix 140400): island 8200, kontor 8201, profile 8202, PaMSy 8203, quest lighthouse 8204, biography 8207, item pool 8210, feedback 8212-8219, scenery 8230-8296, audio 8300-8372.
- Files: `AI/buildings/assets_kidusi_orient.xml` (generated), `AI/buildings/assets_kontor_karim.xml`, `AI/assets_profile_karim_orient.xml`, `AI/islands/assets_orient_storyisland_01.xml`, `AI/reward_pools/trade/assets_karim_orient.xml`, `data/graphics/buildings/orient/kidusi/`.
- **The excavation is gone.** The pit is filled up to the surface of the old sand cover as real terrain, with a decorative oasis on it (noria, canals, four farms with fields, two warehouses, palms; 8270/8271). Seen in game.
  The library was removed; the bazaar with its stalls and tents stands on its levelled plateau, with trodden paths around it (ground decals 8272).
- **Seen in game:** fences, tents and camels of the yard and the camp, the lower half of the paths.
- **Later rounds, not seen in game:** five tents on the hill above the harbour, the ground cut free along the harbour stairs, paths as `Terrain` decals with ShaderID 1 (with ShaderID 2 they were not drawn), own picture in the island bar (`MoodImage`), natural pond with a pier in place of the ritual pool (water 8273).
- **Name:** "Khan Al Karim" (text 8373), set like Kahina's by `ActionSetIslandName` in `AI/triggers/assets_enter_session.xml`; the triggers fire on the first visit, so a save that has already been in the session keeps the old name (expected, not tested).
- Terrain: reskinned like the other islands, but with its own material set `enbesa_orient_karim`, because material ID 0 is the base layer here. Reason and script: tool README. Keep it in step with `enbesa_orient`.
- Same conventions as below: no teal, no military equipment, rigid cfg copies for buildable models on decks, terrain-adapted ones on the ground.
- Portrait, voice, goods and prices are the ones described in the next section.

## Karim's older fortress island: branch `native_trader`

**Not in `develop`, and replaced by the island above.** It uses the same GUIDs, so do not merge the branch. The assets (1404008200-8399), the island `colony02_storyisland_02` and the tool `.misc_data/tools/angereb_orient` with its README live on the branch `native_trader`. Read a file without switching:
`git show native_trader:.misc_data/tools/angereb_orient/README.md`.

- Karim is the Anno 1404 caravanserai keeper, a third-party trader with the ParticipantID **Mod13** (183) on an Orient copy of Angereb (`colony02_storyisland_02`, 192x192; vanilla profile 120283 Prince Caleb, participant Africa_Angereb = id 100 in the gamedata, kontor 123720). Island label `karim_orient_island`.
- Placed at 2312/304, `Rotation90` 0 (harbour faces -x), in the east corner; Kahina is in the north. **Confirmed in game:** position, trader and portrait. The later rounds are untested.
- GUIDs (last four digits, prefix 140400): island 8200, kontor 8201, profile 8202, PaMSy 8203, quest lighthouse 8204, biography text 8207, item pool 8210, feedback copies 8212-8219, scenery 8230-8297 (harbour depot 8256), audio 8300-8372. 8205/8206 are free again.
  This mod stays below 1404010000, because 1404010000 and up is reserved for other mods.
- Portrait: 1404004606 from `shared_portraits/Natoncy_portrait_1404_31_caravanserai`; the profile needs that submod. Voice: sound bank `Natoncy_Orient_Karim` 1403272298, own Wwise project.
- The tool recolours textures in Lab to cream sandstone via each texture's own median, turns cool hues to terracotta and ochre, and writes cfg copies and assets. Its README covers the scripts for the island patch, packing, the trader profile and the whole-island preview.
- "Melted" houses and kontor came from terrain adaption; fixed with rigid cfg copies in the branch's `angereb/` graphics folder.
- **Conventions for this island:** no teal, no cannons or military equipment. Cannon props, cannon and gun towers, soldiers, patrols and warships at anchor were removed. The 75 police inhabitants 123780 became nomad and envoy men (1404002047 / 1404002052, variations 0/1 in turn), and the patrol feedback became 1404008219.
  Only these two and the street worker 1404002044 (variations 0-3) have the guards' standing sequence 4000. The mod has no Orient guard or soldier unit.
- The harbour depot 122976 became 1404008256 with its own texture (thatch -> palm brown, zigzag band tone on tone); hut and market textures went from orange paint to sandstone. The mod's own depot `harbor_01_orient` still uses the vanilla Enbesa texture.
- Footprint fit: scales end up around 0.42 (nomad houses) and 0.73 (envoy houses). Untested in game.
- Open: goods and prices are a first guess (dates, camels, tools, spiced tea, copper, sabers, turbans; sells Dhow and Baghlah; pays x3 for hookahs). The kontor is the caravanserai at scale 0.8 on the fortress kontor's `.ifo`. The envoy houses keep their blue domes.
