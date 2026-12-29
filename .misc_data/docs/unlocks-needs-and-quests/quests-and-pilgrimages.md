# Story quests, resident quests and pilgrimage rewards

The Orient main quest line, the 37 resident quests with their voice and text conventions, and the goods pools of the Grand Mosque pilgrimages.
Files below `data/config/export/main/asset/assets_includes/`: `story/`, `quests/`, `reward_pools/monument/`, `monument_events/`.

## Main story line (1404000797)

`story/quests/assets__orient_qNN_*.xml`; file numbers follow the chain order. Untested in game.

Conventions:
- Quests **alternate**: a population quest reaches exactly the trigger threshold that unlocks the next special building, then a build quest builds it. Two buildings that unlock at the same threshold share one build quest.
- **Monuments get only a foundations quest**, never one per stage.
- **A story objective must not depend on an optional DLC or on Old World progress.** Q07 once also asked for the Biscuits stall 1404000373, which needs High Life + 15 level 2 Investor skyscrapers, and stalled the story for everybody else.
- If an unlock threshold in `triggers/assets_intermediate_orient_*.xml` changes, update the matching population quest.

| Q | GUID | Objective |
|---|---|---|
| 01 | 1404000800 | expedition |
| 02 | 1404000801 | 50 Nomads |
| 03 | 1404000802 | noria 1404000212 + 10 filled canal tiles |
| 04 | 1404000803 | 1 Envoy |
| 05 | 1404000804 | Consulate 1404000204 + Bedouin Camp 1404008100 |
| 06 | 1404000805 | 300 Envoys |
| 07 | 1404000806 | Pocket Watches stall 1404000356 |
| 08 | 1404009200 | 600 Envoys |
| 09 | 1404009201 | lighthouse foundations 1404004800 |
| 10 | 1404000807 | 2250 Envoys |
| 11 | 1404000808 | Grand Mosque foundations 1404000323 |
| 12 | 1404009210 | 6000 Envoys |
| 13 | 1404009211 | Research Outpost 1404001115 |
| 14 | 1404009212 | 300 Scholars (118745, counted in the Orient session; this unlocks the palace through trigger 3.1) |
| 15 | 1404009213 | Sultan's Palace 1404004211 |

- Questbook text GUID = quest GUID + 20 (1404009220/9221, 9230-9233). Hints: 1404009240-9244 (camp, lighthouse, outpost, scholars, palace). Envoy population quests reuse hint 1404000839.
- Whether a save with Q07 already running picks up the shorter objective list is untested.

Accepted as is, not bugs:
- Q14 needs a first Scholar from an Old World Research Institute, because the Scholar residence 1404001113 unlocks only with trigger 3.0 (1 Scholar anywhere + 3250 Envoys). Q13 never stalls: the Research Outpost also unlocks at 2.8 (6000 Envoys, no Scholar).
- Q09 and Q11 count only the foundation-stage GUID.
- Unique types per island: the Bedouin Camp is `UniqueType Hacienda` and the Research Outpost is now `CoalHarbor`, both with scope Area. Earlier both were Hacienda and excluded each other on one island; that was accepted too.

## Resident quests (`quests/envoys`, `quests/nomads`)

37 quests, first copied from Enbesa's elder and shepherd quests, then rewritten. Console commands and chain prerequisites: `.misc_data/Quest console commands.md`. All texts for review: `.misc_data/Quest stories (EN-DE).md` (generated).

### Writing conventions

- **New stories, not renamed ones.** A first pass that only swapped shepherd for nomad was rejected. Envoys live in the Sultanate's politics and diplomacy, Nomads in desert life.
- Match the mod's own writing: stories open with a bold lead-in phrase and use the Sultan, the Grand Vizier, the "Diwan" (this spelling), the Consulate's paperwork and reports to the capital, and Madame Kahina's harbour as the place where East meets West.
- **Workflow:** write English and German first. The other 11 languages follow after approval. All 13 are done for the current quests.

### Story arcs

- *Honoured Guests*: Nureddin Efendi, former master of ceremonies, prepares the visit of Murad Bey (Diwan member from the coast): seat-of-honour protocol, a bull-butting contest, and his niece Leyla, matched to the Bey's son Orhan but in love with the caravan guide Karim.
- *Young Masters*: Selim Efendi, tutor of the envoys' children, confiscates Western toys and takes the children to weavers and herds. Rustam forges a seal asking the Grand Vizier for a pony.
- *Diwan Intrigues*: Kemal Bey, exiled after spilling coffee on the Grand Vizier: the speech, voting with white and black pebbles, following Tariq Bey (who only buys apricots), decrees against the hookah.
- *A Pasha's Legacy*: demoted Faruq Pasha founds a pious endowment (waqf): mosaic name tiles, beggars at the gate, a witnessed soup kitchen, an Eid pavilion, penance with the Nomads, a marzipan fast.
- *Standalone Envoy quests*: a fable of young envoy Yunus and a desert emir, the scribes' chandeliers, the inspector from the capital, a riot, tea diplomacy, a consulate physician, Kahina's reception, sons studying in the West.
- *Nomads*: the rabi' desert spring, a tax farmer (Hajja Zubaida), Hamza's falcon hunt and lion, Amira who runs off as a camel boy with a caravan, the feast in the Sultan's name, the little brothers, the old ones of the clan, a palm-climbing harness, Bahja the bell goat,
  goats heading for the Consulate's papers, the zoo, a qasida about wells running dry from the norias.

### Voice lines

Enbesa quests have a recorded line per quest; nomads and envoys do not. So every quest `AudioText` points its `AudioAsset` at one of the mod's 1404 voice `Audio` assets, chosen by message type and mood. The subtitle keeps the quest text.

| Type | Nomads (odd GUIDs 1404000385-461) | Envoys (even GUIDs 1404000464-560) |
|---|---|---|
| start | 385-391 | 464-470 |
| reminder | 393, 395 | 472, 474 |
| resolve | 397, 399 | 476, 478 |
| abort | 401, 403 | 480, 482 |
| success | 405, 407 | 484, 486 |
| fail | 409, 411 | 488, 490 |
| angry | 413-431 | 492-510 |
| neutral | 433-441 | 512-520 |
| happy | 443-461 | 522-540 |
| demands | - | 542-560 |

(last three digits of 1404000xxx)

### Orient stand-ins for Enbesa objects

- Monastery: Mosque 1404000148. Town Hall 1404000202. Marketplace: Bazaar 1404000147. Palace: Consulate 1404000204. Hospital 1404001151. Trade Union 1404000203. Residences 1404000016 / 1404000017. Goat Farm: Camel Farm 1404000303. Shepherds: Nomads 1404000010.
- Madame Kahina's Harbour 1404000974 is the only NPC prebuilt object on the Orient map, so both transport quests go there.
- The Orient pool islands are copies of Enbesa's, so the Campaign_01/02 spawn areas exist.
- Every vanilla follow-up `ActionStartQuest` was cut and the chains re-linked. New helper GUIDs: 1404001664-1676.
- **Quest givers:** starter objects 1404002074 (Nomad) and 1404002075 (Envoy) in `quests/assets_starter_objects.xml`, with TextOverride to the profile names 1404000018 / 1404000019. With the vanilla givers 118754 / 118755, Enbesan crowds spawned and their
  asset names showed up in the objectives ("Sail to Shepherd", "Farmer Starter Object").
- **Quest crowds:** `data/graphics/units/orient/quest/<name>/` are copies of vanilla's `dlc06/graphics/quest/quest_unit_groups`; only the GuidVariationList GUIDs in the `.fc` were swapped to 1404002045-2054. The Envoy group is led by a man (the stories say "he").
  `starting_group_envoy_female` is only for Hajja Zubaida (1404001546). Untested in game.
- Left as vanilla: goat, bull, lion, sheep, props, the word "herder" where Nomads speak of themselves, the reward pools 130369 / 130378 / 130517 (Enbesan specialists and items) and the DRYMUR murmur sounds.

### Translation conventions

- Keep "Wadi Al Zahir" in Latin script in every language, also in Chinese, Japanese, Korean and Russian.
- Use the product names from each texts file's `ProductionChain` entries: Spanish "cachimbas" (not narguile), Polish "marcypan", Japanese 水ギセル, Korean 마지팬. Madame Kahina is 마담 카히나 in Korean and 卡希纳女士 in Chinese.
- The Diwan is 迪万议会 / 迪萬議會 in Chinese / Taiwanese. The older item texts use 地府, which means "underworld"; do not copy that.
- Brazilian "Scholars" = Estudiosos.

## Pilgrimage reward pools

The Grand Mosque's foundation unlocks at 2250 Envoys, but the mosque completes at 6000. Pilgrimages (events 1404000329-331, category 1404000328) are therefore late game, so skyscraper and 6000-Envoy goods are fine as rewards.

Convention: follow the World's Fair pools (17030-17050). Small = tier 1-2 basics. Medium = tier 3 goods plus one overlap from below. Large = top luxuries plus one overlap. Decorations = fabrics (felt, cotton, fur). No alcohol, because it is a pilgrimage (so no arak).

Current pools (`reward_pools/monument/`):

| | Small | Medium | Large |
|---|---|---|---|
| Food | dates, roasted chickpeas (1404000754) | hummus, marzipan (0757) | lokum, candied dates, marzipan (0760) |
| Drinks | pomegranate juice, goat milk (0753) | spiced tea, pomegranate juice (0756) | hibiscus tea 114390, spiced tea (0759) |
| Goods | camels, rugs (0755) | kaftans, hookahs (0758) | illuminated script 117698, turbans, hookahs (0761) |
| Decoration | - | rugs, silk fabric (1404004893) | chandeliers, silk fabric (1404001217) |

- 1404004893 replaced vanilla's decoration pool 17034.
- The original plan had rose water instead of hibiscus tea and oudh perfume instead of illuminated script in the large pools.
- **Known mismatch:** the text 1404001212 (large goods) still names "precious oudh perfume", which is not in the pool.
- Fluff texts 1404001196, 1198, 1204, 1208, 1210 and 1212 name the goods in all 13 texts files. Rewrite them when a pool changes. The generic ones (1200, 1202, 1206, 1214, 1216) name no goods. Pool name texts exist only for 1404001217 and 1404004893.
