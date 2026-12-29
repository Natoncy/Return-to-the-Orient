# Programs and extracted game data

Placeholders, the extracted vanilla files, and the external programs used for Anno 1800 modding, with their traps.

## Placeholders used in these guides

| Placeholder | Meaning |
|---|---|
| `<game>` | Anno 1800 install folder (contains `Bin/Win64/Anno1800.exe` and `maindata/`) |
| `<extracted>` | Folder with the extracted vanilla files. It contains `data/...` with the same paths as in the game |
| `<anno1404>` | Extracted Anno 1404 data |
| `<mods>` | The game's `mods` folder |
| `<documents>` | `Documents/Anno 1800` (config, logs, save games) |

## Extracted vanilla data

- Look in `<extracted>` first. It is much faster than unpacking an archive.
- If the same folder is also the data root of the Blender add-on, it is not purely vanilla. It can then hold working copies of mod graphics (`data/graphics/buildings/orient`, `data/graphics/1404_import`, `1404_import_old`) and generated `.glb` files next to vanilla `.rdm` files. Exclude those when you search for vanilla patterns.
- The archives are `<game>/maindata/data*.rda`. Higher-numbered archives override lower ones.

### Reading an `.rda` from PowerShell

1. Copy the RDAExplorer 1.4.0.0 files to a local folder and `Unblock-File` them. Otherwise .NET throws `0x80131515`.
2. `Add-Type -Path AnnoRDA.dll`
3. `(New-Object AnnoRDA.Loader.ContainerFileLoader).Load(path)`. `Load` is an instance method, not a static one.
4. Walk `.Root.Folders` and `.Files`. Get the bytes with `file.ContentsSource.GetReadStream()`.

The same method opens save games.

## External programs

| Program | Used for |
|---|---|
| Git Bash, Node.js | Most scripts. Node needs `C:/...` paths |
| Python 3.12 with Pillow and numpy | Image and geometry work |
| Anno Modding Tools extension for VS Code (jakobharder) | `annomod.exe` or `xmltest.exe`, `rdm4-bin.exe` |
| texconv, annotex, RdaConsole, rdm4-bin, AnnoFCConverter | Textures, archives, models, `.fc` files |
| GIMP 2.10 | The scripting host used for `.xcf` files |

ImageMagick is not used.

### GIMP without its window

```
gimp-console-2.10.exe -idf --batch-interpreter python-fu-eval -b "execfile(r'script.py')" -b "pdb.gimp_quit(1)"
```

- It can dump `.xcf` layers and save layers back.
- Its bundled librsvg turns SVG into pixels through `pdb.file_svg_load`.

## Format converters

| Tool | Use |
|---|---|
| `rdm4-bin` | rdm <-> glTF; limits in the mesh guide |
| `annomod fc --decode`, `AnnoFCConverter` (`-w` writes) | `.fc` <-> text (`.cf7`) |
| `annomod rdp --decode` | particle files |
| `texconv` | PNG <-> DDS (BC7) |
| `annotex` | UI textures (`-f=diff -l=4` for portrait tiles) |

## FileDBReader

Converts `.a7tinfo` / `.a7minfo` and similar files to XML and back:
`FileDBReader.exe decompress ...`, `compress -c 1 -i FileFormats/a7tinfo.xml`. The environment variable some tools expect
(`FileDBReader`) holds the folder, not the exe. `.a7m` island files are RDA 2.2 archives; a script of one's own can read
and rewrite them byte-identically; RdaConsole works too. AnnoMapEditor is open source and a good reference for map templates.

## Blender

- Headless runs (`blender -b --factory-startup --python script.py -- args`) are the most reliable way: no add-on, repeatable, scriptable.
- Mesh and bake pitfalls are listed in the guide on making models that look vanilla.
- A Blender MCP bridge drives a running Blender. Its calls time out after 180 s: start long steps from `bpy.app.timers`, keep the state in `bpy.app.driver_namespace` and poll. Blender must be running first; the add-on starts its server. Add-on and server versions may differ, then some libraries are switched off.

## Generating a 3D model (Tripo and similar)

- The official MCP server is the npm package `tripo-cli` (needs Node 22.12 or newer), started as `tripo mcp`. Login is a browser device code (`tripo login`), so no key has to be stored. Analytics can be switched off with `TRIPO_ANALYTICS_ENABLED=0`. New tools appear only in a new session.
- API credits are separate from the web studio's credits. Order of cost when this was written: text to 3D 10 credits, 20 textured; image to 3D 20 / 30; low-poly +10; quads +5; conversion 5 to 10; retopology 10 to 40. `--dry-run` estimates; failed tasks were not charged. Check current prices.
- A generated mesh still has to be fitted: scale to the plot, own `.cfg` / `.ifo`, four levels of detail, the four texture maps.
- Tripo route used once: put the generated model into a donor's files, mirrored on conversion. Fully scripted models need no mirroring (see mesh conventions).

## Generated icons

- Ask for aspect ratio 1:1, about 1K, and a transparent background; the defaults are often 16:9 and opaque.
- One master per good, kept unfiltered; conversion and style filter run from the master. See the goods icons guide.

## Desktop app and AppData

If the assistant runs in the Claude desktop app for Windows (an MSIX package), its shells' writes to `%APPDATA%` are redirected into the package's own `LocalCache\Roaming`. A normal terminal does not see them. Install command-line tools **outside** AppData, for example `npm install -g --prefix <tools folder> <package>`. The user's home folder itself is not redirected.

## Python notes

- Pillow / numpy installed in the user site-packages: `python -I` cannot import them, `python -P` can.
- `glob` fails on folders whose name contains `[Addon]`: square brackets are a character class. Use `os.listdir` or `glob.escape`.
- scipy and OpenCV are not needed for any of the methods described here.

## Sound

`ffmpeg` on Windows wants Windows paths, not `/c/...`. `vgmstream` decodes the `.wem` files of vanilla banks, for example
to measure loudness.
