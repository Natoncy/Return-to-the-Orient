# Drifting sand dust for the Orient islands

The dust is split into 66 compact patches of up to about 2400 tiles of ground (`SPOT`, `WIDE`). A patch hides while a building stands near it (radius = covers `HIDE` % of
its visible dust, 30-40 tiles) and comes back when the last one is gone. Every patch looks once a minute (58-62 s, `EVERY` and `SPREAD` in place.py):
timer -> two checks "building near" / "no building near", MutuallyExclusive, so the first one that is true ends the round -> ActionResetTrigger.
Near the sea a streak fades out before the strongest wind can carry it over the shore (`SHORE`). Streets, fields and ornaments don't count.

1. `python texture.py` (needs TEXCONV = path of texconv.exe) draws the texture (4 soft smoky puffs without a direction).
2. `python build.py colony02_l_01` writes one .cfg/.ifo/.rdp per patch to `data/graphics/effects/orient/sand_dust`. The puffs stand still in the files:
   the game's shader moves them along the ship wind (`WindImpact` in the .cfg = `IMPACT` in `common.py`), so a group of wide puffs released one after
   another becomes a cloud that is drawn out along the wind. `out/<island>.json` is the patch list. `python preview.py <island> <wind angle> <second> [x z size]` draws a picture.
3. `python buildings.py <S3.xml>` lists the buildings that hide the dust in `buildings.json`. S3.xml is the merged assets.xml written by
   `mod_audit/chain.sh`. Repeat it when the mod gets new buildings, then run place.py.
4. `python place.py <islands>` puts the patches into the island's gamedata.xml in `.misc_data` and writes
   `buildings/assets_sand_dust_orient.xml` (pool + patches) and `triggers/assets_sand_dust_triggers.xml`.
5. `pack.ps1 colony02_l_01 <empty temp folder>` packs the island and copies it into `.misc_data` and the mod.
6. `python check.py colony02_l_01` verifies the result, `python check_guids.py` looks for GUID clashes with every installed mod.

Knobs: top of `build.py` (`HIDE` smaller = tighter hide radius but more dust over the outermost houses, `AREA_PER_WISP` smaller = denser, `PUFFS`, `LIFE`, `ALPHA`, `COLORS`, `SIZE`, `REACH`), `IMPACT` in `common.py`.
GUIDs: 1404002500 building pool, 1404002501-749 patches, +250 their triggers. (1404010000+ belongs to Paradise in Chains; check_guids.py finds such clashes.) The 12 S/M/L islands have dust (not the decoration islands and not the trader island); `FIRST` in `place.py` holds the first GUID of each, `python layout.py` rewrites it after a build with other patch counts. place.py needs the `out/<island>.json` of all 12, so run build.py for every island first.
Island changes only reach new games. Changes to .rdp/.cfg/texture reach games that already have the patches.

`python draw_areas.py colony02_l_01` draws the hide areas on a top-down map (`out/<island>_areas.png`), `python overview.py` puts all 12 on one sheet (`out/all_areas.png`).

Wishes per island are in `common.py`: `NO_DUST` keeps circles free of dust (l_03: the mountain crater), `VALLEY` also allows dust over the dry riverbed inside a box (m_02).

A change of the look only (texture, `SIZE`, `ALPHA`, `PUFFS`, `AREA_PER_WISP`): texture.py and build.py for all 12, compare the `pos` values in `out/*.json` with the old ones. If they are the same, the islands need no place.py/pack.ps1, only `python -c "import place;place.asset()"` for the hide radii.
