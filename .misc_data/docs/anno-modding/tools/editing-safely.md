# Editing files safely

Line endings, shell traps, shared checkouts, long paths and large pushes.

## Line endings

- The asset XML and `.cfg` files are CRLF without BOM in a Windows checkout with `core.autocrlf=true`. Mixed endings make noisy diffs for the other contributors.
- **`sed -i` in Git Bash rewrites the whole file as LF.** `git diff` still shows only the lines you changed. The only hint is git's warning "LF will be replaced by CRLF".
- Edit with an editor, Claude's Edit tool, or PowerShell:

```powershell
$p = (Resolve-Path -LiteralPath 'data\file.xml').Path
$t = [IO.File]::ReadAllText($p)
$t = $t.Replace('old', 'new')
[IO.File]::WriteAllText($p, $t, (New-Object Text.UTF8Encoding $false))
```

- To restore CRLF, replace `` "`r?`n" `` with `` "`r`n" `` before writing.
- Do not test for CRLF with `grep -q $'\r'` in Git Bash. It has reported LF for CRLF files. Count `\r\n` in Node instead.
- Claude's Write tool creates LF files, so convert new XML files to CRLF. The Edit tool keeps the file's line endings.

## Shell traps

| Trap | What to do |
|---|---|
| Brackets in `[Addon]`, `[Shared]` and `[Product]` are wildcards in PowerShell cmdlets | Use `-LiteralPath`. `Get-Content -Raw <path>` fails without it |
| Brackets are a glob class in git pathspecs | Do not use `:(glob)` for these folders |
| `/c/...` arguments that contain `[Addon]` are not converted for Windows programs. Node then resolves them against the drive root and can write files into a stray `C:\c\...` tree | Pass `C:/...`, for example from `pwd -W` |
| Inline `node -e '...'` and quoted heredocs can lose backslashes, so `/\\/g` arrives as `/\/g` | Put scripts that handle Windows paths or `.cfg` `FileName` values into a file. Use `split('\\').join('/')` or `String.raw` |

## Shared checkout

Several people or Claude sessions may work in the same folder, so uncommitted changes you did not make are normal.

- Never run `git stash`, `git checkout` or `git reset` to get a before/after comparison. It takes other people's uncommitted files away while they are being edited.
- Use `git worktree add`, or copy single files with `git show HEAD:<file>` into a temporary folder.

## Short-lived file errors
`OSError: [Errno 22] Invalid argument` or `WinError 5` while writing into the mods folder means another program (the game, a second build, a scanner) holds the file for a moment. It also happens with the game closed. Retry a moment later, do not run two builds at once, and check that a
failed edit really landed.

## Path length

- The game does not find files whose full path is too long. Windows' limit is 259 characters, and `Anno1800.exe` has no `longPathAware` entry in its manifest, so enabling long paths in Windows does not help. Whether the mod loader adds a `\\?\` prefix is not known.
- The default Ubisoft install takes 74 characters up to and including `mods\`, the Steam default 61. Your mod's folder name comes on top.
- Players also unpack zips in Downloads or nest a mod in another folder, so leave a margin. Return to the Orient aims for at most 230 characters in total on the default Ubisoft install.
- Prefer short folder names. Long chains usually come from converted model packs.
- `.cfg` files name textures as `.psd` or `.png` files that do not exist on disk, because the game loads `_0.dds`. When you move folders, rewrite the folder part of every reference, not only references to existing files.

## Pushing a repo with many binary files
- GitHub refuses pushes above 2 GB, regardless of the size of single files. Several commits with thousands of textures can exceed it.
- Without rewriting commits: upload the new blobs first as trees under 0.9 GB each to temporary tags (`<tree>:refs/tags/tmp-upload-N`), push the branch, delete the tags. 7.7 GB took about 25 minutes, mostly server processing.
- Use `-c gc.auto=0` on fetch and push while there are tens of thousands of loose objects; the automatic gc otherwise blocks for minutes.
- If git hangs silently on push it may be waiting at a credential prompt.
