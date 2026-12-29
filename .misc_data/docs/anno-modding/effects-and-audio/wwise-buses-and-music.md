# Vanilla Wwise buses, ducking and region music

How Anno 1800 lowers music under voice lines, how a mod bank can join that system, and how to play music for one region or session, at the right loudness and without breaking multiplayer. Building the bank itself: [wwise-soundbanks.md](wwise-soundbanks.md). General facts; the Orient's own state is in [orient-audio.md](https://github.com/Natoncy/Return-to-the-Orient/blob/develop/.misc_data/docs/feedback-units-and-audio/orient-audio.md).

## Where the information is

Everything below was decoded from the vanilla Init bank `<extracted>/data/sound/generatedsoundbanks/windows/1355168291.bnk` (`<extracted>` = extracted vanilla data; ID = FNV-1 of "init"). The `.txt` next to it names every bus, state, game parameter and effect; some buses carry author notes like "duck music".

## Bus chain (static volume)

```
Master Audio Bus 3803692087   (meter, -1 dB limiter)
  Muted_When_Minimized        (RTPC Menu_Volume_Master)
    PREMASTER                 +10 dB
      INGAME                  +4 dB (EQ)
        MUSIC 3991942870      -8 dB (compressor, RTPC Menu_Volume_Music, states in_pause / in_bink_mus_off / in_credits ...)
          MUSIC_ingame 2186578306   -14 dB (EQ, RTPCs Camera_Height, gp_ui_notif_ani_volume, gp_festival_music_volume; state in_newspaper)
        VO_3d > VO_commands, VO_murmur
      VO 1534528548           -10 dB (Dialog_Leveler, meter, Menu_Volume_VO)
        InternalVoice
```

In sum -8 dB for in-game music (BusVolume property 0x05 in the bank).

A mod sound on "Master Audio Bus" bypasses the vanilla sliders. That is why the Wwise template has its own `Menu_Volume_*` RTPCs (-200 dB at 0, 0 dB at 100). It also does not mute when the game is minimised; vanilla has Muted_When_Minimized for that. Vanilla in-game music is one Music Switch Container on MUSIC_ingame (bank `BNK_MUS_main` 2558193660).

## Ducking = auto-duck lists on buses, no engine code

| Bus that plays | Ducks |
|---|---|
| `VO` | `INGAME` -3, `MUSIC_ingame` -4 (1 s out / 1 s in), `BINK` -5, `bld_heavy_industry` -8, `VO_murmur` -96 |
| `VO_commands` | Vehicles, Combat, `VO_murmur`; **not music** |
| `MUSIC_incident` | `MUSIC_ingame` -90 |
| `MUSIC_ingame_overlay` (world map, expeditions) | `MUSIC_ingame`, `MUSIC_meta`, `MUSIC_incident` -90 |
| `pavilion_music_2d` | `MUSIC_ingame` -96 |
| `UI_place_kontor` | `MUSIC` -96 |

- Music therefore drops 7 dB under a character line. Only the one mixer of `BNK_VO_main` on `VO` + `InternalVoice` triggers it. Unit and ship barks are on `VO_commands`.
- The meter → `gp_voice_vol` only drives the BINK bus. Maximum duck -96 dB, no instance limits on the music buses.
- Binary entry of a duck list, 18 bytes: bus u32, volume f32, fade out i32, fade in i32, curve u8, target property u8.

## Joining the system from a mod bank

- A node's OverrideBusId only has to **name a bus of the loaded Init bank**. To be ducked, set your music mixer's output bus to `MUSIC_ingame` 2186578306. No vanilla bank needs a patch for that.
- Then flatten the mixer's own Master and Music slider curves, or the sliders count twice, and compensate the chain's static volume (+8 dB; compressor, EQ and Camera_Height not included, tune by ear).
- To make your voice lines duck the music, output them to `VO`. On Master Audio Bus they duck nothing.
- Changing a rule itself (depth, new target) needs a patched Init bank. Whether a mod can override a vanilla bank at all is untested.
- This rerouting was worked out from the banks and is untested in game.

## Loudness of music tracks

- Convert all tracks to WAV at one loudness. Vanilla standard Europe music files measure -11.6 to -22.1 LUFS, median -16.6.
- With the -8 dB of the bus chain, **-24.5 LUFS on the Master Audio Bus equals vanilla music in game**. Return to the Orient's music files measure about -21. The final level was not confirmed in game.
- Streaming (`.wem` files next to the bank, as vanilla's music bank does) saves memory, but matters only with many tracks.

## Playing music for one region

1. **Silence the vanilla music:** `MetaSoundConfig` 9899005 → `STRegionConfig/<Region>/State` selects the Wwise state of group `ST_region` (203339, Wwise ID 3349761223). Pointing it at a GUID that is not a state leaves the region silent.
2. **Start and stop your own.** Do not use `ConditionEvent` SessionEnter / SessionLeave triggers for this: they fire only on the PC of the player who switched the session, trigger state is synced game state, and the result is a multiplayer desync. Two local ways exist:
   - **Lua hooks** (`event.OnSessionEnter`, `event.OnLeaveUIState` with id 63 = game left) that call `game.playSound` with the Play or Stop Audio GUID. A complete example is the [AddCustomMusic](https://github.com/anno-mods/AddCustomMusic) template.
   - **Wwise states.** The engine sets `ST_region` and `ST_screen` (203372: in game, world map, pause …) locally on each PC. Groups and states with the same names in your project get the same IDs, so a switch container can follow them. Post Play once and Wwise does the rest.

### Several sets of music in one bank

- Per set one random container (shuffle, continuous, loop forever) with a Play and a Stop event; all in one bank. Assets: one `SoundBank` (anchor 234859) and `Audio` assets for the events (anchor 224035).
- Make the Lua update script stateless: stop everything first, then play what fits (`session.getSessionGUID()`, `ts.Unlock.GetIsUnlocked(flag)`, `game.playSound(audioGuid)`). Then it can run from any number of hooks or triggers and never plays twice. Example of a second set: a flag switches between normal and event music, with one trigger per flag state, each re-armed by the opposite state.
- Wrap event handlers in `pcall`: an error inside one crashes the game without a message.
- When the player leaves for the main menu no trigger runs. Only the hook `event.OnLeaveUIState` (UI state 63) can stop the music there.

## Silencing the vanilla music in a session on a vanilla region

With a modded Region enum, the region's state row (`STRegionConfig`) can be left out or pointed elsewhere (above). A session on a vanilla region cannot do that. Alternative, built and checked offline, not confirmed in game:

- Set the audio state group ST_region (203339) to a value without music with `ActionSetAudioState`: Asia (203338) while the player is in the session. Music in the decision tree of `BNK_MUS_main` resolves to nothing for an unused region (Asia, New_Holland). Incident and military music still play.
- Set it back to the region's own value (Europe for the Old World) on entering the other sessions of that region (`ConditionActiveRegion`, ActiveRegion = region GUID).
- **Race:** restore immediately, silence with a delay (0.5 s after entering, and only if the player is still there). Every session mod must follow this pattern so that several can coexist.
- The version these notes come from used `SessionEnter` / `SessionLeave` / `ProfileLoaded` triggers for all of this. Those desync multiplayer games (see [multiplayer-safe-triggers.md](../unlocks-and-balance/multiplayer-safe-triggers.md)), so use them in single player only, or a synced condition or Lua hook instead.
- Open: whether the game sets ST_region again on its own, and whether `SessionEnter` fires when a savegame is loaded.
