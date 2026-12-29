# Path length budget

The limit for shipped paths in this repo, and a rename plan that meets it. Line endings, shell traps and working in a shared checkout: [editing-safely.md](../anno-modding/tools/editing-safely.md).

**No shipped path may be longer than 127 characters relative to the mod root.**

- The limit is 230 characters in total for the default Ubisoft install. `C:\Program Files (x86)\Ubisoft\Ubisoft Game Launcher\games\Anno 1800\mods\[Addon] Return to the Orient\` already takes 103. The Steam default takes 90.
- Windows' own limit of 259 would allow 156. The margin is for players who unpack the zip in Downloads or nest the mod in another folder. With a path that is too long, the game does not find the file.
- `Anno1800.exe` has no `longPathAware` entry in its manifest, so enabling long paths in Windows does not help. Whether the mod loader adds a `\\?\` prefix is not known.
- `.misc_data` is not shipped and does not count.

**The current tree does not meet this yet:** 668 files are over the limit, and the longest path has 152 characters. Check it from the mod root in Git Bash:

```bash
find . \( -path ./.git -o -path ./.misc_data -o -path ./.vs -o -path ./.vscode -o -path ./.claude -o -path ./.modcache \) -prune -o -type f -printf '%P\n' | awk '{n=length($0); if(n>127){c++; print n, $0}} END{print c+0, "over"}'
```

For new files, use short folder names rather than long chains such as `iaam/orient/005kustengebaude/...`.

## Renames that would meet the limit

This mapping brought every path to 127 or less in a test, but it is **not applied** in the repo. It moves 1,918 files and rewrites 2,950 references.

Under `data/graphics/buildings/orient/`:

| Now | Shorter |
|---|---|
| `lighthouse/iaam/orient/005kustengebaude/leuchtturm/*` | `lighthouse/*` |
| `lighthouse/iaam/okzident/005kustengebaude/{meerkai,mittlerer_kran}` | `lighthouse/{meerkai,mittlerer_kran}` |
| `lighthouse/iaam/stairs_bridges` | `lighthouse/stairs_bridges` |
| `sbm/iaam/orient/001offenliche_gebaude/{o_speicherstadt,herrenhaus}`, `sbm/iaam/orient/005kustengebaude/kaimauer` | `sbm/<name>` |
| `palm_leaves_module_orient/iaam/orient/003farmen_plantagen/forsthaus` | `palm_leaves_module_orient/forsthaus` |
| `citywall/iaam/orient/007militar/*` | `citywall/*` |
| `airship_platform/airship_landing_platform`, `..._modules` | `airship_platform/platform`, `airship_platform/modules` |
| `scholar_residences/residence_tier06_estate0N` | `scholar_residences/tier06_estate0N` |

Elsewhere:

- Units: `units/orient/inhabitants/residents/residence_colony_02_tier_0N_*` to `residents/t0N_*`, and `production/production_generic_worker_colony_*` to `production/worker_*`. File names stay.
- `1404_import`: two `s_*_ground_diff_0_0_512_512.png` to `s_*_ground_diff.png`.
- Includes: `assets_agriculture_orient_*` and `assets_manufacturer_orient_*` to `assets_orient_*`, `assets_orient_construction_menu_*` to `assets_orient_menu_*`, and guildhouse item files cut at the comma.
- Submod folders, with ModIDs and in-game paths unchanged: `shared_portraits/NN_x`, `shared_importdock/{Natoncy_honey,Taludas_ebony}`, `shared_misc/Taludas`, `shared_misc/general_modules_kurila`, `shared_products/sulfur_lion053`, and `shared_production_silver_bars` to `shared_silver`.

Traps when you move files:

- `.cfg` files name textures as `.psd` or `.png` files that do not exist on disk, because the game loads `_0.dds`. So rewrite the folder part of every reference, not only references to existing files.
- These tools contain paths into the moved folders: `lighthouse_feedback/gen.js`, `lighthouse_beacon/gen_off.js`, `portrait_body`, `mod_audit/chain.sh`, `unlock_editor`, `night_glow/masks.json` and `monument_blueprint`.
- Run the XML path check and the mod audit afterwards.
