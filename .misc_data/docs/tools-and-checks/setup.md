# Setting up the repo tools

What the scripts in `.misc_data/tools/` need, and what to change before they run on your PC. Programs, placeholders and the extracted game data: [programs-and-game-data.md](../anno-modding/tools/programs-and-game-data.md).

## Hardcoded paths

Many scripts name the mod folder, the extracted game data or `texconv` by an absolute path. Search the tool's folder for a drive letter before you run it, for example:

```powershell
Get-ChildItem .misc_data/tools/mod_audit -File | Select-String -Pattern '[A-Z]:[\\/]'
```

- `mod_audit/chain.sh`: `R=` is the mod root and `V=` the vanilla `assets.xml`. The mod root must be in Windows style (`C:/...`). With the Git Bash form (`/c/...`) the validator logs "Failed to open" and reports 0 warnings, which looks like a pass.
- `xml_path_check/run.sh` and `unused_files/run.sh`: the `cd` to the extracted data, used once to build `unused_files/out/vanilla_files.txt`.
- Shared helpers: `night_glow/lib.js`, `window_lights/lib.js`, `need_balance/lib.js`, `terrain_bake/common.js`.
- Some scripts pin a version of the Anno Modding Tools extension in the path to `rdm4-bin.exe`. Point them at the version you have.
- The icon `.xcf` sources are in `.misc_data/shared mod data/`.

## Local browser tools

Start with `node` from the mod root, then open `http://localhost:<port>`:

| Script | Port | Purpose |
|---|---|---|
| `.misc_data/tools/recipe_art/server.js` | 8765 | Recipe book art |
| `.misc_data/tools/unlock_editor/server.js` | 8767 | Unlock editor |
| `.misc_data/tools/night_glow/painter.js` | 8768 | Night glow mask painter |
