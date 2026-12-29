# Ambient resident voices (murmurs)

Where the random voice lines of streets, residences and factories come from, and how to silence or replace them. True for any Anno 1800 mod.

- Random street and residence lines are **not** PaMSy. PaMSy profiles are portrait and click speech, see [resident-voice-lines.md](resident-voice-lines.md).
- They come from `AmbientMoodProvider/HappinessDependentMurmur/<mood>/Murmur` on the building. Factories, farms and harbours also have Productivity- and AttractivityDependentMurmur.
- `Murmur` values are the `MurmurType` dataset in `datasets.xml` (122 names, Ids up to 144).
- One global asset maps name → sound: `SessionSoundConfig` 9899004, `Values/SessionSoundConfig/MurmurTypeMapping/<Name>/MurmurEvent`. Changing a vanilla entry there changes the vanilla regions too.
- Each MurmurEvent is a single Wwise event holding a random container of many lines: Africa_ShepherdHappy → 279105 `wwe_voc_mur_shepherd_happy`, Unhappy → 279106, Elder 279099/279100, Scholar 279103/279104. **Individual lines cannot be removed in XML.**
- Names that no vanilla asset uses and that are not in the mapping, so a mod event could claim them: `DLC12_Stadium_Idle`, `Monument`, `MonumentFast`, `MonumentSlow`, `PoliceSuppression`, `ResidenceUnsatisfied`, `ThirdPartyEdvardBurning`. Untested whether the exe triggers any of them itself.
- Custom murmurs need your own soundbank: [wwise-soundbanks.md](wwise-soundbanks.md).

## Murmurs are voices only

Their Audio assets carry per-language durations. Other ambient noise comes from the same provider's `AmbientMood` (template default `ResidenceTier1`) and `DynamicEnvironmentType` (vanilla Enbesa shepherds and elders: `ResidenceT1`, scholars: `ResidenceScholars`). Without murmurs those noises stay. New Horizon's Asia residences do exactly that
(empty `<AmbientMoodProvider />`); its "Sound New" component only covers PaMSy/portrait speech.

## Silencing

**Write `<Murmur>None</Murmur>`. Do not delete the element.**

- The `FarmBuilding` template defaults to `Farm` (Old World voices), and `BaseAssetGUID` clones of Kontors inherit `Harbor`. A deleted element falls back to those.
- `None` (Id 0) is the engine default in `properties.xml`.
- Typical symptom: a building cloned from Enbesa talks about lions or lungfish in another region.

## Return to the Orient

Convention: farms, factories, warehouses, Kontors and piers of the Orient use `None`, because the copied `Africa_*` lines do not fit. Enbesa's own buildings keep theirs. When this was written these still had a voice type:
scholar residences (`ScholarHappy/Unhappy`), airship platform, the finished Grand Mosque (`MonumentEvent`), pearl diver (`Harbor`), Agar Orchard (`Farm`) and one creative field (`Africa_Farms`, in `buildings/ornaments/assets_orient_creative_fields.xml`).
