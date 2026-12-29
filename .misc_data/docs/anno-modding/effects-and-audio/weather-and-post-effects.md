# Weather and post effects in the engine

Wind-driven particles, the Arctic snowdrift effect, the Enbesa heat mirage and the `SessionFilter` order. The Orient's own dust is in [orient-sand-dust.md](https://github.com/Natoncy/Return-to-the-Orient/blob/develop/.misc_data/docs/islands-and-maps/orient-sand-dust.md).

Exe addresses are from the game build analysed in December 2026.

## Particles moved by the ship wind

Works in game. Particles that stand still in the `.rdp` can be moved by the wind that turns the mast flags: `WindImpact` in the `.cfg` drives them in `particle.fx`:

```
offset = t^2 * lifeSeconds * 0.2 * strength * cWindDirection * WindImpact
```

t = relative age, world space, no clamp in the exe. In the shader the factor is 0.0002 per ms; the per-frame value is `FrameTime * TimeScale * WindImpact * min(strength, 2)`. |direction x strength| is assumed to be 1.3 (1.1-1.45).

- Release several puffs from one spot one after another and the wind pulls them into a streak, in any direction, also on rotated islands. Because of the t^2, hide the first third of a puff's life.
- Colours in the `.rdp` are multiplied in **linear** space.
- Particles are not hidden under buildings (see [vegetation-and-props.md](../islands-and-terrain/vegetation-and-props.md)). To hide them, place them as game objects and switch their visibility with triggers. Setting the same visibility again does nothing (0x140C13F10 compares the flags first).
- Repeating check: `ConditionTimer` with `SubConditionCompletionOrder MutuallyExclusive`, two SubTriggers (`ConditionObjectPosition` and the negated one) with their own TriggerActions, main action `ActionResetTrigger`.

## Arctic ground wind (`cSnowDrift`)

Tried for the Orient (region Mod3). **The switch works there, but the dust is invisible on bright sand**, so it was removed.

- Shader `posteffect_snowdrift.fx`, run from `config/engine/posteffects/post/default.pfx` with `if (cSnowDrift)`. Colour, speed and strength are `#define`s. It shows only on flat ground, up to 1 unit above terrain, terrain height > 0.
- The engine switches it by the session's RegionID (0x1468C6420 on, 0x1468C6A00 off): Arctic (3) -> mask 0x80, Africa (4) -> 0x4000 = mirage, anything else, including Mod3 -> nothing. A session mod whose region is Arctic gets it from the engine.
- Lua `game.setPostEffectEnabled(enabled, index)` (0x1415F9110) ORs `1 << index` into the same global mask (engine+0x28+0x4688, view -1), through render queue 1. Snowdrift is index 7. A second setter (0x141C6B620) overwrites the whole mask (one caller seen: 0x144225313).
- v1, hooked on `shared_EventOnGameLoaded` (1500004636) + `OnSessionEnter`: nothing visible. A log proved `OnSessionEnter` fired, so either the hook never ran or the call did not last.
- v2, a trigger every 2 s calling the script: mask bit 7 was set in the active view (0x4a0) and the wind normal, but still no dust to see. Screenshots 5 s apart: small streaks change only green +12 / blue +15 / red +1. **Cause:** the shader blends 5-10 % towards white, and sunlit sand is already R 249 G 226 B 162.
- Stronger wind does not help (simulated): wind 17 instead of 1.2 lifts the streaks from +6 to +14 levels and makes them 4x as fast.
- **A mod cannot recolour it.** The engine reads every `.pfx` and post-effect `.fx` at start, even unused ones, before "Load mods" appears in `mod-loader.log`. Own `default.pfx`, `snowdrift.pfx` or `.fx` files come too late.
- Lua `print` does not reach the game log. `io.open("logs/...")` works (working directory = game folder).
- Lua code can be tested outside the game against mocks with any Lua 5.3 DLL through Python `ctypes`.

## Heat mirage (`ActionSetWeather` Change/SetMirageEffect)

Tried for the Orient and dropped by decision. Findings:

- `CActionSetWeather::OnExecute` (0x14153E2C0) resolves **one** session from the SessionFilter, takes its weather manager (`[session+0x4A8]`), sets byte `+0xA5` and render feature bit 0x4000 for that session's view (setter 0x14028FBF0). So the flag is per session.
- The only other caller of the setter is the cheat `ts.Weather.ToggleMirageEffect()`, so the effect is probably not re-applied after loading a save.
- Shader `posteffect_mirage.fx`: strength = (1 - |camDir.y|)^2, needs mask >= 0.2, only over land (terrain height >= 0), within 3 units above ground, from 20 units distance (full at 90). Invisible from top-down views; warp factor 0.005 = subtle shimmer. Check it with a flat camera.
- Vanilla uses it only in the Heatwave quest (text 53806, scenario session 655).
- The game does not ship `mirage.pfx` although `default.pfx` calls it, which may be why the triggers showed nothing.

## SessionFilter order

Resolver 0x140A5F490 picks the session in this order:

1. the parent condition's session
2. `AllowProcessingSession`: the session current while the trigger is processed, if any
3. the quest area
4. the first entry of `Sessions`

With `AllowProcessingSession 1` the `Sessions` list is only a fallback. **For a global Trigger that must hit a specific session, list only `<Sessions>`.** A mirage trigger that copied vanilla's `AllowProcessingSession 1` + Sessions showed nothing in the Orient, probably because it hit another session (not proven).
