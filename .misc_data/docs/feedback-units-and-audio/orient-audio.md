# Orient audio: banks, voices and music

Which soundbanks Return to the Orient ships, where their sources are, and how its music works. How to build a bank: [wwise-soundbanks.md](../anno-modding/effects-and-audio/wwise-soundbanks.md).

## Banks

Asset XML: `data/config/export/main/asset/assets_includes/audio/`. Banks: `data/sound/generatedsoundbanks/windows/`. Projects: `.misc_data/data/sound/wwise/`.

| Bank | ID | SoundBank asset | Content | Project |
|---|---|---|---|---|
| `Natoncy_Orient_Nomad` | 1318901147 | 1404000384 | 39 lines × 4 languages | `Anno1800_wwise_Project_1nomads` |
| `Natoncy_Orient_Envoy` | 291168151 | 1404000463 | 49 lines × 4 | `…_2envoys` |
| `Natoncy_Orient_Ships` | 802060587 | 1404005225 | 25 ship barks × 4 | `…_3ships` |
| `Natoncy_Orient_Intro_Voice` | 1190886831 | 1404009600 | 4 intro lines × 4 | `…_4intro` |
| `BackgroundMusic` | 626769978 | 1404000853 | 11 music tracks, no language | not in the repo |

- **Every new bank must also go into the Orient's own list**, `RequiredSoundBanks` in `assets_includes/assets_region.xml`. That list is written by hand. The ship barks were silent in the Orient because this was missed.
- The envoy project is at 49 of the 50 lines the free licence allows. New envoy lines need a new project.
- `.misc_data/data/sound/rename_soundbanks.bat` copies the generated banks to their ID names, but its hard-coded paths are out of date. Copy by hand or fix the paths first.
- Building a bank was tested end to end and its structure matched the shipped banks; the ships and intro banks were untested in game when noted.

## Voice conventions

- `VolumeOffset` per language on nomad and envoy lines: en +2, de +7, fr +2, ru +2 dB. The intro bank adds the RMS correction from the general guide.
- Lip-sync markers on all portrait lines.
- **Ship barks:** `Play_trade_ship_<id>` / `Play_war_ship_<id>`. There are no Russian recordings, so convention: the English lines are imported as `ru_ru` too (Russian durations = English). Subtitles: AudioText 1404005181-192 (trade) and 1404005208-220 (war) in all 13 text files.
  The recordings have no transcripts, so the subtitles were translated from the German line names and may not match the English recording word for word.
- **Intro:** 4 Al Zahir lines, `Play_alzahir_intro_<id>`.

## Music

### The bank

- Decoded from the `.bnk`: Random Container `Background Music` (247208028) under `SFX Mixxer`, 11 tracks in memory (32 MB, not streamed), random + shuffle, avoid last 2, continuous, infinite, transition Delay 2.5 s, global scope. Mixer RTPCs Master + Music, no attenuation.
- Events: `Play_Background_Music` 65769146 (delay 0.5 s, fade-in 3 s; Audio 1404000854) and `Stop_Background_Music` 467769552 (scope global, fade-out 1 s; Audio 1404000857).
- The Wwise project is not in the repo, but `.misc_data/data/sound/soundfiles/music/` holds 10 source tracks as mp3 and wav (the bank has 11).

### Playback on `develop`

- `data/script/music/music.lua` hooks `event.OnSessionEnter` and `event.OnLeaveUIState` (63) once per player: in session 1404000000, with unlock 1404000859 present, it plays; anywhere else it stops. It is based on the AddCustomMusic template.
- The script is started after every load through `triggers/assets_music_triggers.xml`, which adds it to the shared mod `shared_EventOnGameLoaded_Serp` (trigger 1500004636). That shared mod is a dependency.
- The first play and the unlock 1404000859 come from `triggers/assets_enter_session.xml` and `triggers/assets_cutscene_end.xml`.
- Vanilla music is silenced through `STRegionConfig/Mod3/State` = 1404000856 in `assets_region.xml`. That GUID deliberately is not a state. Do not delete the entry.
- 1404005236 unregisters the old triggers 1404000855, 856, 858 and 860 in old saves. The files in `data/script/music/DEPR/` are retired.
- Known flaw: the mixer outputs to Master Audio Bus, so the music does not duck under voice lines or monument jingles. The mod's voice lines duck nothing either.

### Alternative on branch `mp_music_fix` (untested)

- Wwise states instead of Lua: state `Natoncy_Orient` 2856010307 in `ST_region` (asset 1404005235), and in the bank `Orient_Music_Screen` 562288010 (switch on `ST_screen`: in_game, in_pause, in_camera_sequence, in_questbook) > `Orient_Music_Region` 756607026 (switch on `ST_region`) > the container above. Play is posted once per loaded game.
- `.misc_data/tools/wwise_audio/music_state_patch.py` on that branch splices the switch containers into the shipped bank, because the project cannot be regenerated. It must run on the original bank.
- A further step was only designed, not committed: output bus → `MUSIC_ingame`, the three slider curves flattened, container volume -7 → +1 dB. With it the music would duck like vanilla music. See [wwise-buses-and-music.md](../anno-modding/effects-and-audio/wwise-buses-and-music.md).
- A test for overriding the vanilla Init bank (VO → MUSIC_ingame -96 instead of -4) was prepared as a separate submod. Its result is unknown, and it is not in the repo. Such a submod must not ship in a release.
