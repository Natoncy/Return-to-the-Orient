# Return to the Orient

Anno 1800 mod: a new desert region (session Wadi Al Zahir, region Mod3) with nomads and envoys. See `README.md` for the features. Folders: `data/` is the mod, `shared_*/` are bundled submods, `Natoncy_orient_*/` are helper submods, `.misc_data/` holds tools, notes and sources and is not shipped.

## Read before you edit

Open the README of the topic first. It lists the costliest traps and says which file to read.

| You work on | Read |
|---|---|
| ModOps, GUIDs, shared submods, items | `.misc_data/docs/assets-and-guids/README.md` |
| Triggers, build menus, needs, balance, quests, texts | `.misc_data/docs/unlocks-needs-and-quests/README.md` |
| `.cfg`, `.ifo`, `.rdm` files | `.misc_data/docs/model-files/README.md` |
| Converting 1404 models, Blender, makeovers | `.misc_data/docs/model-conversion/README.md` |
| Textures, ground, streets, icons, portraits | `.misc_data/docs/textures-and-icons/README.md` |
| Islands, map, mines, fertilities, weather | `.misc_data/docs/islands-and-maps/README.md` |
| People, animals, carts, voices, music | `.misc_data/docs/feedback-units-and-audio/README.md` |
| One building (palace, lighthouse, embassy, docks, walls, ...) | `.misc_data/docs/orient-buildings/README.md` |
| Checking changes, running repo tools | `.misc_data/docs/tools-and-checks/README.md` |
| Anything about the game itself | `.misc_data/docs/anno-modding/README.md` |

Most folders in `.misc_data/tools/` have a README with usage.

## Rules for every change

- **XML and `.cfg` files are CRLF without BOM.** `sed -i` in Git Bash rewrites them as LF. Use the Edit tool or PowerShell.
- **The brackets in the folder name are wildcards** in PowerShell, globs and git pathspecs. Use `-LiteralPath`.
- **Uncommitted changes you did not make belong to someone else.** Never `git stash`, `checkout` or `reset` to get a baseline. Use a worktree or `git show`.
- **Every `.xml` in a mod is a patch** of a game file, never a replacement.
- "Untested" or "not confirmed in game" in a guide means exactly that. Do not treat it as fact.
- Guides are snapshots. If the files disagree with a guide, trust the files and correct the guide.

## Rules for this mod

- **New GUIDs: 1404000000 to 1404009999 only.** Search all branches and the submods before you claim one. Intetsch uses 1400201xxx.
- **Unlock through triggers and asset pools,** never `DefaultLockedState`. A menu entry alone does not unlock a building.
- **Do not edit third-party submods.** Only those by Natoncy and Intetsch are ours.
- **No electricity in the Orient, and no new teal** in textures.
- **Texts in all 13 languages.** Place names stay in their English form. Skip TextOverride assets.
- **Shipped paths: at most 127 characters** relative to the mod root.

## Check your change

`bash .misc_data/tools/mod_audit/run.sh` from Git Bash. Change the paths at the top of `chain.sh` first. Expected: no warning except the known ebony import dock one. Say clearly what you did not test in the game.

## Keeping the guides current

- When you learn something that would have saved you time, add it to the matching guide in `.misc_data/docs/`, not only to your own memory. Write no personal details, names of people or absolute paths.
- `.misc_data/docs/anno-modding/` is the **same in four repos**, one of them public. Put only facts in it that hold for any Anno 1800 mod, without naming unannounced mods, and copy a change to the other repos you have.
