# Validating patches without the game

How to run ModOps against the vanilla assets offline, and what the results mean.

## The program

The Anno Modding Tools extension (`~/.vscode/extensions/jakobharder.anno-modding-tools-*/external/`) contains the game's own mod loader. It applies patches to the vanilla `assets.xml` in a few seconds.

Since extension 2.6.0 the program is `annomod.exe`:

```
annomod patch 1800 <target.xml> <patch.xml> -m <mod> [-p <mod>]... [-o out.xml | -s] [-v]
annomod diff  1800 <target.xml> <patch.xml> -m <mod>
```

Older versions ship `xmltest.exe` (or `xmltest3.exe`):

```
xmltest.exe -s -v "<extracted>/data/config/export/main/asset/assets.xml" "<mod>/data/config/export/main/asset/assets.xml" -m "<mod>"
xmltest.exe -c diff <vanilla assets.xml> <single patch file> -m "<mod>"
```

- `-s` skips the output file. Leave it out to get the fully patched assets, for example to walk the Orient build menu (asset 25000035, RegionMenu/Mod3). `-o name.xml` sets the file name.
- `-v` prints `[warning] No matching node for Path` with file and line.
- `-p "<mod folder>"` applies a whole mod before the target. The order of the arguments is the order of application.
- xmltest wants options as separate arguments: `-c diff`. Its help text shows `-c=diff`, but that fails with "Invalid argument".
- Without `-o`, xmltest writes `patched.xml` into the current folder. Run it from a temporary folder.
- `Condition="#modid"` cannot be evaluated: the log says "Condition not matching", even if that mod is passed. To test such a patch, copy it without the condition and apply it to an output that contains the other mod's assets.

## More about annomod

- annomod 2.6.0: the two files come first, options after them. Options first fails with "Specify target and patch file".
  (The old xmltest wanted options before the two files.) `-s` and `-o` cannot be combined.
- **Without `-o`, `annomod patch` writes `patched.xml` (about 290 MB) into the current folder.** Always pass `-o` to a
  temporary file.
- It also patches `texts_*.xml` and `.fc` files.
- Zero `[warning]` lines = every ModOp path matched. A mod with shared goods has a fixed baseline of warnings unless the
  shared mods are applied first; note the baseline and compare.
- `-p "<mod folder>"` applies another mod first; repeatable, with a space, not `-p=`:
  - Use a Windows path (`C:/...`). A Git Bash path (`/c/...`, for example from `$PWD`) is ignored without a message.
    With `-v` each applied mod logs `[info] Prepatch:` - look for it.
  - A folder that contains the mod under test is rejected as "Invalid argument". Test a nested shared mod from a copy.
  - Sub-mod folders are not found by themselves: pass each one.
  - Too many `-p` are ignored without a message in xmltest3 (148 paths, about 14,000 characters). About 150 work in
    annomod, 390 exceed the command line. Apply mods in stages: write `stage1.xml`, use it as target of the next run.
- `#modid` conditions are not evaluated offline (xmltest3), so assets added under them are missing.
- `-o` adds about 6 s; measure ModOp time with `-s`.
- `-o` failed in xmltest 2.3.1 in some setups ("Invalid argument", or a crash from another folder).
- Some mods add assets after `</AssetList>`: wrap the output in an extra root element before parsing it.
- Right after a run, Windows can refuse to write a file for a moment (`OSError 22`): retry.
- Many released mods make a good reference set. Some ship a `modinfo.json` that is not valid JSON (stops annomod), and
  folder names can end in a space.
- `assets.xml` is about 289 MB: build an index by GUID instead of searching it again and again.

- Paths that belong to other shared mods only resolve with those mods given as `-p`. Without them they show as warnings.

## Reproducing the game's order

1. Read the load order in `<documents>/log/mod-loader.log`.
2. Apply everything that loads before your mod with `-p`, with your mod as the patch, and write `S1.xml`.
3. Use `S1.xml` as the target for the mods that load after it.

Done this way, the warnings are the same as in the game's log. The order changes with the installed mods.

## Comparing with the last commit

1. Export HEAD into a temporary folder: `git archive HEAD data/config/export <changed submod> modinfo.json | tar -x`.
2. Validate that copy. Pass the folder by its 8.3 short path if it is long. Above 260 characters the validator logs "Failed to open". Short path in PowerShell: `(New-Object -ComObject Scripting.FileSystemObject).GetFolder($p).ShortPath`.
3. Compare the two output files, or the warning lines. Do not compare only the number of warnings.

`git archive` with `:(glob)**/*.xml` silently drops the `[Shared] ...` folders, because brackets are a glob class. A baseline made that way is meaningless.

## Testing Lua without the game

Run the original scripts with a Lua binding for Python (lupa) and a small stand-in for `ts`. Point every path the script
reads (loader log, user profile, home) at a test folder, otherwise it reads the real files of the PC.
