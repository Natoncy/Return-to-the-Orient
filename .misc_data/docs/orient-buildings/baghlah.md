# Baghlah, the Orient warship (1404009702)

Warship built in the Oriental Shipyard: asset wiring, hull conversion rules, guns, sails, sinking model.
Prefix: `A/` = `data/config/export/main/asset/assets_includes/`. `<anno1404>` = extracted Anno 1404 data.

Status: model, sails, flag, cannon angles and sinking animation were confirmed in game (2026-12-07/08).

## Asset

- `A/units/assets_ship_orient_war_ship.xml`, template `WarShip`, after the Frigate 100439. Stats = vanilla Frigate, the same way the Dhow mirrors the Clipper. Cost 40 palm planks, 20 sails, 15 weapons.
  Description text 1085 (the Frigate's).
- Pools a sailing warship needs: effect pools 191454, 191455, 191458, 1398, 190608, 193986; AssetPools 700151, 102500; counter pools 700065, 700155, 119965.
- Unlock: shown from game start (vanilla trigger 5329) and at 2.5 (1404000822), unlocked at 2.8 (1404000825, 6000 Envoys), both by GUID. **Not** in pool 1404009701, because that pool unlocks at 2.6. In creative
  trigger 1404000791. Background in [shipyard.md](shipyard.md).
- Texts in 13 languages. Icon `data/graphics/icons/ships/icon_ship_orient_baghlah.png` from `.misc_data/tools/ornament_icons/render_ships.js`, red pennants.

## Graphics

Folder `data/graphics/vehicle/orient/orient_baghlah/`. Tool with README: `.misc_data/tools/baghlah/`; `bash build.sh install` rebuilds byte-identically from `<anno1404>` `units/ships/south/cannon_warship`.
The scripts contain hard-coded data and tool paths.

- 1404 `s_cannon_warship_lod2` is the HIGH LOD, lod0 the low one (the Dhow uses 1404 lod0).
- Coordinates: `(x, y, z) -> (-z, y, x) * 1.3`, bow at +x. The mirrored variant sets the sails the other way round than the Dhow and shows them edge-on in the icon.
- **UVs: use the v that `evegr2toobj` writes, no `1 - v`,** for these 1404 ship meshes. A flipped v looked plausible (planks everywhere) but lost the gold shields and discs. **Compare a converted model with
  a picture of the original before installing it.**
- Alpha test on the rig material (`cAlphaRef` on ShaderID 8) is a guess; only 9 tiny rig triangles need it.
- `rdm4-bin` writes one MeshInstance per glTF primitive, and also skin and animation rdms (`-s -a`). It writes a garbage bounding box into the Meta entry; `install.js` fixes that for the hull.

### Sails

- The Dhow's cloth rdms are templates; only vertices were moved to the corners of the 1404 sails. Textures and night-glow mask are shared with the Dhow, so changing them changes both ships.
- Cloth vertex colour ff = pinned (yard and foot), 55/64 = free.
- Rebuilding a sail resets its player-logo UV; `build.sh` re-applies `.misc_data/tools/sail_logo` afterwards.

### Guns

- 7 guns per side: 3 from the 1404 mesh plus 4 copies of that gun. Fire comes from `shootLeft_n` (+z) and `shootRight_n` (-z) dummies in the `.ifo` plus the asset's `Attacker`.
- **Symptom:** with 7+7 own dummies at the muzzles the ship attacked bow-on like a gunboat, although asset, `ShootingTracking` (default Side; gunboat Front) and dummy rotations matched the Frigate, which turns broadside.
- **What the exe does** (function 0x140CAB4A0): it collects `shootFront/Left/Right/Turret` dummies by name, copies only their positions (rotation is ignored) and sorts them.
- **Fix, confirmed in game:** the Frigate's 40 shoot dummies copied verbatim (`gen_cfg.js`). Cost: some flashes start inside the hull or at the stern. Which layout property matters is unknown (count 20 vs 7, aft-biased
  centroid -0.75 vs 0, height 0.6 vs 1.0 m).

### Sinking model

- `rdm/baghlah_death_lod0.rdm` and `anims/baghlah_death_01.rdm` are Intetsch's model (1404 wreck pieces, 15 bones, 8.3 s, commit 40e4f008). `build.sh` does not touch them.
- The first export was at 1404 scale (1/1.3) and mirrored across z. `node fit_death.js death.rdm anim.rdm --scale 1.3 --mirror-z` fixed it (mean distance to the hull 0.043 -> 0.012 m); `--check-only` measures without installing.
- rdm4's own tangents came out mixed, so the script writes the vanilla frame: G = -dP/du, B = -dP/dv, as in `frigate_destructio.rdm`.
