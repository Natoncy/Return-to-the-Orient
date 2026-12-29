# From mp3 to a working Anno 1800 soundbank

Step by step: audio files → Wwise 2019.2 bank → mod assets, for voices in four languages and for background music. Works for any Anno 1800 mod.

The helper scripts are in the Return to the Orient repo under `.misc_data/tools/wwise_audio/`: `mp3towav.py`, `waapi.py`, `wwise_id.py`, `bnk_info.py`, `lipsync_detect.py`. The Wwise projects to copy are in `.misc_data/data/sound/wwise/`. How that mod uses them: [orient-audio.md](https://github.com/Natoncy/Return-to-the-Orient/blob/develop/.misc_data/docs/feedback-units-and-audio/orient-audio.md).

## Hard facts

- **Bank version must be 135 = Wwise 2019.2** (used: 2019.2.15). A newer Wwise writes banks the game cannot load.
- Audio languages: only `en_us`, `de_de`, `fr_fr`, `ru_ru`. A missing language probably means silence for those players (assumption). If you have no recording, import another language's file for it.
- **The free Wwise licence allows 200 media files, and every language counts:** at most 50 lines × 4 languages. Use one project per bank.
- Every bank, event, bus, state group and game parameter ID = **FNV-1 32-bit of the lowercase name**. `wwise_id.py <name>` predicts it before you build. Names must be unique against vanilla and other mods: prefix them with your nickname and mod.
- The game parameters `Menu_Volume_Master`, `Menu_Volume_VO`, `Menu_Volume_SFX`, `Menu_Volume_Music` are the game's option sliders. Keep the names exact.
- **The bank file name in the mod is the bank ID**, not its name.
- Check value for the ID hash: `Play_Background_Music` = 65769146.

## Steps

### 1. mp3 → wav

Wwise imports PCM wav only: 16-bit, 44.1 or 48 kHz, mono or stereo. Without ffmpeg, Blender's audio library does it:

```
blender -b --factory-startup --python mp3towav.py -- in.mp3 out.wav [in2 out2 ...]
```

(`aud.Sound.write()` failed; the script goes through `data()` + `wave`.) Use the same file name for every language.

### 2. Project

Copy an existing project, drop `.cache`, `Originals/*` and `GeneratedSoundBanks/*`, and delete the old sounds, events and bank. Never work in the original. The template (by another modder, see `HowToUse.txt` in each project) has:

- `\Actor-Mixer Hierarchy\Default Work Unit\Voice Mixxer`: no attenuation, volume RTPCs Master + VO.
- `…\SFX Mixxer`: 3D positioning, RTPCs Master + SFX.
- Conversion Vorbis q6, applied automatically when you generate. In a project of your own, set Vorbis yourself: a project default of PCM made 147 MB out of six tracks instead of 11 MB.
- The bank `.json` needs the project settings GenerateSoundBankJSON and GenerateMultipleBanks.

The manual route through the Wwise GUI is described in `HowToUse.txt`. The rest of this guide is scripted.

### 3. Start Wwise headless

```
WwiseConsole.exe waapi-server "<project>.wproj" --allow-migration
```

Run it in the background; it prints "Wwise Authoring API server started". Loading re-saves the project. WAAPI is then at `ws://127.0.0.1:8080/waapi` and `http://127.0.0.1:8090/waapi`. The GUI with WAAPI enabled should work the same (untested). Stop `WwiseConsole` when done.

You can drive it with `waapi.py` (plain HTTP, no packages) or with a Wwise MCP server.

### 4. Import

- **Music / SFX:** create a `RandomSequenceContainer`, import into it.
- **Voices** need languages: `ak.wwise.core.audio.import` with `importOperation: "useExisting"`, `default: {importLanguage: "en_us"}`, `imports: [{audioFile, objectPath: "...\\Voice Mixxer\\<Sound Voice>line_name"}]`. Call it once per language. en_us first creates the object, the others add sources. The MCP's import cannot do this (it creates SFX sounds, `IsVoice` false).

### 5. Music container settings (values verified)

| Property | Value |
|---|---|
| `RandomOrSequence` | 1 |
| `NormalOrShuffle` | 0 (= shuffle) |
| `RandomAvoidRepeatingCount` | 2 |
| `PlayMechanismStepOrContinuous` | 0 |
| `PlayMechanismLoop` | True |
| `PlayMechanismInfiniteOrNumberOfLoops` | 1 |
| `PlayMechanismSpecialTransitions` | True |
| `PlayMechanismSpecialTransitionsType` | **1 = Delay** (2 is sample accurate) |
| `PlayMechanismSpecialTransitionsValue` | 2.5 |
| `GlobalOrPerObject` | 1 |

On `SFX Mixxer`: `EnableAttenuation` False, `3DSpatialization` 0. For the music slider, rename the game parameter `Menu_Volume_SFX` to `Menu_Volume_Music`; the mixer's RTPC follows. RTPCs cannot be created through WAAPI in 2019.2.

### 6. Events

One `Play_<sound>` event per line, for example with `ak.wwise.core.object.create`, type Event, `children: [{type: "Action", "@ActionType": 1, "@Target": <sound id>}]`. Fade, delay and scope are properties of the **action** (`FadeTime`, `Delay`, `Scope`). A music Stop event needs `Scope` 1 = Global, otherwise the stop only applies to one object. In the bank a global Stop reads 0x0102.

### 7. Bank

Create the SoundBank, include the events with `ak.wwise.core.soundbank.setInclusions` (events, structures, media), save with `ak.wwise.core.project.save`, stop the server, then:

```
WwiseConsole.exe generate-soundbank <wproj> --bank <name> --platform Windows --language en_us --language de_de --language fr_fr --language ru_ru
```

### 8. Deploy

Copy `GeneratedSoundBanks/Windows/[<lang>/]<Bank>.bnk` and `.json` to `data/sound/generatedsoundbanks/windows/[<lang>/]<bankId>.*`. Banks without a language go directly into `windows/`. Check with `bnk_info.py <bnk>`: version 135, events, actions, container settings.

### 9. Assets

- **`SoundBank` asset** (`addNextSibling` 234859): `WwiseStandard/WwiseID` = bank ID. Voice banks add `<SoundBank><SoundBankLocalized>1</SoundBankLocalized></SoundBank>`.
- **Register it in every region** where it must play: `/Values/RequiredSoundBanks/SoundBanks` of `5000001,5000000,160001,114327`, and the Asia mod's `133700001` with `Condition="@133700001"`. All four vanilla regions have such a list at `/Values/RequiredSoundBanks` (checked in assets.xml). **A region added by a mod needs the bank in its own list.** Without it the sounds are silent there and nothing reports an error.
- **`Audio` asset per event:** `WwiseID` = event ID. Voices carry `DurationLanguageArray` (German, English, French, Russian; `DurationMinimum`/`Maximum`) in **milliseconds** = `DurationMin` × 1000 from each language's bank `.json` (`IncludedEvents[].Id/DurationMin`).
- **Voice line use:** `AudioText` (its GUID is also the subtitle text GUID in all `texts_*.xml`; `AudioAsset` → Audio GUID, `SpeechAudioType`, `Mood`) → `TextPool/AudioTextPool` → `<Subtitle>` in the PaMSy profile reactions.
- **Music use:** `ActionPlaySound` or Lua `game.playSound` with the Play and Stop Audio GUIDs. Mind multiplayer, see [wwise-buses-and-music.md](wwise-buses-and-music.md).

## Loudness and lip sync of voice lines

Both live on each **AudioFileSource** (one per language), not on the Sound.

- **`VolumeOffset`** = gain in dB per file. A good rule for a new bank: offset = your language offset + (median RMS of an existing good bank - this file's RMS), clamped to 0…7 dB.
- Do not put a volume on `Voice Mixxer`: projects copied from the template all share the same mixer ID (639631737).
- **Lip-sync markers:** `MarkerInputMode` 2 + `PluginInnerObjectList/List Name="Markers"`, PluginID 993, each with `Label` and `Time` in seconds. Use `Start` … `Stop` around each spoken segment and `End` at the last one. **Without them the portrait's lips do not move.** They end up as cue chunks in the bank media.
- WAAPI 2019.2 cannot set markers. Edit the `.wwu` directly while the server is stopped, with new uuid4 IDs.
- `lipsync_detect.py` (run in Blender's Python, needs numpy) finds the segments: frame energy, gap 0.22 s, threshold 30 dB below the 95th-percentile frame, minimum segment 0.12 s. It matched a hand-made pattern on 114 of 127 lines, median timing error 12 ms.

## Wwise MCP on 2019.2

- It only connects to a running WAAPI server ("Could not connect" otherwise). First plan step: `connect_to_wwise()`.
- `execute_plan` takes Python-call strings. Wwise paths need `\\` inside them (`\\\\` in the JSON). **A failed plan is not rolled back**: earlier steps stay.
- Works: `connect_to_wwise`, `resolve_all_path_relationships_in`, `list_all_event_names`, `get_objects_info` (paths only), `get_property_and_reference_names`, `create_objects`, `import_audio_files` (SFX only), `create_events` (returns the action GUIDs), `set_object_property` (path or GUID), `rename_objects`, `delete_object`,
  `include_in_soundbank(event paths, bank path, ['events','structures','media'])`, `generate_soundbanks([bank], ['Windows'], languages)`.
- Fails (needs Wwise 2021/2022+): `get_project_info`, `run_waql`. `ak.wwise.core.object.set` does not exist in 2019.2, so `set_object`, `set_rtpc_curve` and the playlist, music-transition and effect helpers cannot work. There is no save; call `ak.wwise.core.project.save` yourself.
- `ak.wwise.waapi.getFunctions` lists the 97 available calls, `ak.wwise.core.object.getPropertyInfo` gives enum values.
- Git Bash heredocs can collapse `\\` to `\`. Write helper scripts with an editor.
