# Lighting profiles and falling snow

How a session gets its light, day and night, and the Arctic's falling snow; and why a mod's own profile fails.

- Falling snow in the vanilla Arctic is not a weather event. It is a value in the lighting profile:
  `<Snow>0.4` in `data/config/engine/ambientsettings/local/dlc03_01.xml`.
- The map names its profile in the `.a7t`: `SessionSettings/GlobalAmbientName` (UTF-16). Light comes from the map file, not
  from the session's region.
- Profiles are matched by their `<Name>`. With snow: `DLC03_01` 0.4, `DLC03_02` 0.6, `DLC03_01_storm` 1.0. The profile brings its whole
  light, sky, water and nights along, not only the snow.
- Random rain is something else: `WeatherFeature` 140832 together with the Region's `AllowedWeather` (Old World: Rain). The
  Arctic region has none.
- Weather darkening = max(rain, snow) x `WeatherFogDensity`; with density 0 snow cannot darken the scene.

The Arctic's blowing ground snow is a post effect, not this value: [weather-and-post-effects.md](weather-and-post-effects.md).

## Only name vanilla profiles

A profile shipped by a mod under a new name (a copy of `Moderate_01_day_night` with Snow 0.4 and WeatherFogDensity 0) failed in
game: the session was dark and dull blue, worst with a tilted camera, had no morning / evening / night, and no snow. These
values cannot darken anything, so most likely the name was unknown and the game fell back to another light. The game loads
the profiles once at program start, before mods are loaded (the log's `dlc03_01_storm.xml` error appears once, before
"Load mods"). The loader has a second caller behind a flag the mod file scan sets; why that does not help is not known.

Let the build check that the named profile exists in the extracted `ambientsettings/local` or `global` folder.
Using `DLC03_01` in a session that is not the vanilla Arctic: not seen in game yet when written.
