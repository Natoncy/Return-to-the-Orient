# Oriental Embassy in the Old World (1404009400)

Old World service building that consumes Sultan's Seals and lets Orient goods count for vanilla needs: assets, buff, unlock, model, icon.
Prefixes: `A/` = `data/config/export/main/asset/assets_includes/`, `G/` = `data/graphics/buildings/orient/`. `<extracted>` = your extracted vanilla data.

> **Two new models exist.** The tower below is in the files since 2026-12-29. The club-based one is a separate, uncommitted work on the
> same `.cfg` and `.ifo`: whoever commits second gets a conflict there, and one of the two has to be chosen.
>
> **Not in `develop` as of 2026-12-29:** the club-based model (`.misc_data/tools/oriental_embassy/club/`, the `oriental_embassy_banner`, `_body`, `_orient` and `_ground` files). Until it is committed, those paths do not exist in a checkout.

## GUIDs and files

| GUID | What | File |
|---|---|---|
| 1404009400 | building, template `BuffFactory` | `A/buildings/city/assets_service_orient_15_embassy.xml` |
| 1404009401 | `TownhallBuff` it hands out | `A/buffs/assets_embassy_buff.xml` |
| 1404009402 | description text | with the building |

Info tip: `data/infotips/infotips_embassy.xml`. Texts exist in 13 languages.

## What it does

- **Substitution**, modelled on Franck von Lewenstein 190674. `NeedProvideNeedUpgrade`: `SubstituteNeed` = the good the residence has,
  `ProvidedNeed` = the need that then also counts as fulfilled. Plus `TaxModifierInPercent` 10.
- It consumes **Sultan's Seals 1404000207**, 1 per 120 s, like a silo consumes grain. It does not consume the Orient goods.

| Residents | Orient good | also fulfils |
|---|---|---|
| Artisans | hummus 1404005087 | canned food 1010217 |
| Engineers | astrolabes 1404005131 | sewing machines 1010206 |
| Investors | lokum 1400201053 | chocolate 1010258 |
| New Horizon Magnates | oud perfume 1404005059 | blue cheese 1440004 |

- The last pair is a ModOp with `Condition="#new_horizons_session"` in the buff file itself (a comment there still
  names `Natoncy_orient_after_other_mods`). New Horizon adds its Magnates residence 14443037 to the target pool 194015 (all Old World residences).
- The pairs only work because `A/assets_needs.xml` gives those populations the Orient good as a need.
- Vanilla uses `NeedProvideNeedUpgrade` only on items, never on a `TownhallBuff`. That it works from a buff is **unverified**.
- `ProductionBuffScope` is `Area` (whole island). The dataset has Local, ModuleOwner, Radius, Area, Session, StreetDistance; vanilla
  never uses Area here. Untested.
- **Threshold trap:** `ProductivityThresholdUp` is the productivity (0..1) needed to switch the buff ON, `Down` switches it off.
  Up 4 meant "never": the buff showed in the embassy panel but no residence got it. Now 0.7 / 0.4, like the coffee houses.

## Placement, limit, cost

- `AssociatedRegions` Moderate. Investors menu 500447 after the department store 135100, and last in the Old World City tab 500092.
- **Once per island**: `BuildingUnique` UniqueType `Mod16`, scope Area, shared with the Sultan's Palace (they never share an
  island). The template has no `BuildingUnique` by default, so `data/config/export/main/asset/templates.xml` adds an empty one to
  `BuffFactory` (`Path="/Properties[not(BuildingUnique)]/Culture"`, `AllowNoMatch`). The limit is confirmed in game (2026-12-05).
  It first used Mod4; Mod3 is the Taludas trading company, and other mods use Mod types too.
- A fallback nobody needed: Serpens' trigger method (`ConditionThreshold` on `BuildingsWithGameLogicCount` per area, a lock/unlock pair).
  It is not multiplayer-safe.
- Cost 25,000 coins plus 40/80/40/40 of the template's materials. Upkeep 250 coins and **1000 Engineer workforce 1010117**. Workforce
  GUIDs: 1010052 Farmers, 1010115 Workers, 1010116 Artisans, 1010117 Engineers, 1010128 Investors.
- Unlock: consulate pool 1404000768, which also unlocks the seals.

## Icon

`data/graphics/icons/public_services/icon_oriental_embassy.png` (building and buff). Generator `.misc_data/tools/public_service_icon/embassy.js`
with `temple_silhouette.png`: mosque icon frame, green field, crescent removed (field refilled by mirroring the symmetric right half plus
diffusion), a classical temple shaded with the consulate turban's colour ramp. The field is flattened (the mosque's round glow left a dark
half circle beside the temple), highlights are near-white with a crisp edge bevel, and the pediment hole is a crescent opening to the top right.

## Tower model (2026-12-29)

Skyscraper-like seat of the Sultan's envoy, 17.9 high (investor skyscrapers 5.4 to 13.9, monument 23.8), made for the Old World climate: brick and
sandstone, slate roofs, dormers, chimneys, glazed windows, turret clocks, clipped yews. All domes are gilded, because blue, green and grey roofs already mean
engineers, investors and New Horizons magnates. **Untested in game.**

- Files in `G/oriental_embassy/`: `rdm/oriental_embassy_tower_lod0..3.rdm` (34,400 / 21,800 / 6,900 / 4,900 triangles), `rdm/oriental_embassy_tower_banner_cloth.rdm`, `maps/oriental_embassy_tower_{diff,norm,metal,mask,ground_diff,ground_norm,ground_height}_0..2.dds`.
  One model, one material, no vanilla or 1404 geometry.
- The gold is real metal: `_metal` R 215 to 235, gloss (alpha of `_norm`) 165 to 170. Cobalt ribs and drops are not metallic.
- **Stands level on slopes, like vanilla:** `ADJUST_TO_TERRAIN_HEIGHT` 0 and the lights' `AdaptTerrainHeight` 0. It stands on a podium from 1.2 below to 0.56 above the middle of the plot.
  The first slab ended at 0.025 and the uphill side sank into the ground (seen in game). Measured on 914,577 plots of 6 x 4 on the 35 L, M and S islands: the ground
  rises at most 0.43 above the middle on 99.9 % of them, 0.54 at most, and falls as far.
  With `ADJUST_TO_TERRAIN_HEIGHT` 1 the whole tower leaned with the slope (seen in game). This is an exception to the project rule in `orient-model-status.md`.
- **The entrance is cut into the podium**, 0.44 below the terrace: landing at 0.36, seven steps, 34 degrees. The first stairs ran up to the terrace at 56 degrees and looked too steep in game.
  On the same plots the ground before the portal rises 0.32 above the middle at most. The door niche has to end before the foot of the palace wall (y -1.04 in `model.py`).
- Relief per material: `RELIEF` in `build_textures.py` (sharp edge, wide bevel, roughness).
- `cAlphaRef` 0.4 and `RenderPropertyFlags` + 256 for the pierced railings and the banners.
- Night: `_mask` R lights all windows, G leaves the small ones dark, B lights them late; each instance picks one channel.
  The first version glowed far too bright in game (seen 2026-12-29). Now glass, mask and `cEmissiveColor` 1.333 follow `monument_05_04`; the clock and the lamps have a low mask value.
- BuildBlocker unchanged (x +-3, z +-2). `infolayer` at y 18.56, above the tip, as vanilla does on `monument_05_04` (25 at a height of 23.8). Eight stacked hit boxes follow the outline.
- **Ground:** slabs and kerb of the investor residence `residence_tier05_04`, laid out anew for 6 x 4 (`build_textures.py`). The kerb is 1.8 times as wide as the original and lighter,
  or it would not show beside the podium. The same slabs lie on the terrace (atlas region `paving`).
- **The older decal was not drawn in game** (seen 2026-12-29: bare grass and no shadow), although its name was empty. The cause is not known. It lacked the `Detail*` tags that 908 of 947
  vanilla `Terrain` decals have, had no height map, and its texture was 1040 high. The new decal is a copy of the residence's block with other maps and extents (3 x 2, no overlap with the street). **Untested in game.**
- **Flicker of the window surrounds** (seen in game): they were wider than their bays and overlapped in one plane, also on the upper storey; roof ledges lay 0.002 apart. `overlaps.py` finds such faces.
  The front has two larger windows per side now, the sides three, the upper storey three and four.
- **Banners are cloth:** prop `oriental_embassy_tower_banner.cfg` (settings and collision plane of the vanilla wall flag `flag_queen.cfg`), placed twice by the building's cfg at (+-1.40, 5.90, -0.79). The rod belongs to the tower mesh.
  Size, grid and place: `BANNER` in `model.py`; they end 0.1 above the battlements of the portal. The movement is **untested in game**.
- **Holes** (seen in game beside the stairs, and the gallery railing had no inner side): the game does not draw the back of a face. `holes.py` finds them on the shipped mesh.
- `oriental_embassy_ground_norm_*` and `_metal_*` are no longer used by the cfg.
- Tools and rebuild steps: `.misc_data/tools/oriental_embassy/tower/README.md`.
- The previous model's files (`indian_warehouse_*`, `s_ambassador_house03_*`, `s_sultan_residence_*`, `warehouse_*`, `oriental_embassy_ground_diff_*`) were deleted on 2026-12-29; git has them. Its tools and the embassy entries of `uv_repack` and `night_glow/masks.json` need them back to run.
- Look at in game: brightness of the brick and gold, the icon height, clicking the shaft, LOD changes, the new night windows, a sloped plot, the paving and its kerb, the stairs.

## Club-based model (2026-12-28, not in this checkout)

Idea: fits the Old World, still reads as the Sultanate's embassy. Vanilla members' club `service_09` cut down to the 6x4 footprint, plus new
Orient parts on their own atlas: horseshoe tile portal, main dome, two lantern domelets, mashrabiya bays, green crescent banners. Untested in game.

- Files in `G/oriental_embassy/`: `oriental_embassy.cfg`, `.ifo`, `oriental_embassy_banner.cfg/.ifo` (a copy of the vanilla cloth flag
  `flag_police` with an own diffuse; its picture sits in the left third), `rdm/oriental_embassy_body_lod0..3.rdm`,
  `rdm/oriental_embassy_orient_lod0..3.rdm`, `maps/oriental_embassy_{orient,ground,banner}_*`. The body still uses the vanilla `service_09` textures.
- **Colours:** no teal or turquoise (convention for all new art). Domes cobalt with gold, tiles cobalt and terracotta, banners warm green,
  roofs vanilla dark red.
- **The street side is -z.** `transporter_spawn` at (0, 0, -1.95), just inside the footprint edge (z -2). The BuildBlocker (x +-3, z +-2) is unchanged from
  the older model, so existing embassies stay valid.
- Both models have `ADJUST_TO_TERRAIN_HEIGHT` 1. Ground decal extents 3.05 x 2.05, `HasDetails` 0.
- Own hit boxes (`Hitbox_0` ...) and damage dummies are written by the install script.

Tools: `.misc_data/tools/oriental_embassy/club/` (with README). `bash build.sh <empty work folder>` rebuilds and installs everything, byte-identical. Give the folder as a Windows path with forward slashes.
Needs Python with numpy and Pillow, texconv, and `<extracted>`; **`build.sh` and `install.py` contain hard-coded paths, adjust them first.** `install.py` starts from the existing `.ifo`.
Preview render: `.misc_data/oriental_embassy_preview.png`.

| Script | Makes |
|---|---|
| `atlas.py` | 2048 px atlas of the Orient parts: portal tiles, domes, mashrabiya, banners, crescents (diff/norm/metal/night mask); geometric and floral ornament only, no script |
| `model.py`, `comps.py`, `rdmio.py` | `body` (club with one window bay removed, made symmetrical, rotunda and garden dropped) and `orient` meshes, 4 LODs each |
| `ground.py` | forecourt decal from the club's paving: four lawns, star-tile strips, building shadow |
| `install.py` | cfg, ifo, banner cfg, DDS files |

### Pitfalls found while building it

- **An empty `<Name></Name>` in a cfg must stay on one line.** A pretty-printer that splits it makes a name of whitespace, and a
  named decal is not drawn: the ground is invisible in game.
- The preview renderer (`.misc_data/tools/ornament_icons/scene.js`) caches textures per path. After replacing a DDS, render from a copy
  in a new folder or you see the old picture.
- Give Python Windows drive paths with forward slashes, not Git Bash's `/<drive>/...` form: Git Bash did not convert them (brackets in the mod folder name) and the files landed in the wrong place.

## Previous model (2026-11-10 to 2026-12-28)

Kept because its scripts are still in `.misc_data/tools/oriental_embassy/` (`promote.js`, `ground.js`, `reskin/`) and the lessons are general. The
new model does not use them. Its meshes and textures (`indian_warehouse_*`, `s_ambassador_house03_*`, `s_sultan_residence_*`,
`warehouse_*` in `G/oriental_embassy/`) are deleted.

- `promote.js` built it from the IAAM model `speicherstadt/warehouse_var01.cfg` in the mod's `sbm` folder. That folder was deleted; commit 2525a4ce
  still has it, and promote.js needs it. Dropped then: 6 quay plates `s_footbridge_4x2`, `s_footbridge_wood01_4x1`, market stand, goods piles, harbour crane and
  crate box. Everything was shifted z -1.4 for the 6x4 footprint. `.misc_data/tools/hitbox_fit/fitall.js` added the click boxes (100 % covered).
- Rebuild order was promote.js, ground.js, fitall (promote rewrites cfg and ifo), then `.misc_data/tools/uv_repack` with `embassy_roof.json` and
  `embassy_dome.json`, then set the roof and dome Scales back to 1 with baked meshes (a fix for blurry textures until zoom). promote.js knows
  neither that nor the hand-moved `transporter_spawn` (0, 0, -1.8; it was (-0.75, 0, -0.65), and the doors are at z +-0.78).
- Ground: min-cut quilting of the vanilla `factory_06_ground` herringbone. Clean source rects (630,400)-(1200,1190) and (300,700)-(1200,1190); wider ones
  catch the inner soldier courses as hatched streaks. Building shadow, procedural light kerb with rounded corners, 1536x1040 px over extents
  3.05 x 2.05, BC7, no height map. **Measured normal convention for these decals: R = 127 - k dh/dx, G = 127 + k dh/dy (image y down).**
- Invisible ground: decal and material were named `ground`. In vanilla only conditional decals have names (`dry`/`irrigated` fields,
  `BirdScat`), so a named decal is probably hidden until switched on. Textures, headers and cfg layout were compared with `factory_06` and ruled out. Names blanked, parallax 1.
- Reskin (`reskin/README.md`): walls clean cream limestone, dome Old World verdigris from the vanilla `institution_03` copper sheet with gilded bands, vaults
  Iznik blue/white. `reskin.py` at S=4 gives 2048 px diffuses (roof 2048x1024), normals stay 512.
- `.misc_data/tools/night_glow/masks.json` still has keys for the old maps.
