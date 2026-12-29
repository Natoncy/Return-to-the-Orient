# Rendering limits, caches and flicker

Scope: fixed limits in the renderer and what is really known about flickering shadows and blurry terrain. Addresses are RVAs unless they start with 0x14; build with PE timestamp 2024-11-11. A finished in-memory fix exists as a separate project, AnnoDescriptorFix (`d3d12.dll` proxy).

## State of knowledge
- **No theory about the flicker is proven.** It could not be reproduced on the test PC with about 30 loaded sessions, neither on DX11 nor DX12, with the fix switched off.
- Blurry island terrain with about 30 sessions was real and was cured by larger terrain node texture and general texture budgets. Which one did it was not separated.
- Two patches based only on reading code were wrong. Get a scene that shows the problem and an on/off comparison first. Search `<documents>/log/Anno1800_LOGFILE_*.log` for `Increase the size of` (`<documents>` = the "Anno 1800" folder in the Windows Documents folder).
- Community view: late-game flicker is tied to the number of continental islands and sessions on DX12. Some flicker-fix mods strip terrain LOD meshes.

## Limits
| What | Limit | When full |
|---|---|---|
| Shadow culling, models | 26,624 objects / 6,144 batches (a variant with 106,496 / 24,576 exists but is not used) | all GPU-culled model shadows of that frame are skipped, without a log line |
| Shadow culling, props | from a settings formula, with an unused "double" flag | same |
| CPU descriptor pool (DX12) | 65,536 | wraps around |
| Permanent GPU descriptor pool (DX12) | 499,968 | runs into the per-frame slices; logs "Increase the size of the ... descriptor pool"; led to one crash |
| Upload ring for dynamic buffers (DX12) | per context | logs "Increase the size of the dynamic resource pool 'Upload'!" and the map fails |
| Terrain mesh cache | settings value x `TerrainCacheSizeFactor`, 41 MB measured at run time | removes nodes, in theory also visible ones |
| Ground mesh chunks (`.tmc`), all islands of all sessions | 80 MiB, fixed; 3 load at a time | the least recently used ones go, coarser ground is drawn: blurry |
| Ground nodes with a mesh | 2,000 | the least recently used ones go |
| Streamed terrain page cache | 90 MB, fixed | - |
| Baked terrain texture cache | 812 slices of about 426 KB (budget 209,715,200 x 1.65), one per ground node; at most 5 new ones per frame (settings +0x170) | the least recently used ones go |

- Measured peaks in one large save: 4,323 models and 29,535 props, nothing skipped. The shadow capacity was not the cause there.
- The GPU culling shaders `model_culler.fx` and `prop_culler.fx` do not check bounds when writing.
- Making cull buffers huge (262,144 models, props x 5) filled the upload ring and caused new problems. 65,536 and x 2 were fine.
- Switching off `ShadowCascadeCulling` made flicker worse in a DX12 test.
- An RTX 4090 refuses shader-visible descriptor heaps above 1 million entries.

## Addresses
| Address | What |
|---|---|
| 0x141D94D10 | creates the model cull buffers; its only caller passes "small" |
| 0x141ED6E90 | model cull dispatch, compares the CPU list with the buffer size; caller 0x141ED5290 skips the shadows; list filled in 0x141ED7670 |
| 0x141DA0F10 | prop culler; call sites of the "double" flag 0x141DA072F, 0x141DA0C97; multipliers 0x141DA108D, 0x141DA1098; dispatch 0x141F087A0 |
| 0x141D6A014, 0x141D5449A, 0x141D69DF0 | CPU pool size, permanent GPU pool size, per-frame slice offsets |
| 0x141EBA720 | baked terrain texture cache setup (settings global 0x62BC5E8, fields +0x164, +0xB0) |
| 0x1EB98C0, 0x1EB98D9 | terrain mesh cache: make room, budget (settings +0x168 and +0xB0); object at global 0x62BC758 |
| 0x1EB7AEB | page cache budget; object at `[0x62BC758]+0xD8` |
| 0x1DDE030, 0xF9937F0 | mesh chunks: request, trim; object at `[0x62BC758]+0xC0` (+0x24 bytes used, +0x3088 loading now) |
| 0x1DE252A-0x1DE37A6 | walk through the ground nodes: which are split, which are drawn |
| 0x1D5EF20, 0x1D69ECA-0x1D69F15 | dynamic buffer map (DX12), upload ring sizes |
| `[modelRenderer+0x8A8]`, `[propRenderer+0xA8]` (prop renderer global 0x62BC688) | per-cascade culling switches |

## Settings
`<documents>/config/engine.ini` holds `DeviceType` (DX11 or DX12) and `ExtendedCameraDistance`.
