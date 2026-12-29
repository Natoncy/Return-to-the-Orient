# Load order and bundled submods

General rules for any Anno 1800 mod that bundles or depends on shared submods. The examples come from Return to the Orient. Its own submod list and conventions are in [shared-submods.md](https://github.com/Natoncy/Return-to-the-Orient/blob/develop/.misc_data/docs/assets-and-guids/shared-submods.md).

## Load order rules

Seen in `mod-loader.log` (in the `log` folder of the game's documents folder):

- **`ModDependencies` does not order anything.** Only `LoadAfterIds` does.
  - Seen in game: a main mod loaded before all shared product mods it depends on, every ModOp on them hit "No matching node", and the goods had two main factories. Symptom: empty building tooltips (no icon, description, costs). Fix: list the ModIDs in `LoadAfterIds` as well.
- **Check the log first** when a ModOp works offline but not in game: `mod-loader.log` lists the real load order (`[info] Load ... (version, ModID)`) and the warnings of the running game.
- **Undeclared order is not stable.** Adding any mod with a `LoadAfterIds` entry can reshuffle the whole sort. If your ModOps anchor on assets of a submod, name that submod in your `LoadAfterIds`.
  - Example: a small test submod with `LoadAfterIds: [<main mod>]` moved three bundled submods behind the main mod. The main mod's `addNextSibling` anchors on their GUIDs failed, and a whole feature was missing.
- `"LoadAfterIds": ["*"]` puts a mod into the **late phase**, after all others. A nested submod with it, listed in the main mod's `ModDependencies`, can react to other mods.
- Late-phase mods load among themselves in alphabetical order of their **ModID** (not folder or display name; seen in game). A ModID starting with `zzz_` sorts last.
- **Test submods use `"LoadAfterIds": ["*"]`**, never the main mod's ID.
- **Duplicate ModIDs** (several mods bundle the same shared submod): the higher `Version` wins. On a tie the mod.io copy won in the logs seen. A fix to a bundled copy only takes effect with a version bump.
- Patches on assets that load after your main mod find nothing. Put them into a separate submod with `LoadAfterIds` `*`.
- To find hidden order dependencies: list the ModOp targets of your main mod that are defined only in a submod.
- If only the order of entries in a shared list matters, do not add `LoadAfterIds`. Use the order-independent insertion in [modops-and-mod-loader.md](modops-and-mod-loader.md).

Loader documentation: https://jakobharder.github.io/anno-mod-loader/loading-order

## Compatibility without naming other mods

Convention: a mod must work with any known or unknown mod, so no other mod's ID goes into `LoadAfterIds`, exclusion lists or compatibility lists. Exception: shared mods that are deliberately bundled. Solve conflicts with rules that need no knowledge of the other mod: the sort order of the ModID, conditions on the data, marks that several mods agree on. The ModOp patterns for this are in [modops-and-mod-loader.md](modops-and-mod-loader.md).

## Shared product submods

How they are built, their placeholder main factory and the warehouse list: [goods-and-shared-products.md](goods-and-shared-products.md).

## `shared-pools-and-definitions`

- It replaces vanilla building GUIDs in `//ItemEffect/EffectTargets/Item` with pool GUIDs. That only reaches items that are already loaded, so the result depends on the load order.
- If your item should also affect other mods' buildings, name the pool GUID yourself. Examples: indigo pool 1500301958, pearl farm 1010339 -> pool 1500301936.
- If your patch looks for a vanilla GUID in `EffectTargets`, match the pool GUID as well.

## Jakob's shared submods arrive as sources

Submods copied from `jakobharder/anno1800-shared-mods` are **unbuilt**: `.gltf` / `.bin`, `.cf7`, `.cfg.yaml`, `*_diff` / `_rga` / `_height.png`.

- **Symptom:** the building shows only its props. The main mesh is missing (no `rdm/*_lodN.rdm`) and there is grass where its concrete yard should be (no `data/jakob/decals/*.cfg`).
- **Fix:** build them with the `ModBuilder` of the anno-modding-tools VS Code extension. In the Return to the Orient repo `.misc_data/tools/jakob_build` runs it headless; its README covers build, refcheck, meshcheck and mipcheck.
- The extension's texconv output keeps normal-map mips intact (checked), unlike plain texconv.
- Before committing any newly added shared submod, look for `.gltf`, `.cf7` or `.cfg.yaml` files.
- A fresh copy from GitHub overwrites built files with sources again.

## Test submods

- A `-` in front of a nested submod's folder name disables it. A `.` prefix does too. Both were checked in `mod-loader.log`: no Load line for the submod. The loader docs only describe `-`, for top-level mod folders.
- Disable or delete every test submod before a release, and look for empty leftover folders. Git does not see them, but a zip built from the working folder does.
- A new trigger GUID is needed if a running save should pick up a test trigger on load. A trigger that already fired is gone from the save.
