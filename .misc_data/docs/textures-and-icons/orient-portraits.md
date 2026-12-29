# Orient portraits: submods, Nomad and Envoy meshes

Which portraits are in this repo, how the submods are organised, and how the Nomad and Envoy portraits are built. General rules: [portraits-general.md](../anno-modding/textures-and-icons/portraits-general.md).

## Submod layout

- Each portrait is its own submod in `shared_portraits/Natoncy_portrait_1404_<nn>_<short>`, bundled by `shared_portraits/modinfo.json`, on which the main mod depends.
- This repo holds **26-33**: nomad, envoy, al_zahir, sultan, assassin, caravanserai, alchemist, scholar. Of the 36 in the set (34 converted from 1404: 32 base game, 2 Venice addon), 01-25 and 34-36 were removed from this repo (commit `17cf3283`).
- **Folder name and ModID differ.** ModIDs keep the old form `natoncy_player_portrait_1404_<nn>_<id>`, for example folder `Natoncy_portrait_1404_30_assassin`, ModID `natoncy_player_portrait_1404_30_assassine_keeper`.
- GUIDs: Nomad 1404000154, Envoy 1404000155, the others from 1404004600-633. Nomad and Envoy keep their older asset, tile and graphics names (`orient_resident_portrait01/02`, `orient_portrait_*`, `resident_orient_tier01/02`; fields assetName/icon/graphics in `picker.json`).
- **The Nomad and Envoy submods are required:** the resident profiles and three Envoy quest DecisionPortraits use their GUIDs. A missing dependency only logs a warning.
- Each submod inserts its own picker entry independent of load order. Checked with xmltest, not seen in game.
- The picker order is grouped by hand (AI Easy/Medium/Hard, Occident and Orient by population level, traders, neutral powers, Corsairs, Venetians; Nomad and Envoy open the Orient group). Its only source is `.misc_data/tools/portrait_1404/picker.json`. Never rebuild the order from the conversion manifest; that once overwrote a hand-made grouping.
- **Do not run `portrait_1404/submods.js` on this repo as it is.** It still writes all 36 submods under the old folder names into the mod root and edits the main modinfo dependencies. Update it first. It writes only changed files, because a git client can lock `modinfo.json`.
- This mod's player logos: `assets_includes/profiles/assets_orient_player_logos.xml`.
- The converted 1404 portraits have not been seen in game yet.

## Nomad and Envoy meshes

Files: `shared_portraits/Natoncy_portrait_1404_26_nomad` and `_27_envoy`, under `data/graphics/portraits/orient/resident_orient_tier01` / `02`. 1404 sources are in `.misc_data/data/graphics/Portraits/`. Used by `profiles/assets_orient_nomads.xml` and `assets_orient_envoys.xml`.
The original chain is `.misc_data/data/graphics/Portraits/originals/import_*_from_cn6_na2.bat`; a headless rerun reproduces the shipped files byte for byte.

- **Axes in mesh space:** +Z is world down, -Y is the face direction, X is left/right. The cfg's ORIENTATION_TRANSFORM maps mesh +Z to world -Y and yaws the figure about 20°.
- Each bust is an **open, front-facing shell**: no back, no bottom cap. Both end in a 7-vertex bottom edge (the lowest surface point at each angle; hems hanging in mid-air sit above it).
- Head and face are weighted to `Bone_Head` and facial bones; from the shoulders down it is `neutral_bone` weight 1. In the animations `neutral_bone` stays at rest and `root` at identity.
- The Nomad's `Bone_cloth_Left` was a mirrored bone; its weights were removed by hand. The shipped Nomad also keeps about 1.5 units of face drift from its 1.08 head scale. That is accepted: do not redo it.

### Lower body

- A second, static MODEL per cfg: `rdm/*_body.rdm` (`P4h_N4b_G4b_B4b_T2h`, NumBonesPerVertex 0, no Animations) with its own 1024x512 `maps/*_body_diff`. Bounds of cfg and ifo grown in Y to -6.6.
- Shape: the bust's bottom edge **extruded straight down** to the hips, in rows with checkerboard triangles, back open. Shaped torsos and arms were tried and rejected ("missing arms", a second pair of shoulders, too wide, too narrow, then an A-line).
- Rebuild with `bash build.sh` in `.misc_data/tools/portrait_body` (reproduces the shipped files byte for byte). `patchcfg.js` adds the MODEL to a clean cfg once. Change length, sash, braids or cape through `CFG` in `body.js` and the styles in `bake.js`.
- Texture rules: the Nomad's robe folds continue the bust's folds (sampled just above the rim), densely sampled with grain, otherwise it looks blurry. The Envoy's kaftan has horizontal folds lifted to the shirt's brightness; its braids are tone-mapped to the bust braids, because the raw frieze is too dark. Braids, belt and sash stay.
- Placement: Nomad Position.y -0.5, Envoy -0.78 in both models (at 0 it stood ~77 px higher in the profile screen). Eyes sit at world y 2.95.
- Not verified in game: whether the portrait camera shows the hips, and whether the larger bounds change the framing.
- Picker tiles: `portrait_body/icon.js` (256 px, bust + body). After a tile change rerun the population icons ([orient-icons.md](orient-icons.md)).
