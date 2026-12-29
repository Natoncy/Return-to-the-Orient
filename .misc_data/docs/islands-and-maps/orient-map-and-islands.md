# The Orient's map and islands

Which islands and map files the mod has, the scripts that build them, and what was done to them. Formats are in [island-files.md](../anno-modding/islands-and-terrain/island-files.md) and [map-templates.md](../anno-modding/sessions-and-world-map/map-templates.md).

`AI/` = `data/config/export/main/asset/assets_includes/`.

## Which islands and which files

24 pool islands: `colony02_d_01`-`d_10` (decoration), `colony02_l_01/03/05/06`, `m_02/04/05/09`, `s_01/02/03/05`, Madame Kahina's
`moderate_3rdparty08_01` and Karim's `colony02_storyisland_01`. "The 12 S/M/L islands" are the settleable ones. They are copies of the Enbesa (DLC06, colony02) pool.

| Path | Content |
|---|---|
| `data/sessions/islands/pool/orient/<island>/` | shipped: `.a7m`, `.a7me`, `.a7minfo`, `_gamedata/` (map images, terrain pages) |
| `.misc_data/data/sessions/islands/pool/orient/<island>/` | source: `gamedata.xml`, `gamedata.data`, `rd3d.xml`, `rd3d.data`, `<island>.xml` (= decoded `.a7minfo`), working `.a7m` |
| `.misc_data/data/sessions/islands/pool/original/<island>/` | untouched vanilla islands, for comparing or copying objects back |
| `AI/islands/assets_orient_*.xml` | the `RandomIsland` assets (path, region `Mod3`, `IslandType`) |

Counts on the 12 S/M/L islands: 83 mine placeholders with 83 caves, 31 river slots with 31 work areas, 66 dust patches.

The island files are FileDB V2; the vanilla copies in `original` are V1.

## Scripts

- `.misc_data/tools/sand_dust/pack.ps1 <island> <empty temp folder>` packs one island's `gamedata.xml` + `rd3d.data` and copies the result to both places. It works for any
  gamedata edit. It does **not** rebuild `rd3d.data` from `rd3d.xml` or the `.a7minfo`.
- `.misc_data/data/sessions/islands/pool/pack_single_island.bat` and `pack_island_data.bat` rebuild gamedata, rd3d and `.a7minfo` and copy with robocopy.
- All of them contain absolute tool and mod paths. Change these to yours first.
- **`pool/orient/extract_island_data.bat` deletes `pool/orient` and rebuilds it from `pool/original`. Running it discards every Orient island edit in your working tree.**

## The session map

- Live template: `data/sessions/maps/orient/orient_wadi_al_zahir.a7t`, `.a7te`, `.a7tinfo`, used by MapTemplate asset 1404000002 in `AI/assets_session.xml`. The `orient*.` files in `.misc_data/data/sessions/maps/` are old drafts.
- Current content (map 2880x2880, playable 256-2624): ship start 1728/2416; 4 Small, 4 Medium (all Normal), 4 Large (all Starter); Kahina's island fixed at 2224/2096, `Rotation90` 3, label `kahina_orient_island`; Karim's island fixed at 2400/288, `Rotation90` 3, label `karim_orient_island`.
- The S/M/L slots are random: which island file lands in a slot is chosen when the map is generated.
- The 4 Large slots are Starter since 2026-10-28, and `AI/islands/assets_orient_l_01/03/05/06.xml` have `IslandType` `Normal;Starter`.
- The sea-area grid was fixed on 2026-11-23; see "Sea area ID" in [map-templates.md](../anno-modding/sessions-and-world-map/map-templates.md). It must be checked after every re-export of the `.a7t`.
- Camera sequences 52 and 53 are baked into the `.a7t`; see [orient-intro-and-world-map.md](orient-intro-and-world-map.md).

## Mirroring, done and reverted

All 22 `colony02_*` Orient islands were mirrored (x -> S - x) on 2026-11-27 and reverted by 2026-11-30. The tool folder is gone, and the slot positions equal vanilla (plus the moves in
[orient-mine-slots.md](orient-mine-slots.md)). All coordinates in these guides are the unmirrored ones. Rules for mirroring are in [island-files.md](../anno-modding/islands-and-terrain/island-files.md).
