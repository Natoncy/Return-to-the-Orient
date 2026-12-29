# Tools and checks

How to validate the mod, set up the repo tools on your PC, edit files safely, and work with the game files and the exe.

## Read this first

- **Run the audit before a release and after larger asset changes:** `bash .misc_data/tools/mod_audit/run.sh` from Git Bash. The expected result is no warning except the known ebony import dock one. See [audits.md](audits.md).
- **Many tools contain paths of the PC they were written on.** They fail or read nothing on yours until you change them. See [setup.md](setup.md).
- **XML and `.cfg` files are CRLF without BOM in the working copy.** `sed -i` in Git Bash silently rewrites them as LF. See [editing-safely.md](../anno-modding/tools/editing-safely.md).
- **The folder name `[Addon] ...` contains brackets.** They are wildcard characters in PowerShell, git pathspecs and globs. See [editing-safely.md](../anno-modding/tools/editing-safely.md).
- **Several people or Claude sessions may share one checkout.** Never `git stash`, `checkout` or `reset` to get a baseline. Use a separate worktree or `git show`.
- **New shipped paths stay at or below 127 characters** relative to the mod root. See [path-length-budget.md](path-length-budget.md).

## Files

| File | Covers | Read it when |
|---|---|---|
| [setup.md](setup.md) | Hardcoded paths, browser tools | You run a repo tool for the first time |
| [audits.md](audits.md) | Mod audit, load order, XML path check, unused files scan, known harmless results | You check changes or judge a warning |
| [path-length-budget.md](path-length-budget.md) | 127 character limit, rename plan | You add, move or rename files |
| [../anno-modding/tools/](../anno-modding/tools/) | Programs, game data, offline validation, safe editing, save games | You need the general background |
| [../anno-modding/engine-and-exe/](../anno-modding/engine-and-exe/) | Flicker fix DLL, reading the exe | Someone reports flicker, or files do not explain a behaviour |

Most folders in `.misc_data/tools/` have their own `README.md` with usage. The topic folders next to this one explain the background.
