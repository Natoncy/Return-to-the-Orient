# Feedback units and audio

People, animals and carts that bring buildings and streets to life (`.fc` files, units, 1404 conversions), plus voices, soundbanks and music.

Tags: **[general]** = true for any Anno 1800 mod, **[orient]** = this mod's GUIDs, buildings, scripts and decisions, **[mixed]** = both.

## Read this first

1. **`ValidSequenceIDs` in a `.fc` must list state 1 on production buildings**, or all people vanish after about 30 seconds. → [fc-file-format.md](../anno-modding/figures-and-feedback/fc-file-format.md)
2. **Every unit `.cfg` needs an `.ifo` next to it**, or it never appears as a building unit. → [converting-1404-units.md](../anno-modding/figures-and-feedback/converting-1404-units.md)
3. **`.fc` files contain binary blocks.** Edit them byte-safe, write CRLF, and validate with AnnoFCConverter. → [fc-file-format.md](../anno-modding/figures-and-feedback/fc-file-format.md)
4. **Name dummies `<group>_0, _1, _2 …` without gaps**, or the units stand inside each other. → [fc-file-format.md](../anno-modding/figures-and-feedback/fc-file-format.md)
5. **Do not invent sequence IDs.** Custom clips on new IDs (6100+) never showed; use vanilla IDs. → [converting-1404-units.md](../anno-modding/figures-and-feedback/converting-1404-units.md)
6. **No `.fc` for the Orient police, fire station and hospital.** Their people are baked into the `.cfg`. → [orient-emergency-services.md](orient-emergency-services.md)
7. **Register every new soundbank in the Orient region's hand-written list too**, or it is silent there. Build banks only with Wwise 2019.2. → [orient-audio.md](orient-audio.md), [wwise-soundbanks.md](../anno-modding/effects-and-audio/wwise-soundbanks.md)
8. **Silence voices with `<Murmur>None</Murmur>`**, never by deleting the element. → [ambient-voices.md](../anno-modding/effects-and-audio/ambient-voices.md)
9. **No SessionEnter/SessionLeave triggers for music**: they desync multiplayer. → [wwise-buses-and-music.md](../anno-modding/effects-and-audio/wwise-buses-and-music.md)

## Files

| File | Tag | Read it when you … |
|---|---|---|
| [fc-file-format.md](../anno-modding/figures-and-feedback/fc-file-format.md) | [general] | edit or generate a `.fc`, mirror or empty one, or find out why nobody shows up |
| [placing-people.md](../anno-modding/figures-and-feedback/placing-people.md) | [general] | need spots and loops for a building without people |
| [people-in-cfg.md](../anno-modding/figures-and-feedback/people-in-cfg.md) | [general] | build people, held tools or particles directly into a `.cfg` |
| [vanilla-units-and-street-traffic.md](../anno-modding/figures-and-feedback/vanilla-units-and-street-traffic.md) | [general] | look up vanilla units and sequence IDs, swap a region's people, or change street traffic |
| [converting-1404-units.md](../anno-modding/figures-and-feedback/converting-1404-units.md) | [general] | bring Anno 1404 people, clips or feedback spots into Anno 1800 |
| [animals-and-carts.md](../anno-modding/figures-and-feedback/animals-and-carts.md) | [general] | swap the animal in front of a cart |
| [ambient-voices.md](../anno-modding/effects-and-audio/ambient-voices.md) | [mixed] | silence or replace random resident voices |
| [wwise-soundbanks.md](../anno-modding/effects-and-audio/wwise-soundbanks.md) | [general] | build a soundbank for voices, sounds or music |
| [wwise-buses-and-music.md](../anno-modding/effects-and-audio/wwise-buses-and-music.md) | [general] | deal with music volume, ducking, or music for one region |
| [orient-units.md](orient-units.md) | [orient] | need an Orient unit GUID, its sequences, its 1404 body, or a traffic class |
| [orient-building-people.md](orient-building-people.md) | [orient] | change people on an Orient building |
| [orient-emergency-services.md](orient-emergency-services.md) | [orient] | touch police, fire station or hospital |
| [orient-camels-and-carts.md](orient-camels-and-carts.md) | [orient] | touch the transporter cart or the residence wagons |
| [orient-jugglers-camp-fire.md](orient-jugglers-camp-fire.md) | [orient] | touch the fire breather's flames |
| [orient-audio.md](orient-audio.md) | [orient] | add or change this mod's voices or music |
