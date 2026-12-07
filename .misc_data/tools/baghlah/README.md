# baghlah: the Orient warship's graphics

Rebuilds `data/graphics/vehicle/orient/orient_baghlah/` (Baghlah, asset 1404009702) from the Anno 1404 Orient warship
`D:\anno_data\1404\data\graphics\units\ships\south\cannon_warship`. The Dhow's cfg/ifo and sail rdms are the templates.

```
bash build.sh            # everything into work/stage/ (work/ is not in git)
bash build.sh install    # ... and copy it into the mod
node ../ornament_icons/render_ships.js --only orient_baghlah --install   # the icon
```

Needs Node, `C:\tools\evegr2toobj.exe`, `rdm4-bin.exe`, `texconv.exe`. A rebuild gives byte-identical files.

| Script | Does |
|---|---|
| `lib.js` | obj reader, 1404 → Anno 1800 coordinates: `(x, y, z) → (−z, y, x) · 1.3`. The bow is +x, as on the Dhow. |
| `build_hull.js` | `s_cannon_warship_lod2` (the 1404 high LOD) → triangles with three materials: 0 deck and superstructure (water cutout), 1 outer hull, keel, rudder (no cutout), 2 rig. Adds the extra guns, see below. Writes `hull_tris.json` with the muzzle positions. |
| `gltfw.js` | triangles → glTF, one primitive per material; `rdm4-bin` turns that into one rdm with one MeshInstance each. |
| `build_death.js` | the sinking model: the same mesh cut into five rigid pieces (stern, mid, bow, mizzen, main mast), one bone each, and a generated 10.4 s break-and-sink animation (`MOVE`). |
| `build_sails.js` | the three cloth sails. The Dhow's sail rdms are the templates (7×7 grid, UVs, pinned edges, indices); only positions, normals and tangents are rewritten to the corners of the 1404 sail cloths, so the sails hang on this ship's yards and forestay. Writes the cfg transforms to `out/sails.json`. |
| `gen_cfg.js` | Dhow cfg/ifo → Baghlah cfg/ifo: meshes, materials, sails, two mast collision cylinders, two flags, lanterns, `shootLeft_n` / `shootRight_n` dummies, hitbox. The Dhow's deck cargo props are dropped. |
| `mktex.js` | texture grade; `build.sh` encodes BC7 `_0.._2` with `-sepalpha`. |
| `install.js` | copies the stage into the mod and writes the real bounding boxes into the two model rdms. |

## Guns

The 1404 mesh has three small deck guns per side amidships. `build_hull.js` copies that gun four more times per side
(`GUNS` default: two with carriage over the shields under the fore roof, two barrels through the aft castle wall), so the
ship has 7 guns per side. Each entry is `[x, y, withCarriage, yProbe, out]`: the barrel is pushed `out` metres past the
hull skin found at `(x, yProbe)`. The `.ifo` gets one `shootLeft_n` (+z) / `shootRight_n` (−z) dummy per muzzle; the game
fires the Attacker's muzzle effects from those.

## Sails and the player logo

The sails use the Dhow's cloth textures (`orient_cargo_ship/maps/s_cannon_trading_ship_sail_diff` and `_dye`) and its
night-glow mask, so those files are shared. The main sail carries the player logo: `build.sh` runs
`../sail_logo/sail_logo.js apply … 2 --at 0.45,0.9 --size 1.2 --view +x` after every rebuild (override with `LOGO_AT`,
`LOGO_SIZE`), because rebuilding the sail resets its logo UV to the Dhow's.
