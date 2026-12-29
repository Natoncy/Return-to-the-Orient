# Camera sequences, movies and world map camera

How sessions play a fly-over or a movie, and how the world map camera is limited. The Orient's own intro and the shared world map mod are in [orient-intro-and-world-map.md](https://github.com/Natoncy/Return-to-the-Orient/blob/develop/.misc_data/docs/islands-and-maps/orient-intro-and-world-map.md).

## Camera sequences in a session

A fly-over such as New Horizon's on first entering Asia has three parts:

1. **Path data in the session's map template** (`.a7t` gamedata, `//CameraSequenceManager`), not in assets. Vanilla maps have an empty `<CameraSequenceManager />`. New Horizon patches it with a `gamedata_patch.xml` next to the map.
2. An asset of template `CameraSequence` with `CameraSequenceID` (optional `VideoSubtitle` voice lines).
3. A trigger: `ConditionActiveSession` -> `ActionPlayCameraSequence`, with a SubTrigger "not `ConditionIsCreativeMode`". A second trigger on `ConditionEvent` `CameraSequenceEnd` + `ContextAsset` restores weather and fog through Lua and sets the camera to a marker with `ActionSetCamera`.
   Start Lua in New Horizon: `ts.HideUndiscoverVisuals(true)`, `ts.Weather.ForcePreset`, `session.daytime`.

- A sequence has SequenceID, Length, `CamerasAtTime` (pairs of tick and camera id), `Cam` blocks with 7 keyframe channels (X, height, Z, field of view in radians, then three angles whose order was not verified) and `SequenceAction` (TimeTick + ScriptPath `.lua`). Ticks look like 30 per second.
- Baking: apply the patch to the decoded gamedata with xmltest, `FileDBReader compress -c 3`, `RdaConsole pack -v 2`. This makes the `.a7t` uncompressed and FileDB V3. **Afterwards check the sea-area grid**, see [map-templates.md](map-templates.md).
- Not verified for camera sequences: whether a save that already has the session picks up a changed template. For islands and playable area it does not, see [map-templates.md](map-templates.md).
- Scripted sound: `startSequenceByAsset` left the AudioScenes silent, while `session.startSequence(<id>)` with `system.start` / `system.waitForGameTimeDelta` works for scripted audio.

## Movies

- A `Video` asset is played with `ActionPlayMovie`. Its end raises `ConditionEvent` `MovieFinished` with the asset as `ContextAsset`. If the movie is skipped for some players (creative mode, multiplayer), the event never fires for them, so they need their own trigger for the follow-up actions.
- **Size:** vanilla story movies are Bink 2 **1920x1200**, 30 fps (only tiny clips are 1080). The game crops the frame to 16:9. A 1920x1080 file shows a black strip of about 60 px at the bottom. Encode at 1920x1200 with 60 px black above and below.
- **Test** from the console: `ts.FullscreenMovieQueueManager.SetEnqueueMovieGUID(<guid>)`. It uses the same queue as `ActionPlayMovie`.
- **Subtitles and voice:** `VideoSubtitle/AudioScenes` items with `PortraitType/Right/{Portrait, Audio}`. **`Audio` is an AudioText GUID** (subtitle text + `AudioAsset`, `SpeechAudioType Movie`, as in vanilla movie 300000). `Timing TimeCode` + `Time` in ms; items without `Timing` follow the previous line; `Timing Pause` items also exist.
- **Portrait placement:** the portrait camera looks along +z, so +x = screen right and -y = down. Move a portrait by shifting its MODEL transforms and the cfg/ifo bounds.
- Lip sync comes from Wwise markers.

## World map camera limits

WorldMapConfig **500475**, `Camera`. The coordinates are the dummy x/z in `data/graphics/ui/3d_objects/world_map/world_map_01.fc` (read the vanilla file with `AnnoFCConverter -r file.fc -o out.cf7`):

- `CenterX`/`StartX` = fc x, **lower = further east** (right on screen)
- `CenterY`/`StartY` = fc z, **lower = further north**
- Pan limit = `CloseMaxPanDistance` / `FarMaxPanDistance` from the center (zoomed in / out). Whether it is a circle or a box is unknown.
- **Center and pan distance move all four edges together.** To move one edge, shift the center by half the change and shrink the pan distance by the other half.
- Vanilla start 8.8 / 4.7 lies between the Old World and the New World.

Marker positions of the sessions, in the same coordinates: [world-map-markers-and-routes.md](world-map-markers-and-routes.md).

Edges for the zoomed-in camera:

| | Center | Pan close / far | East | West | North | South |
|---|---|---|---|---|---|---|
| Vanilla | 6.3 / 2.2 | 14 / 7.5 | -7.7 | 20.3 | -11.8 | 16.2 |
| New Horizon | 4.3 / 0.2 | 20 / 20 | -15.7 | 24.3 | -19.8 | 20.2 |
| Shared world map mod | -5.5 / -1.5 | 17.5 / 15.5 | -23 | 12 | -19 | 16 |
