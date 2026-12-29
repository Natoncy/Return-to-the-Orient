# Reading Anno1800.exe when files do not explain the behaviour
How to disassemble the game with Visual Studio's dumpbin, and the functions already located (terrain, ocean, fog, minimap, air blockers, lighting).

`<game>` = the Anno 1800 install folder. All addresses are virtual addresses (image base `140000000`) of
`<game>/Bin/Win64/Anno1800.exe`, build with PE timestamp 2024-11-11 (the file on disk is dated 2024-12-05). They are wrong for any other build: find the code again by its strings.

## When to do this
- When neither the asset XML, the vanilla files nor the shader sources (`data/shaders`) explain something. Several rounds of
  guessing about one fault (vanishing ocean) all missed; one session of reading the code gave the exact rule and a way to
  check a cure offline. Look for the code before proposing a cause or asking for in-game test variants.
- Search the non-XML files too (`.ifo`, `.cfg`, `.fc`, gamedata) before saying "no object can do this": the airship
  blocker lives only in `.ifo` files.

## Method
- Program: 430 MB. Sections: `.text` rva 1000 (code), `.xtext` rva 4EC9000 (read-only data: constants, strings), `.text1`
  rva 682D000 (320 MB of further code). Some `.text` functions are only a `jmp` into `.text1`; still readable.
- Names of serialized fields (`ActiveMap`, `CoarseHeightMap`, `MinYArray`) are plain strings. RTTI class names are
  scrambled (`.?AVONE`), so they do not tell what a caller is.
- Disassemble a range (a few seconds per call; dumpbin comes with the Visual Studio C++ tools):

```
dumpbin /nologo /disasm:nobytes /range:0x<from>,0x<to> Anno1800.exe
```
  From Git Bash, set `MSYS_NO_PATHCONV=1` and write the switches with `-`. Otherwise `/nologo` is turned into a file path.
- Finding code: search the file for a constant or string (Python `mmap`), turn the file offset into an rva with the section
  table, then scan the code sections for 4 bytes whose rip-relative target (`rva + 4 + disp32`) is that address. Callers of a
  function the same way (the byte before is `E8` or `E9`). Expect many false hits: disassemble around each.
- Floats: read the 4 bytes at the address used by e.g. `comiss xmm, [addr]`.

## More search hints
- Read only: never change the exe on disk. It is copy-protected, and Steam or Ubisoft Connect flags or restores a changed file. Prefer data mods or config changes.
- Strings are in `.xtext` (file offset 0x4EC8600 = rva 0x4EC9000), not in `.rdata`.
- Name lookups appear as `lea r, [str]; mov [rsp+..], len`, passed to one getter.
- For larger searches, map the exe into memory with Python and numpy. A scan of `.text` for one target takes about 3 seconds. Function bounds come from the exception directory. There is no section named `.pdata`.
- The same scan finds GUIDs that are fixed in the exe.

## Located functions
| Area | Address | What |
|---|---|---|
| Ocean | 141EC4F5F | quadtree set-up; top square centred on the camera position ([cam+10h], [cam+18h]), snapped |
| Ocean | 141EC7A50 / 141EC6E50 / 141EC71B0 | buildNodeList / node visibility test / coverage estimate (NVIDIA Ocean sample; 16-point table at file offset 52061C0) |
| Ocean | 141E42170 | node constructor (clamps the test level) |
| Water info manager | 141D19000 | composes the session's WaterInfos / WaterFlow from the islands' active cells |
| Water info manager | 141D19B80 | builds the per-level "is there water" table |
| Terrain manager | 141DCCAD0 / 141DCCF90 | island at a point (chunk index map) / height at a point (-12 where no island) |
| Terrain manager | 141DCDE40 | chunk index map builder |
| Terrain manager | 14F9A08F0 | session height texture builder |
| Island terrain | 141DD9610 | IsCellActive (ActiveMap at +298h) |
| Island terrain | 141DD87C0 | GetHeight (CoarseHeightMap at +270h..+280h) |
| Island terrain | 141DBFB0B | the updater that calls all of it when islands load |
| Gameplay | 14116DDA0 | gameplay GetHeight (110+ calling functions) |
| Trade route map | 1427EA9D0 | picture loader |
| Minimap | 140289040 | terrain texture |
| Minimap | 1408C2E40, 14090C5D0, 1409324E0 | owner layer |
| Minimap | 1408C35B0 / 1408C3610 | owner colour / layer blend |
| Weather | 141E74050 | weather colours: strength = max(rain, snow) x WeatherFogDensity |
| Lighting | 141DFC590 | loads the lighting profiles; called at program start (14031D984) and at 1403C054D when the mod scan 1400A6C60-1400A6E13 flagged a file |
| Fog of war | 1410DA860, 1410DAF20, 1410DCBE0, 1410DC3C0 | re-hiding, class set-up, distance field, update |
| Fog of war | 142350370, 14153F6BD, 1410D8280, 1410DC5E0 | FogOfWarSpecialDiscovery reader, spawn action, circle, "is the marker near fog" test |
| Airship blocking | 141BE2C80, 141BE1550, 1402140A0, 140D05260 | path planner painted per rectangle of a 128-tile grid |
| Object height for shaders | 141CAB03E..141CAB263 | packs the height into 15 bits (see [building-height-above-60.md](building-height-above-60.md)) |
| Object matrix | 141CABDE0 | world matrix from the model position (+70h / +74h / +78h) |

## Layout
| Section | Content |
|---|---|
| `.text` | RVA 0x1000, file offset 0x600, size 0x4EC8000 (78.8 MB). Normal readable x64 code |
| `.text1` | about 306 MB, copy protection and obfuscated code. Some relocated game code in it is plain |
| `.xtls` | entry point |
| exception directory | RVA 0x19A52000, 279,568 entries: 207,674 real functions in `.text`, about 63,000 chained fragments, 8,900 in `.text1`. There is no section named `.pdata` |

- About 26,000 small leaf functions are not in the exception directory. Find them through call targets and relocation pointers.
- No symbols, no PDB path, RTTI names stripped. About 15,000 functions can be named from log strings of the form `ns::Class::Method: text` they refer to.
- Game code is only in `Anno1800.exe` and `dbdata.dll`. Everything else in `<game>/Bin/Win64` is third-party (CEF, Bink, Steam, Ubisoft, Python 3.5, Aftermath, AGS).

## Hardcoded GUIDs, strings and the image base
- **Hardcoded GUID:** search `.text` for the 4-byte little-endian value, then look up the function in the exception directory. A full scan found 836 hardcoded asset GUIDs. Examples: palace 249947 about 40 times, world map session 180039 about 80 times.
- **Strings:** search for RIP-relative references to the string's address.
- **Disassembler:** Visual Studio's `dumpbin /nologo /disasm /range:0xLO,0xHI Anno1800.exe` is enough.
- `LOAD_LIBRARY_AS_IMAGE_RESOURCE` maps the exe already relocated to its random base. The header's ImageBase is then that base, not 0x140000000.

## DLL proxies
The game loads these from `<game>/Bin/Win64` before the system copies, so different tools can coexist, one per name:

| Name | Why it loads |
|---|---|
| `version.dll` | statically imported (3 functions) and not a KnownDLL |
| `d3d11.dll` | the game imports `D3D11CreateDevice` |
| `d3d12.dll` | loaded in DX11 mode too, because the game creates a D3D12 device at startup |

## Hooking many functions
Design of a call counter that passed offline tests. **Not run in the game**; whether the copy protection tolerates about 216,000 changed function entries, and the cost in fps, is unknown.
- Thunk = increment counter, the moved prologue instructions, jump back. Enter by jump, not call, so stacks stay untouched.
- Move only prologue instructions, checked against the unwind codes, or a single first instruction.
- 4-byte prologues (`sub rsp,28h`) can be entered through the 5 padding bytes in front of the function (`EB F9` at the entry). About 8,300 short functions without padding cannot be hooked.
- A sampling thread needs its own stack unwinder. `RtlLookupFunctionEntry` takes a lock and can deadlock while threads are suspended. Weight the samples by `QueryThreadCycleTime` differences.
