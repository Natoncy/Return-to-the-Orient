# Own voice lines for a population tier

How vanilla wires resident voice lines and how to give a tier its own, with or without audio. Read from vanilla data; the
text-only variant has not been tested in game.

- The resident profile points through `ParticipantMessageObject/ParticipantMessages` to a "PaMSy" message archetype
  (CharacterNotification): Workers 156, Jornaleros 188. The base archetype 174 holds the condition of each reaction, by
  reaction index (happiness, incident, infolayer icon, cooldown).
- A reaction's `NotificationSubtitle` names a TextPool or AudioText GUID, or a `SubtitleGroup` hash of the vanilla AudioText
  groups. Nothing else refers to the AudioTexts.
- `AudioText/Mood` is Negative or Positve (vanilla's spelling) or absent.

The random street and residence murmurs are a different system: [ambient-voices.md](ambient-voices.md).

## Recipe

1. Copy archetype 156 (or 188) per tier and point the profile's ParticipantMessages to the copy.
2. Make one AudioText per line, one TextPool per reaction, and point every reaction to its pool. Vanilla anchors: AudioText
   224035, TextPool 204954.
3. Replace the notification headers ("The Worker greets you.") with the tier's own.
4. `BuildingBuilt` reactions name a building through `RequiredContextAsset`: point them to the tier's own buildings.
5. Drop `ProgressLevelLevelUp` if no tier is reached by upgrading.
6. Make the build fail when a category has no lines or when a reaction still holds a vanilla line; otherwise the residents
   speak as Workers there.

- Vanilla has 117 AudioTexts without an AudioAsset, so text-only lines are valid data. Whether the subtitle shows without
  audio is untested.
- For real voices, add an Audio asset per line and a SoundBank, as Return to the Orient does for its residents: [wwise-soundbanks.md](wwise-soundbanks.md).
- Several tiers can share one archetype until they have lines of their own.
- Group the AudioTexts and TextPools of a tier into one file each to keep the number of included files low.
