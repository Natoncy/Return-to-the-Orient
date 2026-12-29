# Looking up vanilla data and mod folders

Scope: where to find what a field means, how the loader treats folders and files, and small script traps. `<extracted>` = unpacked vanilla data, `<game>` = install folder, `<documents>` = the "Anno 1800" folder in the Windows Documents folder.

## Finding out what a field does
- Search `<extracted>/config/export/main/asset/properties-toolone.xml` first. It is the editor's schema and has a `<Description>` for many fields. `properties.xml` lacks them but has the defaults.
- `assets.xml` and `templates.xml` are in the same folder, texts in `config/gui`, shader sources in `shaders/fx` and `shaders/include`.
- `datasets.xml` lists enums, but editing it does not extend them (see [regions-and-enums.md](../sessions-and-world-map/regions-and-enums.md)).

## Mod folders and loader
- The loader reads `<documents>/mods` and `<game>/mods`. With the same ModID in both it loads only one copy; seen once: the one in the game folder. A stale copy there hides the version you edit.
- mod.io mods live in the public mod.io folder of Windows, under game ID 4169.
- Loader log: `<documents>/log/mod-loader.log`.
- A mod's `.xml` is always a patch of a game file. New engine files need another extension plus a `.xml.lnk`.

## Script traps
- Python's `open(path, "w", newline=<invalid value>)` empties the file before it raises the error.
- Run scripts that read downloaded mods or archives with `python -I`, and read zip members in memory instead of unpacking.
