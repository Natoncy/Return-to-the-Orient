# Karim's island (Orient copy of Kidusi Anitoni)

Vanilla Kidusi Anitoni (`colony02_storyisland_01`, the monastery with the dig site in Enbesa) sits in the east corner of
the Orient session as the harbour of **Karim**, the Anno 1404 caravanserai keeper. The Enbesa island keeps its vanilla
look: the Orient copy places its own assets. `preview.png` shows the result (software render: no normal maps, missing
textures show white, the pier decks are such a case in vanilla too; the blue and red rocks on the dig site get the mountain texture in game).

## Rebuild

`<work>` is a scratch folder **without brackets in its path**. It needs `va/<guid>.xml` (one file per vanilla asset placed on
the island), and in `van/` the decoded vanilla `gamedata.xml` and `rd3d.xml`, `objects.json` (from `objects.py`) and
`guidmap.json` (guid -> cfg list in variation order).

```
python build.py "<mod root>" <work>/va                  # recoloured maps (slow), cfg copies, assets, out/*.json
bash build_all.sh "<mod root>" <work>                   # everything else in one pass, writes <work>/gamedata.xml and rd3d.xml
powershell -File pack.ps1 -Work <folder with gamedata.xml + rd3d.xml> -ModRoot "<mod root>" -Interpreter <copy of island_gamedata_2021.xml> -GuidMap <work>/map_all.json [-Reuse]
node island.js "<mod root>" <objects.json> <guidmap.json> <out.png> [json options]     # preview
```

- `ONLY=<regex>` rebuilds only the matching maps, `--notex` skips all maps. `build.py` ends with a tidy step: CRLF for every
  cfg, unused cfg copies are deleted.
- **`island_gamedata_2021.xml` is needed for packing.** The stock interpreter writes `DisablePropGridHandling` and
  `IsInitialized` with 4 bytes instead of 1 and `EscortMetaID`, `MetaID`, `Collector` with 4 instead of 8. With this copy a
  repack of the untouched vanilla island has the same values and sizes in every node.
- `preview/` is an extra root for `island.js`: a stand-in mesh for the excavation cover, whose vanilla model is a `.prp`
  the renderer cannot draw.

## Terrain

`reskin_terrain.py` does what was done to the other Orient islands: Orient material set, dry bushes and all trees except stumps ->
`empty.prp` (same index). `patch_island.py` sets `VegetationPropSetName` to `DLC10_Scenario02`. The painted layout stays vanilla.

- **The height map is raised to the sand cover** (`out/cover.json`, made by `cover.js`) in both height maps, gamedata and rd3d, with the node bounds. Models that adapt to the terrain
  then stand on the cover; without it they would drop into the pit under it. The height pages keep the pit, so the ground that is drawn stays hidden below the cover.
- `rocks.json`: boulders over the two emptied cliff niches and the former tunnel, added as PropGrid instances like the rocks around them.

## Mirrored island

Everything above is written for the vanilla orientation: `extras.json`, `edits.json`, `rocks.json` and the renders of `<work>/new_objects.json`. **`pack.ps1` mirrors the finished island as its last step**
(`mirror_island.py`, x -> 192 - x). With `Rotation90` 3 instead of 2 in the session map the result is a mirror image along the diagonal through harbour and dig, and the harbour keeps its coast.

- Models cannot be mirrored, only turned. `symmetry.js` measures for every model whether left-right or front-back symmetry fits better; the script picks Direction -d or pi - d from that and
  shifts models whose box is not centred on their origin. All kit parts, the library and the pier fit to within a few hundredths of a unit.
- Written for the mirrored island in `build.py`, so they look wrong in an unmirrored render: `kidusi_kontor.cfg`, `karim_lighthouse.cfg`, and the sand cover, which has a mirrored mesh of its own (`rdm/kidusi_sand_plane_lod0.rdm`).
- The terrain part takes 40 s. `-Reuse` keeps it when only objects changed; it is redone by itself when the height map changed.
- `check_mirror.py` compares the drawn ground with the vanilla pages and mirrors the documents back. Expected: 99.9 % of the ground within 0.002 units, one difference in `MaxYArray` (a coarse node bound).
- `island_transform.py`, `filedb.py` and `rda.py` are copies from sister mods.

- **This island needs its own set, `enbesa_orient_karim`.** Material ID 0 is painted under the whole island here, on the other islands only
  on about a tenth. `enbesa_orient` draws ID 0 over the sand IDs as the duller `beach_10`, so all beaches would turn grey-brown. The copy has ID 0
  first, as `beach_06`. The script writes it from `enbesa_orient.materialset`: run it again after an edit of that file.
- The excavation cover is a prop of type Terrain with its own textures: `kidusi_sand_plane.prp` has the sand instead of Enbesa mud.

## What changes

| vanilla | Orient |
|---|---|
| excavation cover 128878 (`Excavation_Dirt_Plane_01`, taken away by the vanilla quest) | 1404008263, a plain VisualObject: the dig site stays closed for good |
| temple, library, ruins, gates, stairs, statues | same meshes, maps recoloured from grey stone to warm sandstone (`maps/kid_*`) |
| Enbesa huts (120297), houses (128315), tents (123380) | the mod's nomad and envoy houses and tents as rigid copies, fitted into the old footprint by `fit.py` |
| monastery kontor | `kidusi_kontor.cfg`: the 1404 caravanserai in its original size on a 7.2 x 7.2 foundation (blocks and planks in `extras.json`, `pier` = position in the frame of the harbour office). `loadingpier01` and the marker 100772 moved out to sea with it |
| quest lighthouse 129034 | `karim_lighthouse.cfg`: city wall tower, on its platform the top of the round storage tower (cut at y 1.55 by `clip_rdm`, own mesh `rdm/karim_lighthouse_top_lod0.rdm`) centred between the turrets, a fire bowl on each turret, with the vanilla beacon light and fire. Not the lighthouse monument |
| four stone houses with straw roofs | carpet workshop, perfumery, roast house, confectioner |
| ruins in two cliff niches, `visible_ruins`, `scriptorium` | removed (`edits.json`), boulders in the niches |
| tunnel (1404008267), hut at the start of the mountain path (1404008268) | removed with their lamps, poles and fences; boulders where the tunnel was. The tunnel cut its own hole into the ground (`cutout_objects/sphere.rdm` in its cfg), so the ground is closed without it |
| blue and teal cloth | warm dyes (no teal) |
| residents and strolling people | the mod's Orient inhabitants |
| tombs of the cemetery, priests, dig props, hidden quest objects | removed |

New small buildings come from `extras.json`: the bazaar in the middle of the excavation cover with a ring of 12 stalls and a ring of 13 tents, a fenced yard with two tents and eight camels where the cemetery was, stalls and two houses east of the library, a caravan
camp with camels south of the dig (1404008293 has four variations, each starting with another idle animation), groups of talking people. They stand on the terrain height.
The diggers and the digging dust of the cover are gone, they would stand inside the stalls.

**Terrain adaption:** all of these use the mod's own terrain-adapted models. The swapped huts and tents (8290, 8291, 8296) have every model twice in their variation list, rigid first, then adapted; `patch_island.py` takes the adapted one unless a corner
stands more than 0.45 above the ground (two tents on the library terrace; `adapt` in `edits.json` forces it for single objects). The harbour office and the lighthouse stay rigid: adapted, they would follow the sea floor.

Pure light sources (114222) stay vanilla: they have no mesh, so a lamp model would appear out of nowhere.

## Assets (1404008200-1404008399)

- 1404008200 island (label `karim_orient_island`), 8201 kontor, 8202 profile (participant **Event_character_01_Arctic** = 41), 8203 PaMSy,
  8204 quest lighthouse, 8207 biography, 8210 item pool
- 8212-8219 feedback copies, 8230-8244 recoloured kit, 8250-8269 former quest objects as scenery
- 8208/8209 player logos scale and crescent, 8220/8221 minimap icon (map and strategic map)
- 8290 small houses, 8291 envoy house, 8292 new buildings, 8293 camels, 8296 tents
- 8300-8372 sound bank, audio, texts, text pools
- Map template element: 2400 288, `Rotation90` 3 (belongs to the mirrored island, 2 to the unmirrored one)

The branch `native_trader` has an older version on Angereb. It uses the **same GUIDs**, so never merge it on top of this one.
