# Cloning vanilla assets with BaseAssetGUID

What a `BaseAssetGUID` clone inherits, where it has to sit in the file, and how to find clones that still carry vanilla models or foreign workforce.

## The clone must come after its base

- **Symptom:** the building shows only its name (from `texts_*.xml`), a broken icon and no tooltip. It cannot be built, not even in creative mode, or it is simply missing from a menu.
- **Cause:** a `BaseAssetGUID` only resolves against assets that come **earlier** in the patched assets.xml.
- **Fix:** anchor the clone on its own base:

```xml
<ModOp Type="addNextSibling" GUID="117743">   <!-- same GUID as the BaseAssetGUID -->
    <Asset>
        <BaseAssetGUID>117743</BaseAssetGUID>
```

Evidence:

- Agate Collector 1404003903 (base 117743) was first anchored on the mod's clay pit 1404001285. That sits at about line 569,000 of the patched file, while 117743 sits at about 3,350,000. Anchoring on 117743 fixed it. Its work area is anchored on 120274.
- Harbour towers 1404004112-114 (bases 823, 4799, 743) were anchored too early as one group. The Fire, Armor Pierce and FlaK towers were missing from the Orient harbour menus while Puckle and Cannon showed. This was confirmed in game and fixed by one ModOp per base.

Check: patch the assets with line numbers kept and compare the line of each clone with the line of its base.

State of Return to the Orient on 2026-12-29: of 162 clones, one still has a vanilla anchor before its base. It is quest walker **1404001664** (anchor 153293, base 118780). Whether it is broken in game has not been tested.

## A clone inherits everything it does not override, silently

A clone without an `<Object>` node uses the base's `Object/Variations/Item/Filename`. No path appears anywhere in the mod's files, so searching for `.cfg` misses it. The Orient oil chain was invisible to such a search for that reason: Oil Harbor I-IV 1404000867-870, Oil Storage 1404000873, Oil Heavy Industry 1404000874, Oil Pump 1404000875. The harbour later got its own cfgs, meshes and textures in `harbor_orient_04`, and the plant and pump have `heavy_orient_01`.

Other things clones inherit without notice:

| Inherited | Effect | Where |
|---|---|---|
| `Blocking/GroundDecalAsset` + `GroundDecalInvisible` | The Enbesa quay under an Orient harbour building | [buildings-quays-rails-monuments.md](buildings-quays-rails-monuments.md) |
| `Slot/WorkArea` | The base's far-bank station and channel bridge | [river-slots.md](river-slots.md) |
| Workforce | Enbesa Shepherds | Below |

### Find every building that renders with a vanilla model

Fast and complete way:

1. Build the fully patched assets (`.misc_data/tools/mod_audit/chain.sh` in the Return to the Orient repo, order taken from `mod-loader.log` by ModID).
2. Resolve the `BaseAssetGUID` chains in that file and read the effective `Object/Variations`.

Without a patched file:

1. Parse the mod's `<Asset>` blocks. Collect those with a `BaseAssetGUID` and no `Object/Variations/Item/Filename` of their own.
2. Resolve each base GUID in the vanilla assets.xml (289 MB; `.misc_data/_original_assets.xml`) and read *its* `Object/Variations`. Stream the file line by line with an `<Asset>` / `</Asset>` depth stack. It is pretty-printed, one tag per line.

Traps:

- Strip XML comments first, or disabled ModOps count as live.
- Exclude `.misc_data/`. Its vanilla dumps turn 1,700 assets into 107,000.
- A path missing from `data/graphics/` may be shipped by a submod folder. Compare on the substring from `data/` onward, not on the repo-relative path.
- A cfg counts as ours only if its path relative to a `modinfo.json` root starts with `data/`. A `.vanilla/` folder in a source submod holds vanilla-path reference copies that the game never loads.
- cfgs mix `data\...` and `data/...`. Normalise before checking which meshes and textures are local.
- A local cfg path can still be a vanilla look. When checked in October 2026, `harbor_orient_05.cfg` (Oil Storage) was line for line the Enbesa `harbor_15_colony_02/harbor_15.cfg`, and the olive and chickpea fields were caoutchouc and sugar-cane fields with the plants sunk.

Buildings still on vanilla cfgs at that check: Kahina harbour (reskinned since, see `data/graphics/buildings/orient/kahina`), Wooden Bridge, Pier / Advanced Pier / Repair Crane, Marketstall Blank (`mall_04`), the silver deposit slot, and all creative copies 1404004510-574 (on purpose).

### Pointing a clone at your own model copy

- The new `<Object>` needs a sibling `<Mesh/>`. Without it the inherited mesh data stays.
- Copying a vanilla model into `data/graphics/buildings/orient/` only needs the `.cfg`, `.ifo` and `.fc`. Every mesh, texture and prop path inside a vanilla `.cfg` is absolute, so the copy works untouched. You can localise single `rdm` / `maps` lines later as you re-skin. `coastal_orient_01` was built that way.

## Enbesa farm modules demand Shepherds

- **Symptom:** an Orient farm module asks for Shepherds in game, although the patched data shows no workforce at all.
- **Cause:** seen on clones of Africa `BuffFactoryModule` assets whose vanilla `<Maintenance />` is empty: tractor 119026, fertiliser silo 25242, Teff silo 119025. Without a `Maintenance` of its own, the clone uses Shepherd workforce.
- An XML scan for foreign workforce GUIDs does not find this.
- **Fix:** write an explicit `<Maintenance>` in every Orient clone of a building or module from another region. Use Nomads 1404000012 or Envoys 1404000013.

```xml
<Maintenance>
    <Maintenances>
        <Item><Product>1010017</Product><Amount>10</Amount><InactiveAmount>5</InactiveAmount></Item>
        <Item><Product>1404000012</Product><Amount>5</Amount></Item>
    </Maintenances>
</Maintenance>
```

The tractor 1404005010, fertiliser silo 1404005007 (used by every Orient crop farm) and camel farm silo 1404003400 have this block. For the two silos the fix is untested in game.

Audit idea: list the clones with region Mod3 whose base region is not Mod3 and that have no `Maintenance` of their own. Towers and harbour clones without workforce were left alone on purpose.
