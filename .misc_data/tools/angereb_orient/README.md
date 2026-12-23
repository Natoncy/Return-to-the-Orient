# Karim's fortress island (Orient copy of Angereb)

Vanilla Angereb (`colony02_storyisland_02`, Prince Caleb's fortress in Enbesa) sits in the east corner of the Orient
session as the harbour of **Karim**, the Anno 1404 caravanserai keeper. The Enbesa island keeps its vanilla look: the
Orient copy places its own assets.

## Rebuild

```
python build.py "<mod root>" <dir with vanilla assets as <guid>.xml> [--notex]   # maps, cfg copies, assets, out/*.json
node bbox.js "<mod root>" out/bbox_list.json out/bbox.json                     # footprint boxes of old + new models
python fit.py <vanilla objects.json>                                            # out/fit.json: model, turn, scale, centre per object
python patch_island.py <vanilla gamedata.xml> <work>/gamedata.xml               # GUID swaps, deletions, owner
powershell -File pack.ps1 -Work <work> -ModRoot "<mod root>"                    # compress, pack, install
python gen_trader.py "<mod root>" <vanilla 120283.xml>                          # profile, kontor, towers, texts
```

- `build.py` needs `out/used_variations.json` (guid -> placed variation indices, from `objects.py`), Pillow + numpy and
  `C:\tools\texconv.exe`. `ONLY=<regex>` rebuilds single maps, `--notex` skips them.
- The vanilla gamedata.xml comes from the vanilla `.a7m` (copy as `.rda`, RdaConsole extract, FileDBReader decompress
  with `Island_Gamedata_V2.xml`); `<work>` also needs its `rd3d.data`.
- `objects.py <gamedata.xml> <objects.json>` + `node island.js <mod root> <objects.json> <guidmap.json> <out.png> [json]`
  render the whole island from the placed objects (az 135 = in-game north up for Rotation90 0). `preview_before_after.png`
  was made that way (left vanilla, right Orient). Software render: no normal maps, missing textures show white.

## What changes

| vanilla | Orient |
|---|---|
| fortress kit (walls, towers, platforms, stone houses, doors), temple kit, main castle, palace | same meshes, maps recoloured from grey-brown stone to cream sandstone (`maps/ang_*`); cool paint (blue friezes) turned to terracotta / ochre |
| Enbesa huts (120297) / houses (123307) | the mod's nomad and envoy houses, as **rigid copies** (see below) |
| Enbesa production huts, farm, warehouse, Kahina tower, tents | carpet / confectioner / kaftan / mosaic / perfumery / roast-house workshops, spice farm, oriental market building, IAAM harbour tower, the mod's tents |
| Kahina tents, hanging cloth, market umbrellas | same meshes, blue / teal dyes replaced by warm ones (**no teal**) |
| quay system 2 | Kahina's Orient copy 1404008913 |
| ships at anchor | Dhows (small boats at 0.4); no warships |
| cast-iron lamps | the Enbesa wooden lamps used on the rest of the island |
| kontor | `angereb_kontor.cfg`: fortress kontor cfg/ifo (loading pier dummies, props, flags) with the 1404 caravanserai as the building |
| quest lighthouse | reskinned copy, owner Mod13 |
| harbour depots, hut parts of the fortress houses, market huts, well | Enbesa paint → sandstone / cream (`ang_depot`, `ang_hut`, `ang_market_hut`, `ang_clay_hut`); the depot's near-black thatch → palm brown, its zigzag band tone on tone |
| strolling / talking / working people | copies of the `colony02_fb_*` feedback whose `.fc` name the Orient inhabitants 1404002040-055 |
| palace ruins, debris, secret-passage rocks, nursery, hidden quest props, Enbesa quest crowds, Enbesa murmur + music spots | removed |
| cannon props, cannon / gun towers, soldiers and their patrols, the harbour master's cannons | removed (user, 2026-12-22: no cannons or military equipment) |
| 75 police guards on walls and squares, police patrols | nomad and envoy men in turn (1404002047 / 1404002052, the only Orient inhabitants with the guards' standing sequence 4000); patrol copy 1404008219 |

Still vanilla: harbour sheds, cranes, animals, props, terrain and vegetation (`rd3d.data`).

**Rigid copies.** The mod's buildable models carry `ADJUST_TO_TERRAIN_HEIGHT` 1 (terrain_bake). On this island they stand
on fortress terraces and piers, so adapted they melted onto the slope or sea floor underneath (seen in game
2026-12-22). Every replacement model and the kontor's caravanserai is therefore copied into `angereb/` with
`ADJUST_TO_TERRAIN_HEIGHT` and `AdaptTerrainHeight` set to 0, nested cfgs included. The baked meshes need no other change.

**Footprint fit.** The island's Enbesa huts are miniatures (0.7-1.7 wide), the mod's houses are about 3 wide. Dropped in
at the old scale they hung over the terraces and cut into each other (seen in game 2026-12-22). `fit.py` picks, per
object, the candidate model and a 0 / 90 degree turn that cover most of the old footprint box when scaled uniformly to
fit inside it (never above 1.25), and aligns the box centres; `patch_island.py` writes variation, scale, orientation
and position. Typical scales: nomad houses 0.42, envoy houses 0.73, tents 0.64. `preview_town_fit.png`: vanilla left,
fitted right. `out/bbox_list.json` = the old variations in use plus every replacement cfg.

## Assets (1404008200-1404008399)

- 1404008200 Island (label `karim_orient_island`), 8201 kontor, 8202 profile (participant **Mod13**), 8203 PaMSy,
  8204 quest lighthouse, 8207 biography text, 8210 item pool. 8205/8206 (towers) were removed again and are free.
- 8212-8219 feedback copies, 8230-8255 fortress / temple / cloth copies, 8256 harbour depot, 8260-8281 former quest objects as scenery,
  8290-8297 replacements. Variation lists keep the vanilla order (the island stores variation indices).
- 8300 sound bank `Natoncy_Orient_Karim` (1403272298), 8301-330 Audio, 8331-360 AudioText, 8361-372 TextPools
  (Wwise project `.misc_data/data/sound/wwise/Anno1800_wwise_Project_6karim`).
- Map template: `orient_wadi_al_zahir.a7tinfo` element at 2312 304 (east corner; north = +x +y, east = +x -y),
  Rotation90 0, and `Mod13` in the template's FixedPreplacedParticipants.
