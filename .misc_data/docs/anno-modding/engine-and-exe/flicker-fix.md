# Flicker fix DLL

What the separate AnnoDescriptorFix DLL does and what tests showed. How to read the exe: [reading-the-exe.md](reading-the-exe.md).

## AnnoDescriptorFix

"The flicker fix" is a `d3d12.dll` proxy that patches `Anno1800.exe` (build 2024-11-11) in memory. It is **not part of any mod**. The source is [Natoncy/Anno-1800-DLL-Flicker-Fix](https://github.com/Natoncy/Anno-1800-DLL-Flicker-Fix).

- Installed as `<game>/Bin/Win64/d3d12.dll`. To turn it off, remove the file.
- The DLL also loads when the game runs in DX11, because the game creates a D3D12 device at startup. The DirectX version is `DeviceType` in `<documents>/config/engine.ini`.
- The final version is 1.6.0. All values are fixed in the code. The optional `AnnoDescriptorFix.ini` has one key, `TextureBudgetMB`. 0 means automatic: a third of the dedicated video memory of the largest non-software adapter.
- Source layout: `src/dllmain.cpp`, `build.bat`, `out/`, `tools/exe_analysis/`.
- Build by running `build.bat` with its full path from PowerShell. `cmd //c build.bat` from Git Bash does not find it. The message "'vswhere.exe' is not recognized" comes from `vcvars64` and is harmless. The script calls `vswhere` with `-all`, because it otherwise skips Visual Studio installs it considers incomplete.
- Self-test without starting the game: `rundll32 out\d3d12.dll,SelfTest "<exe>"`. The name must be `SelfTest`. With `SelfTestW` the path arrives as ANSI and log lines are blank.

### What the tests showed

All on one PC with a save of about 30 loaded sessions:

- **Blurry island terrain:** it came from the number of loaded sessions, not from the DLL. A save without the extra test sessions was sharp. Version 1.5.0 cured it on DX11. That version raised two budgets at once, the terrain node textures (80 to 1600 MB) and the general texture budget (to 8192 MB). Which of the two did it was not separated. The automatic budget of 1.6.0 was not tested again in the game.
- The "node textures" turned out to be the `.tmc` mesh chunks (read in the code: 32 x 32 nodes each, loaded 3 at a time by 0x1DDE030). Islands with heavy chunks fill that budget alone, see [terrain-height-and-meshes.md](../islands-and-terrain/terrain-height-and-meshes.md).
- Last measurement with 1.5.0: node textures used 872 MB against the game's 80 MB. The game's own texture budget was 3,145 MB, with 2,647 MB resident.
- **Flicker:** it could not be reproduced on that PC, neither on DX11 nor DX12, even with the DLL switched off. So none of the patches is proven against a real flicker.
- Forcing `ShadowCascadeCulling=0`, or a terrain mesh cache of 5 MB, did not cause flicker on DX11. An earlier DX12 test found that `ShadowCascadeCulling=0` made flicker worse.
- On DX12 without the fix, the log had 313 errors about the `'Upload'` ring, and 0 with it.
- Not the cause of the blur: the mesh cache patch, the streamed page cache (90 to 1024 MB changed nothing), and the baked slices.

If someone reports flicker, get a scene that reproduces it and an on/off comparison before you change anything. Two patches based only on reading the code turned out to be wrong. Search `<documents>/log/Anno1800_LOGFILE_*.log` for `Increase the size of` first.

### Patch addresses (RVA, build 2024-11-11)

| Address | What |
|---|---|
| 0x1EB98D9 | Terrain mesh cache budget (`mov eax,[r8+168h]`). LRU cache object at global 0x62BC758, make-room loop 0x1EB98C0, hard cap of 2000 nodes at 0x1EB9C9B |
| 0x1EB7AEB | Streamed page cache budget (`mov dword [rdi+4], 5A00000h`). Object at `[0x62BC758]+0xD8` (+4 budget, +8 used, +0x50 pages), trim 0x1DD3130 |
| 0x1D69ECA-0x1D69F15 | DX12 upload ring sizes. `Increase the size of the dynamic resource pool 'Upload'!` in the log means a ring was full |
| 0xF993842, 0xF993926 | Cache of the ground mesh chunks (`.tmc` files), first taken for "terrain node textures"; 80 MiB fixed (`cmp dword [rdi+24h], 5000000h`, in `.text1`). Object `[0x62BC758]+0xC0` (+0x20 enabled, +0x24 bytes used), trim 0xF9937F0 (reached by a jump at 0x1DDCA80) |
| 0x1DEC590 | Sets the general texture budget. Object `[0x62BC750]+0x50` (+0xE0 used, +0xF0 low = 2/3 of high, +0xF8 high), eviction 0x1DEC6F0 |

- Texture budget formula: high = max(uint32(0.3 x adapter memory), (3 - settings[+0x180]) x 512 MiB + 256 MiB). The `mov edx,edx` at 0x1DEC627 cuts the value to 32 bits. A 16 GB card therefore gets 1792 MiB and a 24 GB card about 3.2 GB.
- The game's terrain mesh limit is 41 MB (25 MB x 1.65 at run time) and holds about 870 nodes. One view needs 50 to 100 nodes of about 45 KB each.
- The shadow cull buffers are set to 65,536 models and twice the props. The 262,144 and five times the props of version 1.3 filled the upload ring.

There is another tool with the same purpose, a C# launcher that writes into the running game. It also has a guard against an endless loop in the mesh make-room code, which can hang when the cache is over budget and nothing can be removed, and a fix for an overflow in a square transpose (0x1F7AB50). Its fixed values are 700 MiB mesh cache, 1800 MiB page cache, 1600 MiB node textures, 14336/9557 MiB texture budget, and a 3200 MiB upload ring for context 0 only. The two tools refuse each other's patched bytes, so do not run them together.

### Making a stress test

The blur was reproduced with a test mod of 20 copies of the Kingsgrove session:

- Each copy has its own session, map template and hotkey text GUID.
- The world map marker of a session is a dummy `<GUID>_0` in the group `<GUID>`, added to `world_map_01.fc` by a `world_map_01.fc.xml` patch with `<Id>$auto</Id>`.

All limits and more addresses: [rendering-limits-and-caches.md](rendering-limits-and-caches.md).
