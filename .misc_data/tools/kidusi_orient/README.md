# Karim's island (Orient copy of Kidusi Anitoni)

Vanilla Kidusi Anitoni (`colony02_storyisland_01`, the monastery with the dig site in Enbesa) sits in the east corner of
the Orient session as the harbour of **Karim**, the Anno 1404 caravanserai keeper. The Enbesa island keeps its vanilla
look: the Orient copy places its own assets. `preview.png` shows the result (software render: no normal maps, missing
textures show white: the pier decks, in vanilla too, and the water in the canals; the red rocks get the mountain texture in game).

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
- `preview/` is an extra root for `island.js` with stand-ins for rock props, which the renderer cannot draw as `.prp`.

## Terrain

`reskin_terrain.py` does what was done to the other Orient islands: Orient material set, dry bushes and all trees except stumps ->
`empty.prp` (same index). `patch_island.py` sets `VegetationPropSetName` to `DLC10_Scenario02`. The painted layout stays vanilla.

- **The dig pit is filled for real.** `ground.py` works out the new ground from the vanilla height map and `cover.json` (surface of the vanilla sand cover, a frozen source made once by `cover.js`; that script no longer runs, the cover asset is gone).
  The plateau of the former library is level at 9.6; the canals and buildings of the oasis get even ground. `patch_island.py` writes the result to the gamedata height map, `reskin_terrain.py` to the coarse height map, node bounds and paint,
  `mirror_island.py` (`Ground`) to the meshes, height pages and the three map pictures. `check_ground.py <mirrored folder>` compares pages and meshes with the coarse heights.
- `swallowed()` in `patch_island.py` deletes by position: buried under the new ground, in the library zone, or standing in an oasis tile. Loose props go in `reskin_terrain.py`.
- Green ground is material ID 22 `colony02_grass_08_green`, the last one in the set.
- `rocks.json`: boulders over the two emptied cliff niches and the former tunnel, added as PropGrid instances like the rocks around them; `move` shifts single props (two lopsided boulders lay on the harbour stairs after the mirroring, because a prop is turned, not mirrored); `remove` takes loose props out; `fences` are lines (mirrored coordinates) along which `reskin_terrain.py` sets fence pieces, tilted with the ground.

## Oasis

`oasis.json` is the plan, one letter per tile, drawn in the **finished (mirrored)** coordinates; its legend is in the file. `oasis.py` turns it into objects, pads for `ground.py` and plants. Edit the letters and run `build_all.sh`.

- 1404008270 `karim_oasis`: noria, two domed warehouses, four farms and their fields (date, chickpea, pomegranate, aniseed). 1404008271 `karim_oasis_canals`: canal pieces, chosen and turned by their neighbours. All of it is scenery.
- The cfg copies in `kidusi/oasis/` differ from the originals: condition 67108864 set to 0 (the watered look always shows), sequences 1000 and 3000 swapped (idle = working, so the wheels turn), models adapted to the terrain.
- Canal water: the game's own water plane cfg stands on every canal tile (variation 13), because a VisualObject has no canal state. Not seen in game yet.
- The canal bed falls 0.006 per tile away from the noria; on the raw sand the canals would have climbed.

## Pond, paths and stairs

All in mirrored coordinates.

- `pond.py`: the pond in place of the ritual pool. One uneven outline drives the hollow and rim in the height map, the green ground, the plants and the water surface (1404008273: the grid of the canal water plane bent to the shore, level, ends inside the bank). The pier is three planked pieces in `extras.json`.
- `paths.py "<mod root>"`: trodden paths, drawn from a list of lines into three ground decals (1404008272: bazaar, pond, market; they hand over to each other). Decal type `Terrain` with ShaderID 1, copied from a loose vanilla grass decal: as `Terrain-Baked` (the vanilla cobblestones, ShaderID 2) the market part stopped at z 112 in game, and `Terrain` with ShaderID 2 was not drawn at all. The decals are only cfgs and maps, so changing them needs a restart, not a new game. Run it after an edit of the lines or the colour, about 40 s; `build_all.sh` only writes their cfgs.
- `stairs.py`: cuts the ground down along the two harbour stairs and the wall between them. In vanilla the uphill ends of the steps already dip into the cliff. It only lowers ground; it is part of `share` (new ground) but not of `soil` (new sand) in `out/ground.npz`.
- `banner.py "<mod root>" [preview.png]`: the picture behind the name in the island bar, from `banner_source.webp`. The game draws it mirrored and cuts about 29 columns off the outer edge.
- Tiles in `cleared` of `oasis.json` lose their palms and grass without moving the other plants (changing the letters shuffles all of them).

## People on slopes

The talk groups spread over 3 units but keep the height of their middle (`HeightAdaptationMode` 0), so on the ramp of the plateau they floated. Variation 3 of 1404008212 (`_ground`, mode 1) puts every figure on the ground; use it for new groups on land.

## Mirrored island

Everything above is written for the vanilla orientation: `extras.json`, `edits.json`, `rocks.json` and the renders of `<work>/new_objects.json`. **`pack.ps1` mirrors the finished island as its last step**
(`mirror_island.py`, x -> 192 - x). With `Rotation90` 3 instead of 2 in the session map the result is a mirror image along the diagonal through harbour and dig, and the harbour keeps its coast.

- Models cannot be mirrored, only turned. `symmetry.js` measures for every model whether left-right or front-back symmetry fits better; the script picks Direction -d or pi - d from that and
  shifts models whose box is not centred on their origin. All kit parts and the pier fit to within a few hundredths of a unit.
- Written for the mirrored island in `build.py`, so they look wrong in an unmirrored render: `kidusi_kontor.cfg` and `karim_lighthouse.cfg`. `oasis.json` is mirrored back by `oasis.py`.
- The terrain part takes 40 s. `-Reuse` keeps it when only objects changed; it is redone by itself when the height map changed.
- `check_mirror.py` compares the drawn ground with the vanilla pages and mirrors the documents back. It leaves out the new ground. Expected: 99.9 % of the rest within 0.002 units, one difference in `MaxYArray` (a coarse node bound).
- `island_transform.py`, `filedb.py` and `rda.py` are copies from sister mods.

- **This island needs its own set, `enbesa_orient_karim`.** Material ID 0 is painted under the whole island here, on the other islands only
  on about a tenth. `enbesa_orient` draws ID 0 over the sand IDs as the duller `beach_10`, so all beaches would turn grey-brown. The copy has ID 0
  first, as `beach_06`. The script writes it from `enbesa_orient.materialset`: run it again after an edit of that file.

## What changes

| vanilla | Orient |
|---|---|
| excavation cover 128878, the dig under it, its props | removed; real sand terrain in the same shape, with the oasis on it |
| library with shelves and tables | removed; level plateau with the bazaar |
| temple, ruins, gates, stairs, statues | same meshes, maps recoloured from grey stone to warm sandstone (`maps/kid_*`) |
| Enbesa huts (120297), houses (128315), tents (123380) | the mod's nomad and envoy houses and tents as rigid copies, fitted into the old footprint by `fit.py` |
| monastery kontor | `kidusi_kontor.cfg`: the 1404 caravanserai in its original size on a 7.2 x 7.2 foundation (blocks and planks in `extras.json`, `pier` = position in the frame of the harbour office). `loadingpier01` and the marker 100772 moved out to sea with it |
| quest lighthouse 129034 | `karim_lighthouse.cfg`: city wall tower, on its platform the top of the round storage tower (cut at y 1.55 by `clip_rdm`, own mesh `rdm/karim_lighthouse_top_lod0.rdm`) centred between the turrets, a fire bowl on each turret, with the vanilla beacon light and fire. Not the lighthouse monument |
| everything on the hill above the harbour (houses, terraces, tents, people), gates of the harbour stairs, ruins on the beach | removed |
| ritual pool with its ruins, statue above it | natural pond with palms, reeds and a small pier; statue removed |
| cemetery gate and walls of the camel yard, wall at the caravan camp | wooden fences, the entrance is open |
| ruins in two cliff niches, `visible_ruins`, `scriptorium` | removed (`edits.json`), boulders in the niches |
| tunnel (1404008267), hut at the start of the mountain path (1404008268) | removed with their lamps, poles and fences; boulders where the tunnel was. The tunnel cut its own hole into the ground (`cutout_objects/sphere.rdm` in its cfg), so the ground is closed without it |
| blue and teal cloth | warm dyes (no teal) |
| residents and strolling people | the mod's Orient inhabitants |
| tombs of the cemetery, priests, dig props, hidden quest objects | removed |

New small buildings come from `extras.json`: the bazaar on the plateau of the former library with a ring of 12 stalls and a ring of 13 tents, a fenced yard with two tents and seven camels where the cemetery was, a caravan
camp of three tents around an open middle with camels south of the dig, five tents on the hill above the harbour (1404008293 has four variations, each starting with another idle animation), groups of talking people. They stand on the terrain height.

**Terrain adaption:** all of these use the mod's own terrain-adapted models. The swapped huts and tents (8290, 8291, 8296) have every model twice in their variation list, rigid first, then adapted; `patch_island.py` takes the adapted one unless a corner
stands more than 0.45 above the ground (`adapt` in `edits.json` forces it for single objects). The harbour office and the lighthouse stay rigid: adapted, they would follow the sea floor.

Pure light sources (114222) stay vanilla: they have no mesh, so a lamp model would appear out of nowhere.

## Assets (1404008200-1404008399)

- 1404008200 island (label `karim_orient_island`), 8201 kontor, 8202 profile (participant **GGJ_OldNate** = 122; `OWNER_NEW` in `patch_island.py` writes it into the island file), 8203 PaMSy,
  8204 quest lighthouse, 8207 biography, 8210 item pool
- 8212-8219 feedback copies, 8230-8244 recoloured kit, 8254-8269 former quest objects as scenery (8250-8253 and 8263-8265 are free again), 8270 oasis, 8271 its canals, 8272 paths, 8273 water of the pond
- 8208/8209 player logos scale and crescent, 8220/8221 minimap icon (map and strategic map)
- 8290 small houses, 8291 envoy house, 8292 new buildings, 8293 camels, 8296 tents
- 8300-8372 sound bank, audio, texts, text pools; 8373 name of the island
- Island name "Khan Al Karim": `ActionSetIslandName` next to the one for Kahina's island in the three triggers of `triggers/assets_enter_session.xml`. They run once, on the first visit to the session
- Map template element: 2400 288, `Rotation90` 3 (belongs to the mirrored island, 2 to the unmirrored one)

The branch `native_trader` has an older version on Angereb. It uses the **same GUIDs**, so never merge it on top of this one.
