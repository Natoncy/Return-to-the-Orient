# Orient water and river slots

Lakes on the Orient islands, the Orient river slot, the Agate Collector and the Agates good. General rules: [lakes-irrigation-river-slots.md](../anno-modding/islands-and-terrain/lakes-irrigation-river-slots.md).

`AI/` = `data/config/export/main/asset/assets_includes/`.

## Lakes and rivers

State: lakes exist on **l_01, m_02 and m_05**. Water and the green ring work in game. The ring is wider than the stored tiles because each lake spreads irrigation 5-9 tiles. The other nine S/M/L islands have an empty static grid; full vanilla static
irrigation was restored on all 12 once (so that AIs find irrigated farmland) and is no longer in the files. The long rivers and waterfalls stay removed.

- An earlier pass had covered the dry lake and river beds with scale-5 `rocks_decoration_03/08` props in rd3d. They were removed on the restored lakes and replaced elsewhere by water-cutout planes (VisualObject 1002784).
- **Palms on the irrigated ring:** 34/50/45 base-game `tree_jungle_palm_*` props (7 variants) in the rd3d `PropGrid`. Placement rules used: within 1 tile of spread around the lake tiles, at least 0.12 above water level, flat ground, first
  `MaterialIDs2` 5-bit field not rock (6/12/13/17/26/27), 3.5 tiles away from slots.
- **Seaweed in dry beds** = rd3d prop `underwater_plant_02.prp`. Two on the dry lake bed of s_03 (about 119.9/119.0 and 121.1/121.1) were removed. A scan for water plants on ground not connected to the sea below 0 found no others. The 9 on m_05 stand in its lake. One on Kahina's island at
  (31.7, 48.5), Y 0.13, was not checked.

## River slots

31 river slots with 31 work areas on the 12 S/M/L islands: l_01 4, l_03 2, l_05 4, l_06 4, m_02 3, m_04 2, m_05 2, m_09 3, s_01 2, s_02 2, s_03 1, s_05 2. They came from the vanilla islands and then got Orient GUIDs, so an old save made without them has none.

| GUID | What |
|---|---|
| 1404003905 | Orient river slot, clone of 117741 ("Riverbed Plot") |
| 1404003913 | its work area, clone of 117742 |
| 1404003906 | description text shown above the build button |
| 1404003912 | info layer (floating icon over unused slots), clone of 117781 with the slot's name. Whether that was the hover text seen is untested |

All in `AI/buildings/production/assets_river_orient_01_agate_collector.xml`.

- **Why an own slot:** the RiverSlot panel of the vanilla slot 117741 lists the whole global RiverslotFeature 131694 with no region filter, so the Orient offered Enbesa's water pump, clay collector and paper mill. The clone uses `GUIType Generic` and only `Mod3`; its build button takes
  Region Orient `SlotBuildings/<River>` -> 1404003903. Confirmed in game: the panel shows "Build Mine" (hardcoded) and builds the Agate Collector.
- **Do not add Orient buildings to 131694.** The Agate Collector and the River Noria were taken out of it because they then appeared on Enbesa's river slots. Untested side effect: whether AIs still build the River Noria (1404004103). If they stop, put it back into that list; see the comment at the end of `AI/buildings/production/assets_river_orient_02_river_noria.xml`.
- The panel title is the text with the slot's GUID, the icon is `IconFilename`, the line above the button is `InfoDescription`.
- **No grass:** slot and work area use `data/graphics/landscape/terrain/mining_blockers/mining_blocker_orient/` = the vanilla `mining_blocker_colony02` main_left/right/station cfg, ifo and bfg without the `grass_moderate_05` PROPs. (The vanilla cfgs have LF line ends.) Untested in game.
- A GUID swap must be done in the gamedata `<guid>` and in the `.a7minfo` `ObjectGuid`, for every slot.

## Agate Collector and the Agates good

History: beryl mine -> quartz -> Agates on river slots. Not tested in game as a whole.

- Shared good: `shared_products/Natoncy_sharedproduct_agates` (ModID `natoncy_sharedproduct_agates`), product **1404003900**, description 1404003901, icon `data/modgraphics/ui/icon_agates.png` inside that submod.
- Building **1404003903**: based on Enbesa's Clay Collector 117743, `SlotType River`, 30 s cycle (one collector per Mosaic Workshop), costs 2500 coins / 20 palm wood / 25 rammed earth, upkeep 120 (60 inactive) and 100 nomads. Work area **1404003904** = clone of 120274 (station + channel).
  Item pools 6000018, 193856, 368 and the WorkforceMenu 25000087; not in the mine pools and not in the Dewatering Pump.
- Used by the Mosaic Workshop (clay + agates), Chandeliers (instead of glass) and the Turban Weaver (4th input). Glass and quartz sand remain for perfumery, lokum and rose water. Asset pools: mosaic 1404000782, chandeliers 1404000766, turbans 1404000789.
- Saves without river slots: the submod `.misc_data/[Misc] Return to the Orient - Beta Compatibility` has the import dock 1404003909 for Agates.
- **Model** `data/graphics/buildings/orient/river_orient_01/`: byte copies of `production_colony02_23` main/station/channel cfgs with only the texture lines swapped (CRLF kept), `.fc` workers mapped to the Orient inhabitants 1404002040-055. Maps `_0`-`_4`, BC7 with `-sepalpha`.
  - Pipeline order matters: remove the grass, lighten the dirt, then paint the agates.
  - Grass: all bush PROPs dropped (the main cfg's "plants" container, 4 bushes in the station cfg), main decal `HasDetails 0` + `DetailMeshEmpty 1`. In the main diffuse and normal map, clean dirt blocks were quilted over the green (hue 82-200 degrees, chroma >= 12-20, speck filter; looser limits
    also took tent cloth and planks). On the ground decals the grass fades to alpha 0 with the RGB set to the mean dirt.
  - Dirt: linear-RGB gain 1.12/1.71/2.03, weighted by orange hue and chroma, to bring it halfway to the surrounding sand (Lab 68/26/45 towards 90.6/-2/38).
  - Stones: painted where a warm Lab mask and up-facing UV texels agree, about 255 px per unit, stones 0.02-0.07 units, muted dusty colours (a saturated first version looked cartoonish), gloss 150 in the normal map's alpha.
  - Icon: cut from a white background. Its halo is pure grey (chroma 0), so the outside fill stops at chroma >= 0.8 and the halo stays as a 75 % black shadow. The import dock icon is this icon plus the old dock's yellow arrow.
- **Preview trap:** `.misc_data/tools/ornament_icons/scene.js` caches decoded textures in `cache/tex_<md5 of path>.png` by path only. After changing a texture, delete those files or the render shows the old one.
